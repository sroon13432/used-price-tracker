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
import hashlib
import json
import math
import os
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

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


def num(v):
    return "—" if v is None else f"{v:,}"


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


# ---------------------------------------------------------------- style
STYLE = r"""
/* ============================================================
   중고시세 랩 · v3 — 미니멀 · 직관
   가격이 1초에 들어오도록 정보를 덜어낸 화면.
   ============================================================ */
:root{
  --ink:#0F172A; --ink2:#334155; --sub:#5F6B7C; --muted:#8B95A5; --faint:#B4BCC8;
  --line:#EAEDF2; --line2:#DBE0E7;
  --brand:#2563EB; --brand-700:#1D4ED8; --brand-soft:#EEF3FF;
  --green:#059669; --green-700:#047857; --green-soft:#EAF9F1;
  --amber:#B45309; --amber-soft:#FEF6E7;
  --red:#DC2626; --red-soft:#FEEFEF;
  --max:1140px;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{
  margin:0;background:#fff;color:var(--ink);
  font-family:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",
    "Noto Sans KR","Malgun Gothic",system-ui,sans-serif;
  font-size:16px;line-height:1.6;letter-spacing:-.01em;word-break:keep-all;overflow-wrap:break-word;
  -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;
}
a{color:inherit;text-decoration:none}
p{margin:0}
h1,h2,h3,h4{margin:0;line-height:1.25;letter-spacing:-.035em}
ul{margin:0;padding-left:18px}
li{margin:4px 0}
svg{display:block}
.wrap{width:100%;max-width:var(--max);margin:0 auto;padding:0 24px}
.num{font-variant-numeric:tabular-nums}
.note{font-size:12px;color:var(--muted);line-height:1.6}
.micro{font-size:11px;color:var(--muted);line-height:1.55}
.muted{color:var(--muted)}
[id]{scroll-margin-top:132px}
#models{scroll-margin-top:132px}

/* ---------------- header ---------------- */
header.site{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.9);
  -webkit-backdrop-filter:saturate(180%) blur(12px);backdrop-filter:saturate(180%) blur(12px);
  border-bottom:1px solid var(--line)}
.hd{display:flex;align-items:center;gap:12px;height:56px}
.brand{display:inline-flex;align-items:center;gap:8px;color:var(--ink);font-weight:800;
  font-size:15.5px;letter-spacing:-.035em}
.brand .mark{border-radius:8px;flex:0 0 auto;box-shadow:0 2px 6px rgba(37,99,235,.25)}
.brand-strong{color:var(--brand)}
.brand-pill{display:none}
nav.top{margin-left:auto;display:flex;align-items:center;gap:2px}
nav.top a{color:var(--sub);font-size:13.5px;font-weight:600;padding:7px 10px;border-radius:8px;
  letter-spacing:-.01em}
nav.top a:hover{background:#F4F5F7;color:var(--ink)}
nav.top a.on{color:var(--ink);font-weight:700}

/* ---------------- hero (compact) ---------------- */
.hero{padding:22px 0 0}
.hero h1{font-size:clamp(22px,2.4vw,30px);font-weight:800;letter-spacing:-.045em;line-height:1.24}
.hero .sub{margin-top:4px;font-size:12.5px;color:var(--sub);letter-spacing:-.005em}
.search{position:relative;display:flex;align-items:center;gap:10px;margin-top:14px;max-width:620px;
  height:52px;padding:0 16px;background:#fff;border:1.5px solid var(--line2);border-radius:14px;
  transition:border-color .15s,box-shadow .15s}
.search:focus-within{border-color:var(--brand);box-shadow:0 0 0 4px rgba(37,99,235,.10)}
.search .ico{color:var(--muted);flex:0 0 auto}
.search input{flex:1;min-width:0;height:100%;border:0;outline:0;background:none;
  font-family:inherit;font-size:16px;font-weight:600;color:var(--ink);letter-spacing:-.015em;
  -webkit-appearance:none;appearance:none}
.search input::-webkit-search-cancel-button{-webkit-appearance:none}
.search input::placeholder{color:var(--faint);font-weight:400;letter-spacing:-.01em}
.search kbd{font-family:inherit;font-size:11px;font-weight:700;color:var(--muted);
  border:1px solid var(--line2);border-radius:6px;padding:1px 6px;background:#FAFBFC}
.quick{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:8px}
.quick .ql{font-size:11.5px;color:var(--muted);margin-right:2px}
.qtag{font-family:inherit;font-size:12px;font-weight:600;color:var(--sub);background:#F4F5F7;
  border:0;border-radius:999px;padding:5px 10px;cursor:pointer;transition:.13s;letter-spacing:-.01em}
.qtag:hover{background:var(--brand-soft);color:var(--brand)}

/* ---------------- filter bar ---------------- */
.bar{position:sticky;top:56px;z-index:40;margin-top:12px;background:rgba(255,255,255,.94);
  -webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.bar-in{display:flex;align-items:center;gap:12px;height:54px}
.chips{display:flex;flex:1 1 auto;gap:6px;overflow-x:auto;scrollbar-width:none;min-width:0;
  padding:2px;margin:-2px;
  -webkit-mask-image:linear-gradient(to right,#000 calc(100% - 24px),transparent 100%);
  mask-image:linear-gradient(to right,#000 calc(100% - 24px),transparent 100%)}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;height:32px;padding:0 13px;border:1px solid var(--line2);border-radius:999px;
  background:#fff;font-family:inherit;font-size:13px;font-weight:600;color:var(--sub);cursor:pointer;
  white-space:nowrap;transition:background .13s,border-color .13s,color .13s;letter-spacing:-.01em}
.chip:hover{border-color:#C7D6FB;color:var(--brand)}
.chip.on{background:var(--ink);border-color:var(--ink);color:#fff}
select.sort{flex:0 0 auto;appearance:none;-webkit-appearance:none;height:32px;padding:0 28px 0 11px;
  border:1px solid var(--line2);border-radius:9px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='11' height='11' viewBox='0 0 12 12'%3E%3Cpath d='M2.5 4.5L6 8l3.5-3.5' fill='none' stroke='%2364748B' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") no-repeat right 10px center;
  font-family:inherit;font-size:12.5px;font-weight:600;color:var(--ink);cursor:pointer;letter-spacing:-.01em}
select.sort:hover{border-color:#C7D6FB}

/* ---------------- index grid ---------------- */
.res{margin:14px 0 10px;font-size:12.5px;color:var(--muted)}
.res b{color:var(--ink);font-weight:700;font-variant-numeric:tabular-nums}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(246px,1fr));gap:12px}
.card{position:relative;display:flex;flex-direction:column;min-height:150px;padding:14px 15px 13px;
  background:#fff;border:1px solid var(--line);border-radius:15px;
  transition:border-color .15s,box-shadow .15s,transform .15s;
  content-visibility:auto;contain-intrinsic-size:auto 150px}
.card:hover{border-color:#C9D8F9;box-shadow:0 10px 24px rgba(16,24,40,.08);transform:translateY(-2px)}
.card:focus-visible{outline:2px solid #93B4FA;outline-offset:2px}
.c-top{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:19px}
.c-cat{font-size:11.5px;font-weight:600;color:var(--muted);white-space:nowrap;overflow:hidden;
  text-overflow:ellipsis;letter-spacing:-.005em}
.c-badge{flex:0 0 auto;font-size:11px;font-weight:800;border-radius:6px;padding:2px 6px;
  letter-spacing:-.02em;line-height:1.5}
.c-badge.good{background:var(--green-soft);color:var(--green-700)}
.c-badge.bad{background:var(--red-soft);color:#C02626}
.c-name{margin-top:8px;font-size:15px;font-weight:700;letter-spacing:-.025em;line-height:1.35;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:39px}
.c-price{margin-top:5px;font-size:clamp(20px,5.6vw,28px);font-weight:800;letter-spacing:-.05em;
  line-height:1.15;font-variant-numeric:tabular-nums;white-space:nowrap}
.c-price small{font-size:13.5px;font-weight:700;color:var(--sub);letter-spacing:-.02em;margin-left:1px}
.c-bar{position:relative;height:4px;border-radius:999px;background:#F0F2F5;margin-top:auto;overflow:hidden}
.c-bar i{position:absolute;top:0;bottom:0;border-radius:999px;background:var(--brand)}
.c-range{margin-top:7px;font-size:11.5px;color:var(--muted);font-variant-numeric:tabular-nums;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:-.01em}
.card.dim{background:#FCFCFD}
.card.dim .c-name{color:var(--sub);font-weight:600}
.card.dim .c-price{font-size:14px;font-weight:700;color:var(--muted);letter-spacing:-.02em;
  margin-top:8px}
.card.dim .c-range{color:var(--faint)}
#empty{margin:22px 0 8px;padding:30px;text-align:center;border:1px dashed var(--line2);
  border-radius:14px;color:var(--muted);font-size:13.5px;display:none}
.endnote{margin:26px 0 0;padding-top:16px;border-top:1px solid var(--line);font-size:11.5px;
  color:var(--muted);line-height:1.7}
.endnote a{color:var(--sub);text-decoration:underline;text-underline-offset:2px}

/* ---------------- detail ---------------- */
.detail{padding:22px 0 8px;max-width:900px}
.crumb,.crumbs{display:flex;align-items:center;gap:7px;flex-wrap:wrap;font-size:12.5px;
  color:var(--muted);margin-bottom:16px}
.crumb a,.crumbs a{color:var(--sub)}
.crumb a:hover,.crumbs a:hover{color:var(--brand)}
.summary{display:flex;align-items:flex-start;justify-content:space-between;gap:26px;flex-wrap:wrap;
  padding:24px 26px;background:#fff;border:1px solid var(--line);border-radius:18px}
.s-main{min-width:0}
.s-cat{display:inline-block;font-size:11.5px;font-weight:600;color:var(--muted)}
.summary h1{margin-top:5px;font-size:clamp(20px,2.6vw,24px);font-weight:750;letter-spacing:-.035em}
.price{margin-top:12px;font-size:clamp(36px,6.6vw,52px);font-weight:800;letter-spacing:-.055em;
  line-height:1.02;font-variant-numeric:tabular-nums}
.price small{font-size:.42em;font-weight:700;color:var(--sub);letter-spacing:-.02em;margin-left:3px}
.price.na{font-size:clamp(24px,4vw,30px);color:var(--sub);letter-spacing:-.03em}
.plab{margin-top:6px;font-size:12.5px;color:var(--muted)}
.save{display:inline-flex;align-items:center;gap:6px;margin-top:14px;padding:6px 12px;
  background:var(--green-soft);color:var(--green-700);font-size:13px;font-weight:800;
  border-radius:999px;letter-spacing:-.01em}
.save.hot{background:var(--red-soft);color:#C02626}
.save.none{background:#F4F5F7;color:var(--sub);font-weight:600}
.side{display:flex;flex-direction:column;align-items:flex-end;gap:8px;flex:0 0 auto;padding-top:4px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:46px;padding:0 18px;
  border-radius:12px;background:var(--brand);color:#fff;font-size:14px;font-weight:700;
  box-shadow:0 6px 16px rgba(37,99,235,.22);white-space:nowrap;transition:background .15s}
.btn:hover{background:var(--brand-700)}
.side .micro{text-align:right;max-width:210px}

.panel{margin-top:14px;padding:20px 22px;background:#fff;border:1px solid var(--line);
  border-radius:18px}
.ph{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}
.ph h2{font-size:16px;font-weight:750;letter-spacing:-.03em}
.ph .note{margin:0}

/* gauge */
.gauge{margin-top:16px}
.gwrap{position:relative;margin-top:36px}
.gtrack{display:flex;height:12px;border-radius:999px;overflow:hidden;background:#F0F2F5}
.gseg{height:100%}
.gseg.a{background:#A9E6C9}
.gseg.b{background:#C3D6FE}
.gseg.c{background:#F8D8A4}
.gmark{position:absolute;top:-5px;bottom:-5px;width:2px;margin-left:-1px;background:var(--ink);
  border-radius:2px}
.gmark b{position:absolute;left:50%;bottom:calc(100% + 7px);transform:translateX(-50%);
  padding:2px 8px;border-radius:7px;background:var(--ink);color:#fff;font-size:11.5px;font-weight:700;
  letter-spacing:-.02em;white-space:nowrap}
.glabels{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-top:16px}
.glabels > div:nth-child(2){text-align:center}
.glabels > div:nth-child(3){text-align:right}
.glabels b{display:block;font-size:14px;font-weight:750;letter-spacing:-.025em;
  font-variant-numeric:tabular-nums}
.glabels span{display:block;margin-top:3px;font-size:11.5px;color:var(--muted);letter-spacing:-.01em}
.glabels .a b{color:var(--green-700)}
.glabels .c b{color:var(--amber)}

/* listing rows */
.rows{margin-top:8px}
.row{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:14px;align-items:center;
  padding:11px 0;border-bottom:1px solid #F2F4F7;font-size:13.5px}
.row:last-child{border-bottom:0}
.row .rt{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--ink2);
  font-weight:500;letter-spacing:-.01em}
.row:hover .rt{color:var(--brand)}
.row b{font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap;letter-spacing:-.02em}
.row .rd{min-width:46px;text-align:right;font-size:11.5px;color:var(--muted);white-space:nowrap}

/* faq (작게, 접이식) */
.faq{margin-top:22px}
.faq details{border-bottom:1px solid #F2F4F7}
.faq summary{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:11px 2px;
  font-size:13px;font-weight:650;color:var(--sub);cursor:pointer;list-style:none;letter-spacing:-.015em}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";font-size:15px;color:var(--faint);font-weight:600}
.faq details[open] summary::after{content:"–"}
.faq details p{padding:0 2px 12px;font-size:13px;color:var(--sub);line-height:1.7}

/* related + stamp */
.related{display:flex;flex-wrap:wrap;align-items:center;gap:7px;margin-top:24px;font-size:11.5px;
  color:var(--muted)}
.related a{padding:5px 9px;border-radius:8px;background:#F5F6F8;color:var(--sub);font-size:12px;
  font-weight:600;letter-spacing:-.01em}
.related a:hover{background:var(--brand-soft);color:var(--brand)}
.stamp{margin-top:18px;font-size:11px;color:var(--muted);line-height:1.7}
.stamp a{text-decoration:underline;text-underline-offset:2px}

/* ---------------- about / doc ---------------- */
.doc{padding:24px 0 8px;max-width:880px}
.doc h1{font-size:clamp(23px,3vw,30px);font-weight:800;letter-spacing:-.045em;margin-bottom:8px}
.doc-lead{font-size:14.5px;color:var(--sub);margin:0 0 4px;line-height:1.7}
.doc h2{font-size:16px;font-weight:750;letter-spacing:-.03em;margin-bottom:10px}
.doc p,.doc li{font-size:13.5px;color:var(--sub);line-height:1.75}
.doc ul{margin-top:6px}
.doc code{font-family:"SFMono-Regular",Consolas,monospace;font-size:12px;background:#F3F4F6;
  border-radius:5px;padding:1px 5px;color:var(--ink2)}
.tablewrap{margin-top:6px;border:1px solid var(--line);border-radius:12px;overflow:auto;background:#fff}
table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#FAFBFC;font-size:11.5px;font-weight:650;color:var(--sub);text-align:left;
  padding:9px 13px;border-bottom:1px solid var(--line);white-space:nowrap;letter-spacing:-.01em}
td{padding:9px 13px;border-bottom:1px solid #F4F6F8;color:var(--ink2)}
tbody tr:last-child td{border-bottom:0}
td.n{text-align:right;font-variant-numeric:tabular-nums;font-weight:650;white-space:nowrap}

/* ---------------- footer ---------------- */
footer.site{margin-top:56px;border-top:1px solid var(--line);padding:26px 0 34px}
.foot{display:flex;align-items:flex-start;justify-content:space-between;gap:24px;flex-wrap:wrap}
.foot p{margin-top:8px;max-width:560px;font-size:11.5px;color:var(--muted);line-height:1.7}
.foot-links{display:flex;gap:16px;flex-wrap:wrap;font-size:12.5px;color:var(--sub);font-weight:600}
.foot-links a:hover{color:var(--brand)}
.foot-legal{margin-top:18px;padding-top:14px;border-top:1px solid #F2F4F7;font-size:11px;
  color:var(--muted);line-height:1.7}
.foot-legal p{margin:2px 0}
.foot-grid,.foot-brand{display:contents}

/* ---------------- responsive ---------------- */
@media (max-width:860px){
  .detail{max-width:none}
  .side{align-items:flex-start}
  .side .micro{text-align:left}
}
@media (max-width:680px){
  .wrap{padding:0 16px}
  .hero{padding:20px 0 2px}
  .hero h1{font-size:23px}
  .search{height:50px;margin-top:14px}
  .search input{font-size:15.5px}
  .search kbd{display:none}
  .bar{margin-top:14px}
  .bar-in{height:50px;gap:8px}
  .chip{height:30px;padding:0 11px;font-size:12.5px}
  select.sort{height:30px;font-size:12px;padding-right:25px}
  .grid{grid-template-columns:repeat(2,1fr);gap:10px}
  .card{min-height:142px;padding:12px 12px 11px;border-radius:13px}
  .c-name{font-size:13.5px;min-height:37px}
  .c-price small{font-size:12px}
  .c-range{font-size:11px}
  .summary{padding:20px 18px;gap:18px}
  .price{margin-top:10px}
  .side{width:100%;align-items:stretch}
  .btn{width:100%}
  .side .micro{text-align:left;max-width:none}
  .panel{padding:18px 16px;border-radius:16px}
  .glabels{gap:6px}
  .glabels b{font-size:12.5px}
  .glabels span{font-size:10.5px}
  .row{gap:10px;font-size:13px}
  .row .rd{min-width:38px}
  .hd{height:56px}
  nav.top a{padding:7px 8px;font-size:13px}
}
@media (prefers-reduced-motion:reduce){
  *{animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
"""

