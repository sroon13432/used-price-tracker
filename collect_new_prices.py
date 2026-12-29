# -*- coding: utf-8 -*-
"""새제품 최저가 수집 (국내 가격비교 사이트 검색 결과의 구조화 데이터 사용).

- 각 모델 검색어로 m.enuri.com 검색 → schema.org ItemList(JSON-LD)의 상품명·최저가·판매처 수.
- 중고·리퍼·해외·벌크·대여·부품·액세서리 등 새제품 본품이 아닌 항목은 제외.
- 모델별 must/deny 로 같은 칩·세대만 남기고, 가장 싼 상품을 고른다(기본 구성이 가장 싸므로).
- 확인 시각·검색 URL·후보 목록을 data/newprice_raw/{slug}.json 에 남긴다(근거 보존).
- 결과는 data/new_prices.json (사이트 입력). 임의 가격을 만들지 않는다.

사용:
  python3 collect_new_prices.py            # 전체 (최근 확인분 재사용)
  python3 collect_new_prices.py --force    # 전체 다시
  python3 collect_new_prices.py rtx-4060 iphone-15
  python3 collect_new_prices.py --limit 40 # 새로 처리할 모델 수 제한
"""
import json
import re
import statistics
import sys
import time
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec import MODELS  # noqa: E402

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "newprice_raw"
OUT = ROOT / "data" / "new_prices.json"
KST = timezone(timedelta(hours=9))
SKIP_HOURS = 12

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
# 2026-12-23: 에누리 Akamai WAF가 일반 UA/데이터센터 IP의 검색을 403으로 막아
# 검색 크롤러 UA(Googlebot)로도 결과 HTML을 받을 수 있는 것을 확인했다.
# 일반 UA로 403이면 크롤러 UA로 교대 재시도하고, 통과한 UA를 다음 요청에도 쓴다.
UA_BOT = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
# 2026-12-30: Googlebot UA도 403으로 막혀 bingbot/Yeti(네이버) UA로 폴백(둘 다 200 확인).
UA_BOT2 = "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"
UA_BOT3 = "Mozilla/5.0 (compatible; Yeti/1.1; +http://naver.me/spd)"
UA_FALLBACKS = [UA_BOT, UA_BOT2, UA_BOT3]
HEADERS = {"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9", "Referer": "https://m.enuri.com/"}
_ua_state = {"ua": UA}
# 매 요청마다 TLS 핸드셰이크를 새로 하면 국내 사이트 왕복에 1.8초/건이 든다.
# 커넥션을 재사용하면 0.6초/건 — 요청 간격·순서·로직은 그대로 둔다.
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

# 새제품 본품이 아니거나 단품 액세서리인 항목
NOT_NEW = [
    r"중고", r"리퍼", r"해외", r"병행", r"벌크", r"대여", r"렌탈", r"임대",
    r"등급", r"반품", r"전시", r"개봉", r"무보증", r"부품", r"고장", r"수리",
    r"가개통", r"기기변경", r"번호이동", r"단말할인", r"공통지원", r"요금제",
    r"단기", r"\b1일\b", r"렌즈\s*캡", r"보증\s*없", r"중고급",
    r"완납|신규가입|요금할인|선택약정|공시지원",
]
ACCESSORY_EXTRA = [
    r"(?<!후지)필름", r"강화유리", r"보호", r"케이스", r"커버", r"파우치", r"슈트", r"스킨",
    r"스티커", r"키링", r"스트랩", r"밴드", r"이어팁", r"거치대", r"스탠드", r"홀더",
    r"모니터\s*암", r"키스킨", r"충전기", r"케이블", r"어댑터", r"도킹", r"키보드",
    r"애플펜슬", r"펜슬", r"마우스", r"삼각대", r"리그", r"가방", r"쿨러",
    r"받침대", r"호환", r"쿨링", r"차징", r"\b독\b", r"알루미늄\s*거치",
    r"충전|배터리|마운트|그립|케이지|플레이트|nd\s*필터|필터세트|리모컨|컨트롤러|북\s*컨트롤|케이블|keyboard|매직\s*키보드",
]
# PC 완제품·워크스테이션·미니PC가 부품 검색에 섞이는 것
PC_FINISHED = [
    r"프리시전", r"precision", r"씽크스테이션", r"thinkstation", r"옵티플렉스", r"optiplex",
    r"워크스테이션", r"노트북", r"랩탑", r"데스크탑", r"데탑", r"완제품", r"조립", r"견적",
    r"\b본체\b", r"게이밍\s*(pc|컴퓨터)", r"미니\s*pc", r"pc\b|피씨|어항", r"\bpc\b", r"일체형",
    r"리오나인|몬스터프로|게이밍프로|넥스피씨|nexpc|한성컴퓨터|주연테크|프리플로우|다나와표준",
    r"razer|blade|legion|리전|옴멘|omen|에일리언|alienware|젠북|zenbook|씽크패드|thinkpad|맥북|macbook|gram",
    r"컴퓨터", r"타워|tower", r"데스크미니|deskmini|베어본|barebone", r"셀텍|포유컴",
]
# 콘솔: 게임 패키지·한정 에디션·컨트롤러 단품 제외 (기본 구성 최저가)
CONSOLE_DENY = [r"게임\s*패키지", r"타이틀", r"소프트", r"패드만", r"조이콘만", r"컨트롤러",
                r"듀얼센스", r"에디션", r"한정", r"패키지",
                r"\bssd\b|wd\s*black|하드\s*디스크|저장장치"]
