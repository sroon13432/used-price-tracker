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
/* ============ tokens ============ */
:root{
  --bg:#F7F8FA; --card:#FFFFFF;
  --ink:#0F172A; --ink-2:#1E293B; --sub:#5B6577; --muted:#8A94A6; --faint:#AEB6C4;
  --line:#E8EBF1; --line-2:#DDE2EA;
  --brand:#2563EB; --brand-700:#1D4ED8; --brand-soft:#EFF4FF; --brand-line:#CBDCFF;
  --green:#059669; --green-700:#047857; --green-soft:#E9F8F1;
  --amber:#B45309; --amber-soft:#FFF6E7;
  --red:#DC2626; --red-soft:#FEF2F2;
  --surface:#F8FAFC;
  --r-lg:20px; --r:16px; --r-sm:11px;
  --sh-xs:0 1px 2px rgba(16,24,40,.04);
  --sh-sm:0 2px 6px rgba(16,24,40,.05);
  --sh:0 8px 24px rgba(16,24,40,.07);
  --sh-lg:0 18px 44px rgba(16,24,40,.12);
  --max:1180px;
}
*,*::before,*::after{box-sizing:border-box}
[id]{scroll-margin-top:84px}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{
  margin:0;background:var(--bg);color:var(--ink);
  font-family:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",
    "Noto Sans KR","Malgun Gothic",system-ui,sans-serif;
  font-size:16px;line-height:1.6;letter-spacing:-.005em;word-break:keep-all;overflow-wrap:break-word;
  -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;
}
a{color:var(--brand);text-decoration:none}
a:hover{text-decoration:none}
p{margin:8px 0}
h1,h2,h3,h4{margin:0;line-height:1.3;letter-spacing:-.025em}
ul{margin:8px 0;padding-left:18px}
li{margin:4px 0}
strong,b{font-weight:700}
em{font-style:normal}
svg{display:block}
.wrap{width:100%;max-width:var(--max);margin:0 auto;padding:0 24px}
.note{font-size:13px;color:var(--muted);line-height:1.6}
.micro{font-size:11.5px;color:var(--muted);line-height:1.55}
.muted{color:var(--muted)}
.num{font-variant-numeric:tabular-nums;font-feature-settings:"tnum"}

/* ============ header ============ */
header.site{position:sticky;top:0;z-index:60;background:rgba(255,255,255,.86);
  -webkit-backdrop-filter:saturate(180%) blur(14px);backdrop-filter:saturate(180%) blur(14px);
  border-bottom:1px solid var(--line)}
.hd{display:flex;align-items:center;gap:14px;height:64px}
.brand{display:inline-flex;align-items:center;gap:9px;color:var(--ink);font-weight:800;
  font-size:17px;letter-spacing:-.03em}
.brand .mark{border-radius:9px;box-shadow:0 3px 10px rgba(37,99,235,.32);flex:0 0 auto}
.brand-strong{color:var(--brand)}
.brand-pill{font-size:10.5px;font-weight:700;letter-spacing:0;color:var(--brand-700);
  background:var(--brand-soft);border:1px solid var(--brand-line);border-radius:999px;padding:3px 8px;
  margin-left:2px}