APP_JS = r"""
(function(){
  var q=document.getElementById('q');
  var sort=document.getElementById('sort');
  var grid=document.querySelector('.grid');
  var cards=grid?[].slice.call(grid.querySelectorAll('.card')):[];
  var chips=[].slice.call(document.querySelectorAll('.chip[data-cat]'));
  var empty=document.getElementById('empty');
  var shown=document.getElementById('shown');
  var activecat=document.getElementById('activecat');
  var cat='all';
  cards.forEach(function(c,i){ c.dataset.idx=i; });

  function label(c){
    var el=document.querySelector('.chip[data-cat="'+c+'"]');
    return el&&el.dataset.label?el.dataset.label:'전체';
  }
  function num(c,key,missing){
    var v=parseFloat(c.dataset[key]);
    return isNaN(v)?missing:v;
  }
  function sortList(){
    if(!sort||!grid) return;
    var mode=sort.value, arr=cards.slice();
    arr.sort(function(a,b){
      if(mode==='price') return num(a,'price',Infinity)-num(b,'price',Infinity);
      if(mode==='discount') return num(b,'discount',-Infinity)-num(a,'discount',-Infinity);
      if(mode==='name') return (a.dataset.name||'').localeCompare(b.dataset.name||'','ko');
      return num(a,'idx',0)-num(b,'idx',0);
    });
    arr.forEach(function(c){ grid.appendChild(c); });
  }
  function apply(){
    var v=(q&&q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){
      var okCat = cat==='all' || c.dataset.cat===cat;
      var okQ = !v || (c.dataset.key||'').toLowerCase().indexOf(v)>=0;
      var ok = okCat && okQ;
      c.style.display = ok?'':'none';
      if(ok) n++;
    });
    if(empty) empty.style.display = n?'none':'block';
    if(shown) shown.textContent = n;
    if(activecat) activecat.textContent = cat==='all'?'전체':label(cat);
    sortList();
  }
  chips.forEach(function(ch){
    ch.setAttribute('aria-pressed', ch.classList.contains('on')?'true':'false');
    ch.addEventListener('click', function(){
      chips.forEach(function(x){x.classList.remove('on');x.setAttribute('aria-pressed','false');});
      ch.classList.add('on'); ch.setAttribute('aria-pressed','true');
      cat=ch.dataset.cat; apply();
      try{ ch.scrollIntoView({block:'nearest',inline:'center'}); }catch(e){}
    });
  });
  [].slice.call(document.querySelectorAll('.qtag[data-q]')).forEach(function(t){
    t.addEventListener('click', function(){
      if(q){ q.value=t.dataset.q; }
      cat='all';
      chips.forEach(function(x){x.classList.toggle('on', x.dataset.cat==='all');
        x.setAttribute('aria-pressed', x.dataset.cat==='all'?'true':'false');});
      apply();
      var g=document.getElementById('models');
      if(g) g.scrollIntoView({behavior:'smooth',block:'start'});
      if(q) q.focus({preventScroll:true});
    });
  });
  if(q){
    q.addEventListener('input', apply);
    q.addEventListener('keydown', function(e){
      if(e.key==='Enter'){ e.preventDefault();
        var g=document.getElementById('models');
        if(g) g.scrollIntoView({behavior:'smooth',block:'start'});
      }
      if(e.key==='Escape'){ q.value=''; apply(); }
    });
    document.addEventListener('keydown', function(e){
      if(e.key==='/' && document.activeElement!==q){ e.preventDefault(); q.focus(); }
    });
  }
  if(sort) sort.addEventListener('change', apply);
  var m=(location.hash||'').match(/^#cat=([a-z-]+)$/);
  if(m){
    var found=document.querySelector('.chip[data-cat="'+m[1]+'"]');
    if(found){ found.click(); }
  }
  apply();
})();
"""