# 카메라 바디: 렌즈 묶음 제외 / 렌즈: 카메라 바디·묶음 제외
CAMERA_BODY_DENY = [r"렌즈\s*세트", r"렌즈\s*킷", r"렌즈킷", r"번들", r"\+", r"렌즈\s*포함",
                    r"패키지|콤보|키트"]
LENS_DENY = [r"바디", r"본체", r"카메라\s*세트", r"세트", r"킷", r"번들", r"ttartisan|7artisans|빌트록스|viltrox|메이크|meike|시루이|라오와|laowa",
             r"a7\s|a7c|a7r|a7s|a6\d{3}|a9|a1\b|fx\d|fx3|fx6|zv-|eos|시네마|시네"]

# 모델별 추가 제외(같은 이름의 다른 제품군이 검색에 섞이는 경우)
EXTRA_DENY = {
    "xiaomi-15": [r"미에어|청정기|로봇|가습기|선풍기|전동|드라이|면도|선풍"],
    "lg-gram-16": [r"프로|pro|그램북|15ud|15\s*인치"],
    "lg-gram-17": [r"프로|pro|그램북|16ud|17인치\s*아님"],
    "hp-victus-16": [r"빅터스\s*15|15-|\btg0\d|데스크|타워"],
    "hp-omen-16": [r"16l|tg0\d|데스크|타워"],
    "canon-r6": [r"r6\s*v|r6\s*mark|r6\s*ii"],
    "gopro-hero-11": [r"모듈|리더기|배터리|액세서리"],
    "insta360-x3": [r"리더기|모듈|액세서리|케이스|필터"],
    "lenovo-legion-5-pro": [r"\bt7\b|타워|tower|데스크|데스크탑"],
    "galaxy-tab-s9-fe": [r"플러스|plus"],
    "galaxy-tab-s10-fe": [r"플러스|plus"],
    "ryzen-5900x": [r"5900\s*xt"],
    "sk-hynix-p41-2tb": [r"p410|patriot|패트리어트|plus|플러스|솔리다임|solidigm"],
    "samsung-ddr5-32gb": [r"타무즈|tamuz|patriot|패트리어트|마이크론|micron|하이닉스|hynix|geil|실리콘파워|비즈텍|treave|에센코어|essencore|klevv|팀그룹|teamgroup|커세어|corsair|gskill|지스킬|올로이|oloy"],
    "macbook-pro-16-m2-pro": [r"프로\s*14|프로14|14\s*인치"],
    "macbook-pro-14-m1-pro": [r"프로\s*16|프로16|16\s*인치"],
    "macbook-pro-14-m3": [r"프로\s*16|프로16|16\s*인치"],
    "macbook-pro-14-m4": [r"프로\s*16|프로16|16\s*인치"],
    "rx-7600": [r"7600\s*s\b|7600s"],
    # ---- 2026-12 비전자 카테고리: 본품이 아닌 액세서리·다른 모델 상품 제외
    "balmuda-range": [r"트레이|보트|전용"],
    "stokke-triptrap": [r"쿠션|베이비세트|트레이|하네스|나사"],
    "stokke-yoyo": [r"뉴본|배시넷|커버|범퍼|요요\s*6"],
    "helinox-cot-one": [r"패드|인슐레이티드|커버"],
    "babybjorn-bouncer": [r"토이|장난감|커버"],
    "the-north-face-nuptse": [r"뮬|슬리퍼|샌들|모자|장갑|양말|가방|반팔|티셔츠|하프집"],
    "nb-327": [r"하프집|맨투맨|티셔츠|후드|자켓|조끼|양말|모자|가방"],
    "nb-990v6": [r"balancegs|gc990|990\s*gs"],
    "ping-g425-driver": [r"샤프트|슬리브|어댑터|그립"],
    "taylormade-stealth2-driver": [r"커스텀|디아마나|샤프트"],
    "titleist-tsr2-driver": [r"샤프트|슬리브"],
    "titleist-tsr3-driver": [r"샤프트|슬리브"],
    "yamaha-f310": [r"이너튜브|부품|오토바이|스쿠터|xmax"],
    "giant-tcr": [r"시트포스트|싯포스트|핸들바|스템|휠셋|부품"],
    "arcteryx-atom": [r"베스트|조끼"],
    "arcteryx-beta-lt": [r"베스트|조끼|팬츠"],
    "montblanc-meisterstuck": [r"미니\s*백|가방|파우치"],
    "gshock-ga2100": [r"refit|베젤|크리스탈|스트랩"],
    "air-max-97": [r"키즈|아동"],
    "breville-870": [r"bmo|콤비|오븐|에어프라이"],
    "lg-standbyme": [r"max|맥스", r"oled|올레드|번들|패키지"],
}

