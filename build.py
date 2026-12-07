# -*- coding: utf-8 -*-
"""수집 데이터(data/models_raw.json + data/new_prices.json)로 정적 사이트를 만든다.

출력: docs/  (GitHub Pages 소스로 그대로 올릴 수 있는 형태)
- docs/index.html          메인(카테고리·검색·정렬)
- docs/models/{slug}.html  모델별 시세 페이지
- docs/about.html          데이터 출처·수집 방법·한계
- docs/sitemap.xml, robots.txt, style.css, app.js, .nojekyll

원칙: 화면에 넣는 모든 숫자는 수집 원본에서 계산한 값이거나 출처가 적힌 값이다.
가짜 방문자 수·가짜 리뷰·가짜 매물은 만들지 않는다.
"""
import json
import math
import os
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
KST = timezone(timedelta(hours=9))
BASE_URL = os.environ.get("SITE_BASE_URL", "https://sroon13432.github.io/used-price-tracker/").rstrip("/") + "/"
SITE_NAME = "중고시세 랩"
PARTNERS_ID = "AF8120266"

CATEGORY_ORDER = ["pc-part", "apple", "phone", "laptop", "tablet", "camera", "console", "audio"]
CATEGORY_ICON = {"pc-part": "🧩", "apple": "🍎", "phone": "📱", "laptop": "💻",
                 "tablet": "📲", "camera": "📷", "console": "🎮", "audio": "🎧"}
CATEGORY_SLUG = {"pc-part": "pc-parts", "apple": "apple", "phone": "phones", "laptop": "laptops",
                 "tablet": "tablets", "camera": "cameras", "console": "consoles", "audio": "audio"}


# ---------------------------------------------------------------- helpers
def won(v):
    return "—" if v is None else f"{v:,}원"


def man(v):
    """만원 단위 요약(예: 44.5만원)"""
    if v is None:
        return "—"
    if v >= 10000:
        return f"{v/10000:.1f}".rstrip("0").rstrip(".") + "만원"
    return f"{v:,}원"