CSS_VER = hashlib.md5(STYLE.encode("utf-8")).hexdigest()[:8]
JS_VER = hashlib.md5(APP_JS.encode("utf-8")).hexdigest()[:8]

BRAND_MARK = """<svg class="mark" width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3B82F6"/><stop offset="1" stop-color="#1D4ED8"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#mg)"/><path d="M7.2 21.6l5.3-6.3 4.1 3.1 6.8-9.5" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="23.4" cy="9" r="1.9" fill="#fff" opacity=".92"/></svg>"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='9' fill='%232563EB'/%3E"
           "%3Cpath d='M7.2 21.6l5.3-6.3 4.1 3.1 6.8-9.5' fill='none' stroke='%23fff' "
           "stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")

CHECK = ('<svg width="13" height="13" viewBox="0 0 14 14" aria-hidden="true"><path d="M2.5 7.4l3 3 6-6.4" '
         'fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" '
         'stroke-linejoin="round"/></svg>')

SEARCH_ICO = ('<svg class="ico" width="18" height="18" viewBox="0 0 20 20" aria-hidden="true">'
              '<circle cx="8.6" cy="8.6" r="5.4" fill="none" stroke="currentColor" stroke-width="1.7"/>'
              '<path d="M12.7 12.7L17 17" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>')

CART_ICO = ('<svg width="12" height="12" viewBox="0 0 14 14" aria-hidden="true">'
            '<path d="M1 1.5h1.9l1.5 7.2h6.2l1.3-5.1H4" fill="none" stroke="currentColor" '
            'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="5.4" cy="11.7" r="1" fill="currentColor"/>'
            '<circle cx="10.4" cy="11.7" r="1" fill="currentColor"/></svg>')


def head(title, desc, canonical, extra_jsonld=None, P="", active=""):
    ld = ""
    if extra_jsonld:
        ld = "\n<script type=\"application/ld+json\">\n" + json.dumps(extra_jsonld, ensure_ascii=False, indent=1) + "\n</script>"
    nav_models = ' class="on"' if active == "models" else ""
    nav_about = ' class="on"' if active == "about" else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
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
<link rel="stylesheet" href="{P}style.css?v={CSS_VER}">{ld}
</head>
<body>
<header class="site"><div class="wrap hd">
<a class="brand" href="{P}index.html" aria-label="{SITE_NAME} 홈">{BRAND_MARK}<span>중고시세<span class="brand-strong">랩</span></span></a>
<nav class="top">
<a href="{P}index.html#models"{nav_models}>기기별 시세</a>
<a href="{P}about.html"{nav_about}>데이터 안내</a>
</nav>
</div></header>
"""