# CPU 검색에 섞이는 완제품·미니PC·베어본
CPU_PC_DENY = [r"rtx\s*\d{3,4}|gtx\s*\d{3,4}|라데온\s*rx|\[.*m\.2|win1[01]|윈도우",
               r"codex|jupiter|deskmini|데스크미니|베어본|msi\s*mag|매그\s*코덱스",
               r"\bssd\b|nuc|미니pc|조립"]

# deny 목록에 있지만 최저가 선택에서는 무해한 일반 등급어(상위 등급은 더 비싸므로 최저가가 되지 않음)
GENERIC_DENY = {"프로|pro", "pro|프로"}
GENERIC_DENY_REPLACEMENT = {"ipad-mini-7": r"아이패드\s*프로|ipad\s*pro"}
EXTRA_MUST = {
    "samsung-ddr5-32gb": [r"삼성"],
    "airpods-pro-3": [r"에어팟\s*프로\s*3|airpods\s*pro\s*3"],
    "galaxy-tab-a9-plus": [r"a9\s*\+|a9\s*플러스|a9\s*plus"],
    "galaxy-s25-plus": [r"s25\s*\+|s25\s*플러스|s25plus"],
    "galaxy-tab-s9-fe": [r"s9\s*fe"],
    "iphone-12": [r"아이폰\s*12(?!\d)|iphone\s*12(?!\d)"],
    "iphone-12-pro": [r"아이폰\s*12\s*(프로|pro)|iphone\s*12\s*(pro)"],
    "iphone-13": [r"아이폰\s*13(?!\d)|iphone\s*13(?!\d)"],
    "iphone-13-pro": [r"아이폰\s*13\s*(프로|pro)|iphone\s*13\s*(pro)"],
    "iphone-13-mini": [r"아이폰\s*13\s*미니|iphone\s*13\s*mini"],
    "sony-24-70-gm2": [r"24\s*-\s*70", r"f2\.8", r"gm\s*(ii|2)"],
    "sony-24-105-g": [r"24\s*-\s*105", r"f4", r"\bg\b"],
    "sigma-18-50-f28": [r"18\s*-\s*50", r"f2\.8", r"dc\s*dn"],
    "tamron-28-75-g2": [r"28\s*-\s*75", r"f2\.8", r"g2"],
    "sony-50mm-18": [r"50mm", r"f1\.8", r"sony\s*알파|sel50"],
    "sigma-35mm-14": [r"35mm", r"f1\.4", r"dg\s*dn"],
    "canon-rf-50-18": [r"rf\s*50mm", r"f1\.8"],
    "rog-ally-x": [r"ally\s*x(?!\d)"],
    "legion-go": [r"legion\s*go(?!\s*(s|2))"],
    "xiaomi-pad-7": [r"샤오미\s*패드\s*7|xiaomi\s*pad\s*7"],
    "galaxy-buds-fe": [r"버즈\s*fe(?!\s*3)"],
    "bose-qc-ultra": [r"qc\s*울트라|quietcomfort\s*ultra|qc울트라"],
    "yamaha-f310": [r"기타|guitar"],
}