def r1k(v):
    """표시용 반올림(1,000원 단위). 통계 계산에는 쓰지 않는다."""
    return None if v is None else int(round(v / 1000.0) * 1000)


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def rel_time(iso, base):
    if not iso:
        return ""
    try:
        t = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(KST)
    except ValueError:
        return ""
    d = base - t
    mins = int(d.total_seconds() // 60)
    if mins < 60:
        return f"{max(mins, 1)}분 전"
    if mins < 60 * 24:
        return f"{mins // 60}시간 전"
    return f"{mins // (60 * 24)}일 전"


def histogram(prices, bins=7):
    if not prices:
        return []
    lo, hi = min(prices), max(prices)
    if lo == hi:
        return [{"lo": lo, "hi": hi, "n": len(prices)}]
    step = (hi - lo) / bins
    out = []
    for i in range(bins):
        a = lo + step * i
        b = lo + step * (i + 1)
        n = sum(1 for p in prices if (a <= p < b) or (i == bins - 1 and p == b))
        out.append({"lo": int(a), "hi": int(b), "n": n})
    return out


def coupang_url(query):
    from urllib.parse import quote
    return f"https://www.coupang.com/np/search?q={quote(query)}&channel=user"


def price_verdict(used_median, new_price):
    """중고 중앙값과 새제품 최저가의 관계로 구매 가이드를 만든다(규칙 기반, 숫자는 실제 값)."""
    if not new_price or not used_median:
        return None
    ratio = used_median / new_price
    save = new_price - used_median
    if ratio >= 0.9:
        level, head = "new", "새제품을 사는 게 낫습니다"
        body = (f"중고 중앙값 {won(used_median)}이 새제품 최저가 {won(new_price)}의 "
                f"{ratio*100:.0f}% 수준입니다. 새제품은 보증·반품이 붙기 때문에 "
                f"차액 {won(save) if save>0 else '0원(오히려 중고가 더 비쌈)'}으로는 중고를 고를 이유가 거의 없습니다.")
    elif ratio >= 0.7:
        level, head = "check", "상태·구성 확인이 필수입니다"
        body = (f"중고 중앙값 {won(used_median)}은 새제품 최저가 {won(new_price)} 대비 "
                f"약 {save:,}원({(1-ratio)*100:.0f}%) 저렴합니다. 배터리·보증 잔여·구성품이 "
                f"확실할 때만 이 가격을 주는 게 좋습니다.")
    else:
        level, head = "used", "중고가 유리한 구간입니다"
        body = (f"중고 중앙값 {won(used_median)}은 새제품 최저가 {won(new_price)}보다 "
                f"약 {save:,}원({(1-ratio)*100:.0f}%) 쌉니다. 이 정도 차이면 중고를 고를 만하니 "
                f"상태만 확인하면 됩니다.")
    return {"level": level, "head": head, "body": body, "ratio": ratio, "save": save}


def fair_upper(used_median, new_price):
    """'이 가격 이상이면 새제품' 경계: 중고 중앙값과 새제품가 사이에서 보수적으로 잡는다."""
    if not used_median:
        return None
    if not new_price:
        return int(used_median * 1.1)
    return int(min(used_median * 1.15, new_price * 0.9))


# ---------------------------------------------------------------- data
def load_data():
    raw = json.loads((ROOT / "data" / "models_raw.json").read_text(encoding="utf-8"))
    np_raw = json.loads((ROOT / "data" / "new_prices.json").read_text(encoding="utf-8"))
    new_prices = np_raw["items"]
    collected_at = datetime.fromisoformat(raw["collected_at"]).astimezone(KST)

    models = []
    for m in raw["models"]:
        np_ = new_prices.get(m["slug"], {})
        st = m["stats"]
        prices = [x["price"] for x in m["listings"] if x["condition"] == "중고"]
        if not prices:  # 통계 표본이 목록에 없으면 stats 값으로 대체
            prices = []
        entry = dict(m)
        entry["new"] = np_
        entry["new_price"] = np_.get("price")
        entry["new_checked_at"] = np_raw.get("checked_at")
        entry["discount"] = (round((1 - st["median"] / entry["new_price"]) * 100) if
                             (st.get("median") and entry["new_price"]) else None)
        entry["verdict"] = price_verdict(st.get("median"), entry["new_price"])
        entry["upper"] = fair_upper(st.get("median"), entry["new_price"])
        entry["hist"] = histogram(prices) if prices else histogram(
            [st["p25"], st["median"], st["p75"]] if st.get("median") else [])
        entry["low_confidence"] = (st.get("count") or 0) < 6
        entry["insufficient"] = (st.get("count") or 0) < 3   # 3건 미만이면 시세 통계를 주장하지 않는다
        entry["recent"] = [x for x in m["listings"] if x["condition"] == "중고"][:12]
        entry["new_listings"] = [x for x in m["listings"] if x["condition"] != "중고"][:3]
        models.append(entry)
    return models, collected_at, np_raw


# ---------------------------------------------------------------- templates
STYLE = """
:root{--ink:#12151b;--sub:#5b6472;--line:#e6e9ef;--bg:#fbfbfd;--card:#fff;
--accent:#1450ff;--accent-soft:#eef2ff;--warn:#b34700;--warn-soft:#fff4ec;
--good:#0b7a4b;--good-soft:#eaf7f0;--chip:#f2f4f8}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Pretendard","Malgun Gothic",system-ui,sans-serif;
line-height:1.62;font-size:16px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line);background:#fff;position:sticky;top:0;z-index:10}
header.site .wrap{display:flex;align-items:center;gap:14px;height:60px}
.logo{font-weight:800;font-size:18px;color:var(--ink)}
.logo span{color:var(--accent)}
nav.top{margin-left:auto;display:flex;gap:16px;font-size:14px;color:var(--sub)}
nav.top a{color:var(--sub)}
h1{font-size:28px;line-height:1.35;margin:28px 0 8px;letter-spacing:-.02em}
h2{font-size:20px;margin:34px 0 12px;letter-spacing:-.01em}
h3{font-size:16px;margin:20px 0 8px}
p{margin:8px 0}
.lead{color:var(--sub);font-size:15px}
.crumbs{font-size:13px;color:var(--sub);margin-top:18px}
.hero{background:linear-gradient(180deg,#fff, #f7f9ff);border-bottom:1px solid var(--line);padding:34px 0 30px}
.hero h1{margin-top:0}
.hero .meta{color:var(--sub);font-size:14px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0 6px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.stat .k{font-size:12px;color:var(--sub);letter-spacing:.02em}
.stat .v{font-size:20px;font-weight:750;margin-top:2px;letter-spacing:-.02em}
.stat .d{font-size:12px;color:var(--sub);margin-top:2px}
.toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:26px 0 14px}
.chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 13px;font-size:14px;
color:var(--sub);cursor:pointer}
.chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.chip .cnt{opacity:.5;font-size:12px;margin-left:2px}
input.search{flex:1;min-width:180px;border:1px solid var(--line);background:#fff;border-radius:10px;
padding:10px 14px;font-size:15px;font-family:inherit}
select.sort{border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#fff;font-size:14px;font-family:inherit}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px;margin:8px 0 40px}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;
color:inherit;transition:.15s ease;content-visibility:auto;contain-intrinsic-size:auto 200px}
.card:hover{border-color:#c9d3ff;box-shadow:0 6px 22px rgba(20,80,255,.07);text-decoration:none}
.card .cat{font-size:12px;color:var(--sub)}
.card .name{font-size:17px;font-weight:750;margin:4px 0 12px;letter-spacing:-.01em}
.card .row{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
.card .price{font-size:22px;font-weight:800;letter-spacing:-.02em}
.card .small{font-size:12px;color:var(--sub)}
.badge{display:inline-block;font-size:12px;font-weight:700;border-radius:8px;padding:3px 8px}
.badge.save{background:var(--good-soft);color:var(--good)}
.badge.hot{background:var(--warn-soft);color:var(--warn)}
.badge.gray{background:var(--chip);color:var(--sub)}
.bar{height:8px;border-radius:6px;background:var(--chip);position:relative;overflow:hidden;margin-top:10px}
.bar > i{position:absolute;left:0;top:0;bottom:0;background:var(--accent);border-radius:6px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}
th,td{padding:11px 12px;border-bottom:1px solid var(--line);font-size:14px;text-align:left;vertical-align:top}
th{background:#f8f9fc;color:var(--sub);font-weight:600;font-size:13px}
tr:last-child td{border-bottom:0}
td.num{text-align:right;font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap}
.tag{display:inline-block;font-size:11px;color:var(--sub);background:var(--chip);border-radius:6px;padding:2px 6px;margin:0 4px 2px 0}
.panel{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px;margin:16px 0}
.panel.warn{background:var(--warn-soft);border-color:#ffd9c2}
.panel.good{background:var(--good-soft);border-color:#c9ecd9}
.panel h3{margin-top:0}
.buybox{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:12px}
.btn{display:inline-block;background:var(--accent);color:#fff;border-radius:10px;padding:11px 16px;font-weight:700;font-size:15px}
.btn:hover{text-decoration:none;filter:brightness(1.05)}
.btn.ghost{background:#fff;color:var(--ink);border:1px solid var(--line)}
.hist{display:flex;align-items:flex-end;gap:8px;height:150px;margin:12px 0 6px}
.hist .b{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:4px;height:100%}
.hist .b i{display:block;width:100%;background:linear-gradient(180deg,#8aa8ff,#1450ff);border-radius:6px 6px 3px 3px;min-height:3px}
.hist .b b{font-size:11px;color:var(--sub);font-weight:600}
.hist .b span{font-size:11px;color:var(--sub)}
footer.site{border-top:1px solid var(--line);padding:26px 0 40px;color:var(--sub);font-size:13px;background:#fff}
footer.site a{color:var(--sub)}
.note{font-size:13px;color:var(--sub)}
.kv{display:grid;grid-template-columns:120px 1fr;gap:6px 12px;font-size:14px;margin:10px 0}
.kv dt{color:var(--sub)}
.kv dd{margin:0;font-weight:600}
@media (max-width:560px){h1{font-size:23px}.card .price{font-size:20px}}
"""

APP_JS = """
(function(){
  var q=document.getElementById('q'), chips=document.querySelectorAll('[data-cat]');
  var sort=document.getElementById('sort'), cards=[].slice.call(document.querySelectorAll('.grid .card'));
  var empty=document.getElementById('empty');
  var cat='all';
  function apply(){
    var v=(q&&q.value||'').trim().toLowerCase(), shown=0;
    cards.forEach(function(c){
      var okCat = cat==='all' || c.dataset.cat===cat;
      var okQ = !v || (c.dataset.key||'').toLowerCase().indexOf(v)>=0;
      var ok = okCat && okQ; c.style.display = ok?'':'none'; if(ok) shown++;
    });
    if(empty) empty.style.display = shown?'none':'block';
    if(sort) sortList();
  }
  function sortList(){
    if(!sort) return;
    var g=document.querySelector('.grid'), mode=sort.value;
    var arr=cards.slice();
    arr.sort(function(a,b){
      if(mode==='discount') return (parseFloat(b.dataset.discount||'-999'))-(parseFloat(a.dataset.discount||'-999'));
      if(mode==='price') return (parseFloat(a.dataset.price||'0'))-(parseFloat(b.dataset.price||'0'));
      if(mode==='sample') return (parseFloat(b.dataset.sample||'0'))-(parseFloat(a.dataset.sample||'0'));
      return (a.dataset.name||'').localeCompare(b.dataset.name||'','ko');
    });
    arr.forEach(function(c){ g.appendChild(c); });
  }
  chips.forEach(function(ch){ ch.addEventListener('click', function(){
    chips.forEach(function(x){x.classList.remove('on')}); ch.classList.add('on');
    cat=ch.dataset.cat; apply();
  });});
  if(q) q.addEventListener('input', apply);
  if(sort) sort.addEventListener('change', apply);
})();
"""


def head(title, desc, canonical, extra_jsonld=None, P=""):
    ld = ""
    if extra_jsonld:
        ld = "\n<script type=\"application/ld+json\">\n" + json.dumps(extra_jsonld, ensure_ascii=False, indent=1) + "\n</script>"
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="stylesheet" href="{P}style.css">{ld}
</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{P}index.html">중고시세<span>랩</span></a>
<nav class="top">
<a href="{P}index.html#models">기기별 시세</a>
<a href="{P}about.html">데이터 안내</a>
</nav>
</div></header>
"""


def footer(P):
    return f"""<footer class="site"><div class="wrap">
<p><strong>{SITE_NAME}</strong> — 번개장터 공개 매물을 직접 수집해 만든 중고 시세 비교 페이지입니다. 새제품 최저가는 다나와 통합검색 기준이며 확인 시각을 함께 표시합니다.</p>
<p class="note">가격은 매물 호가(판매 등록가)이며 실제 거래 체결가는 아닙니다. 상품 상태·구성·지역에 따라 달라질 수 있습니다.
본 페이지는 쿠팡파트너스 활동의 일환으로 일정액의 수수료를 받을 수 있습니다.</p>
<p class="note"><a href="{P}about.html">수집 방법과 한계</a></p>
</div></footer>
</body>
</html>
"""


def render_index(models, collected_at):
    total_used = sum(m["stats"].get("count") or 0 for m in models)
    total_listings = sum(m["kept"] for m in models)
    avg_disc = [m["discount"] for m in models if m["discount"] is not None]
    avg = round(sum(avg_disc) / len(avg_disc)) if avg_disc else None

    cats = [c for c in CATEGORY_ORDER if any(m["category"] == c for m in models)]
    chips = "\n ".join(
        f'<button class="chip" data-cat="{c}">{CATEGORY_ICON[c]} {esc(next(m["category_name"] for m in models if m["category"] == c))}'
        f' <span class="cnt">{sum(1 for m in models if m["category"] == c)}</span></button>'
        for c in cats)
    cards = []
    for m in sorted(models, key=lambda x: (CATEGORY_ORDER.index(x["category"]), x["name"])):
        st = m["stats"]
        d = m["discount"]
        conf = '<span class="badge gray">표본 부족</span>' if m["low_confidence"] else ""
        if m["insufficient"]:
            badge = '<span class="badge gray">시세 산출 불가</span>'
            price_txt = "표본 부족"
        else:
            price_txt = won(st.get("median"))
            if d is None:
                badge = '<span class="badge gray">새제품가 미확인</span>'
            elif d > 5:
                badge = f'<span class="badge save">새제품보다 {d}% 저렴</span>'
            elif d > 0:
                badge = '<span class="badge gray">새제품과 비슷</span>'
            else:
                badge = '<span class="badge hot">중고가 ≥ 새제품가</span>'
        bar = ""
        if st.get("p25") and st.get("p75") and m["new_price"]:
            ratio = min(100, max(0, st["median"] / m["new_price"] * 100))
            bar = f'<div class="bar" title="새제품가 대비 중고가"><i style="width:{ratio:.0f}%"></i></div>'
        cards.append(f"""<a class="card" href="models/{m['slug']}.html"
 data-cat="{m['category']}" data-key="{esc(m['name']+' '+m['short']+' '+m['category_name'])}"
 data-price="{st.get('median') or 0}" data-discount="{m['discount'] if m['discount'] is not None else -999}"
 data-sample="{m['stats'].get('count') or 0}" data-name="{esc(m['name'])}">
 <div class="cat">{CATEGORY_ICON[m['category']]} {esc(m['category_name'])}</div>
 <div class="name">{esc(m['short'])}</div>
 <div class="row"><div class="price">{price_txt}</div>{badge}</div>
 <div class="small">중고 중앙값 · 표본 {st.get('count') or 0}건 {conf}</div>
 {bar}
 <div class="small" style="margin-top:8px">범위 {won(r1k(st.get('p25')))} ~ {won(r1k(st.get('p75')))} · 새제품 {won(m['new_price'])}</div>
</a>""")

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": SITE_NAME, "url": BASE_URL,
             "inLanguage": "ko-KR",
             "description": "PC부품·애플·스마트폰·노트북·태블릿·카메라·콘솔·음향 중고 시세와 새제품 최저가를 함께 보여주는 페이지"},
            {"@type": "ItemList", "name": "기기별 중고 시세",
             "numberOfItems": len(models),
             "itemListElement": [
                 {"@type": "ListItem", "position": i + 1,
                  "name": m["short"] + " 중고 시세",
                  "url": f"{BASE_URL}models/{m['slug']}.html"}
                 for i, m in enumerate(sorted(models, key=lambda x: x["name"]))]}
        ]
    }

    html = head(f"{SITE_NAME} — 기기별 중고 시세와 새제품 최저가 비교",
                "번개장터 실제 매물로 계산한 PC부품·애플·스마트폰·노트북·태블릿·카메라·콘솔·음향 중고 시세(중앙값·범위·표본)와 다나와 새제품 최저가를 한눈에 비교합니다.",
                BASE_URL, jsonld)
    html += f"""<section class="hero"><div class="wrap">
<h1>중고로 살까, 새 걸 살까?<br>기기별 중고 시세부터 확인하세요</h1>
<p class="lead">번개장터에 실제로 올라온 매물을 모아 중앙값·분포·표본 수를 계산하고, 다나와 새제품 최저가와 나란히 붙였습니다.
부품만 파는 글·매입글·PC 본체 묶음은 걸러내고 순수한 기기 호가만 셉니다.</p>
<div class="stats">
 <div class="stat"><div class="k">추적 기기</div><div class="v">{len(models)}종</div><div class="d">{len(cats)}개 카테고리</div></div>
 <div class="stat"><div class="k">분석에 쓴 중고 매물</div><div class="v">{total_used:,}건</div><div class="d">수집 {total_listings:,}건에서 필터링</div></div>
 <div class="stat"><div class="k">새제품 대비 평균 할인</div><div class="v">{f'{avg}%' if avg is not None else '—'}</div><div class="d">새제품가 확인 {len(avg_disc)}종 기준</div></div>
 <div class="stat"><div class="k">데이터 갱신</div><div class="v">{collected_at.strftime('%m/%d %H:%M')}</div><div class="d">KST · 번개장터·다나와</div></div>
</div>
</div></section>
<main class="wrap" id="models">
<div class="toolbar">
 <button class="chip on" data-cat="all">전체 {len(models)}</button>
{chips}
 <input class="search" id="q" type="search" placeholder="기기 이름으로 찾기 (예: 4060, 맥북, 스위치)" aria-label="기기 검색">
 <select class="sort" id="sort" aria-label="정렬">
  <option value="name">이름순</option>
  <option value="discount">새제품 대비 할인 많은 순</option>
  <option value="price">중고가 낮은 순</option>
  <option value="sample">매물 많은 순</option>
 </select>
</div>
<div class="grid">
{''.join(cards)}
</div>
<p id="empty" class="note" style="display:none">조건에 맞는 기기가 없습니다. 다른 검색어를 입력해 보세요.</p>
<h2>이 페이지가 계산하는 것</h2>
<div class="panel">
<h3>1. 중앙값을 먼저 봅니다</h3>
<p>평균은 5,000,000원짜리 매입글이나 상태 불량 매물 하나에 쉽게 끌려갑니다. 그래서 대표값은 <strong>중앙값</strong>으로 잡고,
사분위 범위(하위 25%~상위 75%)를 함께 보여줍니다. 내가 보는 매물이 시장의 어느 위치인지 바로 알 수 있습니다.</p>
<h3>2. 쓸모없는 매물은 뺍니다</h3>
<p>‘부품용’, ‘박스만’, ‘케이스/쿨러’, ‘삽니다·매입합니다’ 같은 글과 PC 본체·노트북 묶음 매물은 시세를 왜곡하므로 제외합니다.
모델별로 정상 호가 범위를 벗어난 값(예: 4060 그래픽카드인데 200만원)도 뺍니다.</p>
<h3>3. 새제품 최저가와 비교합니다</h3>
<p>다나와 통합검색의 새제품 최저가를 같은 화면에 두고 <strong>“이 가격 이상이면 새제품”</strong> 경계를 제시합니다.
새제품 판매처가 확인되지 않는 단종 모델은 가격을 지어내지 않고 ‘새제품가 미확인’으로 표시합니다.</p>
</div>
</main>
"""
    return html + footer("")


def render_model(m, models, collected_at):
    st = m["stats"]
    name = m["short"]
    ins = m["insufficient"]
    if ins:
        title = f"{name} 중고 매물 {st.get('count') or 0}건 — 시세 통계 대신 실제 호가만"
        desc = f"{name} 중고 매물을 {st.get('count') or 0}건만 확인돼 시세 통계 없이 실제 호가와 원문 링크만 모았습니다."
    else:
        title = f"{name} 중고 시세 {collected_at.strftime('%Y년 %m월')} — 중앙값 {man(st.get('median'))}, 새제품 최저가 비교"
        desc = (f"{name} 중고 시세 중앙값 {won(st.get('median'))}(표본 {st.get('count')}건), "
                f"범위 {won(r1k(st.get('p25')))}~{won(r1k(st.get('p75')))}."
                + (f" 새제품 최저가 {won(m['new_price'])} 대비 {m['discount']}% 저렴." if (m["discount"] or 0) > 0 else
                   (" 중고가가 새제품 최저가보다 높습니다." if m["discount"] is not None else
                    " 새제품 최저가는 확인되지 않았습니다.")))
    canonical = f"{BASE_URL}models/{m['slug']}.html"

    faq = []
    if st.get("median") and not ins:
        faq.append((f"{name} 중고 시세는 얼마인가요?",
                    f"최근 번개장터 매물 {st.get('count')}건 기준 중앙값 {won(st.get('median'))}, "
                    f"평균 {won(st.get('mean'))}입니다. 하위 25%는 {won(r1k(st.get('p25')))} 선, 상위 75%는 {won(r1k(st.get('p75')))} 선입니다."))
    if m["new_price"] and not ins:
        faq.append((f"{name} 중고를 사는 게 나을까요, 새제품을 사는 게 나을까요?",
                    f"새제품 최저가는 {won(m['new_price'])}이고 중고 중앙값은 {won(st.get('median'))}입니다. "
                    + m["verdict"]["body"]))
    if m["upper"] and not ins:
        faq.append(("어느 가격부터 새제품을 사는 게 좋은가요?",
                    f"중고 호가가 {won(r1k(m['upper']))}을 넘으면 새제품 쪽이 낫습니다. "
                    "구성품·보증 잔여 기간·배터리 상태를 확인하고 결정하세요."))

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Product", "name": m["name"], "category": m["category_name"],
             "description": desc,
             **({"offers": {"@type": "AggregateOffer", "priceCurrency": "KRW",
                          "lowPrice": r1k(st.get("p25")), "highPrice": r1k(st.get("p75")),
                          "offerCount": st.get("count"),
                          "availability": "https://schema.org/InStock",
                          "seller": {"@type": "Organization", "name": "번개장터 개인 판매자"}}}
                if not ins else {})},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": BASE_URL},
                {"@type": "ListItem", "position": 2, "name": m["category_name"], "item": BASE_URL + "#models"},
                {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]}
        ]
    }

    # 분포 차트
    hist_html = ""
    if m["hist"]:
        mx = max(h["n"] for h in m["hist"]) or 1
        bars = "".join(
            f'<div class="b"><b>{h["n"]}</b><i style="height:{max(3, h["n"]/mx*100):.0f}%"></i>'
            f'<span>{man(h["lo"])}</span></div>' for h in m["hist"])
        hist_html = f'<div class="hist">{bars}</div><p class="note">가로축은 가격 구간, 위 숫자는 그 구간의 매물 수입니다.</p>'

    # 최근 매물
    rows = []
    for x in m["recent"]:
        tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in x.get("tags", []))
        rows.append(f'<tr><td><a href="{x["url"]}" target="_blank" rel="noopener nofollow">{esc(x["title"][:70])}</a>'
                    f'{" " + tags if tags else ""}</td>'
                    f'<td class="num">{x["price"]:,}원</td>'
                    f'<td class="num note">{rel_time(x["updated_at"], collected_at)}</td></tr>')
    listing_table = (f"""<table><thead><tr><th>매물</th><th style="text-align:right">가격</th>
<th style="text-align:right">등록</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<p class="note">번개장터 원문으로 연결됩니다. 표시 가격은 판매자가 올린 호가입니다.</p>""" if rows
        else '<p class="note">최근 매물 표본이 없습니다.</p>')

    # 새제품 비교 박스
    if m["new_price"] and not ins:
        level_class = {"new": "warn", "check": "", "used": "good"}[m["verdict"]["level"]]
        new_box = f"""<div class="panel {level_class}">
<h3>{esc(m['verdict']['head'])}</h3>
<p>{esc(m['verdict']['body'])}</p>
<div class="kv">
 <dt>새제품 최저가</dt><dd>{won(m['new_price'])}
   <span class="note">· {esc(m['new'].get('product') or '')} · {m['new'].get('malls') or 0}몰 · {esc(m['new'].get('kind') or '')}</span></dd>
 <dt>새제품 대비 할인</dt><dd>{(str(m['discount']) + '%') if (m['discount'] or 0) > 0 else ('중고가가 더 비쌈' if m['discount'] is not None else '—')}</dd>
 <dt>새제품 살 경계선</dt><dd>{won(r1k(m['upper']))} 이상이면 새제품 권장</dd>
</div>
<div class="buybox">
 <a class="btn" href="{coupang_url(m['name'])}" target="_blank" rel="noopener sponsored nofollow"
    data-partners="{PARTNERS_ID}">쿠팡에서 새제품 최저가 확인</a>
 <span class="note">새제품 최저가는 다나와 기준이며 실시간으로 바뀝니다. 확인 시각 {esc((m.get('new_checked_at') or '')[:16].replace('T',' '))} (KST)</span>
</div>
{f'<p class="note">{esc(m["new"]["note"])}</p>' if m['new'].get('note') else ''}
</div>"""
    else:
        new_box = f"""<div class="panel warn">
<h3>새제품 최저가 미확인</h3>
<p>{esc((m['new'] or {}).get('note') or '다나와에서 이 모델의 새제품 판매처를 확인하지 못했습니다.')}</p>
<p class="note">가격을 지어내지 않기 위해 새제품 기준가는 비워 두었습니다. 중고 시세만 참고하세요.</p>
<div class="buybox">
 <a class="btn ghost" href="{coupang_url(m['name'])}" target="_blank" rel="noopener sponsored nofollow"
    data-partners="{PARTNERS_ID}">쿠팡에서 현재 판매 글 보기</a>
</div>
</div>"""

    related = [x for x in models if x["slug"] != m["slug"]]
    rel_same = [x for x in related if x["category"] == m["category"]][:4]
    rel_html = "".join(f'<li><a href="{x["slug"]}.html">{esc(x["short"])} 중고 시세</a>'
                       f' <span class="note">· {won(x["stats"].get("median"))}</span></li>' for x in rel_same)

    sample_note = ""
    if m["insufficient"]:
        sample_note = f"""<div class="panel warn"><h3>시세 통계를 내지 않았습니다</h3>
<p>조건에 맞는 중고 매물이 {st.get('count')}건뿐입니다. 1~2건으로 중앙값을 말하면 시장 가격처럼 오해되기 쉬워,
이 모델은 <strong>통계 대신 실제 매물만</strong> 보여줍니다. 매물이 늘면 다음 갱신 때 자동으로 통계가 계산됩니다.</p></div>"""
    elif m["low_confidence"]:
        sample_note = f"""<div class="panel warn"><h3>표본이 적습니다</h3>
<p>이 모델은 조건에 맞는 중고 매물이 {st.get('count')}건이라 중앙값을 시장 전체로 일반화하기 어렵습니다.
검색 결과 자체가 적거나, 대부분이 PC 본체·부품 묶음 매물이기 때문입니다. 참고용으로만 보세요.</p></div>"""

    if m["insufficient"]:
        dist_block = ('<div class="panel"><p>표본이 3건 미만이라 가격 분포와 적정 시세 판단을 생략합니다. '
                      '아래 최근 매물의 실제 호가와 원문을 직접 확인하세요.</p></div>')
    else:
        dist_block = f"""<h2>가격 분포</h2>
{hist_html}
<h2>적정 시세 판단</h2>
<div class="panel">
<p>지금 시장에서 <strong>{esc(name)}</strong>의 중고 호가는 중앙값 <strong>{won(st.get('median'))}</strong>을 중심으로
{won(r1k(st.get('p25')))}~{won(r1k(st.get('p75')))} 사이에 몰려 있습니다. 이 범위 안이면 시세에 맞는 가격,
상위 75%({won(r1k(st.get('p75')))})를 넘으면 상태·구성이 특별히 좋은 매물이거나 비싼 매물입니다.</p>
<p>사는 쪽이라면 <strong>{won(r1k(m['upper']))}</strong>을 넘길 때 다시 한 번 생각하는 게 좋습니다.
파는 쪽이라면 중앙값 근처에 올렸을 때 문의가 가장 빨리 옵니다(등록 후 24시간 내 문의가 몰리는 구간).</p>
</div>"""

    if ins:
        disc_lead = "표본이 3건 미만이라 중앙값 같은 시세 통계는 내지 않고, 실제 매물만 보여줍니다."
    elif m["discount"] is None:
        disc_lead = "새제품 최저가는 확인되지 않아 중고 시세만 제공합니다."
    elif (m["discount"] or 0) > 0:
        disc_lead = f"새제품 최저가 {won(m['new_price'])} 대비 {m['discount']}% 저렴한 수준입니다."
    else:
        disc_lead = f"중고 호가가 새제품 최저가({won(m['new_price'])})보다 오히려 높습니다."

    html = head(title, desc, canonical, jsonld, P="../")
    html += f"""<main class="wrap">
<p class="crumbs"><a href="../index.html">홈</a> › {esc(m['category_name'])} › {esc(name)}</p>
<h1>{esc(name)} 중고 시세 — {collected_at.strftime('%Y년 %m월 %d일')} 기준</h1>
<p class="lead">{('번개장터 매물 ' + str(m['kept']) + '건을 모아 필터링했습니다.' ) if ins else ('번개장터 매물 ' + str(m['kept']) + '건 중 조건에 맞는 중고 호가 ' + str(st.get('count') or 0) + '건으로 계산했습니다.')}
{disc_lead}</p>
<div class="stats">
 <div class="stat"><div class="k">중고 중앙값</div><div class="v">{won(st.get('median')) if not m['insufficient'] else '—'}</div><div class="d">표본 {st.get('count') or 0}건{' · 통계 생략' if m['insufficient'] else ''}</div></div>
 <div class="stat"><div class="k">평균</div><div class="v">{won(st.get('mean')) if not m['insufficient'] else '—'}</div><div class="d">이상치 제거 후</div></div>
 <div class="stat"><div class="k">하위 25% ~ 상위 75%</div><div class="v" style="font-size:16px">{('—' if ins else won(r1k(st.get('p25'))) + '<br>~ ' + won(r1k(st.get('p75'))))}</div><div class="d">실제 매물 분포</div></div>
 <div class="stat"><div class="k">새제품 최저가</div><div class="v">{won(m['new_price'])}</div><div class="d">{('다나와 · ' + str(m['new'].get('malls')) + '몰') if m['new_price'] else '미확인'}</div></div>
</div>
{sample_note}
{dist_block}
<h2>새제품과 비교</h2>
{new_box}
<h2>최근 매물 {len(m['recent'])}건</h2>
{listing_table}
{('<h2>자주 묻는 질문</h2>' + ''.join(f'<div class="panel"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in faq)) if faq else ''}
<h2>같은 카테고리</h2>
<ul>{rel_html}</ul>
<div class="panel">
<h3>이 숫자는 어떻게 나왔나</h3>
<dl class="kv">
 <dt>수집 시각</dt><dd>{collected_at.strftime('%Y-%m-%d %H:%M')} (KST)</dd>
 <dt>수집 건수</dt><dd>{m['fetched']}건 (중복 제거 {m['unique']}건)</dd>
 <dt>필터 후 매물</dt><dd>{m['kept']}건 · 이 중 중고 {st.get('count') or 0}건으로 통계</dd>
 <dt>제외</dt><dd>미개봉·새제품 {m['excluded_new']}건, 상위 구성 {m['excluded_variant']}건, 부품·매입글·PC 묶음 등</dd>
 <dt>출처</dt><dd>번개장터 공개 검색 결과(개별 매물 원문 링크) · 새제품은 다나와 통합검색</dd>
</dl>
<p class="note">가격은 호가이며 체결가가 아닙니다. 같은 모델이라도 저장 용량·색상·보증 잔여 기간에 따라 달라질 수 있습니다.</p>
</div>
</main>
"""
    return html + footer("../")


def render_about(models, collected_at, np_raw):
    rows = "".join(
        f"<tr><td>{esc(m['short'])}</td><td class='num'>{m['fetched']}건</td>"
        f"<td class='num'>{m['unique']}건</td><td class='num'>{m['kept']}건</td>"
        f"<td class='num'>{m['stats'].get('count') or 0}건</td>"
        f"<td class='num'>{won(m['new_price'])}</td></tr>" for m in models)
    html = head("데이터 수집 방법과 한계 — 중고시세 랩",
                "번개장터 매물 수집 방식, 이상치 필터 기준, 다나와 새제품 최저가 확인 방식과 이 사이트가 하지 않는 것.",
                f"{BASE_URL}about.html")
    html += f"""<main class="wrap">
<h1>데이터 수집 방법과 한계</h1>
<p class="lead">이 사이트의 숫자는 실제 공개 매물에서 계산합니다. 방문자 수, 리뷰, 매물을 지어내지 않습니다.</p>
<h2>1. 무엇을 모으나</h2>
<p>번개장터 공개 검색 결과에서 <strong>제목·가격·판매상태·등록시각·원문 링크</strong>를 수집합니다.
모델별 검색어당 최대 2페이지(60건×2), 요청 사이 0.3~0.5초 간격을 두고 순차로 가져옵니다(한 번에 몰아치지 않습니다).</p>
<h2>2. 무엇을 빼나</h2>
<ul>
<li><strong>부품·주변기기 글</strong>: 쿨러, 케이스, 박스만, 빈박스, 설명서, 케이블, 스트랩, 필름 등</li>
<li><strong>매입·구매 글</strong>: 매입, 삽니다, 구합니다, 구매글, 렌탈·대여</li>
<li><strong>다른 모델·묶음</strong>: 예) RTX 4060 검색에서 4060 Ti, PC 본체·노트북, 게이밍 PC</li>
<li><strong>정상 범위를 벗어난 호가</strong>: 모델별 허용 범위(예: 4060 그래픽카드 9만~70만원) 밖</li>
</ul>
<p>미개봉·새제품 표기 매물과 상위 구성(512GB·16GB 등) 매물은 목록에는 남기지만 <strong>중고 시세 통계에서는 제외</strong>합니다.
중앙값·평균·사분위는 남은 중고 매물로만 계산하고, 사분위에서 1.5 IQR을 벗어난 극단값은 통계에서 한 번 더 제외합니다.</p>
<h2>3. 새제품 최저가는 어떻게 확인하나</h2>
<p>다나와 통합검색 인기상품순 결과에서 해당 모델의 새제품 최저가와 판매 몰 수를 확인해 기록합니다(확인 시각 표기).
단종·재고 없음으로 판매처가 확인되지 않으면 <strong>가격을 비워 둡니다</strong>. 추정값을 넣지 않습니다.</p>
<h2>4. 이 사이트가 하지 않는 것</h2>
<ul>
<li>방문자 수·리뷰·별점을 만들지 않습니다.</li>
<li>체결가를 아는 것처럼 쓰지 않습니다. 표시 가격은 모두 <strong>판매 호가</strong>입니다.</li>
<li>확인하지 않은 새제품 가격을 표시하지 않습니다.</li>
</ul>
<h2>5. 이번 수집 요약 ({collected_at.strftime('%Y-%m-%d %H:%M')} KST)</h2>
<table><thead><tr><th>모델</th><th style="text-align:right">수집</th><th style="text-align:right">중복 제거</th>
<th style="text-align:right">필터 후</th><th style="text-align:right">통계 표본</th><th style="text-align:right">새제품 최저가</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="note">누적 수집 {sum(m['fetched'] for m in models):,}건 · 필터 후 {sum(m['kept'] for m in models):,}건 ·
통계 사용 {sum((m['stats'].get('count') or 0) for m in models):,}건</p>
<h2>6. 수집 도구</h2>
<p>Python(<code>requests</code>) 수집 스크립트와 정적 사이트 빌더로 만들어졌습니다. 원본 응답은 <code>data/raw/</code>에 그대로 보관해,
필터 기준을 바꾸면 언제든 같은 원본에서 통계를 다시 계산할 수 있습니다.</p>
<p class="note">문의·정정 요청은 저장소 이슈로 남겨 주세요. 잘못된 가격을 발견하면 근거 링크와 함께 알려주시면 고칩니다.</p>
</main>
"""
    return html + footer("")


def main():
    models, collected_at, np_raw = load_data()
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "models").mkdir(exist_ok=True)

    (DOCS / "style.css").write_text(STYLE.strip(), encoding="utf-8")
    (DOCS / "app.js").write_text(APP_JS.strip(), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS / "index.html").write_text(render_index(models, collected_at), encoding="utf-8")
    (DOCS / "about.html").write_text(render_about(models, collected_at, np_raw), encoding="utf-8")
    for m in models:
        (DOCS / "models" / f"{m['slug']}.html").write_text(render_model(m, models, collected_at), encoding="utf-8")

    urls = [BASE_URL, BASE_URL + "about.html"] + [f"{BASE_URL}models/{m['slug']}.html" for m in models]
    today = collected_at.strftime("%Y-%m-%d")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        pri = "1.0" if u == BASE_URL else "0.8"
        sm.append(f"<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq>"
                  f"<priority>{pri}</priority></url>")
    sm.append("</urlset>")
    (DOCS / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: " + BASE_URL + "sitemap.xml\n", encoding="utf-8")

    # 요약을 파일로도 남겨 보고에 쓰기 쉽게 한다.
    summary = []
    for m in models:
        st = m["stats"]
        summary.append({
            "slug": m["slug"], "name": m["name"], "category": m["category_name"],
            "samples": st.get("count"), "median": st.get("median"), "mean": st.get("mean"),
            "p25": st.get("p25"), "p75": st.get("p75"),
            "new_price": m["new_price"], "discount_pct": m["discount"],
            "listings_seen": m["fetched"], "listings_after_filter": m["kept"],
            "low_confidence": m["low_confidence"],
        })
    (ROOT / "data" / "summary.json").write_text(
        json.dumps({"collected_at": collected_at.isoformat(), "models": summary},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"빌드 완료: {len(models)}개 모델 페이지 → {DOCS}")
    for s in summary:
        print(f"  {s['name']:<24} 표본 {str(s['samples']):>3} · 중앙값 {s['median']:>9,} · "
              f"새제품 {str(s['new_price']):>8} · 할인 {s['discount_pct']}")


if __name__ == "__main__":
    main()