def footer(P, cats=None):
    return f"""<footer class="site"><div class="wrap">
<div class="foot">
 <div>
  <a class="brand" href="{P}index.html">{BRAND_MARK}<span>중고시세<span class="brand-strong">랩</span></span></a>
  <p>번개장터 공개 매물로 계산한 중고 시세입니다. 중앙값·범위·표본을 원본에서 계산하고, 새제품 최저가는 다나와 통합검색 기준으로 확인 시각과 함께 표시합니다.</p>
 </div>
 <div class="foot-links">
  <a href="{P}index.html#models">기기별 시세</a>
  <a href="{P}about.html">데이터 수집 방법</a>
  <a href="{P}about.html#limits">한계와 주의사항</a>
 </div>
</div>
<div class="foot-legal">
 <p><strong>가격은 매물 호가(판매 등록가)이며 실제 거래 체결가가 아닙니다.</strong> 상품 상태·구성·지역에 따라 달라질 수 있습니다.</p>
 <p>본 페이지는 쿠팡파트너스 활동의 일환으로 일정액의 수수료를 받을 수 있습니다. © {SITE_NAME} · 방문자 수·리뷰·매물을 지어내지 않습니다.</p>
</div>
</div></footer>
<script src="{P}app.js?v={JS_VER}"></script>
</body>
</html>
"""