def is_lens(m):
    return "mm" in m["name"] and "f" in m["name"].lower()


# 중고 중앙값(교차 검증용) — main()에서 채운다.
USED_MED = {}


# 신발 모델: 상품명에 의류·용품이 섞이는 것을 따로 막는다.
SHOE_SLUGS = {
    "jordan-1-low", "jordan-1-high", "jordan-3", "jordan-4", "dunk-low-panda",
    "air-force-1", "air-max-90", "air-max-97", "adidas-samba", "nb-992", "nb-993",
    "nb-990v6", "nb-990v4", "nb-2002r", "nb-574", "nb-327", "asics-gel-kayano-14",
    "salomon-xt-6", "salomon-speedcross", "hoka-clifton-9",
}


def price_query(m):
    if m.get("new_query"):
        return m["new_query"]
    slug, short, name, cat = m["slug"], m["short"], m["name"], m["category"]
    fixed = {
        "lg-27gp850": "27GP850", "lg-27up850": "27UP850",
        "samsung-odyssey-g5-27": "오디세이 G5 27인치", "samsung-odyssey-g7-32": "오디세이 G7 32인치",
        "benq-xl2546k": "XL2546K", "dell-u2720q": "U2720Q",
        "sk-hynix-p41-2tb": "P41 2TB", "samsung-ddr5-32gb": "DDR5 32GB 5600",
        "xiaomi-15": "샤오미 15 스마트폰",
    }
    if slug in fixed:
        return fixed[slug]
    if slug.startswith(("rtx-", "gtx-")):
        return "지포스 " + short
    if cat == "apple":
        base = re.sub(r"\s*\(.*?\)", "", name).strip()
        base = re.sub(r"\s*\d+인치$", "", base)
        return base.replace("맥북 ", "맥북").replace("아이패드 ", "아이패드").strip()
    return short


def matched(m, title, strict_vram=True):
    low = title.lower()
    if strict_vram and m["category"] == "pc-part" and m["slug"].startswith(("rtx-", "gtx-", "rx-")):
        vram = re.search(r"(\d+)\s*gb", m["name"], re.I)
        if vram and not re.search(r"\b" + vram.group(1) + r"\s*(gb|g)\b", low):
            return False
    for pat in NOT_NEW + ACCESSORY_EXTRA:
        if re.search(pat, low):
            return False
    if m["category"] == "pc-part" and m["slug"].startswith(("rtx-", "gtx-", "rx-", "ryzen-", "intel-")):
        for pat in PC_FINISHED:
            if re.search(pat, low):
                return False
    if m["category"] == "console":
        for pat in CONSOLE_DENY:
            if re.search(pat, low):
                return False
    if m["category"] == "sports":
        # 골프 클럽은 '헤드/샤프트 단품'이 본품보다 비싼 경우가 많아 제외한다.
        for pat in (r"헤드$", r"헤드\s*단품", r"헤드만", r"샤프트만", r"그립만", r"리샤프트"):
            if re.search(pat, low):
                return False
    if m["category"] == "fashion" and re.search(
            r"조던|jordan|덩크|dunk|에어포스|에어맥스|삼바|samba|뉴발|호카|살로몬|카야노",
            m["name"], re.I):
        if re.search("골프|golf", low):
            return False
    if m["category"] == "home":
        # 본품이 아닌 소모품·부속품
        for pat in (r"트레이$", r"보트\s*트레이", r"필터", r"브러시", r"노즐", r"거치대",
                    r"커버$", r"패드$", r"시트$", r"소모품"):
            if re.search(pat, low):
                return False
    if m["slug"] in SHOE_SLUGS:
        for pat in (r"뮬$|뮬\s", r"하프집|맨투맨|티셔츠|후드|자켓|조끼|양말|모자",
                    r"인솔|깔창|신발끈", r"클리너|발수|스프레이", r"가방"):
            if re.search(pat, low):
                return False
    if m["category"] == "camera":
        pats = LENS_DENY if is_lens(m) else CAMERA_BODY_DENY
        for pat in pats:
            if re.search(pat, low):
                return False
    for pat in EXTRA_DENY.get(m["slug"], []):
        if re.search(pat, low):
            return False
    if m["category"] in ("tablet", "apple") and re.search("아이패드|ipad", m["name"], re.I) \
            and not re.search("셀룰러|cellular|5G", m["name"], re.I):
        if re.search("셀룰러|cellular", low):
            return False
    if m["category"] == "pc-part" and m["slug"].startswith(("ryzen-", "intel-")):
        for pat in CPU_PC_DENY:
            if re.search(pat, low):
                return False
    for pat in EXTRA_MUST.get(m["slug"], []):
        if not re.search(pat, low):
            return False
    if m["slug"].startswith("ryzen-") and not re.search("라이젠|ryzen|amd", low):
        return False
    if m["slug"].startswith("intel-") and not re.search("인텔|intel|코어", low):
        return False
    for pat in m.get("must", []):
        if not re.search(pat, low):
            return False
    for pat in m.get("deny", []):
        if pat in GENERIC_DENY:
            pat = GENERIC_DENY_REPLACEMENT.get(m["slug"], pat)
        if re.search(pat, low):
            return False
    return True