nav.top{margin-left:auto;display:flex;align-items:center;gap:2px}
nav.top a{color:var(--sub);font-size:14px;font-weight:600;padding:8px 12px;border-radius:9px}
nav.top a:hover{background:#F1F5F9;color:var(--ink)}
nav.top a.on{color:var(--ink)}
nav.top a.on::after{content:"";display:block;height:2px;border-radius:2px;background:var(--brand);
  margin-top:5px}

/* ============ hero ============ */
.hero{position:relative;overflow:hidden;padding:54px 0 34px;
  background:
    radial-gradient(920px 430px at 10% -14%, #E4EDFF 0%, rgba(228,237,255,0) 62%),
    radial-gradient(760px 400px at 90% -10%, #E4F7EF 0%, rgba(228,247,239,0) 58%),
    linear-gradient(180deg,#FCFDFF 0%, var(--bg) 100%)}
.hero::after{content:"";position:absolute;inset:0;pointer-events:none;
  background-image:linear-gradient(rgba(15,23,42,.035) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(15,23,42,.035) 1px,transparent 1px);
  background-size:58px 58px;
  -webkit-mask-image:radial-gradient(62% 62% at 50% 0%,#000 0%,transparent 78%);
  mask-image:radial-gradient(62% 62% at 50% 0%,#000 0%,transparent 78%)}
.hero .wrap{position:relative;z-index:1}
.hero-in{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(340px,.8fr);gap:44px;
  align-items:center;padding-bottom:38px}
.eyebrow{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:700;
  color:var(--brand-700);background:#fff;border:1px solid var(--brand-line);border-radius:999px;
  padding:6px 12px;box-shadow:var(--sh-xs);letter-spacing:-.01em}
.eyebrow .dot{width:6px;height:6px;border-radius:50%;background:var(--green);box-shadow:0 0 0 3px rgba(5,150,105,.14)}
h1.hero-h{font-size:clamp(27px,3.2vw,42px);font-weight:800;letter-spacing:-.038em;line-height:1.22;
  margin:16px 0 14px;word-break:keep-all}
h1.hero-h .hl{color:var(--brand);background:linear-gradient(180deg,transparent 60%,#DCE8FF 60%,#DCE8FF 92%,transparent 92%);
  -webkit-box-decoration-break:clone;box-decoration-break:clone;padding:0 2px}
.hero-lead{font-size:16.5px;color:var(--sub);max-width:540px;line-height:1.68;margin:0}
.hero-points{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:20px 0 0}
.hero-points li{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;
  color:var(--ink-2);background:#fff;border:1px solid var(--line);border-radius:999px;
  padding:6px 11px;box-shadow:var(--sh-xs)}
.hero-points svg{color:var(--green)}

/* search card */
.search-card{position:relative;background:#fff;border:1px solid var(--line);border-radius:22px;
  padding:22px 22px 18px;box-shadow:var(--sh-lg);margin-top:6px}
.search-card::before{content:"";position:absolute;inset:0;border-radius:22px;pointer-events:none;
  background:linear-gradient(140deg,rgba(37,99,235,.07),rgba(5,150,105,.05) 55%,transparent 75%)}
.sc-label{display:block;font-size:12.5px;font-weight:700;color:var(--sub);margin-bottom:8px;
  letter-spacing:-.01em}
.search-box{display:flex;align-items:center;gap:9px;height:56px;padding:0 14px;background:#fff;
  border:1.6px solid var(--line-2);border-radius:14px;transition:border-color .16s,box-shadow .16s}
.search-box:focus-within{border-color:var(--brand);box-shadow:0 0 0 4px rgba(37,99,235,.12)}
.search-box .ico{color:var(--muted);flex:0 0 auto}
.search-box input{flex:1;min-width:0;height:100%;border:0;outline:0;background:transparent;
  font-family:inherit;font-size:15.5px;font-weight:600;color:var(--ink);letter-spacing:-.01em}
.search-box input::placeholder{color:var(--faint);font-weight:500}
.search-box kbd{font-family:inherit;font-size:11px;font-weight:700;color:var(--muted);
  border:1px solid var(--line-2);border-bottom-width:2px;border-radius:6px;padding:2px 6px;background:#FAFBFD}
.quick{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:12px}
.quick .ql{font-size:11.5px;font-weight:700;color:var(--muted);margin-right:2px}
.qtag{border:1px solid var(--line);background:#FAFBFD;color:var(--sub);font-family:inherit;
  font-size:12px;font-weight:600;border-radius:999px;padding:5px 10px;cursor:pointer;transition:.14s}
.qtag:hover{border-color:var(--brand-line);color:var(--brand);background:#fff}
.sc-foot{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px;
  padding-top:13px;border-top:1px solid var(--line);font-size:12.5px;color:var(--muted)}
.sc-foot b{color:var(--ink);font-weight:800;font-variant-numeric:tabular-nums}
.sc-foot a{font-weight:700;color:var(--brand);display:inline-flex;align-items:center;gap:4px}

/* stat strip */
.statstrip{display:grid;grid-template-columns:repeat(4,1fr);background:#fff;border:1px solid var(--line);
  border-radius:var(--r-lg);box-shadow:var(--sh-sm);overflow:hidden}
.stat{padding:18px 22px;border-left:1px solid var(--line);min-width:0}
.stat:first-child{border-left:0}
.stat .k{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:var(--sub);
  letter-spacing:-.01em;white-space:nowrap}
.stat .k i{width:5px;height:5px;border-radius:50%;background:var(--brand);display:inline-block}
.stat .v{display:block;font-size:27px;font-weight:800;letter-spacing:-.035em;line-height:1.22;
  margin-top:5px;font-variant-numeric:tabular-nums}
.stat .v small{font-size:14px;font-weight:700;color:var(--sub);letter-spacing:-.02em;margin-left:1px}
.stat .d{display:block;font-size:11.5px;color:var(--muted);margin-top:2px}

/* ============ list controls ============ */
.list-head{display:flex;align-items:flex-end;justify-content:space-between;gap:18px;margin:42px 0 14px}
.list-head h2{font-size:23px;font-weight:800;letter-spacing:-.03em}
.list-head .note{margin:4px 0 0}
.stickybar{position:sticky;top:64px;z-index:45;background:rgba(247,248,250,.86);
  -webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-bottom:1px solid rgba(232,235,241,.9)}
.sb-in{display:flex;align-items:center;gap:12px;padding-top:11px;padding-bottom:11px}
.chips{display:flex;flex:1 1 auto;gap:6px;overflow-x:auto;scrollbar-width:none;-ms-overflow-style:none;
  padding:2px;margin:-2px;min-width:0;
  -webkit-mask-image:linear-gradient(to right,#000 calc(100% - 26px),transparent 100%);
  mask-image:linear-gradient(to right,#000 calc(100% - 26px),transparent 100%)}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;display:inline-flex;align-items:center;gap:5px;height:37px;padding:0 11px;
  border:1px solid var(--line-2);background:#fff;border-radius:999px;font-family:inherit;
  font-size:12.5px;font-weight:700;color:var(--sub);cursor:pointer;white-space:nowrap;
  transition:background .15s,border-color .15s,color .15s,box-shadow .15s;letter-spacing:-.01em}
.chip:hover{border-color:var(--brand-line);color:var(--brand);background:#FBFCFE}
.chip.on{background:var(--ink);border-color:var(--ink);color:#fff;box-shadow:0 6px 16px rgba(15,23,42,.18)}
.chip .ico{font-size:13px;line-height:1}
.chip .cnt{font-size:10.5px;font-weight:800;background:#F1F4F9;color:var(--sub);border-radius:999px;
  padding:1px 5px;min-width:20px;text-align:center;font-variant-numeric:tabular-nums}
.chip.on .cnt{background:rgba(255,255,255,.18);color:#fff}
.sb-right{display:flex;align-items:center;gap:10px;flex:0 0 auto;margin-left:10px;
  padding-left:12px;box-shadow:-12px 0 16px -12px rgba(247,248,250,.95);background:rgba(247,248,250,.9)}
.resultline{margin:16px 0 0;font-size:13px;color:var(--sub);font-weight:600}
.resultline b{color:var(--ink);font-weight:800;font-variant-numeric:tabular-nums;font-size:14px}
.resultline .sep{color:var(--line-2);margin:0 5px}
select.sort{appearance:none;-webkit-appearance:none;height:38px;padding:0 34px 0 12px;
  border:1px solid var(--line-2);border-radius:10px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath d='M2.5 4.5L6 8l3.5-3.5' fill='none' stroke='%2364748B' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") no-repeat right 12px center;
  font-family:inherit;font-size:12.5px;font-weight:700;color:var(--ink);cursor:pointer;
  letter-spacing:-.01em}
select.sort:hover{border-color:var(--brand-line)}

/* ============ cards ============ */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(316px,1fr));gap:16px;
  margin:14px 0 10px}
.card{position:relative;display:flex;flex-direction:column;background:var(--card);
  border:1px solid var(--line);border-radius:18px;padding:17px 17px 15px;box-shadow:var(--sh-xs);
  transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;
  content-visibility:auto;contain-intrinsic-size:auto 316px}
.card:hover{transform:translateY(-3px);border-color:#C5D7FE;box-shadow:0 16px 34px rgba(16,24,40,.11)}
.card:focus-within{outline:2px solid rgba(37,99,235,.4);outline-offset:2px}
.card-main{display:block;color:inherit;flex:1}
.card-main:hover{color:inherit}
.card-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:11px}
.catpill{display:inline-flex;align-items:center;gap:5px;font-size:11.5px;font-weight:700;
  color:var(--sub);background:var(--surface);border:1px solid var(--line);border-radius:8px;
  padding:3px 8px;letter-spacing:-.01em}
.pill{display:inline-flex;align-items:center;gap:4px;font-size:11.5px;font-weight:800;
  border-radius:8px;padding:3px 8px;white-space:nowrap;letter-spacing:-.01em}
.pill.save{background:var(--green-soft);color:var(--green-700)}
.pill.hot{background:var(--red-soft);color:var(--red)}
.pill.mute{background:#F1F4F9;color:var(--sub)}
.card h3{font-size:16px;font-weight:800;letter-spacing:-.025em;line-height:1.35;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;
  min-height:43px}
.card-price{margin-top:9px}
.plabel{display:block;font-size:11.5px;font-weight:650;color:var(--muted);letter-spacing:-.01em}
.pval{display:block;font-size:25px;font-weight:800;letter-spacing:-.04em;line-height:1.24;
  font-variant-numeric:tabular-nums;margin-top:1px}
.pval span{font-size:14px;font-weight:700;color:var(--sub);letter-spacing:-.02em;margin-left:1px}
.pval.dim{font-size:19px;color:var(--faint);letter-spacing:-.02em}
.saveline{display:block;font-size:11.5px;color:var(--muted);margin-top:3px;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.saveline em{color:var(--green-700);font-weight:700}
.rbar{position:relative;height:8px;border-radius:999px;background:#EEF1F6;margin-top:13px;overflow:hidden}
.rbar.empty{background:repeating-linear-gradient(90deg,#EEF1F6 0,#EEF1F6 8px,#F7F8FA 8px,#F7F8FA 14px)}
.rband{position:absolute;top:0;bottom:0;border-radius:999px;
  background:linear-gradient(90deg,#9CBBFF,#2563EB)}
.rdot{position:absolute;top:50%;width:12px;height:12px;margin-left:-6px;margin-top:-6px;
  border-radius:50%;background:#fff;border:2.5px solid var(--ink);box-shadow:0 1px 3px rgba(15,23,42,.25)}
.rlabels{display:flex;justify-content:space-between;gap:8px;margin-top:6px;font-size:11px;
  color:var(--muted);font-variant-numeric:tabular-nums}
.card-foot{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px;
  padding-top:13px;border-top:1px solid var(--line)}
.samp{font-size:11.5px;color:var(--muted);white-space:nowrap}
.samp b{color:var(--ink-2);font-weight:800;font-variant-numeric:tabular-nums}
.card-actions{display:flex;gap:6px;flex:0 0 auto}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:42px;padding:0 16px;
  border-radius:11px;border:1px solid transparent;font-family:inherit;font-size:14px;font-weight:700;
  letter-spacing:-.01em;cursor:pointer;transition:background .15s,border-color .15s,color .15s,box-shadow .15s,transform .15s;
  white-space:nowrap;line-height:1}
.btn:active{transform:translateY(1px)}
.btn-primary{background:var(--brand);color:#fff;box-shadow:0 6px 16px rgba(37,99,235,.24)}
.btn-primary:hover{background:var(--brand-700);color:#fff}
.btn-soft{background:var(--brand-soft);color:var(--brand-700)}
.btn-soft:hover{background:#E4ECFF;color:var(--brand-700)}
.btn-ghost{background:#fff;border-color:var(--line-2);color:var(--ink)}
.btn-ghost:hover{border-color:var(--brand-line);color:var(--brand)}
.btn-dark{background:var(--ink);color:#fff}
.btn-dark:hover{background:#1D2B45;color:#fff}
.btn-sm{height:34px;padding:0 11px;font-size:12.5px;border-radius:9px;gap:5px}
.btn-block{width:100%}
#empty{margin:26px 0 10px;padding:36px;text-align:center;background:#fff;border:1px dashed var(--line-2);
  border-radius:var(--r);color:var(--sub);font-size:14px;display:none}

/* ============ feature cards ============ */
.section-h{margin:52px 0 6px;font-size:23px;font-weight:800;letter-spacing:-.03em}
.section-sub{color:var(--sub);font-size:14.5px;margin:4px 0 18px;max-width:720px}
.features{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:44px}
.feature{position:relative;background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;
  box-shadow:var(--sh-xs)}
.feature .fi{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;
  border-radius:11px;background:var(--brand-soft);color:var(--brand-700);font-weight:800;font-size:13px;
   margin-bottom:12px;border:1px solid var(--brand-line)}
.feature h3{font-size:16px;font-weight:800;margin-bottom:6px}
.feature p{font-size:13.5px;color:var(--sub);margin:0;line-height:1.72}

/* ============ detail page ============ */
.detail{padding:22px 0 40px}
.crumbs{display:flex;align-items:center;gap:7px;font-size:12.5px;color:var(--muted);flex-wrap:wrap}
.crumbs a{color:var(--sub)}
.crumbs a:hover{color:var(--brand)}
.crumbs span{color:var(--faint)}
.dhead{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;
  margin:16px 0 6px;flex-wrap:wrap}
.dhead .pills{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.dhead h1{font-size:clamp(25px,3.2vw,37px);font-weight:800;letter-spacing:-.04em;line-height:1.18}
.dhead h1 .sub{white-space:nowrap;font-size:.48em;font-weight:800;color:var(--faint);letter-spacing:-.02em;margin-left:4px}
.dhead .lead{color:var(--sub);font-size:14.5px;max-width:760px;margin:10px 0 0;line-height:1.7}
.dhead-side{display:flex;flex-direction:column;align-items:flex-end;gap:8px;flex:0 0 auto}
.updated{font-size:12px;color:var(--muted);white-space:nowrap}

.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0 18px}
.kpi{position:relative;overflow:hidden;background:#fff;border:1px solid var(--line);border-radius:16px;
  padding:15px 17px;box-shadow:var(--sh-xs)}
.kpi .k{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:var(--sub);
  letter-spacing:-.01em}
.kpi .k i{width:5px;height:5px;border-radius:50%;background:var(--line-2);display:inline-block}
.kpi .v{display:block;font-size:23px;font-weight:800;letter-spacing:-.04em;line-height:1.24;
  margin-top:7px;font-variant-numeric:tabular-nums}
.kpi .v span{font-size:13px;font-weight:700;color:var(--sub);letter-spacing:-.02em;margin-left:1px}
.kpi .v.dim{color:var(--faint);font-size:19px}
.kpi .s{display:block;font-size:11.5px;color:var(--muted);margin-top:4px;line-height:1.5}
.kpi.hl{border-color:var(--brand-line);background:linear-gradient(180deg,#F7FAFF,#fff)}
.kpi.hl .k i{background:var(--brand)}
.kpi.hl::after{content:"";position:absolute;left:0;right:0;top:0;height:3px;
  background:linear-gradient(90deg,var(--brand),#60A5FA)}
.kpi.good .k i{background:var(--green)}

.callout{display:flex;align-items:center;justify-content:space-between;gap:24px;margin:0 0 22px;
  padding:20px 22px;border:1px solid var(--line);border-radius:18px;background:#fff;box-shadow:var(--sh-xs);
  flex-wrap:wrap}
.callout.good{background:linear-gradient(120deg,#F1FBF6,#fff 62%);border-color:#C8EBD9}
.callout.warn{background:linear-gradient(120deg,#FFF8EC,#fff 62%);border-color:#F4DFBB}
.callout.bad{background:linear-gradient(120deg,#FEF3F2,#fff 62%);border-color:#F5D3CF}
.callout h2{font-size:18px;font-weight:800;margin:6px 0 5px;letter-spacing:-.025em}
.callout p{font-size:13.5px;color:var(--sub);margin:0;line-height:1.7;max-width:720px}
.callout .cal-meta{font-size:11.5px;color:var(--muted);margin-top:7px}
.cal-cta{display:flex;flex-direction:column;align-items:flex-end;gap:6px;flex:0 0 auto}
.cal-cta .micro{text-align:right;max-width:180px}
.callout .eyebrow{background:#fff;box-shadow:none}

.dgrid{display:grid;grid-template-columns:minmax(0,1fr) 336px;gap:18px;align-items:start}
.dmain{min-width:0}
.dside{position:sticky;top:84px;display:flex;flex-direction:column;gap:14px}
.panel{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;
  box-shadow:var(--sh-xs);margin-bottom:16px}
.dside .panel{margin-bottom:0}
.panel h2{font-size:18px;font-weight:800;letter-spacing:-.03em}
.panel .ph{font-size:15px;font-weight:800;letter-spacing:-.02em;margin-bottom:10px}
.phead{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;
  margin-bottom:12px;flex-wrap:wrap}
.phead .note{margin:4px 0 0}
.legend{display:flex;align-items:center;gap:14px;flex-wrap:wrap;font-size:11.5px;color:var(--sub);
  font-weight:600}
.lg{display:inline-flex;align-items:center;gap:6px}
.sw{display:inline-block;width:10px;height:10px;border-radius:3px}
.sw.bar{background:linear-gradient(180deg,#60A5FA,#2563EB)}
.sw.band{background:#EFF4FF;border:1px solid #D8E5FF}
.sw.line{width:2px;height:12px;border-radius:1px;background:var(--ink)}
.sw.up{width:2px;height:12px;border-radius:1px;background:var(--green)}

.chart-wrap{width:100%;overflow:hidden;margin:2px 0 0}
.chart{width:100%;height:auto}
.chart .c-n{font-size:11px;font-weight:800;fill:var(--sub);font-variant-numeric:tabular-nums}
.chart .c-x{font-size:10.5px;font-weight:600;fill:var(--faint);font-variant-numeric:tabular-nums}
.chart .c-lab{font-size:12px;font-weight:800;fill:#fff}
.chart .c-up{font-size:10.5px;font-weight:800;fill:#047857}

.qs{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:14px}
.qs > div{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:11px 13px}
.qs .qk{display:block;font-size:11px;font-weight:700;color:var(--muted);letter-spacing:-.01em}
.qs strong{display:block;font-size:16px;font-weight:800;letter-spacing:-.03em;margin-top:2px;
  font-variant-numeric:tabular-nums}
.qs .qs-sub{display:block;font-size:10.5px;color:var(--faint);margin-top:1px}
.qs .qmid{background:#F5F9FF;border-color:var(--brand-line)}

.tiers{display:grid;gap:9px;margin-top:4px}
.tier{display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;align-items:start;
  padding:14px 15px;border:1px solid var(--line);border-radius:13px;background:#fff;
  border-left-width:3px}
.tier.good{border-left-color:var(--green);background:linear-gradient(90deg,#F7FDFA,#fff 40%)}
.tier.mid{border-left-color:var(--brand);background:linear-gradient(90deg,#F7FAFF,#fff 40%)}
.tier.warn{border-left-color:#F59E0B;background:linear-gradient(90deg,#FFFBF2,#fff 40%)}
.tier-head{display:flex;flex-direction:column;gap:3px}
.tlabel{font-size:11.5px;font-weight:800;letter-spacing:-.01em}
.tier.good .tlabel{color:var(--green-700)}
.tier.mid .tlabel{color:var(--brand-700)}
.tier.warn .tlabel{color:var(--amber)}
.trange{font-size:13px;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.tier p{margin:0;font-size:13px;color:var(--sub);line-height:1.65}

.tablewrap{border:1px solid var(--line);border-radius:14px;overflow:hidden;background:#fff}
table{width:100%;border-collapse:collapse}
th{background:var(--surface);font-size:11.5px;font-weight:700;color:var(--sub);text-align:left;
  padding:10px 15px;border-bottom:1px solid var(--line);letter-spacing:-.01em;white-space:nowrap}
td{padding:12px 15px;border-bottom:1px solid #F1F4F8;font-size:13.5px;vertical-align:middle}
tbody tr:last-child td{border-bottom:0}
tbody tr:hover{background:#FAFBFF}
table.list{table-layout:fixed}
table.list th:nth-child(2){width:112px}
table.list th:nth-child(3){width:88px}
td.n{text-align:right;font-variant-numeric:tabular-nums;font-weight:800;white-space:nowrap}
td.t{text-align:right;color:var(--muted);font-size:12px;white-space:nowrap}
.ltitle{display:block;max-width:560px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
  color:var(--ink);font-weight:600}
.ltitle:hover{color:var(--brand)}
.tag{display:inline-block;font-size:10.5px;color:var(--sub);background:#F1F4F9;border-radius:5px;
  padding:1px 5px;margin:0 4px 0 0;vertical-align:1px}
.st{display:inline-block;font-size:10.5px;font-weight:700;color:var(--green-700);
  background:var(--green-soft);border-radius:5px;padding:1px 6px}

.faq{background:#fff;border:1px solid var(--line);border-radius:13px;margin-bottom:8px;overflow:hidden}
.faq summary{list-style:none;cursor:pointer;padding:15px 18px;font-size:14px;font-weight:700;
  display:flex;align-items:center;justify-content:space-between;gap:12px;letter-spacing:-.015em}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";font-size:17px;font-weight:600;color:var(--faint);line-height:1}
.faq[open] summary::after{content:"–"}
.faq[open] summary{border-bottom:1px solid var(--line);background:#FCFDFF}
.faq p{margin:0;padding:14px 18px;font-size:13.5px;color:var(--sub);line-height:1.72}

.kv{display:grid;grid-template-columns:88px minmax(0,1fr);gap:7px 12px;font-size:13px;margin:0}
.kv dt{color:var(--muted);font-size:12px}
.kv dd{margin:0;font-weight:650;color:var(--ink-2);font-variant-numeric:tabular-nums}

.rel{display:flex;flex-direction:column;gap:1px}
.rel a{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 0;
  border-bottom:1px solid #F1F4F8;color:var(--ink);font-size:13.5px;font-weight:600}
.rel a:last-child{border-bottom:0}
.rel a:hover{color:var(--brand)}
.rel a span{color:var(--muted);font-size:12.5px;font-variant-numeric:tabular-nums;font-weight:650}

.cta{background:linear-gradient(160deg,#0E1729 0%,#16233D 52%,#1B3A7A 100%);color:#fff;
  border-radius:18px;padding:22px;box-shadow:0 18px 40px rgba(15,23,42,.22);position:relative;overflow:hidden}
.cta::after{content:"";position:absolute;width:220px;height:220px;right:-80px;top:-90px;border-radius:50%;
  background:radial-gradient(circle,rgba(96,165,250,.45),transparent 65%)}
.cta .ck{font-size:11px;font-weight:800;color:#93C5FD;letter-spacing:.04em}
.cta h3{color:#fff;font-size:21px;font-weight:800;letter-spacing:-.035em;margin:8px 0 2px;
  font-variant-numeric:tabular-nums}
.cta p{color:#B7C3D6;font-size:12px;margin:4px 0 14px;line-height:1.6}
.cta .btn{position:relative;z-index:1}
.cta .btn-primary{background:#fff;color:#12203A;box-shadow:0 8px 20px rgba(0,0,0,.25)}
.cta .btn-primary:hover{background:#EEF4FF;color:#12203A}
.cta .micro{color:#8FA0B8;margin-top:9px}

/* ============ about ============ */
.doc{padding:26px 0 20px;max-width:940px}
.doc-lead{font-size:16px;color:var(--sub);margin:8px 0 0;max-width:760px}
.doc h1{font-size:clamp(26px,3.2vw,36px);font-weight:800;letter-spacing:-.04em;margin-top:14px}
.doc h2{font-size:19px;font-weight:800;margin:0 0 8px;letter-spacing:-.025em}
.doc p, .doc li{font-size:14.5px;color:var(--sub);line-height:1.75}
.doc .panel{margin-bottom:14px}
.doc ul{padding-left:20px}
.doc code{font-family:"SFMono-Regular",Consolas,monospace;font-size:12.5px;background:#F1F4F9;
  border-radius:5px;padding:1px 5px;color:var(--ink-2)}

/* ============ footer ============ */
footer.site{background:#fff;border-top:1px solid var(--line);margin-top:56px;padding:38px 0 30px}
.foot-grid{display:grid;grid-template-columns:1.7fr 1fr 1fr;gap:32px}
.foot-brand p{font-size:12.5px;color:var(--sub);line-height:1.75;margin:12px 0 0;max-width:440px}
.foot-links h4{font-size:11px;font-weight:800;color:var(--muted);letter-spacing:.06em;margin:4px 0 9px}
.foot-links a{display:block;color:var(--sub);font-size:13px;padding:3px 0}
.foot-links a:hover{color:var(--brand)}
.foot-legal{margin-top:26px;padding-top:16px;border-top:1px solid var(--line);
  font-size:11.5px;color:var(--muted);line-height:1.75}
.foot-legal p{margin:3px 0}

/* ============ responsive ============ */
@media (max-width:1024px){
  .hero-in{grid-template-columns:1fr;gap:26px;padding-bottom:30px}
  .doc{max-width:none}
  .hero-lead{max-width:none}
  .search-card{max-width:640px}
  .dgrid{grid-template-columns:1fr}
  .dside{position:static;flex-direction:row;flex-wrap:wrap}
  .dside .panel{flex:1 1 280px}
  .features{grid-template-columns:1fr}
  .foot-grid{grid-template-columns:1fr 1fr}
}
@media (max-width:860px){
  .kpis{grid-template-columns:repeat(2,1fr)}
  .statstrip{grid-template-columns:repeat(2,1fr)}
  .stat:nth-child(3){border-left:0}
  .stat:nth-child(3),.stat:nth-child(4){border-top:1px solid var(--line)}
}
@media (max-width:680px){
  .wrap{padding:0 16px}
  .chart-wrap{overflow-x:auto;padding-bottom:2px}
  .chart{min-width:560px}
  table.list th:nth-child(2){width:94px}
  table.list th:nth-child(3){width:66px}
  th{padding:9px 12px}
  td{padding:10px 12px}
  .tier{grid-template-columns:1fr;gap:6px}
  .hero{padding:34px 0 26px}
  h1.hero-h{font-size:29px}
  .hd{height:58px}
  .brand-pill{display:none}
  nav.top a{padding:8px;font-size:13px}
  .stickybar{top:58px}
  .sb-in{gap:8px}
  .sb-right{margin-left:0}
  .grid{grid-template-columns:1fr;gap:12px}
  .kpis{grid-template-columns:1fr 1fr;gap:8px}
  .kpi .v{font-size:19px}
  .tier{grid-template-columns:1fr;gap:6px}
  .qs{grid-template-columns:1fr}
  .foot-grid{grid-template-columns:1fr;gap:22px}
  .callout{flex-direction:column;align-items:stretch}
  .cal-cta{align-items:flex-start}
  .cal-cta .micro{text-align:left;max-width:none}
  .dhead-side{align-items:flex-start}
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

  function chipLabel(c){
    var el=document.querySelector('.chip[data-cat="'+c+'"]');
    return el&&el.dataset.label?el.dataset.label:'전체';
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
    if(activecat) activecat.textContent = cat==='all'?'전체 기기':chipLabel(cat);
    if(sort) sortList();
  }
  function sortList(){
    if(!sort||!grid) return;
    var mode=sort.value;
    var arr=cards.slice();
    arr.sort(function(a,b){
      if(mode==='discount') return (parseFloat(b.dataset.discount||'-999'))-(parseFloat(a.dataset.discount||'-999'));
      if(mode==='price') return (parseFloat(a.dataset.price||'0'))-(parseFloat(b.dataset.price||'0'));
      if(mode==='sample') return (parseFloat(b.dataset.sample||'0'))-(parseFloat(a.dataset.sample||'0'));
      if(mode==='name') return (a.dataset.name||'').localeCompare(b.dataset.name||'','ko');
      return (parseFloat(a.dataset.idx||'0'))-(parseFloat(b.dataset.idx||'0'));
    });
    arr.forEach(function(c){ grid.appendChild(c); });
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
<meta name="theme-color" content="#F7F8FA">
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
<a class="brand" href="{P}index.html" aria-label="{SITE_NAME} 홈">{BRAND_MARK}<span>중고시세<span class="brand-strong">랩</span></span><span class="brand-pill">실측 데이터</span></a>
<nav class="top">
<a href="{P}index.html#models"{nav_models}>기기별 시세</a>
<a href="{P}about.html"{nav_about}>데이터 안내</a>
</nav>
</div></header>
"""


def footer(P, cats=None):
    cat_links = ""
    if cats:
        cat_links = "".join(f'<a href="{P}index.html#cat={c}">{CATEGORY_ICON[c]} {esc(n)}</a>'
                            for c, n in cats)
    return f"""<footer class="site"><div class="wrap">
<div class="foot-grid">
 <div class="foot-brand">
  <a class="brand" href="{P}index.html">{BRAND_MARK}<span>중고시세<span class="brand-strong">랩</span></span></a>
  <p>번개장터 공개 매물을 직접 수집해 만드는 중고 시세 비교 페이지입니다. 중앙값·사분위 범위·표본 수를 원본에서 계산하고, 새제품 최저가는 다나와 통합검색 기준으로 확인 시각과 함께 표시합니다.</p>
 </div>
 <div class="foot-links">
  <h4>둘러보기</h4>
  <a href="{P}index.html#models">기기별 시세</a>
  <a href="{P}about.html">데이터 수집 방법</a>
  <a href="{P}about.html#limits">한계와 주의사항</a>
 </div>
 <div class="foot-links">
  <h4>카테고리</h4>
  {cat_links or f'<a href="{P}index.html#models">전체 기기</a>'}
 </div>
</div>
<div class="foot-legal">
 <p><strong>가격은 매물 호가(판매 등록가)이며 실제 거래 체결가가 아닙니다.</strong> 상품 상태·구성·지역에 따라 달라질 수 있습니다.</p>
 <p>본 페이지는 쿠팡파트너스 활동의 일환으로 일정액의 수수료를 받을 수 있습니다. 표시되는 새제품 가격은 다나와 통합검색 최저가이며 실시간으로 바뀝니다.</p>
 <p>© {SITE_NAME} · 번개장터·다나와 공개 정보 기준 · 방문자 수·리뷰·매물을 지어내지 않습니다.</p>
</div>
</div></footer>
<script src="{P}app.js?v={JS_VER}"></script>
</body>
</html>
"""


def cat_pairs(models):
    cats = [c for c in CATEGORY_ORDER if any(m["category"] == c for m in models)]
    return [(c, next(m["category_name"] for m in models if m["category"] == c)) for c in cats]


def chart_svg(m, W=840, H=310):
    """가격 분포를 CSS/SVG 바 차트로 그린다. 값은 모두 실제 표본에서 나온 구간·개수."""
    hist = m.get("hist") or []
    st = m.get("stats") or {}
    if not hist:
        return ""
    lo = min(h["lo"] for h in hist)
    hi = max(h["hi"] for h in hist)
    if hi <= lo:
        hi = lo + max(1, int(lo * 0.06))
    upper = m.get("upper")
    if upper and upper > hi:
        hi = int(upper * 1.02)
    pad_l, pad_r, pad_t, pad_b = 18, 18, 68, 54
    iw = W - pad_l - pad_r
    ih = H - pad_t - pad_b
    mx = max((h["n"] for h in hist), default=1) or 1
    single = len(hist) == 1

    def X(v):
        return pad_l + (v - lo) / (hi - lo) * iw

    out = ['<defs><linearGradient id="bar" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#60A5FA"/><stop offset="1" stop-color="#2563EB"/>'
           '</linearGradient></defs>']
    p25, p75, med = st.get("p25"), st.get("p75"), st.get("median")
    if p25 and p75 and hi > lo and X(p75) > X(p25) + 1:
        out.append(f'<rect x="{X(p25):.1f}" y="{pad_t - 10}" width="{X(p75) - X(p25):.1f}" '
                   f'height="{ih + 10}" rx="8" fill="#EFF4FF"/>')
    out.append(f'<line x1="{pad_l}" y1="{pad_t + ih + 0.5:.1f}" x2="{W - pad_r}" '
               f'y2="{pad_t + ih + 0.5:.1f}" stroke="#E5E9F0" stroke-width="1"/>')

    gap = 7
    for i, h in enumerate(hist):
        if single:
            x0, x1 = pad_l, W - pad_r
        else:
            x0, x1 = X(h["lo"]), X(h["hi"])
        bw = max(4.0, x1 - x0 - gap)
        bh = (h["n"] / mx) * ih
        y = pad_t + ih - bh
        out.append(f'<rect x="{x0 + gap/2:.1f}" y="{y:.1f}" width="{bw:.1f}" '
                   f'height="{max(bh, 3):.1f}" rx="6" fill="url(#bar)" '
                   f'opacity="{0.97 if h["n"] else 0.22}"/>')
        cx = (x0 + x1) / 2
        if h["n"]:
            out.append(f'<text x="{cx:.1f}" y="{y - 9:.1f}" text-anchor="middle" class="c-n">{h["n"]}</text>')
        if single:
            out.append(f'<text x="{cx:.1f}" y="{pad_t + ih + 32:.1f}" text-anchor="middle" class="c-x">'
                       f'모든 매물 {man(h["lo"])}</text>')
        else:
            out.append(f'<text x="{cx:.1f}" y="{pad_t + ih + 32:.1f}" text-anchor="middle" class="c-x">'
                       f'{man(h["lo"])}</text>')

    if med and hi > lo:
        xm = X(med)
        out.append(f'<line x1="{xm:.1f}" y1="{pad_t - 6:.1f}" x2="{xm:.1f}" y2="{pad_t + ih:.1f}" '
                   f'stroke="#0F172A" stroke-width="1.5" stroke-dasharray="5 5" opacity=".55"/>')
        lab = f"중위가 {man(med)}"
        tw = len(lab) * 12.0 + 20
        bx = min(max(xm - tw / 2, pad_l), W - pad_r - tw)
        out.append(f'<rect x="{bx:.1f}" y="4" width="{tw:.1f}" height="26" rx="9" fill="#0F172A"/>')
        out.append(f'<text x="{bx + tw/2:.1f}" y="21.5" text-anchor="middle" class="c-lab">{lab}</text>')
        out.append(f'<circle cx="{xm:.1f}" cy="{pad_t + ih:.1f}" r="4.2" fill="#0F172A"/>')

    # 적정 구매 상한(이 가격 위면 새제품 권장) 마커
    if upper and lo < upper <= hi:
        xu = X(upper)
        out.append(f'<line x1="{xu:.1f}" y1="{pad_t - 4:.1f}" x2="{xu:.1f}" y2="{pad_t + ih:.1f}" '
                   f'stroke="#059669" stroke-width="1.6" stroke-dasharray="2 4" opacity=".9"/>')
        out.append(f'<circle cx="{xu:.1f}" cy="{pad_t + ih:.1f}" r="4" fill="#059669"/>')
        ulab = f"적정 상한 {man(upper)}"
        anchor = "end" if xu > W - 80 else "middle"
        out.append(f'<text x="{xu:.1f}" y="{pad_t + ih + 19:.1f}" text-anchor="{anchor}" class="c-up">{ulab}</text>')

    return (f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="중고 호가 가격 분포 막대 차트">' + "".join(out) + "</svg>")


def render_card(m):
    st = m["stats"]
    d = m["discount"]
    ins = m["insufficient"]
    n = st.get("count") or 0

    if ins:
        pill = '<span class="pill mute">시세 산출 불가</span>'
        price = '<strong class="pval dim">표본 부족</strong>'
        plabel = f"중고 매물 {n}건"
    else:
        price = f'<strong class="pval">{num(st.get("median"))}<span>원</span></strong>'
        plabel = "중고 중앙값"
        if d is None:
            pill = ""
        elif d >= 5:
            pill = f'<span class="pill save">{d}% 저렴</span>'
        elif d > 0:
            pill = '<span class="pill mute">새제품과 비슷</span>'
        else:
            pill = '<span class="pill hot">중고가 더 비쌈</span>'

    p25, p75 = st.get("p25"), st.get("p75")
    mn, mxp, med = st.get("min"), st.get("max"), st.get("median")
    if not ins and p25 and p75 and mxp is not None and mn is not None and mxp > mn:
        span = float(mxp - mn)

        def pos(v):
            return max(0.0, min(100.0, (v - mn) / span * 100))

        left, right = pos(p25), pos(p75)
        band_w = max(6.0, right - left)
        bar = (f'<div class="rbar"><span class="rband" style="left:{left:.1f}%;width:{band_w:.1f}%"></span>'
               f'<b class="rdot" style="left:{pos(med or p25):.1f}%"></b></div>')
        labels = (f'<div class="rlabels"><span>최저 {man(mn)}</span><span>최고 {man(mxp)}</span></div>'
                  if (mn is not None and mxp is not None) else "")
    else:
        bar = '<div class="rbar empty"></div>'
        labels = '<div class="rlabels"><span>표본 3건 미만 · 분포 생략</span></div>'

    if m["new_price"] and not ins and d is not None and d > 0:
        save_line = f'새제품 {won(m["new_price"])} · <em>{man(m["new_price"] - med)} 절약</em>'
    elif m["new_price"]:
        save_line = f'새제품 {won(m["new_price"])}'
    else:
        save_line = "새제품 최저가 미확인"

    key = esc(f"{m['name']} {m['short']} {m['category_name']} {m['category']}")

    return f"""<article class="card" data-cat="{m['category']}" data-key="{key}"
 data-price="{med or 0}" data-discount="{d if d is not None else -999}"
 data-sample="{n}" data-name="{esc(m['name'])}">
 <a class="card-main" href="models/{m['slug']}.html">
  <div class="card-head"><span class="catpill">{CATEGORY_ICON[m['category']]} {esc(m['category_name'])}</span>{pill}</div>
  <h3>{esc(m['short'])}</h3>
  <div class="card-price"><span class="plabel">{plabel}</span>{price}
   <span class="saveline">{save_line}</span></div>
  {bar}
  {labels}
 </a>
 <div class="card-foot">
  <span class="samp">표본 <b>{n}</b>건</span>
  <div class="card-actions">
   <a class="btn btn-soft btn-sm" href="models/{m['slug']}.html">시세 자세히</a>
   <a class="btn btn-dark btn-sm" href="{coupang_url(m['name'])}" target="_blank"
      rel="noopener sponsored nofollow" data-partners="{PARTNERS_ID}"
      aria-label="{esc(m['name'])} 쿠팡 최저가">{CART_ICO}쿠팡</a>
  </div>
 </div>
</article>"""


def render_index(models, collected_at):
    total_used = sum(m["stats"].get("count") or 0 for m in models)
    total_listings = sum(m["kept"] for m in models)
    avg_disc = [m["discount"] for m in models if m["discount"] is not None]
    avg = round(sum(avg_disc) / len(avg_disc)) if avg_disc else None

    cats = [c for c in CATEGORY_ORDER if any(m["category"] == c for m in models)]
    cat_names = {c: next(m["category_name"] for m in models if m["category"] == c) for c in cats}

    chips = "\n ".join(
        f'<button class="chip" data-cat="{c}" data-label="{esc(cat_names[c])}" aria-pressed="false">'
        f'<span class="ico">{CATEGORY_ICON[c]}</span>{esc(cat_names[c])}'
        f'<span class="cnt">{sum(1 for m in models if m["category"] == c)}</span></button>'
        for c in cats)

    cards = "\n".join(render_card(m) for m in
                      sorted(models, key=lambda x: (CATEGORY_ORDER.index(x["category"]), x["name"])))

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
                BASE_URL, jsonld, active="models")
    html += f"""<section class="hero">
 <div class="wrap">
  <div class="hero-in">
   <div>
    <span class="eyebrow"><span class="dot"></span>번개장터 실측 호가 · 다나와 새제품가 비교</span>
    <h1 class="hero-h">중고로 살까, 새 걸 살까?<br><span class="hl">기기별 중고 시세</span>부터 확인하세요</h1>
    <p class="hero-lead">번개장터에 실제로 올라온 매물을 모아 중앙값·분포·표본 수를 계산하고,
    다나와 새제품 최저가와 나란히 붙였습니다. 부품만 파는 글·매입글·PC 본체 묶음은 걸러내고 순수한 기기 호가만 셉니다.</p>
    <ul class="hero-points">
     <li>{CHECK}중앙값 기준</li>
     <li>{CHECK}부품·매입글 제외</li>
     <li>{CHECK}새제품 최저가 비교</li>
    </ul>
   </div>
   <div class="search-card">
    <label class="sc-label" for="q">모델명으로 바로 찾기</label>
    <div class="search-box">{SEARCH_ICO}
     <input id="q" type="search" placeholder="예: RTX 4060, 맥북 에어, 스위치" aria-label="기기 검색" autocomplete="off">
     <kbd>/</kbd>
    </div>
    <div class="quick">
     <span class="ql">빠른 검색</span>
     <button class="qtag" type="button" data-q="4060">RTX 4060</button>
     <button class="qtag" type="button" data-q="맥북">맥북</button>
     <button class="qtag" type="button" data-q="아이폰">아이폰</button>
     <button class="qtag" type="button" data-q="스위치">스위치</button>
     <button class="qtag" type="button" data-q="에어팟">에어팟</button>
    </div>
    <div class="sc-foot"><span>전체 <b>{len(models)}</b>개 기기 · <b>{len(cats)}</b>개 카테고리</span>
     <a href="#models">목록 보기 ↓</a></div>
   </div>
  </div>
  <div class="statstrip">
   <div class="stat"><span class="k"><i></i>추적 기기</span><span class="v">{len(models)}<small>종</small></span><span class="d">{len(cats)}개 카테고리</span></div>
   <div class="stat"><span class="k"><i></i>분석에 쓴 중고 매물</span><span class="v">{total_used:,}<small>건</small></span><span class="d">수집 {total_listings:,}건에서 필터링</span></div>
   <div class="stat"><span class="k"><i></i>새제품 대비 평균 할인</span><span class="v">{f'{avg}<small>%</small>' if avg is not None else '—'}</span><span class="d">새제품가 확인 {len(avg_disc)}종 기준</span></div>
   <div class="stat"><span class="k"><i></i>데이터 갱신</span><span class="v">{collected_at.strftime('%m/%d')}<small> {collected_at.strftime('%H:%M')}</small></span><span class="d">KST · 번개장터·다나와</span></div>
  </div>
 </div>
</section>
<main id="models">
 <div class="wrap">
  <div class="list-head">
   <div><h2>기기별 중고 시세</h2><p class="note">카드를 누르면 중앙값·가격 분포·실제 매물까지 한 번에 볼 수 있습니다.</p></div>
  </div>
 </div>
 <div class="listwrap">
 <div class="stickybar"><div class="wrap sb-in">
  <div class="chips" role="group" aria-label="카테고리 필터">
   <button class="chip on" data-cat="all" data-label="전체 기기" aria-pressed="true">전체 <span class="cnt">{len(models)}</span></button>
   {chips}
  </div>
  <div class="sb-right">
   <select class="sort" id="sort" aria-label="정렬">
    <option value="default">카테고리순</option>
    <option value="discount">할인 많은 순</option>
    <option value="price">중고가 낮은 순</option>
    <option value="sample">매물 많은 순</option>
    <option value="name">이름순</option>
   </select>
  </div>
 </div></div>
 <div class="wrap">
  <p class="resultline"><b id="shown">{len(models)}</b>개 기기 <span class="sep">·</span> <span id="activecat">전체 기기</span></p>
  <div class="grid">
{cards}
  </div>
  <p id="empty">조건에 맞는 기기가 없습니다. 다른 검색어를 입력해 보세요.</p>
 </div>
 </div>
 <div class="wrap">
  <h2 class="section-h">이 페이지가 계산하는 것</h2>
  <p class="section-sub">시세를 말할 때 가장 흔한 실수는 평균과 체결가를 섞는 것입니다. 이 사이트는 세 가지만 지킵니다.</p>
  <div class="features">
   <div class="feature"><span class="fi">01</span><h3>중앙값을 먼저 봅니다</h3>
    <p>평균은 5,000,000원짜리 매입글이나 상태 불량 매물 하나에 쉽게 끌려갑니다. 대표값은 <strong>중앙값</strong>으로 잡고, 사분위 범위(하위 25%~상위 75%)를 함께 보여줍니다.</p></div>
   <div class="feature"><span class="fi">02</span><h3>쓸모없는 매물은 뺍니다</h3>
    <p>‘부품용’, ‘박스만’, ‘케이스/쿨러’, ‘삽니다·매입합니다’ 같은 글과 PC 본체·노트북 묶음 매물은 시세를 왜곡하므로 제외합니다. 모델별 정상 범위를 벗어난 호가도 뺍니다.</p></div>
   <div class="feature"><span class="fi">03</span><h3>새제품 최저가와 비교합니다</h3>
    <p>다나와 통합검색의 새제품 최저가를 같은 화면에 두고 <strong>“이 가격 이상이면 새제품”</strong> 경계를 제시합니다. 판매처가 확인되지 않는 단종 모델은 가격을 지어내지 않습니다.</p></div>
  </div>
 </div>
</main>
"""
    return html + footer("", [(c, cat_names[c]) for c in cats])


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
        desc = (f"{name} 중고 시세 중앙값 {won(med)}(표본 {n}건), "
                f"범위 {won(r1k(p25))}~{won(r1k(p75))}."
                + (f" 새제품 최저가 {won(new_price)} 대비 {d}% 저렴." if (d or 0) > 0 else
                   (" 중고가가 새제품 최저가보다 높습니다." if d is not None else
                    " 새제품 최저가는 확인되지 않았습니다.")))
    canonical = f"{BASE_URL}models/{m['slug']}.html"

    faq = []
    if med and not ins:
        faq.append((f"{name} 중고 시세는 얼마인가요?",
                    f"최근 번개장터 매물 {n}건 기준 중앙값 {won(med)}, "
                    f"평균 {won(st.get('mean'))}입니다. 하위 25%는 {won(r1k(p25))} 선, 상위 75%는 {won(r1k(p75))} 선입니다."))
    if new_price and not ins:
        faq.append((f"{name} 중고를 사는 게 나을까요, 새제품을 사는 게 나을까요?",
                    f"새제품 최저가는 {won(new_price)}이고 중고 중앙값은 {won(med)}입니다. "
                    + m["verdict"]["body"]))
    if upper and not ins:
        faq.append(("어느 가격부터 새제품을 사는 게 좋은가요?",
                    f"중고 호가가 {won(r1k(upper))}을 넘으면 새제품 쪽이 낫습니다. "
                    "구성품·보증 잔여 기간·배터리 상태를 확인하고 결정하세요."))

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Product", "name": m["name"], "category": m["category_name"],
             "description": desc,
             **({"offers": {"@type": "AggregateOffer", "priceCurrency": "KRW",
                            "lowPrice": r1k(p25), "highPrice": r1k(p75),
                            "offerCount": n,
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

    # ---- KPI
    if ins:
        kpi_median = kpi_low = kpi_upper = '<span class="v dim">—</span>'
        kpi_median_s = "표본 3건 미만 · 통계 생략"
        kpi_low_s = "표본이 적어 산출하지 않음"
        kpi_upper_s = "표본이 적어 산출하지 않음"
    else:
        kpi_median = f'<span class="v">{num(med)}<span>원</span></span>'
        kpi_median_s = f"표본 {n}건 · 이상치 제거 후"
        kpi_low = f'<span class="v">{num(st.get("min"))}<span>원</span></span>'
        kpi_low_s = f"표본 내 최저 · 하위 25% {won(r1k(p25))}"
        kpi_upper = (f'<span class="v">{num(r1k(upper))}<span>원</span></span>' if upper else
                     '<span class="v dim">—</span>')
        kpi_upper_s = "이 가격 이상이면 새제품 권장" if upper else "산출 불가"

    if new_price:
        kpi_new = f'<span class="v">{num(new_price)}<span>원</span></span>'
        if d is None:
            kpi_new_s = "다나와 기준"
        else:
            kpi_new_s = f"다나와 {m['new'].get('malls') or 0}몰 · {checked_md} 확인"
    else:
        kpi_new = '<span class="v dim">미확인</span>'
        kpi_new_s = "판매처 확인 안 됨 · 가격 비움"

    # ---- callout (표본이 3건 미만이면 아래 표본 부족 안내로 갈음한다)
    if ins:
        callout = ""
    elif new_price and m["verdict"]:
        vclass = {"new": "bad", "check": "warn", "used": "good"}[m["verdict"]["level"]]
        callout = f"""<section class="callout {vclass}">
 <div class="cal-body">
  <span class="eyebrow">새제품과 비교</span>
  <h2>{esc(m['verdict']['head'])}</h2>
  <p>{esc(m['verdict']['body'])}</p>
  <div class="cal-meta">새제품 최저가 {won(new_price)} · {esc(m['new'].get('product') or '')} · {m['new'].get('malls') or 0}몰 · 확인 {esc(checked)} KST</div>
 </div>
 <div class="cal-cta">
  <a class="btn btn-primary" href="{coupang_url(m['name'])}" target="_blank"
     rel="noopener sponsored nofollow" data-partners="{PARTNERS_ID}">쿠팡에서 새제품 확인</a>
  <span class="micro">다나와 최저가 기준 · 실시간으로 바뀝니다</span>
 </div>
</section>"""
    elif new_price:
        callout = f"""<section class="callout">
 <div class="cal-body">
  <span class="eyebrow">새제품 최저가</span>
  <h2>새제품은 {won(new_price)}입니다</h2>
  <p>표본이 적어 중고 시세와의 비교 문장은 만들지 않았습니다. 새제품 최저가만 참고하세요.</p>
  <div class="cal-meta">{esc(m['new'].get('product') or '')} · {m['new'].get('malls') or 0}몰 · 확인 {esc(checked)} KST</div>
 </div>
 <div class="cal-cta">
  <a class="btn btn-primary" href="{coupang_url(m['name'])}" target="_blank"
     rel="noopener sponsored nofollow" data-partners="{PARTNERS_ID}">쿠팡에서 새제품 확인</a>
 </div>
</section>"""
    else:
        note_txt = ((m.get("new") or {}).get("note")
                    or "다나와에서 이 모델의 새제품 판매처를 확인하지 못했습니다.")
        callout = f"""<section class="callout warn">
 <div class="cal-body">
  <span class="eyebrow">새제품 최저가 미확인</span>
  <h2>중고 시세만 보여드립니다</h2>
  <p>{esc(note_txt)}</p>
  <div class="cal-meta">가격을 지어내지 않기 위해 새제품 기준가는 비워 두었습니다.</div>
 </div>
 <div class="cal-cta">
  <a class="btn btn-ghost" href="{coupang_url(m['name'])}" target="_blank"
     rel="noopener sponsored nofollow" data-partners="{PARTNERS_ID}">쿠팡에서 현재 판매 글 보기</a>
 </div>
</section>"""

    # ---- distribution
    if ins:
        dist = """<section class="panel">
 <h2>가격 분포</h2>
 <p class="muted" style="font-size:14px">표본이 3건 미만이라 가격 분포와 적정 시세 판단을 생략합니다. 아래 최근 매물의 실제 호가와 원문을 직접 확인하세요.</p>
</section>"""
    else:
        dist = f"""<section class="panel">
 <div class="phead">
  <div><h2>가격 분포</h2><p class="note">조건에 맞는 중고 호가를 {len(m['hist'])}개 구간으로 나눈 매물 수입니다.</p></div>
  <div class="legend"><span class="lg"><i class="sw bar"></i>매물 수</span><span class="lg"><i class="sw band"></i>사분위 범위</span><span class="lg"><i class="sw line"></i>중위가</span><span class="lg"><i class="sw up"></i>적정 상한</span></div>
 </div>
 <div class="chart-wrap">{chart_svg(m)}</div>
 <div class="qs">
  <div><span class="qk">하위 25%</span><strong>{won(r1k(p25))}</strong><span class="qs-sub">급매 기준</span></div>
  <div class="qmid"><span class="qk">중위가</span><strong>{won(r1k(med))}</strong><span class="qs-sub">표본 {n}건의 가운데 값</span></div>
  <div><span class="qk">상위 75%</span><strong>{won(r1k(p75))}</strong><span class="qs-sub">시세 상단</span></div>
 </div>
</section>"""

    # ---- timing
    if ins:
        timing = ""
    else:
        if new_price:
            tier3_body = (f"새제품 최저가 {won(new_price)}과의 차액이 작아집니다. 보증·반품·초기 불량 대응이 붙은 "
                          f"새제품이 더 나은 구간입니다.")
        else:
            tier3_body = ("중위가보다 10% 이상 비싼 호가입니다. 급하지 않다면 더 나은 매물을 기다리는 편이 좋습니다.")
        timing = f"""<section class="panel">
 <div class="phead"><div><h2>구매 타이밍 가이드</h2><p class="note">같은 모델이라도 호가가 어디에 있느냐에 따라 판단이 달라집니다.</p></div></div>
 <div class="tiers">
  <div class="tier good">
   <div class="tier-head"><span class="tlabel">급매 구간</span><span class="trange">{won(r1k(p25))} 이하</span></div>
   <p>표본 {n}건 중 하위 25%에 드는 가격입니다. 상태·구성만 확인되면 가장 먼저 연락할 만한 구간입니다.</p>
  </div>
  <div class="tier mid">
   <div class="tier-head"><span class="tlabel">시세 구간</span><span class="trange">{won(r1k(p25))} ~<br>{won(r1k(upper))}</span></div>
   <p>대부분의 거래가 이 안에서 이뤄집니다. 중위가는 {won(r1k(med))}이고, 이 범위 안이면 시세에 맞는 가격입니다.</p>
  </div>
  <div class="tier warn">
   <div class="tier-head"><span class="tlabel">새제품이 나은 구간</span><span class="trange">{won(r1k(upper))} 초과</span></div>
   <p>{tier3_body} 파는 쪽이라면 중위가 근처가 시세에 맞는 가격으로 보입니다.</p>
  </div>
 </div>
</section>"""

    # ---- listings
    rows = []
    for x in m["recent"]:
        tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in x.get("tags", []))
        status = '<span class="st">판매중</span> ' if x.get("status") == "SELLING" else ""
        rows.append(f'<tr><td><a class="ltitle" href="{x["url"]}" target="_blank" rel="noopener nofollow" '
                    f'title="{esc(x["title"])}">{esc(x["title"][:70])}</a>{status}{tags}</td>'
                    f'<td class="n">{x["price"]:,}원</td>'
                    f'<td class="t">{rel_time(x["updated_at"], collected_at)}</td></tr>')
    if rows:
        table = ('<div class="tablewrap"><table class="list"><thead><tr><th>매물</th>'
                 '<th style="text-align:right">호가</th><th style="text-align:right">등록</th>'
                 "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
    else:
        table = '<p class="muted">최근 매물 표본이 없습니다.</p>'

    # ---- FAQ
    faq_html = "".join(f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
                       for q, a in faq)

    # ---- related
    related = [x for x in models if x["slug"] != m["slug"] and x["category"] == m["category"]][:5]
    rel_html = "".join(
        f'<a href="../models/{x["slug"]}.html">{esc(x["short"])}<span>{won(x["stats"].get("median"))}</span></a>'
        for x in related) or '<p class="micro">같은 카테고리에 다른 모델이 없습니다.</p>'

    sample_note = ""
    if ins:
        sample_note = f"""<section class="callout warn">
 <div class="cal-body">
  <span class="eyebrow">표본 부족</span>
  <h2>시세 통계를 내지 않았습니다</h2>
  <p>조건에 맞는 중고 매물이 {n}건뿐입니다. 1~2건으로 중앙값을 말하면 시장 가격처럼 오해되기 쉬워, 이 모델은 통계 대신 실제 매물만 보여줍니다. 매물이 늘면 다음 갱신 때 자동으로 통계가 계산됩니다.</p>
 </div>
</section>"""
    elif m["low_confidence"]:
        sample_note = f"""<section class="callout warn">
 <div class="cal-body">
  <span class="eyebrow">표본 적음</span>
  <h2>참고용으로만 봐 주세요</h2>
  <p>이 모델은 조건에 맞는 중고 매물이 {n}건이라 중앙값을 시장 전체로 일반화하기 어렵습니다. 검색 결과 자체가 적거나, 대부분이 PC 본체·부품 묶음 매물이기 때문입니다.</p>
 </div>
</section>"""

    if ins:
        disc_lead = "표본이 3건 미만이라 중앙값 같은 시세 통계는 내지 않고, 실제 매물만 보여줍니다."
    elif d is None:
        disc_lead = "새제품 최저가는 확인되지 않아 중고 시세만 제공합니다."
    elif (d or 0) > 0:
        disc_lead = f"새제품 최저가 {won(new_price)} 대비 {d}% 저렴한 수준입니다."
    else:
        disc_lead = f"중고 호가가 새제품 최저가({won(new_price)})보다 오히려 높습니다."

    if ins:
        lead = f"번개장터 매물 {m['kept']}건을 모아 필터링했습니다."
    elif m['kept'] == n:
        lead = f"번개장터 매물 {m['kept']}건을 모아 계산했습니다."
    else:
        lead = f"번개장터 매물 {m['kept']}건 중 조건에 맞는 중고 호가 {n}건으로 계산했습니다."

    pills = f'<span class="catpill">{CATEGORY_ICON[m["category"]]} {esc(m["category_name"])}</span>'
    pills += f'<span class="pill mute">표본 {n}건</span>'
    if d is not None and d > 0 and not ins:
        pills += f'<span class="pill save">새제품보다 {d}% 저렴</span>'
    elif d is not None and d <= 0 and not ins:
        pills += '<span class="pill hot">중고가 더 비쌈</span>'

    html = head(title, desc, canonical, jsonld, P="../", active="")
    html += f"""<main class="wrap detail">
<nav class="crumbs" aria-label="현재 위치"><a href="../index.html">홈</a><span>›</span>
<a href="../index.html#cat={m['category']}">{esc(m['category_name'])}</a><span>›</span><span>{esc(name)}</span></nav>

<header class="dhead">
 <div>
  <div class="pills">{pills}</div>
  <h1>{esc(name)}<span class="sub">중고 시세</span></h1>
  <p class="lead">{collected_at.strftime('%Y년 %m월 %d일')} 기준. {lead} {disc_lead}</p>
 </div>
 <div class="dhead-side">
  <span class="updated">최근 갱신 {collected_at.strftime('%Y-%m-%d %H:%M')} KST</span>
  <a class="btn btn-ghost btn-sm" href="#listings">최근 매물 {len(m['recent'])}건 보기</a>
 </div>
</header>

<div class="kpis">
 <div class="kpi hl"><span class="k"><i></i>중고 중위가</span>{kpi_median}<span class="s">{kpi_median_s}</span></div>
 <div class="kpi"><span class="k"><i></i>최저 호가</span>{kpi_low}<span class="s">{kpi_low_s}</span></div>
 <div class="kpi"><span class="k"><i></i>새제품 최저가</span>{kpi_new}<span class="s">{kpi_new_s}</span></div>
 <div class="kpi good"><span class="k"><i></i>적정 구매 상한</span>{kpi_upper}<span class="s">{kpi_upper_s}</span></div>
</div>

{callout}
{sample_note}

<div class="dgrid">
 <div class="dmain">
  {dist}
  {timing}
  <section class="panel" id="listings">
   <div class="phead">
    <div><h2>최근 매물 {len(m['recent'])}건</h2><p class="note">번개장터 원문으로 연결됩니다. 표시 가격은 판매자가 올린 호가입니다.</p></div>
   </div>
   {table}
  </section>
  {('<section class="panel"><h2 style="margin-bottom:12px">자주 묻는 질문</h2>' + faq_html + '</section>') if faq else ''}
 </div>
 <aside class="dside">
  <div class="cta">
   <span class="ck">COUPANG PARTNERS</span>
   <h3>{('새제품 최저가 ' + won(new_price)) if new_price else esc(name)}</h3>
   <p>{('다나와 통합검색 기준 · ' + str(m['new'].get('malls') or 0) + '몰 · 확인 ' + esc(checked)) if new_price else '쿠팡에서 현재 판매 중인 새제품·중고 매물을 확인하세요.'}</p>
   <a class="btn btn-primary btn-block" href="{coupang_url(m['name'])}" target="_blank"
      rel="noopener sponsored nofollow" data-partners="{PARTNERS_ID}">쿠팡에서 가격 확인</a>
   <p class="micro">쿠팡파트너스 활동의 일환으로 일정액의 수수료를 받을 수 있습니다.</p>
  </div>
  <section class="panel">
   <h2 class="ph">이 숫자는 어떻게 나왔나</h2>
   <dl class="kv">
    <dt>수집 시각</dt><dd>{collected_at.strftime('%Y-%m-%d %H:%M')} KST</dd>
    <dt>수집 건수</dt><dd>{m['fetched']}건 (중복 제거 {m['unique']}건)</dd>
    <dt>필터 후</dt><dd>{m['kept']}건 · 통계 표본 {n}건</dd>
    <dt>제외</dt><dd>미개봉·새제품 {m['excluded_new']}건, 상위 구성 {m['excluded_variant']}건, 부품·매입글·PC 묶음 등</dd>
    <dt>출처</dt><dd>번개장터 공개 검색 결과 · 새제품은 다나와 통합검색</dd>
   </dl>
   <p class="micro" style="margin-top:10px">가격은 호가이며 체결가가 아닙니다. 같은 모델이라도 저장 용량·색상·보증 잔여 기간에 따라 달라질 수 있습니다.</p>
  </section>
  <section class="panel">
   <h2 class="ph">같은 카테고리</h2>
   <div class="rel">{rel_html}</div>
  </section>
 </aside>
</div>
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