def cat_pairs(models):
    cats = [c for c in CATEGORY_ORDER if any(m["category"] == c for m in models)]
    return [(c, next(m["category_name"] for m in models if m["category"] == c)) for c in cats]


# ---------------------------------------------------------------- v3 pages
def man1(v):
    """카드·게이지용 짧은 표기: 42.6만 / 450.0만"""
    if v is None:
        return "—"
    if v >= 10000:
        return f"{v/10000:.1f}만"
    return f"{v:,}원"


def range_bar(p25, p75, mn, mx):
    if None in (p25, p75, mn, mx) or mx <= mn:
        return '<div class="c-bar"></div>'
    span = float(mx - mn)
    left = max(0.0, min(100.0, (p25 - mn) / span * 100))
    right = max(0.0, min(100.0, (p75 - mn) / span * 100))
    width = max(4.0, right - left)
    return (f'<div class="c-bar"><i style="left:{left:.1f}%;width:{width:.1f}%"></i></div>')


def render_card(m):
    st = m["stats"]
    d = m["discount"]
    n = st.get("count") or 0
    ins = m["insufficient"]
    key = esc(f"{m['name']} {m['short']} {m['category_name']} {m['category']}")

    badge = ""
    if not ins and d is not None:
        if d >= 5:
            badge = f'<span class="c-badge good">{d}% 저렴</span>'
        elif d <= 0:
            badge = '<span class="c-badge bad">새제품보다 비쌈</span>'

    if ins:
        cls = "card dim"
        price_html = f'<div class="c-price">매물 {n}건</div>'
        bar_html = ""
        range_html = '<div class="c-range">표본 부족 · 시세 대신 매물만</div>'
        price_attr = ""
        aria = f"{m['short']} 중고 매물 {n}건"
    else:
        med, p25, p75 = st["median"], st["p25"], st["p75"]
        cls = "card"
        price_html = f'<div class="c-price">{med:,}<small>원</small></div>'
        bar_html = range_bar(p25, p75, st.get("min"), st.get("max"))
        range_html = f'<div class="c-range">{man1(p25)} ~ {man1(p75)} · 매물 {n}건</div>'
        price_attr = med
        aria = f"{m['short']} 중고 시세 {med:,}원, 매물 {n}건"

    return f"""<a class="{cls}" href="models/{m['slug']}.html" data-cat="{m['category']}" data-key="{key}"
 data-price="{price_attr}" data-discount="{d if d is not None else ''}" data-sample="{n}"
 data-name="{esc(m['name'])}" aria-label="{esc(aria)}">
 <div class="c-top"><span class="c-cat">{esc(m['category_name'])}</span>{badge}</div>
 <h3 class="c-name">{esc(m['short'])}</h3>
 {price_html}
 {bar_html}
 {range_html}
</a>"""