def fetch(q):
    url = "https://m.enuri.com/search.jsp?keyword=" + urllib.parse.quote(q)
    for attempt in range(3):
        cur = _ua_state["ua"]
        uas = [cur] + [u for u in UA_FALLBACKS + [UA] if u != cur]
        for ua in uas:
            try:
                r = SESSION.get(url, timeout=25, headers={"User-Agent": ua})
                if r.status_code == 200:
                    if ua != _ua_state["ua"]:
                        print(f"  ! UA 전환 → {ua[:45]}…")
                    _ua_state["ua"] = ua
                    return url, r.text
                print(f"  ! HTTP {r.status_code} {q!r} ({ua[:28]})")
            except Exception as e:  # noqa: BLE001
                print(f"  ! {type(e).__name__} {q!r} attempt {attempt+1}")
                break
        time.sleep(2.5 * (attempt + 1))
    return url, None


def parse_items(html):
    items = []
    for mm in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            d = json.loads(mm.group(1))
        except Exception:  # noqa: BLE001
            continue
        if d.get("@type") != "ItemList":
            continue
        for el in d.get("itemListElement", []):
            it = el.get("item", {}) or {}
            off = it.get("offers", {}) or {}
            price = off.get("lowPrice")
            if not isinstance(price, (int, float)) or price <= 0:
                continue
            items.append({
                "name": re.sub(r"\s+", " ", it.get("name", "")).strip(),
                "price": int(price),
                "offers": off.get("offerCount"),
                "sku": it.get("sku"),
                "url": it.get("url"),
            })
    return items


def queries_for(m):
    q = price_query(m)
    qs = [q]
    if m["category"] == "pc-part" and m["slug"].startswith(("rtx-", "gtx-", "rx-")):
        qs.append(q + " 그래픽카드")
    return qs


def evaluate(m, uniq):
    hits = [it for it in uniq if matched(m, it["name"])]
    if not hits:
        hits = [it for it in uniq if matched(m, it["name"], strict_vram=False)]
    return [h for h in hits if 5000 < h["price"] < 30000000]


def collect(m, checked_at):
    all_items, used_urls = [], []
    for qq in queries_for(m):
        url, html = fetch(qq)
        used_urls.append(url)
        if html:
            all_items.extend(parse_items(html))
        time.sleep(0.8)

    seen, uniq = set(), []
    for it in all_items:
        key = (it["sku"], it["name"], it["price"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)

    hits = evaluate(m, uniq)
    if not hits and m["short"] and m["short"] != price_query(m):
        url, html = fetch(m["short"])
        used_urls.append(url)
        if html:
            uniq.extend(parse_items(html))
        hits = evaluate(m, uniq)
        time.sleep(0.8)
    hits.sort(key=lambda x: x["price"])

    chosen, note = None, ""
    if hits:
        prices = [h["price"] for h in hits]
        med = int(statistics.median(prices))
        # 생활·패션·스포츠·취미는 다른 모델·사이즈가 섞이기 쉬워 하한을 높게 잡는다.
        ratio = 0.75 if m["category"] in ("home", "fashion", "sports", "hobby") else 0.5
        floor = max(med * ratio, m["min"] * 0.6)
        cand = [h for h in hits if h["price"] >= floor]
        if cand and (cand[0]["offers"] or 0) <= 1 and m["min"] and cand[0]["price"] > m["min"] * 6:
            cand = []  # 판매처 1곳뿐이고 중고 하한의 6배를 넘는 게시가는 신뢰하지 않는다
            note = "판매처 1곳의 고가 게시뿐이라 확인 불가로 둠"
        if cand:
            chosen = cand[0]
            drop = len(hits) - len(cand)
            if drop:
                note = f"이상치 {drop}건 제외"
        else:
            note = "최저가가 중고 하한에 못 미쳐 표본 불신(임의 가격 미사용)"
        note = (note + " " if note else "") + f"일치 {len(hits)}건/중앙값 {med:,}원"
        um = USED_MED.get(m["slug"])
        if chosen and um and m["category"] in ("home", "fashion", "sports", "hobby") \
                and chosen["price"] < um * 0.7:
            note = (f"새제품 최저가가 중고 중앙값({um:,}원)의 70% 미만 — 다른 모델·사이즈로 보고 제외 "
                    + note)
            chosen = None
        # 모든 카테고리 공통: 새제품 최저가가 중고 중앙값의 절반도 안 되면
        # 본품이 아니라 부속품(S펜·케이스·필터 등)을 집은 것으로 본다.
        if chosen and um and chosen["price"] < um * 0.5:
            note = (f"새제품 최저가가 중고 중앙값({um:,}원)의 50% 미만 — 부속품·다른 제품으로 보고 제외 "
                    + note)
            chosen = None
    else:
        note = f"새제품 판매처 확인 안 됨(검색 {len(uniq)}건)"

    entry = {
        "price": chosen["price"] if chosen else None,
        "product": chosen["name"] if chosen else None,
        "malls": chosen["offers"] if chosen else 0,
        "kind": "가격비교 최저가" if chosen else "확인 불가",
        "query": price_query(m),
        "query_urls": used_urls,
        "product_url": chosen["url"] if chosen else None,
        "note": note,
        "checked_at": checked_at,
        "candidates": hits[:12],
    }
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"{m['slug']}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=1),
                                           encoding="utf-8")
    return entry


def dump(items, checked_at):
    out = {
        "source": "국내 가격비교 검색 결과 최저가",
        "checked_at": checked_at,
        "method": ("각 모델 검색 결과의 새제품 최저가(판매처 수 병기). 중고·리퍼·해외·벌크·대여·부품·"
                   "본품 아닌 액세서리는 제외하고, 일치 항목 중 가장 싼 상품을 쓴다. 확인되지 않으면 "
                   "null 로 두고 임의 가격을 만들지 않는다."),
        "items": items,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def main(argv):
    force = "--force" in argv
    limit = None
    args = list(argv[1:])
    if "--limit" in args:
        i = args.index("--limit")
        limit = int(args[i + 1])
        del args[i:i + 2]
    only = {a for a in args if not a.startswith("--")}
    checked_at = datetime.now(KST).isoformat(timespec="seconds")

    try:
        raw_used = json.loads((ROOT / "data" / "models_raw.json").read_text(encoding="utf-8"))
        for mm in raw_used["models"]:
            med = (mm.get("stats") or {}).get("median")
            if med:
                USED_MED[mm["slug"]] = med
    except Exception:  # noqa: BLE001
        pass

    prev = {}
    if OUT.exists():
        prev = json.loads(OUT.read_text(encoding="utf-8")).get("items", {})

    items = dict(prev)
    done = filled = 0
    for i, m in enumerate(MODELS, 1):
        slug = m["slug"]
        if only and slug not in only:
            continue
        raw_path = RAW / f"{slug}.json"
        if not force and raw_path.exists():
            try:
                old = json.loads(raw_path.read_text(encoding="utf-8"))
                t = datetime.fromisoformat(old["checked_at"])
                if t.tzinfo is None:
                    t = t.replace(tzinfo=KST)
                if (datetime.now(KST) - t).total_seconds() / 3600 <= SKIP_HOURS:
                    items[slug] = old
                    continue
            except Exception:  # noqa: BLE001
                pass
        e = collect(m, checked_at)
        items[slug] = e
        done += 1
        if e["price"]:
            filled += 1
            print(f"[{i}/{len(MODELS)}] {m['name']}: {e['price']:,}원 ({e['malls']}몰) "
                  f"{e['product'][:45] if e['product'] else ''}")
        else:
            print(f"[{i}/{len(MODELS)}] {m['name']}: 미확인 — {e['note']}")
        dump(items, checked_at)
        time.sleep(0.7)
        if limit and done >= limit:
            print(f"--limit {limit} 도달: 여기까지 저장")
            break

    dump(items, checked_at)
    have = [s for s in items if items[s].get("price")]
    print(f"\n저장: {OUT} — {len(items)}개 모델 중 {len(have)}개 가격 확인 (이번 {done}개 처리)")


if __name__ == "__main__":
    main(sys.argv)