def render_index(models, collected_at):
    cats = [c for c in CATEGORY_ORDER if any(m["category"] == c for m in models)]
    cat_names = {c: next(m["category_name"] for m in models if m["category"] == c) for c in cats}

    chips = "\n   ".join(
        f'<button class="chip" data-cat="{c}" data-label="{esc(cat_names[c])}" '
        f'aria-pressed="false">{esc(cat_names[c])}</button>' for c in cats)

    # 실측 표본이 있는 기기를 먼저, 표본 3건 미만은 뒤로.
    ordered = sorted(models, key=lambda x: (x["insufficient"], -(x["stats"].get("count") or 0),
                                            x["name"].lower()))
    cards = "\n".join(render_card(m) for m in ordered)
    total_used = sum(m["stats"].get("count") or 0 for m in models)

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": SITE_NAME, "url": BASE_URL, "inLanguage": "ko-KR",
             "description": "PC부품·애플·스마트폰·노트북·태블릿·카메라·콘솔·음향 중고 시세와 새제품 최저가를 함께 보여주는 페이지"},
            {"@type": "ItemList", "name": "기기별 중고 시세", "numberOfItems": len(models),
             "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "name": m["short"] + " 중고 시세",
                  "url": f"{BASE_URL}models/{m['slug']}.html"} for i, m in enumerate(ordered)]}
        ]
    }

    html = head(f"{SITE_NAME} — 기기별 중고 시세와 새제품 최저가 비교",
                "번개장터 실제 매물로 계산한 PC부품·애플·스마트폰·노트북·태블릿·카메라·콘솔·음향 중고 시세(중앙값·범위·표본)와 다나와 새제품 최저가를 한눈에 비교합니다.",
                BASE_URL, jsonld, active="models")
    html += f"""<section class="hero"><div class="wrap">
 <h1>중고 시세, 한눈에 비교</h1>
 <p class="sub">번개장터 매물 {len(models)}종 실측 · {collected_at.strftime('%m/%d')} 갱신 · 분석 표본 {total_used:,}건</p>
 <div class="search">{SEARCH_ICO}
  <input id="q" type="search" placeholder="기기 이름으로 검색 — RTX 4060, 맥북" aria-label="기기 검색" autocomplete="off">
  <kbd>/</kbd>
 </div>
 <div class="quick">
  <span class="ql">인기</span>
  <button class="qtag" type="button" data-q="4060">RTX 4060</button>
  <button class="qtag" type="button" data-q="맥북">맥북</button>
  <button class="qtag" type="button" data-q="아이폰">아이폰</button>
  <button class="qtag" type="button" data-q="스위치">스위치</button>
  <button class="qtag" type="button" data-q="에어팟">에어팟</button>
 </div>
</div></section>
<div class="bar"><div class="wrap bar-in">
 <div class="chips" role="group" aria-label="카테고리 필터">
  <button class="chip on" data-cat="all" data-label="전체" aria-pressed="true">전체</button>
   {chips}
 </div>
 <select class="sort" id="sort" aria-label="정렬">
  <option value="default">인기순</option>
  <option value="price">낮은 가격순</option>
  <option value="discount">할인율순</option>
  <option value="name">이름순</option>
 </select>
</div></div>
<main><div class="wrap" id="models">
 <p class="res"><b id="shown">{len(models)}</b>개 · <span id="activecat">전체</span></p>
 <div class="grid">
{cards}
 </div>
 <p id="empty">조건에 맞는 기기가 없습니다. 다른 검색어를 입력해 보세요.</p>
 <p class="endnote">표시 가격은 번개장터 판매 호가이며 실제 거래 체결가가 아닙니다. 중앙값·사분위 계산과 제외 기준은
  <a href="about.html">데이터 수집 방법</a>에서 확인할 수 있습니다. 본 페이지는 쿠팡파트너스 활동의 일환으로 일정액의 수수료를 받을 수 있습니다.</p>
</div></main>
"""
    return html + footer("", cat_pairs(models))


def gauge_html(m):
    """44만원 이하 급매 / 45만원 평균 / 51만원 이상 비쌈 — 3구간 하나로."""
    st = m["stats"]
    med, p25, upper = st.get("median"), st.get("p25"), m.get("upper")
    n = st.get("count") or 0
    if not med or not p25 or not upper:
        return ""
    band = max(upper - p25, 1000)
    lo = max(0, p25 - band * 0.35)
    hi = upper + band * 0.35
    if hi <= lo:
        return ""

    def pct(v):
        return max(1.0, min(99.0, (v - lo) / (hi - lo) * 100))

    a, b = pct(p25), pct(upper)
    mid = pct(med)
    return f"""<div class="gauge">
 <div class="gwrap">
  <div class="gtrack"><span class="gseg a" style="width:{a:.1f}%"></span>\
<span class="gseg b" style="width:{max(b-a,0):.1f}%"></span>\
<span class="gseg c" style="width:{max(100-b,0):.1f}%"></span></div>
  <span class="gmark" style="left:{mid:.1f}%"><b>평균 {man(med)}</b></span>
 </div>
 <div class="glabels">
  <div class="a"><b>{man(p25)} 이하</b><span>급매 · 먼저 연락할 가격</span></div>
  <div class="b"><b>평균 시세</b><span>표본 {n}건의 가운데 값</span></div>
  <div class="c"><b>{man(upper)} 이상</b><span>비쌈 · 새제품이 나은 구간</span></div>
 </div>
</div>"""


def render_model(m, models, collected_at):
    st = m["stats"]
    name = m["short"]
    ins = m["insufficient"]
    n = st.get("count") or 0
    med, p25, p75 = st.get("median"), st.get("p25"), st.get("p75")
    new_price = m["new_price"]
    upper = m["upper"]
    d = m["discount"]
    checked = (m.get("new_checked_at") or "")[:16].replace("T", " ")
    checked_md = (checked[5:7] + "/" + checked[8:10]) if len(checked) >= 10 else ""

    if ins:
        title = f"{name} 중고 매물 {n}건 — 시세 통계 대신 실제 호가만"
        desc = f"{name} 중고 매물을 {n}건만 확인돼 시세 통계 없이 실제 호가와 원문 링크만 모았습니다."
    else:
        title = f"{name} 중고 시세 {collected_at.strftime('%Y년 %m월')} — 중앙값 {man(med)}, 새제품 최저가 비교"
        desc = (f"{name} 중고 시세 중앙값 {won(med)}(표본 {n}건), 범위 {won(r1k(p25))}~{won(r1k(p75))}."
                + (f" 새제품 최저가 {won(new_price)} 대비 {d}% 저렴." if (d or 0) > 0 else
                   (" 중고가가 새제품 최저가보다 높습니다." if d is not None else
                    " 새제품 최저가는 확인되지 않았습니다.")))
    canonical = f"{BASE_URL}models/{m['slug']}.html"

    faq = []
    if med and not ins:
        faq.append((f"{name} 중고 시세는 얼마인가요?",
                    f"최근 번개장터 매물 {n}건 기준 중앙값 {won(med)}, 평균 {won(st.get('mean'))}입니다. "
                    f"하위 25%는 {won(r1k(p25))} 선, 상위 75%는 {won(r1k(p75))} 선입니다."))
    if new_price and not ins and m.get("verdict"):
        faq.append((f"{name} 중고를 사는 게 나을까요, 새제품을 사는 게 나을까요?",
                    f"새제품 최저가는 {won(new_price)}이고 중고 중앙값은 {won(med)}입니다. "
                    + m["verdict"]["body"]))
    if upper and not ins:
        faq.append(("어느 가격부터 새제품을 사는 게 좋은가요?",
                    f"중고 호가가 {won(r1k(upper))}을 넘으면 새제품 쪽이 낫습니다. "
                    "구성품·보증 잔여 기간·배터리 상태를 확인하고 결정하세요."))

    graph = [
        {"@type": "Product", "name": m["name"], "category": m["category_name"], "description": desc},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": BASE_URL},
            {"@type": "ListItem", "position": 2, "name": m["category_name"], "item": BASE_URL + "#models"},
            {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]}
    ]
    if not ins:
        graph[0]["offers"] = {"@type": "AggregateOffer", "priceCurrency": "KRW",
                              "lowPrice": r1k(p25), "highPrice": r1k(p75), "offerCount": n,
                              "availability": "https://schema.org/InStock",
                              "seller": {"@type": "Organization", "name": "번개장터 개인 판매자"}}
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq]})
    jsonld = {"@context": "https://schema.org", "@graph": graph}

    # ---- 1단: 헤더 요약 (기기명 · 중고 시세 · 새제품 대비 · 쿠팡 버튼)
    if ins:
        price_block = (f'<div class="price na">매물 {n}건</div>'
                       '<div class="plab">표본 3건 미만 · 시세 통계는 생략합니다</div>')
        save_html = ""
    else:
        lowconf = " · 표본이 적어 참고용" if m["low_confidence"] else ""
        price_block = (f'<div class="price num">{med:,}<small>원</small></div>'
                       f'<div class="plab">중고 시세 중앙값 · 번개장터 매물 {n}건{lowconf}</div>')
        if new_price and d is not None and d > 0:
            save_html = f'<div class="save">새제품 {new_price:,}원 대비 {d}% 저렴</div>'
        elif new_price and d is not None:
            save_html = f'<div class="save hot">새제품 {new_price:,}원보다 비쌈</div>'
        elif new_price:
            save_html = f'<div class="save none">새제품 최저가 {new_price:,}원</div>'
        else:
            save_html = '<div class="save none">새제품 최저가 미확인 · 중고 호가 기준</div>'

    if new_price:
        side_note = f"다나와 최저가 {new_price:,}원 · {m['new'].get('malls') or 0}몰 · {checked_md} 확인"
    else:
        side_note = "새제품 판매처 미확인 · 쿠팡 검색으로 연결"
    cta = (f'<a class="btn" href="{coupang_url(m["name"])}" target="_blank" '
           f'rel="noopener sponsored nofollow" data-partners="{PARTNERS_ID}">쿠팡에서 새제품 보기</a>'
           f'<span class="micro">{esc(side_note)}<br>쿠팡파트너스 수수료가 발생할 수 있습니다</span>')

    # ---- 2단: 가격 기준선 (표본 3건 미만은 통계를 주장하지 않는다)
    gauge = "" if ins else gauge_html(m)
    if gauge:
        baseline = f"""<section class="panel">
 <div class="ph"><h2>가격 기준선</h2><span class="note">번개장터 호가 {n}건 기준</span></div>
 {gauge}
</section>"""
    else:
        baseline = ""

    # ---- 3단: 실제 매물
    rows = []
    for x in m["recent"]:
        rows.append(
            f'<a class="row" href="{x["url"]}" target="_blank" rel="noopener nofollow" '
            f'title="{esc(x["title"])}"><span class="rt">{esc(x["title"][:64])}</span>'
            f'<b>{x["price"]:,}원</b><span class="rd">{rel_time(x["updated_at"], collected_at)}</span></a>')
    if rows:
        table = '<div class="rows">' + "".join(rows) + "</div>"
    else:
        table = '<p class="note" style="margin-top:10px">최근 매물 표본이 없습니다.</p>'
    listings_note = ("판매 호가" if not ins
                     else f"표본 3건 미만 · 호가만 {len(m['recent'])}건")

    faq_html = ""
    if faq:
        faq_html = ('<section class="faq">' + "".join(
            f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
            + '</section>')

    related = [x for x in models if x["slug"] != m["slug"] and x["category"] == m["category"]][:5]
    rel_html = ""
    if related:
        rel_html = ('<div class="related"><span>비슷한 기기</span>' + "".join(
            f'<a href="{x["slug"]}.html">{esc(x["short"])}</a>' for x in related) + "</div>")

    html = head(title, desc, canonical, jsonld, P="../", active="")
    html += f"""<main class="wrap detail">
<nav class="crumb" aria-label="현재 위치"><a href="../index.html">홈</a><span>›</span>
<a href="../index.html#cat={m['category']}">{esc(m['category_name'])}</a><span>›</span><span>{esc(name)}</span></nav>

<section class="summary">
 <div class="s-main">
  <span class="s-cat">{esc(m['category_name'])}</span>
  <h1>{esc(name)}</h1>
  {price_block}
  {save_html}
 </div>
 <div class="side">{cta}</div>
</section>

{baseline}

<section class="panel">
 <div class="ph"><h2>최근 매물 {len(m['recent'])}건</h2><span class="note">{listings_note}</span></div>
 {table}
</section>

{faq_html}
{rel_html}
<p class="stamp">번개장터 {m['fetched']}건 수집 → 필터 후 {m['kept']}건 · 갱신 {collected_at.strftime('%Y-%m-%d %H:%M')} KST ·
 <a href="../about.html">계산 방법과 한계</a></p>
</main>
"""
    return html + footer("../", cat_pairs(models))


def render_about(models, collected_at, np_raw):
    rows = "".join(
        f"<tr><td>{esc(m['short'])}</td><td class='n'>{m['fetched']}건</td>"
        f"<td class='n'>{m['unique']}건</td><td class='n'>{m['kept']}건</td>"
        f"<td class='n'>{m['stats'].get('count') or 0}건</td>"
        f"<td class='n'>{won(m['new_price'])}</td></tr>" for m in models)
    html = head("데이터 수집 방법과 한계 — 중고시세 랩",
                "번개장터 매물 수집 방식, 이상치 필터 기준, 다나와 새제품 최저가 확인 방식과 이 사이트가 하지 않는 것.",
                f"{BASE_URL}about.html", P="", active="about")
    html += f"""<main class="wrap doc">
<nav class="crumbs"><a href="index.html">홈</a><span>›</span><span>데이터 안내</span></nav>
<h1>데이터 수집 방법과 한계</h1>
<p class="doc-lead">이 사이트의 숫자는 실제 공개 매물에서 계산합니다. 방문자 수, 리뷰, 매물을 지어내지 않습니다.</p>

<section class="panel">
 <h2>1. 무엇을 모으나</h2>
 <p>번개장터 공개 검색 결과에서 <strong>제목·가격·판매상태·등록시각·원문 링크</strong>를 수집합니다.
 모델별 검색어당 최대 2페이지(60건×2), 요청 사이 0.3~0.5초 간격을 두고 순차로 가져옵니다(한 번에 몰아치지 않습니다).</p>
</section>

<section class="panel" id="limits">
 <h2>2. 무엇을 빼나</h2>
 <ul>
  <li><strong>부품·주변기기 글</strong>: 쿨러, 케이스, 박스만, 빈박스, 설명서, 케이블, 스트랩, 필름 등</li>
  <li><strong>매입·구매 글</strong>: 매입, 삽니다, 구합니다, 구매글, 렌탈·대여</li>
  <li><strong>다른 모델·묶음</strong>: 예) RTX 4060 검색에서 4060 Ti, PC 본체·노트북, 게이밍 PC</li>
  <li><strong>정상 범위를 벗어난 호가</strong>: 모델별 허용 범위(예: 4060 그래픽카드 9만~70만원) 밖</li>
 </ul>
 <p>미개봉·새제품 표기 매물과 상위 구성(512GB·16GB 등) 매물은 목록에는 남기지만 <strong>중고 시세 통계에서는 제외</strong>합니다.
 중앙값·평균·사분위는 남은 중고 매물로만 계산하고, 사분위에서 1.5 IQR을 벗어난 극단값은 통계에서 한 번 더 제외합니다.</p>
</section>

<section class="panel">
 <h2>3. 새제품 최저가는 어떻게 확인하나</h2>
 <p>다나와 통합검색 인기상품순 결과에서 해당 모델의 새제품 최저가와 판매 몰 수를 확인해 기록합니다(확인 시각 표기).
 단종·재고 없음으로 판매처가 확인되지 않으면 <strong>가격을 비워 둡니다</strong>. 추정값을 넣지 않습니다.</p>
</section>

<section class="panel">
 <h2>4. 이 사이트가 하지 않는 것</h2>
 <ul>
  <li>방문자 수·리뷰·별점을 만들지 않습니다.</li>
  <li>체결가를 아는 것처럼 쓰지 않습니다. 표시 가격은 모두 <strong>판매 호가</strong>입니다.</li>
  <li>확인하지 않은 새제품 가격을 표시하지 않습니다.</li>
 </ul>
</section>

<section class="panel">
 <h2>5. 이번 수집 요약</h2>
 <p class="note">{collected_at.strftime('%Y-%m-%d %H:%M')} KST 기준</p>
 <div class="tablewrap"><table><thead><tr><th>모델</th><th style="text-align:right">수집</th>
 <th style="text-align:right">중복 제거</th><th style="text-align:right">필터 후</th>
 <th style="text-align:right">통계 표본</th><th style="text-align:right">새제품 최저가</th></tr></thead>
 <tbody>{rows}</tbody></table></div>
 <p class="note">누적 수집 {sum(m['fetched'] for m in models):,}건 · 필터 후 {sum(m['kept'] for m in models):,}건 ·
 통계 사용 {sum((m['stats'].get('count') or 0) for m in models):,}건</p>
</section>

<section class="panel">
 <h2>6. 수집 도구</h2>
 <p>Python(<code>requests</code>) 수집 스크립트와 정적 사이트 빌더로 만들어졌습니다. 원본 응답은 <code>data/raw/</code>에 그대로 보관해,
 필터 기준을 바꾸면 언제든 같은 원본에서 통계를 다시 계산할 수 있습니다.</p>
 <p class="note">문의·정정 요청은 저장소 이슈로 남겨 주세요. 잘못된 가격을 발견하면 근거 링크와 함께 알려주시면 고칩니다.</p>
</section>
</main>
"""
    return html + footer("", cat_pairs(models))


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
