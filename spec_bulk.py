# -*- coding: utf-8 -*-
"""v8 인기 품목 대량 확장 — 모델 정의 모음.

spec.py 의 기본 376종 외에 인기 중고 품목을 1,200종 이상 추가한다.
규칙은 기존과 같다.
- must : 제목에 모두 있어야 하는 정규식(모델 동일성)
- deny : 제목에 있으면 제외(부품·박스·매입글·다른 모델)
- min/max : 정상 중고 호가 범위. min 은 액세서리 배제용(0.6배, 4만원 하한)
- 새제품 최저가는 collect_new_prices.py 실제 수집 결과만 쓴다(null 허용).

각 줄은 _row() 한 번 = 모델 1종. 검색어는 (한글명, 짧은명) 두 개를 자동 생성한다.
"""
import re

import spec

# ------------------------------------------------------------------ 공통
_T = re.compile


def _uq(*qs):
    out = []
    for q in qs:
        q = (q or "").strip()
        if q and q not in out:
            out.append(q)
    return out


ROWS = []


def _row(slug, name, short, cat, must, mn, mx, deny=(), q=None, q2=None,
         sd=None, nq=None):
    if isinstance(must, str):
        must = [must]
    if isinstance(deny, str):
        deny = [deny]
    ROWS.append({
        "slug": slug, "name": name, "short": short, "category": cat,
        "must": list(must), "deny": list(deny), "min": mn, "max": mx,
        "stats_deny": list(sd or []), "new_query": nq,
        "queries": _uq(q, q2, short, name),
    })


# 카테고리별 기본 제외어 (spec.py 의 기존 목록 재사용)
def phone(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "phone", must, mn, mx, spec.PHONE_DENY + list(deny), **kw)


def tab(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "tablet", must, mn, mx, spec.TABLET_DENY + list(deny), **kw)


def lap(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "laptop", must, mn, mx, spec.LAPTOP_DENY + list(deny), **kw)


def ap(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "apple", must, mn, mx, spec.MAC_DENY + list(deny), **kw)


def iph(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "apple", must, mn, mx, spec.PHONE_DENY + list(deny), **kw)


def aud(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "audio", must, mn, mx, spec.AUDIO_DENY + list(deny), **kw)


def gpu(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, spec.GPU_DENY + list(deny), **kw)


def cpu(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, spec.CPU_DENY + list(deny), **kw)


def mon(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, spec.MON_DENY + list(deny), **kw)


def drv(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, spec.DRIVE_DENY + list(deny), **kw)


RAM_DENY = [r"노트북|랩탑|sodimm|so-dimm|노트북용", r"서버용|ecc\s*registered|rdimm",
            r"외장|케이스", r"부품용|고장|불량", r"방열판만"]
PSU_DENY = [r"케이블만|모듈\s*케이블|커스텀\s*케이블", r"부품용|고장|불량|수리",
            r"케이스만", r"팬만"]
CASE_DENY = [r"팬만|쿨링팬", r"부품용|파손|깨짐", r"강화유리만|유리만", r"led\s*스트립",
             r"선정리|케이블"]
COOL_DENY = [r"팬만|쿨링팬", r"부품용|고장|펌프\s*소음", r"브라켓만", r"서멀\s*그리스|써멀\s*패드"]
KB_DENY = [r"키캡만|키캡\s*세트", r"스위치만", r"보강판만", r"부품용|고장|이중입력|키씹",
           r"손목\s*받침만", r"키보드\s*커버"]
MOUSE_DENY = [r"피트만|피트\s*교체", r"그립\s*테이프", r"부품용|더블클릭|휠\s*튐|고장",
              r"케이스만"]
MOBO_DENY = [r"부품용|고장|핀\s*휨|소켓\s*휨", r"박스만|빈박스", r"매뉴얼만"]


def ram(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, RAM_DENY + list(deny), **kw)


def psu(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, PSU_DENY + list(deny), **kw)


def case(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, CASE_DENY + list(deny), **kw)


def cool(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, COOL_DENY + list(deny), **kw)


def kb(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, KB_DENY + list(deny), **kw)


def mouse(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, MOUSE_DENY + list(deny), **kw)


def mobo(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "pc-part", must, mn, mx, MOBO_DENY + list(deny), **kw)


def cam(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "camera", must, mn, mx, spec.CAM_DENY + list(deny), **kw)


def lens(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "camera", must, mn, mx, spec.LENS_DENY + list(deny), **kw)


def act(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "camera", must, mn, mx, spec.ACTION_DENY + list(deny), **kw)


def cons(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "console", must, mn, mx, spec.CONSOLE_DENY + list(deny), **kw)


def home(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "home", must, mn, mx, spec.HOME_DENY + list(deny), **kw)


def shoe(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "fashion", must, mn, mx, spec.SHOE_DENY + list(deny), **kw)


def fash(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "fashion", must, mn, mx, spec.FASHION_DENY + list(deny), **kw)


def watch(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "fashion", must, mn, mx, spec.WATCH_DENY + list(deny), **kw)


def bag(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "fashion", must, mn, mx, spec.BAG_DENY + list(deny), **kw)


def golf(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "sports", must, mn, mx, spec.GOLF_DENY + list(deny), **kw)


def camp(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "sports", must, mn, mx, spec.CAMP_DENY + list(deny), **kw)


def bike(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "sports", must, mn, mx, spec.BIKE_DENY + list(deny), **kw)


def sport(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "sports", must, mn, mx, list(deny), **kw)


def hobby(slug, name, short, must, mn, mx, deny=(), **kw):
    _row(slug, name, short, "hobby", must, mn, mx, spec.HOBBY_DENY + list(deny), **kw)


# ==================================================================
#  스마트폰 (갤럭시·픽셀·샤오미)
# ==================================================================
phone("galaxy-s24-plus", "갤럭시 S24+ 256GB", "갤럭시 S24+",
      [r"s24\s*\+|s24\+|s24\s*플러스|s24\s*plus"], 450000, 1300000,
      deny=[r"울트라|ultra"], q="갤럭시 S24 플러스", q2="갤럭시S24+")
phone("galaxy-s23-plus", "갤럭시 S23+ 256GB", "갤럭시 S23+",
      [r"s23\s*\+|s23\+|s23\s*플러스|s23\s*plus"], 300000, 800000,
      deny=[r"울트라|ultra|s23\s*fe"], q="갤럭시 S23 플러스")
phone("galaxy-s23-fe", "갤럭시 S23 FE", "갤럭시 S23 FE",
      [r"s23\s*fe|s23fe"], 220000, 600000, deny=[r"울트라|ultra|\bs24\b"])
phone("galaxy-s22", "갤럭시 S22 256GB", "갤럭시 S22",
      [r"s22(?!\d)"], 150000, 480000,
      deny=[r"울트라|ultra|\+", r"플러스|plus|s22\s*fe"])
phone("galaxy-s22-plus", "갤럭시 S22+", "갤럭시 S22+",
      [r"s22\s*\+|s22\+|s22\s*플러스"], 180000, 520000, deny=[r"울트라|ultra"])
phone("galaxy-s22-ultra", "갤럭시 S22 울트라", "갤럭시 S22 울트라",
      [r"s22\s*울트라|s22\s*ultra|s22u"], 250000, 700000)
phone("galaxy-s21", "갤럭시 S21 256GB", "갤럭시 S21",
      [r"s21(?!\d)"], 120000, 380000, deny=[r"울트라|ultra|\+|pl|플러스", r"s21\s*fe"])
phone("galaxy-s21-ultra", "갤럭시 S21 울트라", "갤럭시 S21 울트라",
      [r"s21\s*울트라|s21\s*ultra"], 180000, 520000)
phone("galaxy-s21-fe", "갤럭시 S21 FE", "갤럭시 S21 FE",
      [r"s21\s*fe|s21fe"], 100000, 320000, deny=[r"울트라|ultra"])
phone("galaxy-s20", "갤럭시 S20", "갤럭시 S20",
      [r"s20(?!\d)"], 90000, 300000,
      deny=[r"울트라|ultra|\+|플러스|s20\s*fe|s20\s*fe"])
phone("galaxy-s20-plus", "갤럭시 S20+", "갤럭시 S20+",
      [r"s20\s*\+|s20\+|s20\s*플러스"], 100000, 330000)
phone("galaxy-s20-ultra", "갤럭시 S20 울트라", "갤럭시 S20 울트라",
      [r"s20\s*울트라|s20\s*ultra"], 150000, 450000)
phone("galaxy-note20", "갤럭시 노트20", "갤럭시 노트20",
      [r"노트\s*20|note\s*20"], 120000, 380000, deny=[r"울트라|ultra"])
phone("galaxy-note20-ultra", "갤럭시 노트20 울트라", "갤럭시 노트20 울트라",
      [r"노트\s*20\s*울트라|note\s*20\s*ultra"], 200000, 550000)
phone("galaxy-note10-plus", "갤럭시 노트10+", "갤럭시 노트10+",
      [r"노트\s*10\s*\+|note\s*10\s*\+|노트10플러스|노트\s*10\+"], 80000, 280000)
phone("galaxy-z-fold-4", "갤럭시 Z 폴드4", "갤럭시 Z 폴드4",
      [r"폴드\s*4|fold\s*4|fold4"], 400000, 1100000, deny=[r"폴드\s*[5-7]|fold\s*[5-7]"])
phone("galaxy-z-fold-3", "갤럭시 Z 폴드3", "갤럭시 Z 폴드3",
      [r"폴드\s*3|fold\s*3|fold3"], 280000, 800000, deny=[r"폴드\s*[4-7]|fold\s*[4-7]"])
phone("galaxy-z-fold-2", "갤럭시 Z 폴드2", "갤럭시 Z 폴드2",
      [r"폴드\s*2|fold\s*2|fold2"], 200000, 600000, deny=[r"폴드\s*[3-7]|fold\s*[3-7]"])
phone("galaxy-z-flip-3", "갤럭시 Z 플립3", "갤럭시 Z 플립3",
      [r"플립\s*3|flip\s*3|flip3"], 150000, 500000, deny=[r"플립\s*[4-7]|flip\s*[4-7]"])
phone("galaxy-a55", "갤럭시 A55", "갤럭시 A55",
      [r"a55"], 180000, 450000)
phone("galaxy-a54", "갤럭시 A54", "갤럭시 A54",
      [r"a54"], 130000, 350000)
phone("galaxy-a35", "갤럭시 A35", "갤럭시 A35",
      [r"a35"], 130000, 350000)
phone("galaxy-a34", "갤럭시 A34", "갤럭시 A34",
      [r"a34"], 100000, 280000)
phone("galaxy-a25", "갤럭시 A25", "갤럭시 A25",
      [r"a25"], 80000, 250000)
phone("galaxy-a15", "갤럭시 A15", "갤럭시 A15",
      [r"a15"], 60000, 200000)
phone("galaxy-s10", "갤럭시 S10", "갤럭시 S10",
      [r"s10(?!\d)"], 50000, 220000, deny=[r"울트라|ultra|\+|플러스|5g|s10\s*e|s10e"])
phone("galaxy-s9", "갤럭시 S9", "갤럭시 S9",
      [r"s9(?!\d)"], 40000, 150000, deny=[r"울트라|ultra|\+|플러스|s9\s*fe"])
phone("pixel-8", "구글 픽셀 8", "픽셀 8",
      [r"픽셀\s*8|pixel\s*8"], 200000, 550000, deny=[r"프로|pro|a\b"])
phone("pixel-8-pro", "구글 픽셀 8 프로", "픽셀 8 프로",
      [r"픽셀\s*8\s*프로|pixel\s*8\s*pro"], 300000, 750000)
phone("pixel-8a", "구글 픽셀 8a", "픽셀 8a",
      [r"픽셀\s*8a|pixel\s*8a"], 180000, 450000)
phone("pixel-7", "구글 픽셀 7", "픽셀 7",
      [r"픽셀\s*7|pixel\s*7"], 150000, 420000, deny=[r"프로|pro|a\b"])
phone("pixel-7a", "구글 픽셀 7a", "픽셀 7a",
      [r"픽셀\s*7a|pixel\s*7a"], 130000, 350000)
phone("pixel-10", "구글 픽셀 10", "픽셀 10",
      [r"픽셀\s*10|pixel\s*10(?!\d)"], 500000, 1200000, deny=[r"프로|pro"])
phone("pixel-10-pro", "구글 픽셀 10 프로", "픽셀 10 프로",
      [r"픽셀\s*10\s*프로|pixel\s*10\s*pro"], 650000, 1500000)
phone("xiaomi-14", "샤오미 14", "샤오미 14",
      [r"샤오미\s*14(?!\d)|xiaomi\s*14(?!\d)"], 300000, 800000,
      deny=[r"울트라|ultra|t\s*프로|14t"])
phone("xiaomi-13t", "샤오미 13T", "샤오미 13T",
      [r"샤오미\s*13t|xiaomi\s*13t|13t\s*pro"], 200000, 550000)
phone("xiaomi-redmi-note-13", "샤오미 레드미 노트13", "레드미 노트13",
      [r"레드미\s*노트\s*13|redmi\s*note\s*13"], 80000, 250000)
phone("nothing-phone-2", "낫싱 폰 2", "낫싱 폰2",
      [r"낫싱|nothing", r"폰\s*\(?2\)?|phone\s*\(?2\)?"], 200000, 550000,
      deny=[r"2a|phone\s*1|폰\s*1"])

# ==================================================================
#  태블릿
# ==================================================================
tab("galaxy-tab-s9-plus", "갤럭시 탭 S9+", "갤럭시 탭 S9+",
    [r"탭\s*s9\s*\+|tab\s*s9\s*\+|s9\s*플러스|s9\+"], 400000, 1000000,
    deny=[r"울트라|ultra|fe\b"])
tab("galaxy-tab-s9-ultra", "갤럭시 탭 S9 울트라", "갤럭시 탭 S9 울트라",
    [r"s9\s*울트라|s9\s*ultra"], 600000, 1400000)
tab("galaxy-tab-s8-plus", "갤럭시 탭 S8+", "갤럭시 탭 S8+",
    [r"탭\s*s8\s*\+|tab\s*s8\s*\+|s8\+|s8\s*플러스"], 300000, 800000,
    deny=[r"울트라|ultra"])
tab("galaxy-tab-s8-ultra", "갤럭시 탭 S8 울트라", "갤럭시 탭 S8 울트라",
    [r"s8\s*울트라|s8\s*ultra"], 400000, 1100000)
tab("galaxy-tab-s7", "갤럭시 탭 S7", "갤럭시 탭 S7",
    [r"탭\s*s7|tab\s*s7"], 200000, 600000,
    deny=[r"fe|플러스|\+|s7\s*ultra|울트라"])
tab("galaxy-tab-s7-fe", "갤럭시 탭 S7 FE", "갤럭시 탭 S7 FE",
    [r"s7\s*fe|s7fe"], 150000, 450000)
tab("galaxy-tab-s6-lite", "갤럭시 탭 S6 라이트", "갤럭시 탭 S6 라이트",
    [r"s6\s*라이트|s6\s*lite"], 120000, 350000)
tab("galaxy-tab-a9", "갤럭시 탭 A9+", "갤럭시 탭 A9",
    [r"탭\s*a9|tab\s*a9"], 120000, 320000, deny=[r"a9\s*\+|플러스|plus"])
tab("galaxy-tab-a8", "갤럭시 탭 A8", "갤럭시 탭 A8",
    [r"탭\s*a8|tab\s*a8"], 100000, 280000)
tab("xiaomi-pad-6", "샤오미 패드 6", "샤오미 패드6",
    [r"패드\s*6|pad\s*6"], 180000, 450000,
    deny=[r"프로|pro|6\s*s\s*pro"])
tab("ipad-8", "아이패드 8세대", "아이패드 8",
    [r"아이패드|ipad", r"8\s*세대|8세대"], 200000, 550000,
    deny=[r"에어|air|프로|pro|미니|mini"])
tab("ipad-air-3", "아이패드 에어 3세대", "아이패드 에어 3",
    [r"에어\s*3|air\s*3"], 180000, 500000,
    deny=[r"에어\s*[4-7]|프로|pro|미니"])
tab("ipad-pro-11-m1", "아이패드 프로 11 M1", "아이패드 프로 11 M1",
    [r"아이패드|ipad", r"프로|pro", r"m1"], 500000, 1300000,
    deny=[r"m2|m4|12\.9|13\s*인치|에어|미니"])
tab("ipad-pro-12-9-m1", "아이패드 프로 12.9 M1", "아이패드 프로 12.9 M1",
    [r"아이패드|ipad", r"프로|pro", r"12\.9|12\s*인치"], 600000, 1500000,
    deny=[r"m2|m4|에어|미니|11\s*인치"])

# ==================================================================
#  아이폰 (구형·프로맥스 보강)
# ==================================================================
iph("iphone-13-pro-max", "아이폰 13 프로 맥스", "아이폰 13 프로맥스",
    [r"13\s*-?\s*(프로\s*맥스|프로맥스|pro\s*max|promax)"], 500000, 1200000,
    sd=[r"1tb|512"])
iph("iphone-12-pro-max", "아이폰 12 프로 맥스", "아이폰 12 프로맥스",
    [r"12\s*-?\s*(프로\s*맥스|프로맥스|pro\s*max|promax)"], 350000, 900000,
    sd=[r"512"])
iph("iphone-12-mini", "아이폰 12 미니", "아이폰 12 미니",
    [r"12\s*-?\s*(미니|mini)"], 200000, 600000)
iph("iphone-11", "아이폰 11", "아이폰 11",
    [r"아이폰\s*11(?!\d)|iphone\s*11(?!\d)"], 200000, 550000,
    deny=[r"프로|pro|max|맥스"])
iph("iphone-11-pro", "아이폰 11 프로", "아이폰 11 프로",
    [r"11\s*-?\s*(프로|pro)"], 250000, 700000, deny=[r"맥스|max"])
iph("iphone-xr", "아이폰 XR", "아이폰 XR",
    [r"\bxr\b"], 150000, 450000)
iph("iphone-xs", "아이폰 XS", "아이폰 XS",
    [r"\bxs\b"], 130000, 400000, deny=[r"맥스|max"])
iph("iphone-se2", "아이폰 SE 2세대", "아이폰 SE2",
    [r"se\s*2|se2"], 120000, 350000, deny=[r"se\s*3|se3"])
iph("iphone-x", "아이폰 X", "아이폰 X",
    [r"아이폰\s*x(?!\s*(r|s|11|12|13|14|15|16))|iphone\s*x\b"], 120000, 350000,
    deny=[r"xr|xs|max|맥스"])

# ==================================================================
#  맥북·아이맥·애플 액세서리
# ==================================================================
ap("macbook-pro-13-m1", "맥북 프로 13 M1", "맥북 프로 13 M1",
   [r"프로|pro", r"13", r"m1"], 450000, 1200000,
   deny=[r"m2|m3|m4|14\s*인치|16\s*인치|아이맥|맥\s*미니"],
   sd=[r"512|1tb|16gb|16g"])
ap("macbook-pro-13-m2", "맥북 프로 13 M2", "맥북 프로 13 M2",
   [r"프로|pro", r"13", r"m2"], 700000, 1600000,
   deny=[r"m1|m3|m4|14\s*인치|16\s*인치|에어|air"],
   sd=[r"512|1tb|16gb|24g"])
ap("macbook-air-15-m2", "맥북 에어 15 M2", "맥북 에어 15 M2",
   [r"에어|air", r"m2", r"15"], 800000, 1800000,
   deny=[r"13\s*인치|13\.6|프로|pro"], sd=[r"512|1tb|16gb"])
ap("macbook-pro-16-m1-pro", "맥북 프로 16 M1 Pro", "맥북 프로 16 M1",
   [r"프로|pro", r"16", r"m1"], 900000, 2200000,
   deny=[r"m2|m3|m4|14\s*인치"], sd=[r"512|1tb|맥스|max"])
ap("imac-m1", "아이맥 M1 24인치", "아이맥 M1",
   [r"아이맥|imac", r"m1"], 700000, 1800000,
   deny=[r"m3|m4|맥북|맥\s*미니|모니터\s*암|베사"])
ap("imac-m4", "아이맥 M4 24인치", "아이맥 M4",
   [r"아이맥|imac", r"m4"], 1200000, 2600000,
   deny=[r"m1|m3|맥북|맥\s*미니"])
ap("mac-mini-m1", "맥 미니 M1", "맥 미니 M1",
   [r"미니|mini", r"m1"], 300000, 900000,
   deny=[r"맥북|노트북|아이맥|맥\s*스튜디오|m2|m4|에어팟|홈팟|아이패드"],
   sd=[r"16gb|16g"])
ap("apple-watch-s7", "애플워치 시리즈 7", "애플워치 7",
   [r"애플\s*워치|apple\s*watch", r"시리즈\s*7|s7\b|7\s*세대"], 150000, 450000,
   deny=[r"울트라|ultra|se\b"])
ap("apple-watch-s8", "애플워치 시리즈 8", "애플워치 8",
   [r"애플\s*워치|apple\s*watch", r"시리즈\s*8|s8\b|8\s*세대"], 180000, 500000,
   deny=[r"울트라|ultra|se\b"])
ap("apple-watch-s6", "애플워치 시리즈 6", "애플워치 6",
   [r"애플\s*워치|apple\s*watch", r"시리즈\s*6|s6\b|6\s*세대"], 120000, 350000,
   deny=[r"울트라|ultra|se\b"])
ap("apple-watch-s5", "애플워치 시리즈 5", "애플워치 5",
   [r"애플\s*워치|apple\s*watch", r"시리즈\s*5|s5\b|5\s*세대"], 80000, 250000,
   deny=[r"울트라|ultra|se\b"])
ap("apple-watch-se1", "애플워치 SE 1세대", "애플워치 SE1",
   [r"애플\s*워치|apple\s*watch", r"\bse\b"], 80000, 250000,
   deny=[r"se\s*2|se\s*3|시리즈|울트라"])
ap("airpods-pro-1", "에어팟 프로 1세대", "에어팟 프로 1",
   [r"에어팟|airpods", r"프로|pro"], 60000, 220000,
   deny=[r"프로\s*2|pro\s*2|프로2|2세대|usb-?c|맥스|max"])
ap("airpods-2", "에어팟 2세대", "에어팟 2",
   [r"에어팟|airpods", r"2\s*세대"], 40000, 150000,
   deny=[r"프로|pro|3\s*세대|4\s*세대|맥스"])
ap("homepod-mini", "홈팟 미니", "홈팟 미니",
   [r"홈팟|homepod", r"미니|mini"], 80000, 250000)
ap("apple-pencil-2", "애플펜슬 2세대", "애플펜슬 2",
   [r"애플\s*펜슬|apple\s*pencil", r"2\s*세대|\b2\b"], 80000, 220000,
   deny=[r"프로|pro|usb-?c|1\s*세대"])
ap("magic-keyboard", "애플 매직 키보드", "매직 키보드",
   [r"매직\s*키보드|magic\s*keyboard"], 80000, 300000,
   deny=[r"아이패드|ipad|폴리오|케이스"])
ap("mac-studio-m2-max", "맥 스튜디오 M2 맥스", "맥 스튜디오 M2 맥스",
   [r"맥\s*스튜디오|mac\s*studio", r"m2"], 1500000, 4000000,
   deny=[r"맥북|노트북|아이맥|맥\s*미니"])

# ==================================================================
#  노트북 (그램·갤럭시북·ASUS·레노버·HP·델·MSI·레이저)
# ==================================================================
lap("lg-gram-14", "LG 그램 14인치", "LG 그램 14",
    [r"그램|gram", r"14"], 400000, 1200000,
    deny=[r"17\s*인치|16\s*인치|15\s*인치|그램\s*북|프로|pro"])
lap("lg-gram-15", "LG 그램 15인치", "LG 그램 15",
    [r"그램|gram", r"15"], 350000, 1100000,
    deny=[r"17\s*인치|16\s*인치|14\s*인치|그램\s*북|프로|pro"])
lap("lg-gram-360-14", "LG 그램 360 14인치", "LG 그램 360 14",
    [r"그램\s*360|gram\s*360"], 500000, 1400000,
    deny=[r"16\s*인치|17\s*인치"])
lap("galaxy-book3-pro-14", "갤럭시북3 프로 14인치", "갤럭시북3 프로 14",
    [r"갤럭시\s*북\s*3|galaxy\s*book\s*3", r"프로|pro", r"14"], 450000, 1300000,
    deny=[r"360|16\s*인치|15\.6"])
lap("galaxy-book3-pro-16", "갤럭시북3 프로 16인치", "갤럭시북3 프로 16",
    [r"갤럭시\s*북\s*3|galaxy\s*book\s*3", r"프로|pro", r"16"], 550000, 1500000,
    deny=[r"360|14\s*인치"])
lap("galaxy-book2-pro-360", "갤럭시북2 프로 360", "갤럭시북2 프로 360",
    [r"갤럭시\s*북\s*2|galaxy\s*book\s*2", r"360"], 400000, 1100000,
    deny=[r"북\s*3|book\s*3|북\s*4"])
lap("galaxy-book4-16", "갤럭시북4 16인치", "갤럭시북4 16",
    [r"갤럭시\s*북\s*4|galaxy\s*book\s*4", r"16"], 550000, 1400000,
    deny=[r"프로|pro|360|15\.6"])
lap("samsung-odyssey-nt850", "삼성 오디세이 NT850XHC", "오디세이 NT850",
    [r"오디세이|odyssey", r"nt8[0-9]{2}|nt850"], 200000, 700000,
    deny=[r"모니터|g[3-9]\b"])
lap("asus-vivobook-15", "ASUS 비보북 15", "ASUS 비보북 15",
    [r"비보북|vivobook", r"15"], 250000, 800000,
    deny=[r"프로|pro|16\s*인치|s\s*시리즈|oled"])
lap("asus-zenbook-14", "ASUS 젠북 14", "ASUS 젠북 14",
    [r"젠북|zenbook", r"14|ux340"], 350000, 1100000,
    deny=[r"프로|pro|듀오|duo|16\s*인치|oled"])
lap("asus-rog-strix-g16", "ASUS ROG 스트릭스 G16", "ROG 스트릭스 G16",
    [r"스트릭스|strix", r"g16|16"], 800000, 2200000,
    deny=[r"g14|g17|18|sc(|ar|)\s*1[0-9]|에어|air|플러스|plus"],
    q="ASUS ROG 스트릭스 G16")
lap("asus-rog-strix-g14", "ASUS ROG 스트릭스 G14", "ROG 스트릭스 G14",
    [r"스트릭스|strix", r"g14|14"], 700000, 1800000,
    deny=[r"g16|g17|18|에어|air"])
lap("asus-tuf-a16", "ASUS TUF 게이밍 A16", "ASUS TUF A16",
    [r"\btuf\b", r"a16|16"], 600000, 1500000, deny=[r"a15|a14|f16|f15"])
lap("lenovo-ideapad-slim5", "레노버 아이디어패드 슬림5", "아이디어패드 슬림5",
    [r"아이디어\s*패드|ideapad", r"슬림\s*5|slim\s*5"], 300000, 900000,
    deny=[r"프로|pro|게이밍|5i|3i"])
lap("lenovo-thinkpad-t14", "레노버 씽크패드 T14", "씽크패드 T14",
    [r"씽크패드|thinkpad", r"t14"], 300000, 900000,
    deny=[r"t14s|t480|t490|p14|e14"])
lap("lenovo-thinkbook-14", "레노버 씽크북 14", "씽크북 14",
    [r"씽크북|thinkbook", r"14"], 250000, 800000, deny=[r"16|플러스|plus|프로|pro"])
lap("hp-pavilion-15", "HP 파빌리온 15", "HP 파빌리온 15",
    [r"파빌리온|pavilion", r"15"], 200000, 700000,
    deny=[r"게이밍|gaming|16|x360|에어로"])
lap("hp-envy-x360", "HP 엔비 x360", "HP 엔비 x360",
    [r"엔비|envy", r"x360"], 350000, 1000000, deny=[r"16|15\s*인치|파빌리온"])
lap("dell-inspiron-15", "델 인스피론 15", "델 인스피론 15",
    [r"인스피론|inspiron", r"15"], 200000, 700000, deny=[r"14|16|3520|3530|7420"])
lap("dell-xps-15", "델 XPS 15", "델 XPS 15",
    [r"\bxps\b", r"15"], 500000, 1500000, deny=[r"13|17|플러스|plus"])
lap("msi-gf63", "MSI GF63", "MSI GF63",
    [r"\bgf63|gf\s*63"], 250000, 800000, deny=[r"씬|thin"])
lap("msi-modern-15", "MSI 모던 15", "MSI 모던 15",
    [r"모던\s*15|modern\s*15"], 250000, 800000, deny=[r"14|프로|pro"])
lap("razer-blade-15", "레이저 블레이드 15", "레이저 블레이드 15",
    [r"블레이드|blade", r"15"], 700000, 2200000,
    deny=[r"14|16|17|스텔스|stealth|18"])
lap("hansung-bossmonster", "한성 보스몬스터 게이밍", "한성 보스몬스터",
    [r"보스\s*몬스터|bossmonster"], 400000, 1400000,
    deny=[r"모니터|데스크|조립|본체"])
lap("acer-nitro-5", "에이서 니트로 5", "에이서 니트로5",
    [r"니트로|nitro", r"\b5\b|an515"], 350000, 1100000, deny=[r"16|v15|v16|17"])
lap("acer-swift-3", "에이서 스위프트 3", "에이서 스위프트3",
    [r"스위프트|swift", r"\b3\b|sf3"], 250000, 800000, deny=[r"고|go|에어|air|5|7"])
lap("galaxy-book-go", "삼성 갤럭시북 Go", "갤럭시북 Go",
    [r"갤럭시\s*북\s*고|갤럭시\s*북\s*go|galaxy\s*book\s*go"], 200000, 600000)

# ==================================================================
#  PC 부품 — 그래픽카드(구세대·보강)
# ==================================================================
gpu("rtx-3080-ti", "RTX 3080 Ti 12GB", "RTX 3080 Ti",
    [r"3080\s*ti|3080ti"], 400000, 1100000)
gpu("rtx-3090-ti", "RTX 3090 Ti 24GB", "RTX 3090 Ti",
    [r"3090\s*ti|3090ti"], 700000, 1800000)
gpu("rtx-2080-super", "RTX 2080 SUPER 8GB", "RTX 2080 SUPER",
    [r"2080\s*super|2080super|2080\s*슈퍼"], 250000, 650000)
gpu("rtx-2080", "RTX 2080 8GB", "RTX 2080",
    [r"2080(?!\s*(super|슈퍼|ti))"], 200000, 550000,
    deny=[r"super|슈퍼|ti|2080\s*super"])
gpu("rtx-2070-super", "RTX 2070 SUPER 8GB", "RTX 2070 SUPER",
    [r"2070\s*super|2070super|2070\s*슈퍼"], 150000, 450000)
gpu("rtx-2070", "RTX 2070 8GB", "RTX 2070",
    [r"2070(?!\s*(super|슈퍼|ti))"], 130000, 380000, deny=[r"super|슈퍼|ti"])
gpu("rtx-2060", "RTX 2060 6GB", "RTX 2060",
    [r"2060(?!\s*(super|슈퍼|ti))"], 100000, 300000, deny=[r"super|슈퍼|ti"])
gpu("gtx-1660-ti", "GTX 1660 Ti 6GB", "GTX 1660 Ti",
    [r"1660\s*ti|1660ti"], 80000, 260000)
gpu("gtx-1660", "GTX 1660 6GB", "GTX 1660",
    [r"1660(?!\s*(super|슈퍼|ti))"], 70000, 220000, deny=[r"super|슈퍼|ti"])
gpu("gtx-1650-super", "GTX 1650 SUPER 4GB", "GTX 1650 SUPER",
    [r"1650\s*super|1650super|1650\s*슈퍼"], 60000, 200000)
gpu("gtx-1080-ti", "GTX 1080 Ti 11GB", "GTX 1080 Ti",
    [r"1080\s*ti|1080ti"], 150000, 400000)
gpu("gtx-1070-ti", "GTX 1070 Ti 8GB", "GTX 1070 Ti",
    [r"1070\s*ti|1070ti"], 100000, 300000)
gpu("rx-6900-xt", "RX 6900 XT 16GB", "RX 6900 XT",
    [r"6900\s*xt|6900xt"], 300000, 800000)
gpu("rx-6800", "RX 6800 16GB", "RX 6800",
    [r"6800(?!\s*xt)"], 220000, 600000, deny=[r"6800\s*xt|6800xt"])
gpu("rx-6750-xt", "RX 6750 XT 12GB", "RX 6750 XT",
    [r"6750\s*xt|6750xt"], 200000, 550000)
gpu("rx-6700", "RX 6700 10GB", "RX 6700",
    [r"6700(?!\s*xt)"], 150000, 450000, deny=[r"6700\s*xt|6700xt"])
gpu("rx-6500-xt", "RX 6500 XT 4GB", "RX 6500 XT",
    [r"6500\s*xt|6500xt"], 70000, 220000)
gpu("rx-7700-xt", "RX 7700 XT 12GB", "RX 7700 XT",
    [r"7700\s*xt|7700xt"], 350000, 850000)
gpu("arc-a750", "인텔 아크 A750 8GB", "아크 A750",
    [r"아크\s*a750|arc\s*a750"], 150000, 420000)
gpu("arc-b580", "인텔 아크 B580 12GB", "아크 B580",
    [r"아크\s*b580|arc\s*b580"], 250000, 650000)

# ==================================================================
#  PC 부품 — CPU 보강
# ==================================================================
cpu("ryzen-5700x", "라이젠 7 5700X", "라이젠 5700X",
    [r"5700\s*x|5700x"], 100000, 300000, deny=[r"5700\s*x3d|5700x3d"])
cpu("ryzen-5800x", "라이젠 7 5800X", "라이젠 5800X",
    [r"5800\s*x|5800x"], 120000, 340000, deny=[r"5800\s*x3d|5800x3d"])
cpu("ryzen-5600x", "라이젠 5 5600X", "라이젠 5600X",
    [r"5600\s*x|5600x"], 80000, 240000, deny=[r"5600\s*x3d|5600x3d"])
cpu("ryzen-5600g", "라이젠 5 5600G", "라이젠 5600G",
    [r"5600\s*g|5600g"], 70000, 220000)
cpu("ryzen-5500", "라이젠 5 5500", "라이젠 5500",
    [r"5500(?!\d)"], 50000, 180000, deny=[r"5600|5700|5800"])
cpu("ryzen-3600", "라이젠 5 3600", "라이젠 3600",
    [r"3600(?!\d)"], 50000, 160000, deny=[r"3600\s*x|3600x"])
cpu("ryzen-3700x", "라이젠 7 3700X", "라이젠 3700X",
    [r"3700\s*x|3700x"], 60000, 200000)
cpu("ryzen-5900x", "라이젠 9 5900X", "라이젠 5900X",
    [r"5900\s*x|5900x"], 150000, 420000)
cpu("ryzen-5950x", "라이젠 9 5950X", "라이젠 5950X",
    [r"5950\s*x|5950x"], 250000, 650000)
cpu("ryzen-7600x", "라이젠 5 7600X", "라이젠 7600X",
    [r"7600\s*x|7600x"], 150000, 400000)
cpu("ryzen-7700x", "라이젠 7 7700X", "라이젠 7700X",
    [r"7700\s*x|7700x"], 200000, 500000, deny=[r"7700\s*x3d"])
cpu("ryzen-7900x", "라이젠 9 7900X", "라이젠 7900X",
    [r"7900\s*x(?!3d)|7900x(?!3d)"], 280000, 700000)
cpu("ryzen-7950x3d", "라이젠 9 7950X3D", "라이젠 7950X3D",
    [r"7950\s*x3d|7950x3d"], 500000, 1200000)
cpu("intel-i9-13900k", "인텔 코어 i9-13900K", "i9-13900K",
    [r"13900"], 350000, 900000)
cpu("intel-i5-12600k", "인텔 코어 i5-12600K", "i5-12600K",
    [r"12600"], 120000, 350000)
cpu("intel-i5-12400", "인텔 코어 i5-12400", "i5-12400",
    [r"12400"], 80000, 250000, deny=[r"12400f"])
cpu("intel-i3-12100f", "인텔 코어 i3-12100F", "i3-12100F",
    [r"12100"], 50000, 180000)
cpu("intel-i5-11400f", "인텔 코어 i5-11400F", "i5-11400F",
    [r"11400"], 60000, 200000)
cpu("intel-i7-10700", "인텔 코어 i7-10700", "i7-10700",
    [r"10700"], 100000, 300000)
cpu("intel-i9-9900k", "인텔 코어 i9-9900K", "i9-9900K",
    [r"9900"], 150000, 420000)
cpu("intel-i7-14700f", "인텔 코어 i7-14700F", "i7-14700F",
    [r"14700"], 300000, 800000, deny=[r"14700k"])
cpu("intel-i5-14400f", "인텔 코어 i5-14400F", "i5-14400F",
    [r"14400"], 150000, 450000)

# ==================================================================
#  PC 부품 — SSD·RAM
# ==================================================================
drv("samsung-990-pro-1tb", "삼성 990 PRO 1TB", "990 PRO 1TB",
    [r"990\s*pro|990pro", r"1tb|1테라"], 80000, 420000, deny=[r"2tb|4tb|500gb"])
drv("samsung-980-1tb", "삼성 980 1TB", "980 1TB",
    [r"980(?!\s*pro)", r"1tb|1테라"], 50000, 320000, deny=[r"pro|2tb|500gb"])
drv("wd-sn770-1tb", "WD SN770 1TB", "SN770 1TB",
    [r"sn\s*770|sn770", r"1tb|1테라"], 50000, 320000, deny=[r"2tb|500gb"])
drv("wd-sn850x-1tb", "WD SN850X 1TB", "SN850X 1TB",
    [r"sn\s*850x|sn850x", r"1tb|1테라"], 70000, 420000, deny=[r"2tb|4tb"])
drv("sk-hynix-p31-1tb", "SK하이닉스 P31 1TB", "하이닉스 P31 1TB",
    [r"p31(?!\d)", r"1tb|1테라"], 50000, 320000, deny=[r"2tb"])
drv("crucial-p3-plus-1tb", "크루셜 P3 Plus 1TB", "크루셜 P3+ 1TB",
    [r"p3\s*plus|p3\+|p3plus", r"1tb|1테라"], 50000, 300000, deny=[r"2tb|4tb"])
drv("samsung-970-evo-1tb", "삼성 970 EVO 1TB", "970 EVO 1TB",
    [r"970\s*evo(?!\s*plus)", r"1tb|1테라"], 40000, 280000,
    deny=[r"plus|플러스|2tb|500gb"])
drv("sk-hynix-p41-1tb", "SK하이닉스 P41 1TB", "하이닉스 P41 1TB",
    [r"p41(?!\d)", r"1tb|1테라"], 60000, 340000, deny=[r"2tb"])
ram("ddr4-16gb", "DDR4 16GB 램", "DDR4 16GB",
    [r"ddr4", r"16g"], 40000, 120000, deny=[r"32g|8g\b|64g"],
    q="DDR4 16GB 램")
ram("ddr4-32gb", "DDR4 32GB 램", "DDR4 32GB",
    [r"ddr4", r"32g"], 70000, 220000, deny=[r"16g\b|8g\b|64g"])
ram("ddr5-16gb", "DDR5 16GB 램", "DDR5 16GB",
    [r"ddr5", r"16g"], 50000, 160000, deny=[r"32g|8g\b|64g|48g"])
ram("ddr5-64gb", "DDR5 64GB 램", "DDR5 64GB",
    [r"ddr5", r"64g"], 180000, 500000)

# ==================================================================
#  PC 부품 — 모니터
# ==================================================================
mon("lg-27gp750", "LG 울트라기어 27GP750", "LG 27GP750",
    [r"27gp750|27gp\s*750"], 150000, 420000)
mon("lg-32gp850", "LG 울트라기어 32GP850", "LG 32GP850",
    [r"32gp850|32gp\s*850"], 250000, 650000)
mon("lg-27gr95qe", "LG 울트라기어 27GR95QE OLED", "LG 27GR95QE",
    [r"27gr95qe|27gr\s*95"], 500000, 1300000)
mon("lg-34-ultrawide", "LG 34인치 울트라와이드 모니터", "LG 34 울트라와이드",
    [r"34\s*인치|34wl|34wp|34gl|34gn|34wk"], 200000, 700000,
    deny=[r"29\s*인치|38\s*인치|49"])
mon("samsung-odyssey-g4-25", "삼성 오디세이 G4 25인치", "오디세이 G4 25",
    [r"오디세이|odyssey", r"g4", r"25|24"], 120000, 350000)
mon("samsung-odyssey-g6-27", "삼성 오디세이 G6 27인치", "오디세이 G6 27",
    [r"오디세이|odyssey", r"g6", r"27"], 250000, 650000)
mon("samsung-odyssey-oled-g8", "삼성 오디세이 OLED G8", "오디세이 OLED G8",
    [r"오디세이|odyssey", r"g8", r"oled|올레드"], 600000, 1600000)
mon("samsung-smart-m7", "삼성 스마트 모니터 M7", "삼성 스마트 M7",
    [r"스마트\s*모니터|smart\s*monitor", r"m7"], 200000, 550000,
    deny=[r"m8|m5|m50"])
mon("samsung-smart-m8", "삼성 스마트 모니터 M8", "삼성 스마트 M8",
    [r"스마트\s*모니터|smart\s*monitor", r"m8"], 300000, 800000)
mon("dell-aw2723df", "델 에일리언웨어 AW2723DF", "델 AW2723DF",
    [r"aw2723|에일리언|alienware"], 400000, 1000000)
mon("benq-gw2780", "벤큐 GW2780", "벤큐 GW2780",
    [r"gw2780|gw\s*2780"], 80000, 250000)
mon("benq-ex2710q", "벤큐 모비우즈 EX2710Q", "벤큐 EX2710Q",
    [r"ex2710|ex\s*2710"], 150000, 420000)
mon("aoc-27g2", "알파스캔 AOC 27G2", "AOC 27G2",
    [r"27g2|aoc\s*27"], 100000, 300000, deny=[r"27g2a|27g2e|27g2u|q27g2"])
mon("lg-24gn650", "LG 24GN650", "LG 24GN650",
    [r"24gn650|24gn\s*650"], 80000, 240000)
mon("hansung-32-qhd", "한성 32인치 QHD 144 모니터", "한성 32 QHD",
    [r"한성", r"32", r"qhd", r"144|165"], 120000, 350000)

# ==================================================================
#  PC 부품 — 키보드·마우스·파워·케이스·쿨러·메인보드
# ==================================================================
kb("logitech-gprox-tkl", "로지텍 G PRO X TKL", "로지텍 G PRO X TKL",
   [r"g\s*pro\s*x\s*tkl|gpro\s*x\s*tkl|프로\s*x\s*tkl"], 100000, 280000)
kb("logitech-g915", "로지텍 G915", "로지텍 G915",
   [r"g915"], 100000, 280000, deny=[r"tkl|x\s*lightspeed|x\s*틀"])
kb("corsair-k70", "커세어 K70 RGB", "커세어 K70",
   [r"\bk70"], 70000, 200000)
kb("razer-huntsman-v2", "레이저 헌츠맨 V2", "레이저 헌츠맨 V2",
   [r"헌츠맨|huntsman"], 70000, 200000, deny=[r"미니|mini|v3"])
kb("leopold-fc900r", "레오폴드 FC900R", "레오폴드 FC900R",
   [r"fc900|레오폴드|leopold"], 70000, 200000)
kb("ducky-one3", "덕키 원3", "덕키 원3",
   [r"덕키|ducky", r"원\s*3|one\s*3|one3"], 60000, 190000)
kb("keychron-k8", "키크론 K8", "키크론 K8",
   [r"키크론|keychron", r"k8"], 50000, 170000, deny=[r"k8\s*pro|pro"])
kb("abko-k660", "앱코 K660", "앱코 K660",
   [r"k660"], 40000, 120000)
kb("hansung-tfg", "한성 TFG 키보드", "한성 TFG",
   [r"\btfg\b|한성", r"키보드|tfg"], 40000, 130000)
kb("logitech-mx-keys", "로지텍 MX Keys", "로지텍 MX Keys",
   [r"mx\s*keys"], 60000, 180000, deny=[r"미니|mini|mx\s*keys\s*s\b|기계식"])
mouse("logitech-gprox-superlight-2", "로지텍 G PRO X SUPERLIGHT 2", "G PRO X 슈퍼라이트 2",
      [r"슈퍼\s*라이트|superlight", r"2|2세대"], 100000, 260000,
      deny=[r"1세대|dex|2\s*d"])
mouse("logitech-g502", "로지텍 G502", "로지텍 G502",
      [r"g502"], 40000, 120000)
mouse("razer-viper-v3-pro", "레이저 바이퍼 V3 프로", "바이퍼 V3 프로",
      [r"바이퍼|viper", r"v3"], 100000, 260000, deny=[r"미니|mini|울트라|ultra|v2"])
mouse("razer-deathadder-v3", "레이저 데스에더 V3", "데스에더 V3",
      [r"데스에더|deathadder", r"v3"], 70000, 190000, deny=[r"v2|프로\s*미니"])
mouse("logitech-g304", "로지텍 G304", "로지텍 G304",
      [r"g304"], 40000, 100000)
psu("seasonic-850", "시소닉 850W 파워", "시소닉 850W",
    [r"시소닉|seasonic", r"850"], 80000, 220000, deny=[r"1000|750|650|focus\s*gx만"])
psu("micronics-700", "마이크로닉스 700W 파워", "마이크로닉스 700W",
    [r"마이크로닉스|micronics", r"700"], 40000, 130000)
psu("corsair-rm850x", "커세어 RM850x", "커세어 RM850x",
    [r"rm850"], 90000, 240000)
psu("superflower-850", "슈퍼플라워 850W", "슈퍼플라워 850W",
    [r"슈퍼\s*플라워|super\s*flower", r"850"], 70000, 200000)
case("nzxt-h6", "NZXT H6 Flow", "NZXT H6",
     [r"\bh6\b|h6\s*flow"], 80000, 220000)
case("lianli-o11d", "리안리 O11D", "리안리 O11D",
     [r"o11d|o11\s*dynamic|리안리"], 80000, 230000, deny=[r"mini|evo|에보"])
case("darkflash-dlх", "다크플래쉬 케이스", "다크플래쉬 케이스",
     [r"다크\s*플래쉬|darkflash"], 40000, 130000,
     deny=[r"팬|쿨러|수랭|그래픽\s*지지"])
cool("nzxt-kraken-360", "NZXT 크라켄 360 수랭", "NZXT 크라켄 360",
     [r"크라켄|kraken", r"360"], 150000, 400000)
cool("lianli-galahad-360", "리안리 갤러하드 360", "리안리 갤러하드 360",
     [r"갤러\s*하드|galahad"], 120000, 320000)
cool("deepcool-ak620", "딥쿨 AK620", "딥쿨 AK620",
     [r"ak620"], 40000, 120000)
cool("noctua-nh-d15", "녹투아 NH-D15", "녹투아 NH-D15",
     [r"nh-?d15|녹투아"], 70000, 200000)
mobo("asus-tuf-b650", "ASUS TUF B650 메인보드", "ASUS TUF B650",
     [r"\btuf\b", r"b650"], 130000, 350000, deny=[r"b650e|b650m|m-?atx만"])
mobo("msi-b760", "MSI B760 메인보드", "MSI B760",
     [r"\bb760"], 100000, 280000)
mobo("asus-rog-x670e", "ASUS ROG X670E 메인보드", "ASUS ROG X670E",
     [r"x670e"], 280000, 750000)
mobo("gigabyte-b550", "기가바이트 B550 메인보드", "기가바이트 B550",
     [r"b550"], 70000, 200000)
mobo("msi-mag-b650-tomahawk", "MSI MAG B650 토마호크", "MSI B650 토마호크",
     [r"b650", r"토마호크|tomahawk"], 150000, 400000)
mobo("asrock-b450", "에즈락 B450 메인보드", "에즈락 B450",
     [r"b450"], 50000, 150000)

# ==================================================================
#  카메라 · 렌즈 · 액션캠 · 드론
# ==================================================================
cam("sony-a6000", "소니 A6000", "소니 A6000",
    [r"a6000|a\.?6000"], 250000, 700000, deny=[r"a6100|a6300|a6400|a6600|a6700|렌즈\s*킷"])
cam("sony-a6100", "소니 A6100", "소니 A6100",
    [r"a6100"], 350000, 900000)
cam("sony-a6300", "소니 A6300", "소니 A6300",
    [r"a6300"], 400000, 1100000)
cam("sony-a7r3", "소니 A7R III", "소니 A7R3",
    [r"a7r\.?\s*(3|iii)|a7r3|a7rm3"], 1000000, 2600000)
cam("sony-a7r2", "소니 A7R II", "소니 A7R2",
    [r"a7r\.?\s*(2|ii)|a7r2|a7rm2"], 700000, 1700000)
cam("sony-zv-1f", "소니 ZV-1F", "소니 ZV-1F",
    [r"zv-?\s*1\s*f|zv1f"], 350000, 800000, deny=[r"zv-?\s*1\b|zv-?\s*e10"])
cam("sony-fx30", "소니 FX30", "소니 FX30",
    [r"fx\s*-?\s*30"], 1200000, 2600000)
cam("canon-r100", "캐논 EOS R100", "캐논 R100",
    [r"r\s*-?100"], 350000, 850000)
cam("canon-r5-mark2", "캐논 EOS R5 Mark II", "캐논 R5 Mark2",
    [r"r5\s*mark\s*(2|ii)|r5\s*ii|r5m2"], 3000000, 6000000)
cam("canon-90d", "캐논 EOS 90D", "캐논 90D",
    [r"\b90d\b"], 600000, 1400000)
cam("canon-6d-mark2", "캐논 EOS 6D Mark II", "캐논 6D Mark2",
    [r"6d\s*mark\s*(2|ii)|6d2|6d\s*ii"], 500000, 1300000)
cam("canon-5d-mark4", "캐논 EOS 5D Mark IV", "캐논 5D Mark4",
    [r"5d\s*mark\s*(4|iv)|5d4|5d\s*iv"], 900000, 2200000)
cam("canon-g7x3", "캐논 G7X Mark III", "캐논 G7X Mark3",
    [r"g7x\s*mark\s*(3|iii)|g7x3|g7x\s*iii"], 550000, 1300000)
cam("canon-m6-mark2", "캐논 EOS M6 Mark II", "캐논 M6 Mark2",
    [r"m6\s*mark\s*(2|ii)|m6\s*ii|m62"], 400000, 1000000)
cam("nikon-z6-2", "니콘 Z6 II", "니콘 Z6 II",
    [r"z\s*6\s*(2|ii)|z6ii|z6\s*ii"], 1000000, 2400000)
cam("nikon-z7-2", "니콘 Z7 II", "니콘 Z7 II",
    [r"z\s*7\s*(2|ii)|z7ii|z7\s*ii"], 1400000, 3000000)
cam("nikon-z30", "니콘 Z30", "니콘 Z30",
    [r"z\s*-?30"], 400000, 950000)
cam("nikon-d750", "니콘 D750", "니콘 D750",
    [r"d\s*-?750"], 500000, 1200000)
cam("nikon-d850", "니콘 D850", "니콘 D850",
    [r"d\s*-?850"], 1100000, 2500000)
cam("nikon-d5600", "니콘 D5600", "니콘 D5600",
    [r"d\s*-?5600"], 250000, 700000)
cam("fuji-x100f", "후지필름 X100F", "후지 X100F",
    [r"x\s*-?100\s*f\b|x100f"], 700000, 1600000, deny=[r"x100v|x100vi|x100s"])
cam("fuji-x-e4", "후지필름 X-E4", "후지 X-E4",
    [r"x\s*-?e4|x\s*-?e-4"], 600000, 1400000)
cam("fuji-x-pro3", "후지필름 X-Pro3", "후지 X-Pro3",
    [r"x\s*-?pro\s*(3|iii)|xpro3"], 1000000, 2200000)
cam("fuji-x-h2", "후지필름 X-H2", "후지 X-H2",
    [r"x\s*-?h2(?!s)|xh2(?!s)"], 1200000, 2600000)
cam("lumix-gh5", "파나소닉 루믹스 GH5", "루믹스 GH5",
    [r"gh\s*5(?!\s*(2|ii|s))|gh5(?!\s*(2|ii|s))"], 500000, 1300000)
cam("lumix-gh6", "파나소닉 루믹스 GH6", "루믹스 GH6",
    [r"gh\s*6|gh6"], 900000, 2000000)
cam("lumix-s5", "파나소닉 루믹스 S5", "루믹스 S5",
    [r"루믹스\s*s5|루믹스s5|lumix\s*s5|s5\s*(2|ii)?"], 800000, 1900000,
    deny=[r"s5\s*ii|s5m2|s5\s*2|gh|g9"])
cam("lumix-s5-2", "파나소닉 루믹스 S5 II", "루믹스 S5 II",
    [r"s5\s*(2|ii)|s5m2|s5\s*ii"], 1300000, 2900000)
cam("lumix-g100", "파나소닉 루믹스 G100", "루믹스 G100",
    [r"g\s*-?100(?!\d)"], 400000, 1000000)
lens("sony-16-35-gm", "소니 FE 16-35mm F2.8 GM", "소니 16-35 GM",
     [r"16\s*-\s*35", r"f\s*2\.8", r"\bgm\b|지엠"], 900000, 2200000)
lens("sony-70-200-gm2", "소니 FE 70-200mm F2.8 GM II", "소니 70-200 GM2",
     [r"70\s*-\s*200", r"f\s*2\.8", r"gm\s*(2|ii)|지엠\s*2"], 1800000, 3800000)
lens("sony-85mm-18", "소니 FE 85mm F1.8", "소니 85mm 1.8",
     [r"85\s*mm", r"f\s*1\.8|1\.8"], 350000, 750000)
lens("sony-35mm-18", "소니 FE 35mm F1.8", "소니 35mm 1.8",
     [r"35\s*mm", r"f\s*1\.8|1\.8"], 350000, 750000)
lens("sony-24-70-gm", "소니 FE 24-70mm F2.8 GM", "소니 24-70 GM",
     [r"24\s*-\s*70", r"f\s*2\.8", r"\bgm\b|지엠"], 1100000, 2300000)
lens("sigma-56mm-14", "시그마 56mm F1.4 DC DN", "시그마 56mm 1.4",
     [r"56\s*mm", r"1\.4"], 250000, 550000)
lens("sigma-16mm-14", "시그마 16mm F1.4 DC DN", "시그마 16mm 1.4",
     [r"16\s*mm", r"1\.4"], 250000, 550000)
lens("tamron-70-180", "탐론 70-180mm F2.8", "탐론 70-180",
     [r"70\s*-\s*180", r"f\s*2\.8"], 700000, 1500000)
lens("tamron-35-150", "탐론 35-150mm F2-2.8", "탐론 35-150",
     [r"35\s*-\s*150"], 1100000, 2200000)
lens("canon-rf-24-70-28", "캐논 RF 24-70mm F2.8 L", "캐논 RF 24-70 2.8",
     [r"rf\s*24\s*-\s*70", r"2\.8"], 1600000, 3200000)
lens("canon-rf-70-200-28", "캐논 RF 70-200mm F2.8 L", "캐논 RF 70-200 2.8",
     [r"rf\s*70\s*-\s*200", r"2\.8"], 2000000, 3800000)
lens("canon-ef-50-18", "캐논 EF 50mm F1.8", "캐논 50mm 1.8",
     [r"50\s*mm", r"1\.8"], 60000, 220000, deny=[r"rf|ef-?s|스티키"])
lens("nikon-z-24-70-f4", "니콘 Z 24-70mm F4 S", "니콘 Z 24-70 F4",
     [r"24\s*-\s*70", r"\bf\s*4\b|f4"], 400000, 900000)
lens("nikon-z-50-18", "니콘 Z 50mm F1.8 S", "니콘 Z 50 1.8",
     [r"50\s*mm", r"1\.8"], 250000, 600000)
lens("fuji-23mm-14", "후지논 23mm F1.4", "후지 23mm 1.4",
     [r"23\s*mm", r"1\.4"], 350000, 800000)
lens("fuji-35mm-14", "후지논 35mm F1.4", "후지 35mm 1.4",
     [r"35\s*mm", r"1\.4"], 300000, 700000)
lens("fuji-56mm-12", "후지논 56mm F1.2", "후지 56mm 1.2",
     [r"56\s*mm", r"1\.2"], 500000, 1100000)
lens("fuji-16-55-28", "후지논 16-55mm F2.8", "후지 16-55 2.8",
     [r"16\s*-\s*55", r"2\.8"], 600000, 1300000)
lens("viltrox-27-12", "빌트록스 27mm F1.2 PRO", "빌트록스 27mm 1.2",
     [r"빌트록스|viltrox", r"27\s*mm"], 300000, 650000)
act("gopro-hero-10", "고프로 히어로 10 블랙", "고프로 히어로10",
    [r"히어로\s*10|hero\s*10|hero10"], 180000, 480000,
    deny=[r"11|12|13|미니"])
act("gopro-hero-9", "고프로 히어로 9 블랙", "고프로 히어로9",
    [r"히어로\s*9|hero\s*9|hero9"], 120000, 350000)
act("gopro-max", "고프로 맥스 360", "고프로 맥스",
    [r"히어로\s*맥스|hero\s*max|고프로\s*맥스"], 200000, 550000)
act("dji-osmo-action-3", "DJI 오즈모 액션 3", "오즈모 액션3",
    [r"액션\s*3|action\s*3"], 150000, 400000, deny=[r"4|5|프로"])
act("dji-osmo-pocket-2", "DJI 오즈모 포켓 2", "오즈모 포켓2",
    [r"포켓\s*2|pocket\s*2"], 200000, 480000, deny=[r"포켓\s*3|pocket\s*3"])
act("insta360-one-x2", "인스타360 원 X2", "인스타360 X2",
    [r"인스타\s*360|insta\s*360", r"x\s*2\b|x2"], 200000, 500000, deny=[r"x3|x4"])
cam("dji-mini-4-pro", "DJI 미니 4 프로 드론", "DJI 미니4 프로",
    [r"미니\s*4\s*프로|mini\s*4\s*pro"], 600000, 1400000)
cam("dji-mini-3", "DJI 미니 3 드론", "DJI 미니3",
    [r"미니\s*3(?!\s*프로)|mini\s*3(?!\s*pro)"], 350000, 900000)
cam("dji-air-3", "DJI 에어 3 드론", "DJI 에어3",
    [r"에어\s*3|air\s*3"], 700000, 1600000, deny=[r"air\s*3s"])
cam("dji-mavic-3", "DJI 매빅 3", "DJI 매빅3",
    [r"매빅\s*3|mavic\s*3"], 1000000, 2400000, deny=[r"프로|pro|클래식|classic"])
cam("dji-neo", "DJI 네오", "DJI 네오",
    [r"dji\s*네오|dji\s*neo"], 150000, 400000)
act("dji-rs3-mini", "DJI RS 3 미니 짐벌", "DJI RS3 미니",
    [r"rs\s*3\s*미니|rs3\s*mini"], 250000, 600000)

# ==================================================================
#  콘솔 · 게임 주변기기
# ==================================================================
cons("ps5", "플레이스테이션 5 (디스크 에디션)", "PS5",
     [r"ps5(?!\s*(프로|pro|슬림|slim))"], 400000, 900000,
     deny=[r"프로|pro|슬림|slim|디지털|digital|패드만"])
cons("ps4-slim", "플레이스테이션 4 슬림", "PS4 슬림",
     [r"ps4\s*(슬림|slim)"], 150000, 400000)
cons("ps4", "플레이스테이션 4", "PS4",
     [r"ps4(?!\s*(프로|pro|슬림|slim))"], 120000, 350000,
     deny=[r"프로|pro|슬림|slim|패드만|컨트롤러만"])
cons("xbox-one-x", "엑스박스 원 X", "엑스박스 원X",
     [r"원\s*x|one\s*x"], 200000, 550000, deny=[r"시리즈|series|패드만"])
cons("xbox-one-s", "엑스박스 원 S", "엑스박스 원S",
     [r"원\s*s|one\s*s"], 100000, 300000, deny=[r"시리즈|series|패드만"])
cons("new-3ds-ll", "뉴 닌텐도 3DS LL", "뉴3DS LL",
     [r"뉴\s*3ds|new\s*3ds"], 150000, 450000, deny=[r"포켓|소프트만|게임칩"])
cons("dualsense", "플레이스테이션 듀얼센스 컨트롤러", "듀얼센스",
     [r"듀얼\s*센스|dualsense"], 50000, 140000,
     deny=[r"엣지|edge|충전|거치|케이스|스킨|보호"])
cons("dualsense-edge", "플레이스테이션 듀얼센스 엣지", "듀얼센스 엣지",
     [r"듀얼\s*센스\s*엣지|dualsense\s*edge"], 120000, 280000)
cons("dualshock-4", "플레이스테이션 듀얼쇼크4", "듀얼쇼크4",
     [r"듀얼\s*쇼크\s*4|dualshock\s*4|ds4"], 30000, 90000)
cons("xbox-wireless-controller", "엑스박스 무선 컨트롤러", "엑스박스 패드",
     [r"엑스\s*박스|xbox", r"패드|컨트롤러|controller"], 30000, 90000,
     deny=[r"360|원\s*x|원\s*s|one|시리즈\s*x\s*본체|엘리트\s*2|elite"])
cons("xbox-elite-2", "엑스박스 엘리트 컨트롤러 2세대", "엑스박스 엘리트2",
     [r"엘리트\s*2|elite\s*series\s*2|elite\s*2"], 80000, 220000)
cons("switch-pro-controller", "닌텐도 스위치 프로 컨트롤러", "스위치 프로컨",
     [r"프로\s*컨트롤러|pro\s*controller"], 50000, 130000,
     deny=[r"ps|플레이|엑스박스|xbox|호리|8bit|8비트"])
cons("joy-con", "닌텐도 조이콘", "조이콘",
     [r"조이콘|joy-?\s*con"], 40000, 130000, deny=[r"레일|충전|케이스|스킨|스트랩만"])
cons("steam-deck-lcd", "스팀 덱 LCD", "스팀덱 LCD",
     [r"스팀\s*덱|steam\s*deck"], 400000, 900000, deny=[r"oled|올레드|독|도킹"])
cons("ps-vita", "플레이스테이션 비타", "PS 비타",
     [r"비타|vita"], 80000, 250000, deny=[r"tv|메모리만|케이스"])

# ==================================================================
#  음향 — 헤드폰·이어폰·스피커
# ==================================================================
aud("sony-wh-ch720n", "소니 WH-CH720N", "소니 CH720N",
    [r"ch720n"], 60000, 160000)
aud("sony-wf-c700n", "소니 WF-C700N", "소니 C700N",
    [r"c700n"], 60000, 150000)
aud("sony-wh-xb910n", "소니 WH-XB910N", "소니 XB910N",
    [r"xb910n"], 60000, 150000)
aud("bose-qc-se", "보스 콰이어트컴포트 SE", "보스 QC SE",
    [r"qc\s*se|quietcomfort\s*se|콰이어트\s*컴포트\s*se"], 80000, 200000)
aud("bose-soundlink-flex-2", "보스 사운드링크 플렉스 2", "보스 플렉스2",
    [r"플렉스\s*2|flex\s*2"], 80000, 220000)
aud("bose-soundlink-mini-2", "보스 사운드링크 미니 2", "보스 미니2",
    [r"사운드\s*링크\s*미니|soundlink\s*mini"], 60000, 180000)
aud("sennheiser-momentum-tw4", "젠하이저 모멘텀 트루와이어리스 4", "모멘텀 TW4",
    [r"모멘텀\s*(4|tw4)|momentum\s*(4|true\s*wireless\s*4)"], 150000, 350000)
aud("sennheiser-ie100", "젠하이저 IE 100 PRO", "젠하이저 IE100",
    [r"ie\s*100"], 60000, 160000)
aud("jbl-go-3", "JBL GO 3", "JBL GO3",
    [r"고\s*3\b|go\s*3\b", r"jbl|제이비엘"], 40000, 100000,
    deny=[r"고\s*4|go\s*4|플립|flip|차지"])
aud("jbl-go-4", "JBL GO 4", "JBL GO4",
    [r"고\s*4\b|go\s*4\b", r"jbl|제이비엘"], 50000, 120000)
aud("jbl-flip-5", "JBL 플립 5", "JBL 플립5",
    [r"플립\s*5|flip\s*5"], 60000, 160000, deny=[r"플립\s*6|플립\s*7"])
aud("jbl-flip-7", "JBL 플립 7", "JBL 플립7",
    [r"플립\s*7|flip\s*7"], 100000, 250000)
aud("jbl-charge-4", "JBL 차지 4", "JBL 차지4",
    [r"차지\s*4|charge\s*4"], 60000, 160000, deny=[r"차지\s*5"])
aud("marshall-stanmore-2", "마샬 스탠모어 2", "마샬 스탠모어2",
    [r"스탠모어\s*2|stanmore\s*2"], 150000, 400000, deny=[r"스탠모어\s*3"])
aud("marshall-stanmore-3", "마샬 스탠모어 3", "마샬 스탠모어3",
    [r"스탠모어\s*3|stanmore\s*3"], 250000, 550000)
aud("marshall-acton-3", "마샬 액톤 3", "마샬 액톤3",
    [r"액톤\s*3|acton\s*3"], 200000, 500000, deny=[r"액톤\s*2"])
aud("marshall-emberton-2", "마샬 엠버튼 2", "마샬 엠버튼2",
    [r"엠버튼\s*2|emberton\s*2"], 70000, 200000, deny=[r"엠버튼\s*3"])
aud("marshall-kilburn-2", "마샬 킬번 2", "마샬 킬번2",
    [r"킬번\s*2|kilburn\s*2"], 90000, 250000)
aud("harman-kardon-aura-3", "하만카돈 오라 3", "하만카돈 오라3",
    [r"오라\s*3|aura\s*3"], 100000, 280000, deny=[r"오라\s*스튜디오"])
aud("harman-kardon-aura-studio-4", "하만카돈 오라 스튜디오 4", "오라 스튜디오4",
    [r"오라\s*스튜디오\s*4|aura\s*studio\s*4"], 200000, 500000)
aud("harman-kardon-go-play-3", "하만카돈 고+플레이 3", "하만 고플레이3",
    [r"고\s*\+?\s*플레이\s*3|go\s*\+?\s*play\s*3"], 60000, 180000)
aud("galaxy-buds-2", "갤럭시 버즈2", "버즈2",
    [r"버즈\s*2(?!\s*프로)|buds\s*2(?!\s*pro)"], 40000, 110000,
    deny=[r"프로|pro|라이브|fe"])
aud("galaxy-buds-pro", "갤럭시 버즈 프로", "버즈 프로",
    [r"버즈\s*프로|buds\s*pro"], 50000, 140000, deny=[r"버즈\s*2|buds\s*2|fe"])
aud("audio-technica-m50x", "오디오테크니카 ATH-M50x", "ATH-M50x",
    [r"m50x|m\s*50\s*x"], 80000, 220000, deny=[r"블루투스|bt|무선"])
aud("audio-technica-lp60x", "오디오테크니카 AT-LP60X 턴테이블", "AT-LP60X",
    [r"lp60|at-lp60"], 100000, 260000)
aud("audio-technica-lp120", "오디오테크니카 AT-LP120 턴테이블", "AT-LP120",
    [r"lp120|at-lp120"], 200000, 500000)
aud("apple-homepod-2", "애플 홈팟 2세대", "홈팟 2",
    [r"홈팟|homepod", r"2\s*세대|\b2\b"], 200000, 500000, deny=[r"미니|mini"])
aud("beyerdynamic-dt770", "베이어다이나믹 DT770 PRO", "DT770",
    [r"dt\s*770|dt770"], 100000, 260000)
aud("sony-mdr-7506", "소니 MDR-7506", "소니 7506",
    [r"mdr-?7506|7506"], 70000, 180000)
aud("sonos-one", "소노스 One", "소노스 One",
    [r"소노스|sonos", r"\bone\b"], 150000, 400000, deny=[r"빔|beam|이어|era"])
aud("jbl-partybox-310", "JBL 파티박스 310", "파티박스 310",
    [r"파티\s*박스|partybox", r"310"], 250000, 600000)

# ==================================================================
#  생활가전 — 청소기·공기·제습·가습
# ==================================================================
home("lg-codzero-a9", "LG 코드제로 A9 무선청소기", "LG 코드제로 A9",
     [r"코드\s*제로|cord\s*zero", r"a9(?!s)"], 150000, 900000,
     deny=[r"a9s|오브제|object|타워"])
home("lg-codzero-a9s", "LG 코드제로 A9S 무선청소기", "LG 코드제로 A9S",
     [r"코드\s*제로|cord\s*zero", r"a9s"], 200000, 900000)
home("lg-codzero-object", "LG 코드제로 오브제컬렉션", "LG 코드제로 오브제",
     [r"코드\s*제로|cord\s*zero", r"오브제|object"], 300000, 1000000)
home("samsung-jet-wireless", "삼성 제트 무선청소기", "삼성 제트",
     [r"삼성|samsung", r"제트|jet"], 150000, 800000,
     deny=[r"비스포크|bespoke|에어드레서|냉장고|오븐"])
home("samsung-bespoke-jet-ai", "삼성 비스포크 제트 AI", "비스포크 제트 AI",
     [r"비스포크|bespoke", r"제트|jet", r"ai"], 400000, 1300000)
home("xiaomi-vacuum-g10", "샤오미 미지아 무선청소기 G10", "샤오미 G10",
     [r"미지아|mijia|샤오미", r"g10"], 60000, 200000)
home("ecovacs-t20-omni", "에코벡스 디봇 T20 옴니", "에코벡스 T20",
     [r"에코\s*벡스|ecovacs|디봇|deebot", r"t20"], 250000, 800000)
home("ecovacs-x2-omni", "에코벡스 디봇 X2 옴니", "에코벡스 X2",
     [r"에코\s*벡스|ecovacs|디봇|deebot", r"x2"], 450000, 1300000)
home("ecovacs-t10-plus", "에코벡스 디봇 T10 플러스", "에코벡스 T10",
     [r"에코\s*벡스|ecovacs|디봇|deebot", r"t10"], 150000, 500000)
home("roborock-q8-max", "로보락 Q8 Max", "로보락 Q8 Max",
     [r"로보\s*락|roborock", r"q8"], 250000, 700000, deny=[r"revo|리보"])
home("roborock-s8", "로보락 S8", "로보락 S8",
     [r"로보\s*락|roborock", r"s8(?!\s*(pro|maxv|맥스|프로))"], 300000, 900000)
home("dreame-d10-plus", "드리미 D10 Plus", "드리미 D10",
     [r"드리미|dreame", r"d10"], 150000, 450000)
home("dreame-l10s-pro", "드리미 L10s Pro", "드리미 L10s Pro",
     [r"드리미|dreame", r"l10s"], 250000, 700000)
home("irobot-roomba-j7", "아이로봇 룸바 J7", "룸바 J7",
     [r"룸바|roomba", r"j7"], 250000, 700000)
home("lg-roboking", "LG 로보킹 로봇청소기", "LG 로보킹",
     [r"로보\s*킹|roboking"], 150000, 600000)
home("dyson-v6", "다이슨 V6 무선청소기", "다이슨 V6",
     [r"다이슨|dyson", r"v\s*6"], 50000, 220000)
home("tineco-vacuum", "티네코 무선청소기", "티네코 청소기",
     [r"티네코|tineco"], 80000, 300000)
home("narwal-robot", "나월 로봇청소기", "나월 로봇청소기",
     [r"나월|narwal"], 250000, 700000)
home("xiaomi-miair-4", "샤오미 미에어 공기청정기", "샤오미 미에어",
     [r"미에어|miair|mi\s*air"], 40000, 250000,
     q="샤오미 공기청정기", q2="미에어 2")
home("winix-tower-q", "위닉스 타워Q 공기청정기", "위닉스 타워Q",
     [r"위닉스|winix", r"타워\s*q|tower\s*q"], 80000, 300000)
home("winix-zero-s", "위닉스 제로S 공기청정기", "위닉스 제로S",
     [r"위닉스|winix", r"제로\s*s|zero\s*s"], 100000, 350000)
home("coway-air-purifier", "코웨이 공기청정기", "코웨이 공기청정기",
     [r"코웨이|coway"], 60000, 500000,
     deny=[r"정수기|비데|필터만|렌탈\s*계약|냉정수"])
home("lg-puricare-360-slim", "LG 퓨리케어 360 슬림", "퓨리케어 360 슬림",
     [r"퓨리케어|puricare", r"슬림|slim"], 150000, 600000)
home("blueair-411", "블루에어 411 공기청정기", "블루에어 411",
     [r"블루\s*에어|blueair", r"411"], 100000, 350000)
home("lg-whisen-dehumidifier", "LG 휘센 제습기", "LG 휘센 제습기",
     [r"휘센|whisen"], 150000, 700000,
     deny=[r"에어컨|냉장고|선풍기|가습기|무풍"])
home("samsung-dehumidifier", "삼성 인버터 제습기", "삼성 제습기",
     [r"삼성|samsung", r"제습기"], 150000, 700000)
home("winix-dehumidifier", "위닉스 뽀송 제습기", "위닉스 뽀송",
     [r"위닉스|winix", r"뽀송|제습"], 100000, 500000)
home("xiaomi-dehumidifier", "샤오미 미지아 제습기", "샤오미 제습기",
     [r"미지아|샤오미|mijia", r"제습"], 80000, 300000)
home("xiaomi-humidifier-2", "샤오미 스마트 가습기 2", "샤오미 가습기2",
     [r"샤오미|미지아|xiaomi|mijia", r"가습"], 40000, 180000)
home("lg-whisen-humidifier", "LG 휘센 가습기", "LG 휘센 가습기",
     [r"휘센|whisen", r"가습"], 80000, 350000)
home("dyson-humidify", "다이슨 휴미디파이 가습기", "다이슨 가습기",
     [r"다이슨|dyson", r"가습|휴미디"], 150000, 600000)
home("balmuda-humidifier", "발뮤다 가습기", "발뮤다 가습기",
     [r"발뮤다|balmuda", r"가습"], 150000, 500000)

# ==================================================================
#  생활가전 — 주방·커피
# ==================================================================
home("delonghi-ecam", "드롱기 전자동 커피머신 에카", "드롱기 전자동",
     [r"드롱기|delonghi|de'longhi", r"에카|ecam|전자동"], 300000, 1200000)
home("delonghi-dedica", "드롱기 데디카 반자동 커피머신", "드롱기 데디카",
     [r"드롱기|delonghi", r"데디카|dedica|ec685"], 100000, 350000)
home("philips-lattego", "필립스 라떼고 커피머신", "필립스 라떼고",
     [r"필립스|philips", r"라떼\s*고|latte\s*go"], 250000, 800000)
home("nespresso-essenza-mini", "네스프레소 에센자 미니", "에센자 미니",
     [r"네스프레소|nespresso", r"에센자|essenza"], 60000, 200000)
home("nespresso-pixie", "네스프레소 픽시", "네스프레소 픽시",
     [r"네스프레소|nespresso", r"픽시|pixie"], 60000, 200000)
home("nespresso-citiz", "네스프레소 시티즈", "네스프레소 시티즈",
     [r"네스프레소|nespresso", r"시티즈|citiz"], 60000, 220000)
home("smeg-toaster", "스메그 토스터", "스메그 토스터",
     [r"스메그|smeg", r"토스터|toaster"], 80000, 300000)
home("balmuda-kettle", "발뮤다 더 케틀", "발뮤다 케틀",
     [r"발뮤다|balmuda", r"케틀|kettle|포트"], 60000, 250000)
home("philips-airfryer", "필립스 에어프라이어", "필립스 에어프라이어",
     [r"필립스|philips", r"에어\s*프라이"], 60000, 350000)
home("cuckoo-airfryer", "쿠쿠 에어프라이어", "쿠쿠 에어프라이어",
     [r"쿠쿠|cuckoo", r"에어\s*프라이"], 50000, 250000)
home("lg-microwave", "LG 전자레인지", "LG 전자레인지",
     [r"엘지|lg", r"전자\s*레인지"], 40000, 250000)
home("samsung-microwave", "삼성 전자레인지", "삼성 전자레인지",
     [r"삼성|samsung", r"전자\s*레인지"], 40000, 250000)
home("samsung-cucar-oven", "삼성 큐커 오븐", "삼성 큐커",
     [r"큐커|cucar"], 150000, 500000)
home("lg-dios-dishwasher", "LG 디오스 식기세척기", "LG 디오스 식기세척기",
     [r"디오스|dios", r"식기\s*세척"], 300000, 1200000)
home("samsung-bespoke-dishwasher", "삼성 비스포크 식기세척기", "삼성 식기세척기",
     [r"비스포크|bespoke|삼성", r"식기\s*세척"], 300000, 1200000)
home("miele-dishwasher", "밀레 식기세척기", "밀레 식기세척기",
     [r"밀레|miele", r"식기\s*세척"], 400000, 1400000)
home("skmagic-dishwasher", "SK매직 식기세척기", "SK매직 식기세척기",
     [r"sk\s*매직|sk매직|skmagic", r"식기\s*세척"], 250000, 900000)
home("cuckoo-ih-cooker", "쿠쿠 IH 전기밥솥", "쿠쿠 IH 밥솥",
     [r"쿠쿠|cuckoo", r"ih|압력"], 60000, 350000, deny=[r"에어프라이|정수기|식기"])
home("cuchen-ih-cooker", "쿠첸 IH 전기밥솥", "쿠첸 IH 밥솥",
     [r"쿠첸|cuchen", r"밥솥|ih"], 60000, 350000)
home("philips-blender", "필립스 블렌더", "필립스 블렌더",
     [r"필립스|philips", r"블렌더|blender|믹서"], 40000, 250000)
home("hurom-juicer", "휴롬 원액기", "휴롬",
     [r"휴롬|hurom"], 80000, 350000)
home("lincle-food", "린클 음식물처리기", "린클",
     [r"린클|lincle"], 250000, 800000)
home("smartcara-food", "스마트카라 음식물처리기", "스마트카라",
     [r"스마트\s*카라|smartcara"], 200000, 700000)
home("ecoche-food", "에코체 음식물처리기", "에코체",
     [r"에코\s*체|eco\s*che"], 150000, 600000)

# ==================================================================
#  생활가전 — 세탁·냉장·TV·계절가전
# ==================================================================
home("lg-dryer", "LG 건조기", "LG 건조기",
     [r"엘지|lg", r"건조기"], 300000, 1400000,
     deny=[r"세탁기|워시|식기|신발\s*건조", r"필터만|먼지\s*필터"])
home("samsung-dryer", "삼성 건조기 그랑데", "삼성 건조기",
     [r"삼성|samsung", r"건조기"], 300000, 1400000,
     deny=[r"식기|신발\s*건조|세탁기만"])
home("lg-washer", "LG 트롬 세탁기", "LG 트롬 세탁기",
     [r"트롬|tromm|엘지", r"세탁기"], 250000, 1300000,
     deny=[r"건조기|워시\s*타워|아기\s*세탁기"])
home("samsung-grande-washer", "삼성 그랑데 세탁기", "삼성 그랑데 세탁기",
     [r"그랑데|grande|삼성", r"세탁기"], 250000, 1300000, deny=[r"건조기"])
home("lg-washtower", "LG 워시타워", "LG 워시타워",
     [r"워시\s*타워|wash\s*tower"], 800000, 2500000)
home("samsung-bespoke-fridge", "삼성 비스포크 냉장고", "삼성 비스포크 냉장고",
     [r"비스포크|bespoke", r"냉장고"], 500000, 2500000,
     deny=[r"김치\s*냉장고|필터|도어\s*포켓"])
home("lg-dios-fridge", "LG 디오스 냉장고", "LG 디오스 냉장고",
     [r"디오스|dios", r"냉장고"], 400000, 2200000, deny=[r"김치\s*냉장고"])
home("lg-oled-55-c4", "LG 올레드 TV 55C4", "LG OLED 55C4",
     [r"oled|올레드", r"55", r"c4"], 800000, 2000000)
home("lg-oled-65-c4", "LG 올레드 TV 65C4", "LG OLED 65C4",
     [r"oled|올레드", r"65", r"c4"], 1200000, 3000000)
home("lg-oled-42-c4", "LG 올레드 TV 42C4", "LG OLED 42C4",
     [r"oled|올레드", r"42", r"c4"], 600000, 1500000)
home("samsung-oled-55-s90d", "삼성 올레드 TV 55S90D", "삼성 OLED 55S90D",
     [r"oled|올레드", r"55", r"s90"], 800000, 1900000)
home("samsung-neo-qled-55", "삼성 네오 QLED 55인치", "삼성 네오QLED 55",
     [r"네오\s*qled|neo\s*qled", r"55"], 700000, 1800000)
home("samsung-the-frame-55", "삼성 더 프레임 55인치", "삼성 더 프레임 55",
     [r"더\s*프레임|the\s*frame", r"55|50|65"], 500000, 1500000)
home("lg-qned-65", "LG QNED TV 65인치", "LG QNED 65",
     [r"qned", r"65"], 500000, 1400000)
home("lg-cinebeam", "LG 시네빔 프로젝터", "LG 시네빔",
     [r"시네\s*빔|cinebeam"], 300000, 1200000, deny=[r"가방|케이스|거치대"])
home("xiaomi-projector", "샤오미 미지아 프로젝터", "샤오미 프로젝터",
     [r"미지아|xiaomi|mijia", r"프로젝터|projector"], 150000, 600000)
home("benq-projector", "벤큐 프로젝터", "벤큐 프로젝터",
     [r"벤큐|benq", r"프로젝터|projector"], 250000, 1000000)
home("lg-puricare-water", "LG 퓨리케어 정수기", "LG 퓨리케어 정수기",
     [r"퓨리케어|puricare", r"정수기"], 150000, 800000)
home("coway-water-purifier", "코웨이 정수기", "코웨이 정수기",
     [r"코웨이|coway", r"정수기"], 100000, 700000)
home("xiaomi-fan", "샤오미 선풍기", "샤오미 선풍기",
     [r"샤오미|미지아|xiaomi|mijia", r"선풍기|팬|fan"], 40000, 180000)
home("lezen-circulator", "르젠 서큘레이터", "르젠 서큘레이터",
     [r"르젠|lezen", r"서큘|선풍"], 40000, 150000)
home("xiaomi-heater", "샤오미 그래핀 히터", "샤오미 히터",
     [r"샤오미|미지아|xiaomi|mijia", r"히터|heater"], 50000, 200000)
home("glampalm-iron", "글램팜 고데기", "글램팜",
     [r"글램\s*팜|glampalm"], 80000, 280000)
home("jmw-airshot", "JMW 에어샷 드라이어", "JMW 에어샷",
     [r"제이엠더블유|jmw", r"에어\s*샷|airshot"], 80000, 300000)
home("lg-styler-object", "LG 스타일러 오브제컬렉션", "LG 스타일러 오브제",
     [r"스타일러", r"오브제|object"], 500000, 1800000)
home("lg-whisen-aircon", "LG 휘센 에어컨", "LG 휘센 에어컨",
     [r"휘센|whisen", r"에어컨|에어콘"], 300000, 1500000)
home("samsung-windfree-aircon", "삼성 무풍 에어컨", "삼성 무풍 에어컨",
     [r"무풍|windfree", r"에어컨|에어콘"], 300000, 1500000)
home("carrier-aircon", "캐리어 에어컨", "캐리어 에어컨",
     [r"캐리어|carrier", r"에어컨|에어콘"], 200000, 1000000)
home("jespa-massage-chair", "제스파 안마의자", "제스파 안마의자",
     [r"제스파|jespa|안마\s*의자"], 300000, 2000000)
home("coway-bidet", "코웨이 비데", "코웨이 비데",
     [r"코웨이|coway", r"비데"], 60000, 400000)
home("lg-whisen-fan", "LG 휘센 서큘레이터", "LG 휘센 서큘레이터",
     [r"휘센|whisen", r"서큘|선풍"], 40000, 180000)
home("shark-vacuum", "샤크 무선청소기", "샤크 청소기",
     [r"샤크|shark", r"청소기"], 100000, 400000)
home("miele-vacuum", "밀레 청소기", "밀레 청소기",
     [r"밀레|miele", r"청소기"], 150000, 600000)
home("karche-steam", "카처 스팀청소기", "카처",
     [r"카처|karcher|kärcher"], 60000, 300000)
home("dyson-airblade", "다이슨 에어블레이드", "다이슨 에어블레이드",
     [r"에어\s*블레이드|airblade"], 100000, 400000)

# ==================================================================
#  패션 — 스니커즈·러닝화
# ==================================================================
shoe("jordan-11", "나이키 에어 조던 11", "조던 11",
     [r"조던\s*11|jordan\s*11"], 120000, 500000, sd=[r"레트로|retro|한정|og"])
shoe("jordan-5", "나이키 에어 조던 5", "조던 5",
     [r"조던\s*5|jordan\s*5"], 100000, 450000, sd=[r"한정|og|off-?white"])
shoe("jordan-6", "나이키 에어 조던 6", "조던 6",
     [r"조던\s*6|jordan\s*6"], 100000, 450000)
shoe("jordan-12", "나이키 에어 조던 12", "조던 12",
     [r"조던\s*12|jordan\s*12"], 80000, 350000)
shoe("jordan-1-mid", "나이키 에어 조던 1 미드", "조던 1 미드",
     [r"조던\s*1|jordan\s*1", r"미드|mid"], 60000, 260000)
shoe("dunk-low", "나이키 덩크 로우", "덩크 로우",
     [r"덩크|dunk", r"로우|low"], 60000, 250000,
     deny=[r"범고래|판다|panda"], sd=[r"한정|og|off-?white"])
shoe("dunk-high", "나이키 덩크 하이", "덩크 하이",
     [r"덩크|dunk", r"하이|high"], 70000, 280000)
shoe("air-force-1-07", "나이키 에어포스 1 07", "에어포스 1 07",
     [r"에어\s*포스|air\s*force", r"07|\b1\b"], 50000, 200000)
shoe("air-max-95", "나이키 에어맥스 95", "에어맥스 95",
     [r"에어\s*맥스\s*95|air\s*max\s*95"], 80000, 280000)
shoe("vapor-max-plus", "나이키 베이퍼맥스 플러스", "베이퍼맥스",
     [r"베이퍼\s*맥스|vapor\s*max"], 80000, 300000)
shoe("pegasus-41", "나이키 페가수스 41", "페가수스 41",
     [r"페가수스|pegasus", r"41"], 60000, 180000)
shoe("zoom-fly-5", "나이키 줌 플라이 5", "줌 플라이 5",
     [r"줌\s*플라이|zoom\s*fly", r"5"], 60000, 200000)
shoe("vaporfly-3", "나이키 베이퍼플라이 3", "베이퍼플라이 3",
     [r"베이퍼\s*플라이|vaporfly", r"3"], 150000, 400000)
shoe("adidas-gazelle", "아디다스 가젤", "아디다스 가젤",
     [r"아디다스|adidas", r"가젤|gazelle"], 60000, 220000)
shoe("adidas-superstar", "아디다스 슈퍼스타", "아디다스 슈퍼스타",
     [r"아디다스|adidas", r"슈퍼\s*스타|superstar"], 40000, 150000)
shoe("adidas-ultraboost", "아디다스 울트라부스트", "울트라부스트",
     [r"울트라\s*부스트|ultraboost"], 60000, 220000)
shoe("adidas-forum-low", "아디다스 포럼 로우", "아디다스 포럼",
     [r"아디다스|adidas", r"포럼|forum"], 40000, 150000)
shoe("yeezy-350", "아디다스 이지부스트 350", "이지 350",
     [r"이지|yeezy", r"350"], 150000, 600000)
shoe("nb-530", "뉴발란스 530", "뉴발란스 530",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"530"], 60000, 220000)
shoe("nb-9060", "뉴발란스 9060", "뉴발란스 9060",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"9060"], 80000, 260000)
shoe("nb-1906r", "뉴발란스 1906R", "뉴발란스 1906R",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"1906"], 80000, 260000)
shoe("nb-991", "뉴발란스 991", "뉴발란스 991",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"991"], 80000, 320000)
shoe("nb-990v3", "뉴발란스 990v3", "뉴발란스 990v3",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"990\s*v\s*3|990v3"], 80000, 320000)
shoe("asics-gel-kayano-30", "아식스 젤 카야노 30", "젤 카야노 30",
     [r"아식스|asics", r"카야노|kayano", r"30"], 60000, 200000)
shoe("asics-gel-nimbus-26", "아식스 젤 님버스 26", "젤 님버스 26",
     [r"아식스|asics", r"님버스|nimbus", r"26"], 80000, 240000)
shoe("asics-gt-2000", "아식스 GT-2000", "아식스 GT-2000",
     [r"아식스|asics", r"gt\s*-?\s*2000"], 50000, 170000)
shoe("asics-gel-1130", "아식스 젤 1130", "젤 1130",
     [r"아식스|asics", r"1130"], 40000, 150000)
shoe("hoka-bondi-8", "호카 본다이 8", "호카 본다이 8",
     [r"호카|hoka", r"본다이|bondi", r"8"], 80000, 250000)
shoe("hoka-speedgoat", "호카 스피드고트", "호카 스피드고트",
     [r"호카|hoka", r"스피드\s*고트|speedgoat"], 80000, 250000)
shoe("salomon-xt-quest", "살로몬 XT-QUEST", "살로몬 XT-QUEST",
     [r"살로몬|salomon", r"xt\s*-?\s*quest"], 80000, 280000)
shoe("salomon-acs-pro", "살로몬 ACS PRO", "살로몬 ACS PRO",
     [r"살로몬|salomon", r"acs"], 80000, 260000)
shoe("on-cloud-5", "온 러닝 클라우드 5", "온 클라우드 5",
     [r"온\s*러닝|on\s*running", r"클라우드|cloud", r"5"], 80000, 260000)
shoe("vans-old-skool", "반스 올드스쿨", "반스 올드스쿨",
     [r"반스|vans", r"올드\s*스쿨|old\s*skool"], 40000, 120000)
shoe("converse-chuck-70", "컨버스 척 70", "컨버스 척70",
     [r"컨버스|converse", r"척\s*70|chuck\s*70"], 40000, 130000)
shoe("dr-martin-1460", "닥터마틴 1460", "닥터마틴 1460",
     [r"닥터\s*마틴|dr\.?\s*martin", r"1460"], 70000, 220000)
shoe("dr-martin-1461", "닥터마틴 1461", "닥터마틴 1461",
     [r"닥터\s*마틴|dr\.?\s*martin", r"1461"], 60000, 200000)
shoe("golden-goose", "골든구스 스타", "골든구스",
     [r"골든\s*구스|golden\s*goose"], 150000, 500000)
shoe("balenciaga-triple-s", "발렌시아가 트리플 S", "트리플 S",
     [r"트리플\s*s|triple\s*s"], 250000, 800000)
shoe("mcqueen-oversized", "알렉산더 맥퀸 오버사이즈", "맥퀸 오버사이즈",
     [r"맥퀸|mcqueen", r"오버\s*사이즈|oversized"], 200000, 650000)
shoe("mizuno-wave-rider", "미즈노 웨이브 라이더", "미즈노 웨이브라이더",
     [r"미즈노|mizuno", r"웨이브|wave"], 40000, 150000)
shoe("nike-mercurial", "나이키 머큐리얼 축구화", "머큐리얼",
     [r"머큐리얼|mercurial"], 60000, 250000, deny=[r"풋살화만|인조잔디용"])
shoe("adidas-predator", "아디다스 프레데터 축구화", "프레데터",
     [r"프레데터|predator"], 60000, 250000)
shoe("nike-phantom", "나이키 팬텀 축구화", "나이키 팬텀",
     [r"팬텀|phantom"], 50000, 220000, deny=[r"gx\s*2|루나|가죽"])

# ==================================================================
#  패션 — 가방·지갑
# ==================================================================
bag("lv-speedy-25", "루이비통 스피디 25", "LV 스피디 25",
    [r"루이\s*비통|louis\s*vuitton|lv", r"스피디|speedy"], 600000, 2200000,
    deny=[r"30\b"], q="루이비통 스피디 25")
bag("lv-neverfull", "루이비통 네버풀", "LV 네버풀",
    [r"루이\s*비통|louis\s*vuitton|lv", r"네버\s*풀|neverfull"], 600000, 2200000,
    q="루이비통 네버풀")
bag("lv-alma-bb", "루이비통 알마 BB", "LV 알마 BB",
    [r"루이\s*비통|louis\s*vuitton|lv", r"알마|alma"], 600000, 2000000)
bag("lv-pochette-metis", "루이비통 포쉐트 메티스", "LV 메티스",
    [r"루이\s*비통|louis\s*vuitton|lv", r"메티스|metis"], 900000, 2800000)
bag("lv-onthego", "루이비통 온더고", "LV 온더고",
    [r"루이\s*비통|louis\s*vuitton|lv", r"온\s*더\s*고|on\s*the\s*go"], 1200000, 3500000)
bag("gucci-marmont", "구찌 GG 마몬트", "구찌 마몬트",
    [r"구찌|gucci", r"마몬트|marmont"], 500000, 1800000)
bag("gucci-ophidia", "구찌 오피디아", "구찌 오피디아",
    [r"구찌|gucci", r"오피디아|ophidia"], 400000, 1500000)
bag("chanel-classic-flap", "샤넬 클래식 플랩백", "샤넬 클래식",
    [r"샤넬|chanel", r"클래식|classic"], 3000000, 12000000)
bag("chanel-woc", "샤넬 WOC", "샤넬 WOC",
    [r"샤넬|chanel", r"woc|월렛\s*온\s*체인"], 1500000, 5000000)
bag("chanel-19", "샤넬 19백", "샤넬 19",
    [r"샤넬|chanel", r"19\s*백|19bag|샤넬\s*19"], 3000000, 10000000)
bag("dior-lady", "디올 레이디 디올", "레이디 디올",
    [r"디올|dior", r"레이디|lady"], 1500000, 6000000)
bag("dior-book-tote", "디올 북토트", "디올 북토트",
    [r"디올|dior", r"북\s*토트|book\s*tote"], 1000000, 3500000)
bag("dior-saddle", "디올 사들백", "디올 사들백",
    [r"디올|dior", r"사들|saddle"], 1000000, 4000000)
bag("celine-trio", "셀린느 트리오", "셀린느 트리오",
    [r"셀린느|celine", r"트리오|trio"], 600000, 2000000)
bag("celine-luggage", "셀린느 러기지", "셀린느 러기지",
    [r"셀린느|celine", r"러기지|luggage"], 700000, 2200000)
bag("celine-belt", "셀린느 벨트백", "셀린느 벨트백",
    [r"셀린느|celine", r"벨트|belt"], 700000, 2200000)
bag("prada-saffiano-tote", "프라다 사피아노 토트", "프라다 사피아노",
    [r"프라다|prada", r"사피아노|saffiano"], 400000, 1500000)
bag("balenciaga-city", "발렌시아가 시티백", "발렌시아가 시티",
    [r"발렌시아가|balenciaga", r"시티|city"], 400000, 1500000)
bag("balenciaga-hourglass", "발렌시아가 아워글래스", "발렌시아가 아워글래스",
    [r"발렌시아가|balenciaga", r"아워\s*글래스|hourglass"], 700000, 2500000)
bag("bottega-cassette", "보테가 베네타 카세트", "보테가 카세트",
    [r"보테가|bottega", r"카세트|cassette"], 800000, 3000000)
bag("bottega-jodie", "보테가 베네타 조디", "보테가 조디",
    [r"보테가|bottega", r"조디|jodie"], 700000, 2500000)
bag("goyard-saint-louis", "고야드 생루이", "고야드 생루이",
    [r"고야드|goyard", r"생\s*루이|saint\s*louis"], 800000, 2500000)
bag("fendi-baguette", "펜디 바게트", "펜디 바게트",
    [r"펜디|fendi", r"바게트|baguette"], 700000, 2500000)
bag("burberry-tote", "버버리 토트백", "버버리 토트",
    [r"버버리|burberry", r"토트|tote"], 300000, 1200000)
bag("coach-tabby", "코치 태비", "코치 태비",
    [r"코치|coach", r"태비|tabby"], 150000, 600000)
bag("mk-mercer", "마이클코어스 머서", "마이클코어스 머서",
    [r"마이클\s*코어스|michael\s*kors", r"머서|mercer"], 60000, 250000)
bag("mcm-backpack", "MCM 백팩", "MCM 백팩",
    [r"\bmcm\b", r"백팩|배낭|backpack"], 200000, 900000)
bag("hermes-garden-party", "에르메스 가든파티", "에르메스 가든파티",
    [r"에르메스|hermes|hermès", r"가든|garden"], 2500000, 8000000)
bag("longchamp-le-pliage", "롱샴 르 플리아지", "롱샴",
    [r"롱샴|longchamp"], 40000, 200000)
bag("tumi-backpack", "토미 백팩", "토미 백팩",
    [r"\btumi\b토미|토미", r"백팩|배낭|backpack"], 80000, 400000)
fash("montblanc-belt", "몽블랑 벨트", "몽블랑 벨트",
     [r"몽블랑|montblanc", r"벨트|belt"], 80000, 400000)
fash("gucci-belt", "구찌 GG 벨트", "구찌 벨트",
     [r"구찌|gucci", r"벨트|belt"], 80000, 400000)
fash("lv-belt", "루이비통 벨트", "LV 벨트",
     [r"루이\s*비통|louis\s*vuitton", r"벨트|belt"], 100000, 500000)
fash("hermes-belt", "에르메스 벨트", "에르메스 벨트",
     [r"에르메스|hermes", r"벨트|belt"], 150000, 800000)
fash("lv-wallet", "루이비통 지갑", "LV 지갑",
     [r"루이\s*비통|louis\s*vuitton", r"지갑|wallet"], 150000, 800000)
fash("gucci-wallet", "구찌 지갑", "구찌 지갑",
     [r"구찌|gucci", r"지갑|wallet"], 100000, 500000)
fash("chanel-card-wallet", "샤넬 카드지갑", "샤넬 카드지갑",
     [r"샤넬|chanel", r"카드\s*지갑|지갑|wallet"], 200000, 800000)

# ==================================================================
#  패션 — 시계
# ==================================================================
watch("rolex-submariner", "롤렉스 서브마리너", "롤렉스 서브마리너",
      [r"롤렉스|rolex", r"서브\s*마리너|submariner"], 8000000, 30000000,
      sd=[r"콤비|금통|풀\s*골드|다이아"])
watch("rolex-datejust", "롤렉스 데이저스트", "롤렉스 데이저스트",
      [r"롤렉스|rolex", r"데이\s*저스트|datejust"], 7000000, 25000000)
watch("rolex-explorer", "롤렉스 익스플로러", "롤렉스 익스플로러",
      [r"롤렉스|rolex", r"익스플로러|explorer"], 6000000, 20000000)
watch("rolex-gmt-master2", "롤렉스 GMT 마스터 II", "롤렉스 GMT",
      [r"롤렉스|rolex", r"gmt"], 10000000, 35000000)
watch("omega-speedmaster", "오메가 스피드마스터", "오메가 스피드마스터",
      [r"오메가|omega", r"스피드\s*마스터|speedmaster"], 3000000, 12000000)
watch("omega-seamaster-300", "오메가 씨마스터 300", "오메가 씨마스터 300",
      [r"오메가|omega", r"씨\s*마스터|seamaster", r"300"], 3000000, 10000000)
watch("omega-aqua-terra", "오메가 아쿠아테라", "오메가 아쿠아테라",
      [r"오메가|omega", r"아쿠아\s*테라|aqua\s*terra"], 2500000, 9000000)
watch("tag-heuer-carrera", "태그호이어 까레라", "태그호이어 까레라",
      [r"태그\s*호이어|tag\s*heuer", r"까레라|carrera"], 1500000, 6000000)
watch("tissot-prx", "티쏘 PRX", "티쏘 PRX",
      [r"티쏘|tissot", r"prx"], 300000, 900000)
watch("tissot-le-locle", "티쏘 르 로크", "티쏘 르로크",
      [r"티쏘|tissot", r"르\s*로크|le\s*locle"], 250000, 800000)
watch("hamilton-khaki-field", "해밀턴 카키 필드", "해밀턴 카키",
      [r"해밀턴|hamilton", r"카키|khaki"], 250000, 800000)
watch("oris-aquis", "오리스 아퀴스", "오리스 아퀴스",
      [r"오리스|oris", r"아퀴스|aquis"], 700000, 2000000)
watch("seiko-5", "세이코 5", "세이코5",
      [r"세이코|seiko", r"\b5\b|에스케이엑스|srpd|srpe"], 80000, 300000)
watch("casio-dw5600", "카시오 지샥 DW-5600", "지샥 DW-5600",
      [r"지샥|g-?shock", r"dw\s*-?\s*5600"], 40000, 150000)
watch("gshock-gmw-b5000", "카시오 지샥 GMW-B5000", "지샥 GMW-B5000",
      [r"지샥|g-?shock", r"b5000"], 250000, 800000)
watch("iwc-portugieser", "IWC 포르토기제", "IWC 포르토기제",
      [r"\biwc\b", r"포르토|portug"], 4000000, 12000000)
watch("breitling-superocean", "브라이틀링 슈퍼오션", "브라이틀링",
      [r"브라이틀링|breitling", r"슈퍼\s*오션|superocean"], 2000000, 7000000)
watch("panerai-luminor", "파네라이 루미노르", "파네라이",
      [r"파네라이|panerai", r"루미노르|luminor"], 4000000, 10000000)
watch("cartier-santos", "카르티에 산토스", "카르티에 산토스",
      [r"카르티에|cartier", r"산토스|santos"], 4000000, 12000000)
watch("tudor-black-bay", "튜더 블랙베이", "튜더 블랙베이",
      [r"튜더|tudor", r"블랙\s*베이|black\s*bay"], 2500000, 7000000)
watch("longines-hydroconquest", "롱진스 하이드로콘퀘스트", "롱진스 하이드로",
      [r"롱진스|longines", r"하이드로|hydro"], 800000, 2500000)
watch("mido-baroncelli", "미도 바론첼리", "미도 바론첼리",
      [r"미도|mido", r"바론첼리|baroncelli"], 300000, 900000)

# ==================================================================
#  패션 — 아우터·의류·잠화
# ==================================================================
fash("patagonia-retro-x", "파타고니아 레트로 X 플리스", "파타고니아 레트로X",
     [r"파타고니아|patagonia", r"레트로\s*x|retro\s*x"], 150000, 550000,
     deny=[r"키즈|아동|유아"])
fash("patagonia-down-sweater", "파타고니아 다운 스웨터", "파타고니아 다운",
     [r"파타고니아|patagonia", r"다운\s*스웨터|down\s*sweater"], 100000, 400000)
fash("tnf-goretex-jacket", "노스페이스 고어텍스 자켓", "노스페이스 고어텍스",
     [r"노스\s*페이스|north\s*face|tnf", r"고어\s*텍스|gore-?tex"], 100000, 450000)
fash("arcteryx-gamma-lt", "아크테릭스 감마 LT", "아크테릭스 감마 LT",
     [r"아크테릭스|arcteryx|arc.?teryx", r"감마|gamma"], 200000, 700000)
fash("arcteryx-thorium", "아크테릭스 토리움", "아크테릭스 토리움",
     [r"아크테릭스|arcteryx|arc.?teryx", r"토리움|thorium"], 250000, 800000)
fash("moncler-maya", "몽클레르 마야", "몽클레르 마야",
     [r"몽클레르|moncler", r"마야|maya"], 1000000, 3000000)
fash("moncler-bady", "몽클레르 바디", "몽클레르 바디",
     [r"몽클레르|moncler", r"바디|bady"], 900000, 2500000)
fash("canada-goose-parka", "캐나다구스 파카", "캐나다구스 파카",
     [r"캐나다\s*구스|canada\s*goose"], 700000, 2000000)
fash("canada-goose-langford", "캐나다구스 랭포드", "캐나다구스 랭포드",
     [r"캐나다\s*구스|canada\s*goose", r"랭포드|langford"], 600000, 1800000)
fash("discovery-padding", "디스커버리 익스페디션 패딩", "디스커버리 패딩",
     [r"디스커버리|discovery", r"패딩|다운|구스"], 80000, 350000)
fash("natgeo-padding", "내셔널지오그래픽 패딩", "내셔널지오그래픽 패딩",
     [r"내셔널\s*지오|national\s*geographic|내셔널지오그래픽", r"패딩|다운|구스"], 80000, 350000)
fash("polo-cable-knit", "폴로 랄프로렌 케이블 니트", "폴로 니트",
     [r"폴로|polo", r"니트|knit|스웨터"], 50000, 250000)
fash("tombrown-hoodie", "톰브라운 후디", "톰브라운 후디",
     [r"톰\s*브라운|thom\s*browne", r"후디|후드|hoodie"], 200000, 800000)
fash("stone-island-sweatshirt", "스톤아일랜드 맨투맨", "스톤아일랜드 맨투맨",
     [r"스톤\s*아일랜드|stone\s*island"], 200000, 700000)
fash("supreme-box-logo", "슈프림 박스로고 후디", "슈프림 박스로고",
     [r"슈프림|supreme", r"박스\s*로고|box\s*logo"], 200000, 900000)
fash("stussy-hoodie", "스투시 후디", "스투시 후디",
     [r"스투시|stussy|stüssy", r"후디|후드|hoodie"], 70000, 300000)
fash("ami-sweater", "아미 스웨터", "아미 스웨터",
     [r"아미\s|ami\s*paris|아미파리", r"스웨터|니트|맨투맨"], 80000, 300000)
fash("burberry-trench", "버버리 트렌치코트", "버버리 트렌치",
     [r"버버리|burberry", r"트렌치|trench"], 300000, 1200000)
fash("maxmara-coat", "막스마라 코트", "막스마라 코트",
     [r"막스\s*마라|max\s*mara"], 150000, 700000)
fash("woolrich-parka", "울리치 아틱 파카", "울리치 파카",
     [r"울리치|woolrich"], 200000, 700000)
fash("northface-nupsi-vest", "노스페이스 눕시 조끼", "노스페이스 눕시 조끼",
     [r"노스\s*페이스|north\s*face", r"눕시|nuptse", r"조끼|베스트|vest"], 100000, 400000)
fash("gentle-monster-sunglasses", "젠틀몬스터 선글라스", "젠틀몬스터 선글라스",
     [r"젠틀\s*몬스터|gentle\s*monster"], 80000, 350000)
fash("rayban-sunglasses", "레이밴 선글라스", "레이밴 선글라스",
     [r"레이\s*밴|ray-?ban"], 50000, 250000)
fash("oakley-sunglasses", "오클리 선글라스", "오클리 선글라스",
     [r"오클리|oakley"], 50000, 250000)
fash("gucci-sunglasses", "구찌 선글라스", "구찌 선글라스",
     [r"구찌|gucci", r"선글라스|안경"], 100000, 450000)
fash("prada-sunglasses", "프라다 선글라스", "프라다 선글라스",
     [r"프라다|prada", r"선글라스|안경"], 100000, 450000)
fash("tomford-sunglasses", "톰포드 선글라스", "톰포드 선글라스",
     [r"톰\s*포드|tom\s*ford", r"선글라스|안경"], 120000, 500000)
fash("dior-sunglasses", "디올 선글라스", "디올 선글라스",
     [r"디올|dior", r"선글라스|안경"], 120000, 500000)
fash("chanel-sunglasses", "샤넬 선글라스", "샤넬 선글라스",
     [r"샤넬|chanel", r"선글라스|안경"], 150000, 600000)
fash("tiffany-bracelet", "티파니 팔찌", "티파니 팔찌",
     [r"티파니|tiffany", r"팔찌|bracelet"], 100000, 600000)
fash("cartier-love-bracelet", "카르티에 러브 팔찌", "카르티에 러브",
     [r"카르티에|cartier", r"러브|love"], 1500000, 6000000)

# ==================================================================
#  스포츠 — 골프
# ==================================================================
golf("titleist-gt3-driver", "타이틀리스트 GT3 드라이버", "타이틀리스트 GT3",
     [r"타이틀리스트|titleist", r"gt\s*-?\s*3"], 500000, 1100000)
golf("titleist-gt2-driver", "타이틀리스트 GT2 드라이버", "타이틀리스트 GT2",
     [r"타이틀리스트|titleist", r"gt\s*-?\s*2"], 450000, 1000000)
golf("callaway-paradym-driver", "캘러웨이 패러다임 드라이버", "캘러웨이 패러다임",
     [r"캘러웨이|callaway", r"패러다임|paradym"], 250000, 800000)
golf("callaway-elyte-driver", "캘러웨이 엘리트 드라이버", "캘러웨이 엘리트",
     [r"캘러웨이|callaway", r"엘리트|elyte"], 400000, 1000000)
golf("callaway-apex-irons", "캘러웨이 에이펙스 아이언", "캘러웨이 에이펙스",
     [r"캘러웨이|callaway", r"에이펙스|apex", r"아이언|iron"], 400000, 1400000)
golf("taylormade-qi35-driver", "테일러메이드 Qi35 드라이버", "테일러메이드 Qi35",
     [r"테일러\s*메이드|taylormade", r"qi\s*-?\s*35"], 450000, 1000000)
golf("taylormade-p770-irons", "테일러메이드 P770 아이언", "테일러메이드 P770",
     [r"테일러\s*메이드|taylormade", r"p\s*-?\s*770"], 500000, 1500000)
golf("taylormade-spider-putter", "테일러메이드 스파이더 퍼터", "스파이더 퍼터",
     [r"스파이더|spider"], 120000, 450000)
golf("ping-g440-driver", "핑 G440 드라이버", "핑 G440",
     [r"핑\b|ping", r"g\s*-?\s*440"], 400000, 1000000)
golf("ping-g430-hybrid", "핑 G430 유틸리티", "핑 G430 유틸",
     [r"핑\b|ping", r"g\s*-?\s*430", r"유틸|하이브리드|utility"], 120000, 400000)
golf("cobra-ltdx-driver", "코브라 LTDx 드라이버", "코브라 LTDx",
     [r"코브라|cobra", r"ltdx|ltd\s*x"], 150000, 500000)
golf("cobra-darkspeed-driver", "코브라 다크스피드 드라이버", "코브라 다크스피드",
     [r"코브라|cobra", r"다크\s*스피드|dark\s*speed"], 250000, 700000)
golf("mizuno-jpx923-forged", "미즈노 JPX 923 포지드 아이언", "미즈노 JPX923",
     [r"미즈노|mizuno", r"jpx\s*-?\s*923|jpx923"], 500000, 1500000)
golf("titleist-t200-irons", "타이틀리스트 T200 아이언", "타이틀리스트 T200",
     [r"타이틀리스트|titleist", r"t\s*-?\s*200"], 500000, 1600000)
golf("titleist-t150-irons", "타이틀리스트 T150 아이언", "타이틀리스트 T150",
     [r"타이틀리스트|titleist", r"t\s*-?\s*150"], 600000, 1800000)
golf("scotty-cameron-newport", "스카티 카메론 뉴포트 퍼터", "스카티 뉴포트",
     [r"스카티|scotty", r"뉴\s*포트|newport"], 250000, 1200000)
golf("odyssey-whitehot-putter", "오디세이 화이트핫 퍼터", "오디세이 퍼터",
     [r"오디세이|odyssey"], 80000, 350000)
golf("cleveland-rtx-wedge", "클리브랜드 RTX 웨지", "클리브랜드 RTX",
     [r"클리브랜드|cleveland", r"rtx"], 60000, 250000)
golf("callaway-jaws-wedge", "캘러웨이 조스 웨지", "캘러웨이 조스",
     [r"캘러웨이|callaway", r"조스|jaws"], 60000, 250000)
golf("bushnell-pro-x3", "부시넬 프로 X3 거리측정기", "부시넬 프로 X3",
     [r"부시넬|bushnell", r"프로\s*x3|pro\s*x3"], 250000, 700000)
golf("voicecaddie-l6", "보이스캐디 L6 거리측정기", "보이스캐디 L6",
     [r"보이스\s*캐디|voice\s*caddie", r"\bl6\b"], 80000, 300000)
golf("golfbuddy-aim", "골프버디 에임 거리측정기", "골프버디 에임",
     [r"골프\s*버디|golf\s*buddy"], 60000, 250000)
golf("titleist-stand-bag", "타이틀리스트 스탠드백", "타이틀리스트 스탠드백",
     [r"타이틀리스트|titleist", r"스탠드\s*백|스탠드백|캐디백"], 60000, 300000)
golf("ping-cart-bag", "핑 캐디백", "핑 캐디백",
     [r"핑\b|ping", r"캐디\s*백|스탠드백"], 60000, 300000)
golf("ecco-golf-shoes", "에코 골프화", "에코 골프화",
     [r"에코|ecco", r"골프화"], 60000, 250000)

# ==================================================================
#  스포츠 — 캠핑·아웃도어
# ==================================================================
camp("snowpeak-igt-table", "스노우피크 IGT 테이블", "스노우피크 IGT",
     [r"스노우\s*피크|snow\s*peak|snowpeak", r"igt"], 200000, 700000)
camp("snowpeak-lantern", "스노우피크 랜턴", "스노우피크 랜턴",
     [r"스노우\s*피크|snow\s*peak|snowpeak", r"랜턴|lantern"], 80000, 350000)
camp("snowpeak-chair", "스노우피크 체어", "스노우피크 체어",
     [r"스노우\s*피크|snow\s*peak|snowpeak", r"체어|의자|chair"], 80000, 350000)
camp("snowpeak-burner", "스노우피크 가스버너", "스노우피크 버너",
     [r"스노우\s*피크|snow\s*peak|snowpeak", r"버너|burner|스토브"], 60000, 300000)
camp("helinox-table-one", "헬리녹스 테이블원", "헬리녹스 테이블원",
     [r"헬리녹스|helinox", r"테이블\s*원|table\s*one"], 100000, 350000)
camp("helinox-tactical-chair", "헬리녹스 택티컬 체어", "헬리녹스 택티컬",
     [r"헬리녹스|helinox", r"택티컬|tactical"], 150000, 450000)
camp("coleman-dual-fuel", "콜맨 듀얼퓨얼 스토브", "콜맨 듀얼퓨얼",
     [r"콜맨|coleman", r"듀얼\s*퓨얼|dual\s*fuel"], 80000, 300000)
camp("coleman-tent", "콜맨 텐트", "콜맨 텐트",
     [r"콜맨|coleman", r"텐트|tent"], 60000, 500000)
camp("kzm-tent", "KZM 텐트", "KZM 텐트",
     [r"\bkzm\b|케이지엠", r"텐트|tent"], 100000, 800000)
camp("kovea-tent", "코베아 텐트", "코베아 텐트",
     [r"코베아|kovea", r"텐트|tent"], 80000, 600000)
camp("kovea-burner", "코베아 가스버너", "코베아 버너",
     [r"코베아|kovea", r"버너|스토브"], 40000, 200000)
camp("nordisk-tent", "노르디스크 텐트", "노르디스크",
     [r"노르\s*디스크|nordisk"], 300000, 2000000)
camp("msr-hubba", "MSR 허바 허바 텐트", "MSR 허바",
     [r"\bmsr\b", r"허바|hubba"], 150000, 700000)
camp("goalzero-lighthouse", "골제로 라이트하우스", "골제로",
     [r"골\s*제로|goal\s*zero"], 80000, 300000)
camp("petzl-headlamp", "펫츠 헤드랜턴", "펫츠 헤드랜턴",
     [r"펫츠|petzl"], 40000, 200000)
camp("lumina-lantern", "루메나 랜턴", "루메나",
     [r"루메나|lumena"], 40000, 200000)
camp("campingmoon-burner", "캠핑문 버너", "캠핑문",
     [r"캠핑\s*문|camping\s*moon"], 40000, 250000)
camp("snowpeak-fireplace", "스노우피크 화로대", "스노우피크 화로",
     [r"스노우\s*피크|snow\s*peak|snowpeak", r"화로|fireplace|불멍"], 100000, 500000)
camp("uni-flame-firepit", "유니플레임 화로대", "유니플레임",
     [r"유니\s*플레임|uni\s*flame"], 80000, 350000)
camp("thermarest-mattress", "써모레스트 매트리스", "써모레스트",
     [r"써모\s*레스트|therm\s*a\s*rest|thermarest"], 60000, 300000)
camp("sleeping-bag", "캠핑 침낭", "침낭",
     [r"침낭|sleeping\s*bag"], 40000, 400000, deny=[r"아동|유아|키즈|커버만"])
camp("roostick-tarp", "루스틱 타프", "루스틱",
     [r"루스틱|roostic"], 80000, 400000)
camp("car-camping-table", "캠핑 테이블", "캠핑 테이블",
     [r"캠핑\s*테이블|camping\s*table"], 40000, 300000,
     deny=[r"igt|스노우피크|헬리녹스|커버|가방"])
camp("camping-chair-general", "캠핑 의자", "캠핑 의자",
     [r"캠핑\s*의자|캠핑\s*체어"], 40000, 300000,
     deny=[r"헬리녹스|스노우피크|콜맨|커버|로우체어만"])
camp("camping-cookware", "캠핑 쿠커·냄비 세트", "캠핑 쿠커",
     [r"캠핑\s*(쿠커|냄비|코펠)|쿠커세트|코펠"], 40000, 300000)
camp("camping-cooler-general", "캠핑 아이스박스", "아이스박스",
     [r"아이스\s*박스|아이스박스|쿨러"], 40000, 350000,
     deny=[r"콜맨|coleman|예티|yeti|보온병|텀블러"])
camp("kickstand-tarp", "캠핑 타프", "캠핑 타프",
     [r"타프|tarp"], 40000, 400000, deny=[r"스노우피크|루스틱|플라이만|폴대만"])

# ==================================================================
#  스포츠 — 자전거·킥보드·헬스·라켓·낚시
# ==================================================================
bike("cannondale-quick", "캐논데일 퀵 로드바이크", "캐논데일 퀵",
     [r"캐논\s*데일|cannondale", r"퀵|quick"], 400000, 1600000)
bike("merida-scultura", "메리다 스컬트라", "메리다 스컬트라",
     [r"메리다|merida", r"스컬트라|scultura"], 500000, 1800000)
bike("chelo-road", "첼로 로드 자전거", "첼로 로드",
     [r"첼로|chelo", r"로드|road"], 300000, 1200000)
bike("alton-electric", "알톤 전기자전거", "알톤 전기자전거",
     [r"알톤|alton", r"전기|전동|pas"], 400000, 1500000)
bike("samchuly-electric", "삼천리 전기자전거", "삼천리 전기자전거",
     [r"삼천리|samchuly", r"전기|전동|pas|팬더"], 400000, 1600000)
bike("xiomi-electric-bike", "샤오미 전기자전거", "샤오미 전기자전거",
     [r"샤오미|xiaomi|미지아", r"전기\s*자전거|전동\s*자전거"], 400000, 1300000)
bike("bianchi-road", "비앙키 로드바이크", "비앙키",
     [r"비앙키|bianchi"], 600000, 3000000)
bike("giant-escape", "자이언트 에스케이프", "자이언트 에스케이프",
     [r"자이언트|giant", r"에스케이프|escape"], 200000, 800000)
bike("trek-domane", "트렉 도마네", "트렉 도마네",
     [r"트렉|trek", r"도마네|domane"], 600000, 2500000)
bike("specialized-tarmac", "스페셜라이즈드 타막", "스페셜라이즈드 타막",
     [r"스페셜라이즈드|specialized", r"타막|tarmac"], 1000000, 4000000)
bike("trek-marlin", "트렉 말린 MTB", "트렉 말린",
     [r"트렉|trek", r"말린|marlin"], 250000, 900000)
bike("giant-atx", "자이언트 ATX MTB", "자이언트 ATX",
     [r"자이언트|giant", r"\batx\b"], 150000, 600000)
bike("xiaomi-scooter-3", "샤오미 전동킥보드 3", "샤오미 킥보드3",
     [r"샤오미|xiaomi", r"킥\s*보드|스쿠터|scooter"], 150000, 500000,
     deny=[r"미\s*365|m365|프로\s*2|pro\s*2|4\s*프로|4lite"])
bike("xiaomi-scooter-4-pro", "샤오미 전동킥보드 4 프로", "샤오미 킥보드4 프로",
     [r"샤오미|xiaomi", r"4\s*프로|4\s*pro|4pro"], 300000, 800000)
bike("segway-kick", "세그웨이 전동킥보드", "세그웨이 킥보드",
     [r"세그웨이|segway", r"킥\s*보드|스쿠터|scooter"], 200000, 700000)
bike("ninebot-f-series", "나인봇 F 시리즈 킥보드", "나인봇 F",
     [r"나인봇|ninebot", r"\bf\s*-?\s*[234]0|f시리즈"], 250000, 800000)
sport("treadmill", "러닝머신", "러닝머신",
      [r"러닝\s*머신|트레드밀|treadmill"], 200000, 2000000,
      deny=[r"벨트만|모터만|부품"])
sport("spinning-bike", "실내자전거", "실내자전거",
      [r"실내\s*자전거|스피닝|spinning"], 80000, 600000)
sport("rowing-machine", "로잉머신", "로잉머신",
      [r"로잉\s*머신|rowing"], 200000, 1500000)
sport("home-gym-multi", "홈짐 멀티짐", "멀티짐",
      [r"멀티\s*짐|멀티짐|홈짐"], 150000, 1500000)
sport("kettlebell-set", "케틀벨 세트", "케틀벨",
      [r"케틀\s*벨|kettlebell"], 40000, 300000)
sport("dumbbell-set", "덤벨 세트", "덤벨 세트",
      [r"덤벨|dumbbell", r"세트|set|한쌍|페어"], 40000, 300000)
sport("tennis-wilson-clash", "윌슨 클래시 100 테니스 라켓", "윌슨 클래시",
      [r"윌슨|wilson", r"클래시|clash"], 80000, 350000)
sport("tennis-wilson-blade", "윌슨 블레이드 98 테니스 라켓", "윌슨 블레이드",
      [r"윌슨|wilson", r"블레이드|blade"], 100000, 350000)
sport("tennis-babolat-puredrive", "바볼랫 퓨어드라이브", "퓨어드라이브",
      [r"바볼랫|babolat", r"퓨어\s*드라이브|pure\s*drive"], 80000, 350000)
sport("tennis-yonex-ezone", "요넥스 이존 테니스 라켓", "요넥스 이존",
      [r"요넥스|yonex", r"이존|ezone"], 80000, 350000)
sport("tennis-head-speed", "헤드 스피드 테니스 라켓", "헤드 스피드",
      [r"헤드\b|head", r"스피드\s*(mp|pro|mpl)|speed\s*mp"], 80000, 350000)
sport("badminton-arcsaber", "요넥스 아크세이버 배드민턴", "아크세이버",
      [r"요넥스|yonex", r"아크\s*세이버|arcsaber"], 80000, 350000)
sport("badminton-nanoray", "요넥스 나노레이 배드민턴", "나노레이",
      [r"요넥스|yonex", r"나노\s*레이|nanoray"], 80000, 300000)
sport("badminton-astrox", "요넥스 아스트록스 배드민턴", "아스트록스",
      [r"요넥스|yonex", r"아스트록스|astrox"], 80000, 350000)
sport("fishing-reel-shimano", "시마노 낚시릴", "시마노 릴",
      [r"시마노|shimano", r"릴|reel"], 60000, 700000)
sport("fishing-reel-daiwa", "다이와 낚시릴", "다이와 릴",
      [r"다이와|daiwa", r"릴|reel"], 60000, 700000)
sport("fishing-rod", "바다 낚시대", "낚시대",
      [r"낚시대|로드\s*낚시|바다\s*낚시"], 40000, 600000,
      deny=[r"릴만|가방만|케이스만|찌만"])
sport("hiking-boots-salomon", "살로몬 등산화", "살로몬 등산화",
      [r"살로몬|salomon", r"등산화|트레킹"], 60000, 300000)
sport("hiking-boots-laspo", "라스포르티바 등산화", "라스포르티바",
      [r"라스포르티바|la\s*sportiva", r"등산화|트레킹|부트"], 80000, 400000)
sport("hiking-backpack-osprey", "오스프리 등산 배낭", "오스프리",
      [r"오스프리|osprey"], 60000, 400000)
sport("hiking-backpack-gregory", "그레고리 등산 배낭", "그레고리",
      [r"그레고리|gregory"], 60000, 400000)
sport("hiking-pole-bd", "블랙다이아몬드 등산스틱", "블랙다이아몬드 스틱",
      [r"블랙\s*다이아몬드|black\s*diamond", r"스틱|폴|pole"], 40000, 250000)
sport("snowboard-deck", "스노보드 데크", "스노보드 데크",
      [r"스노\s*보드|snowboard"], 150000, 1000000, deny=[r"바인딩만|부츠만|가방만"])
sport("ski-boots", "스키 부츠", "스키 부츠",
      [r"스키\s*부츠|ski\s*boot"], 80000, 500000)
sport("climbing-shoes", "암벽화", "암벽화",
      [r"암벽화|클라이밍\s*화|climbing\s*shoe"], 50000, 250000)

# ==================================================================
#  취미 — 유아·육아
# ==================================================================
hobby("stroller-rian-solo", "리안 솔로 유모차", "리안 솔로",
      [r"리안|rian", r"솔로|solo"], 200000, 800000, deny=[r"그램|gram|디럭스|뉴본"])
hobby("stroller-rian-deluxe", "리안 디럭스 유모차", "리안 디럭스",
      [r"리안|rian", r"디럭스|deluxe"], 250000, 900000)
hobby("stroller-oyster", "오이스터 유모차", "오이스터",
      [r"오이스터|oyster"], 300000, 1200000, deny=[r"컵홀더|커버|범퍼"])
hobby("stroller-maclaren", "맥클린 유모차", "맥클린",
      [r"맥클린|maclaren"], 150000, 600000)
hobby("stroller-joie", "조이 유모차", "조이 유모차",
      [r"조이\b|joie", r"유모차|stroller"], 150000, 700000,
      deny=[r"카시트|아이유"])
hobby("stroller-silvercross", "실버크로스 유모차", "실버크로스",
      [r"실버\s*크로스|silver\s*cross"], 300000, 1200000)
hobby("carseat-daiichi", "다이치 카시트", "다이치 카시트",
      [r"다이치|daiichi", r"카시트|카\s*시트"], 100000, 500000)
hobby("carseat-britax", "브라이택스 카시트", "브라이택스",
      [r"브라이\s*택스|britax", r"카시트|카\s*시트"], 150000, 600000)
hobby("carseat-fedora", "페도라 카시트", "페도라 카시트",
      [r"페도라|fedora", r"카시트|카\s*시트"], 80000, 400000)
hobby("carseat-joie", "조이 카시트", "조이 카시트",
      [r"조이\b|joie", r"카시트|카\s*시트"], 100000, 500000)
hobby("carrier-ergobaby", "에르고베이비 아기띠", "에르고베이비",
      [r"에르고\s*베이비|ergobaby"], 60000, 300000)
hobby("carrier-pognae", "포그내 아기띠", "포그내",
      [r"포그내|pognae"], 60000, 350000)
hobby("sterilizer-ufang", "유팡 젖병소독기", "유팡",
      [r"유팡|ufang"], 60000, 300000)
hobby("sterilizer-spectra", "스펙트라 젖병소독기", "스펙트라 소독기",
      [r"스펙트라|spectra", r"소독기"], 60000, 300000)
hobby("formula-pot", "분유포트", "분유포트",
      [r"분유\s*포트|분유포트"], 40000, 200000)
hobby("high-chair-joie", "조이 하이체어", "조이 하이체어",
      [r"조이\b|joie", r"하이\s*체어|하이체어"], 80000, 350000)
hobby("baby-crib", "아기 침대", "아기침대",
      [r"아기\s*침대|유아\s*침대|범퍼\s*침대"], 80000, 600000,
      deny=[r"매트리스만|커버만|가드만"])
hobby("baby-bottle-set", "젖병 세트", "젖병 세트",
      [r"젖병", r"세트|set"], 40000, 200000, deny=[r"소독기|세정"])
hobby("baby-playmat", "아기 놀이매트", "아기 놀이매트",
      [r"놀이\s*매트|플레이\s*매트|play\s*mat"], 40000, 250000)
hobby("stroller-wagon", "유아 웨건", "유아 웨건",
      [r"웨건|wagon", r"유아|아기|키즈"], 200000, 900000)

# ==================================================================
#  취미 — 악기·음악 장비
# ==================================================================
hobby("yamaha-p45", "야마하 P-45 디지털피아노", "야마하 P-45",
      [r"야마하|yamaha", r"p\s*-?\s*45\b"], 250000, 700000)
hobby("yamaha-p145", "야마하 P-145 디지털피아노", "야마하 P-145",
      [r"야마하|yamaha", r"p\s*-?\s*145"], 350000, 800000)
hobby("casio-pxs1100", "카시오 PX-S1100", "카시오 PX-S1100",
      [r"카시오|casio", r"px\s*-?\s*s1100|s1100"], 400000, 1000000)
hobby("casio-cdps110", "카시오 CDP-S110", "카시오 CDP-S110",
      [r"카시오|casio", r"cdp\s*-?\s*s110"], 250000, 600000)
hobby("roland-fp10", "롤랜드 FP-10", "롤랜드 FP-10",
      [r"롤랜드|roland", r"fp\s*-?\s*10\b"], 300000, 800000)
hobby("korg-b2", "코르그 B2 디지털피아노", "코르그 B2",
      [r"코르그|korg", r"\bb2\b"], 300000, 800000)
hobby("roland-jdxi", "롤랜드 JD-Xi 신디사이저", "롤랜드 JD-Xi",
      [r"롤랜드|roland", r"jd\s*-?\s*xi"], 300000, 800000)
hobby("korg-minilogue", "코르그 미니로그 신디사이저", "미니로그",
      [r"코르그|korg", r"미니\s*로그|minilogue"], 400000, 1000000)
hobby("yamaha-mx61", "야마하 MX61 신디사이저", "야마하 MX61",
      [r"야마하|yamaha", r"mx\s*-?\s*61"], 350000, 900000)
hobby("gibson-lespaul", "깁슨 레스폴", "깁슨 레스폴",
      [r"깁슨|gibson", r"레스\s*폴|les\s*paul"], 1500000, 6000000)
hobby("squier-strat", "스콰이어 스트라토캐스터", "스콰이어 스트랫",
      [r"스콰이어|squier", r"스트라토|strat"], 200000, 800000)
hobby("ibanez-rg", "아이바네즈 RG 일렉기타", "아이바네즈 RG",
      [r"아이바네즈|ibanez", r"\brg\b"], 300000, 1500000)
hobby("boss-katana", "보스 카타나 기타앰프", "보스 카타나",
      [r"보스|boss", r"카타나|katana"], 150000, 600000)
hobby("fender-champion", "펜더 챔피언 앰프", "펜더 챔피언",
      [r"펜더|fender", r"챔피언|champion"], 100000, 400000)
hobby("roland-td1k", "롤랜드 TD-1K 전자드럼", "롤랜드 TD-1K",
      [r"롤랜드|roland", r"td\s*-?\s*1\s*k?"], 250000, 700000)
hobby("roland-td17", "롤랜드 TD-17 전자드럼", "롤랜드 TD-17",
      [r"롤랜드|roland", r"td\s*-?\s*17"], 600000, 1500000)
hobby("yamaha-dtx", "야마하 DTX 전자드럼", "야마하 DTX",
      [r"야마하|yamaha", r"dtx"], 300000, 1000000)
hobby("focusrite-scarlett-2i2", "포커스라이트 스칼렛 2i2", "스칼렛 2i2",
      [r"포커스\s*라이트|focusrite", r"2i2"], 100000, 300000)
hobby("focusrite-scarlett-solo", "포커스라이트 스칼렛 솔로", "스칼렛 솔로",
      [r"포커스\s*라이트|focusrite", r"솔로|solo"], 60000, 200000)
hobby("uad-volt", "UAD 볼트 오디오인터페이스", "UAD 볼트",
      [r"\buad\b|유에이디", r"볼트|volt"], 150000, 400000)
hobby("shure-sm7b", "슈어 SM7B 마이크", "슈어 SM7B",
      [r"슈어|shure", r"sm\s*-?\s*7b"], 250000, 600000)
hobby("shure-sm58", "슈어 SM58 마이크", "슈어 SM58",
      [r"슈어|shure", r"sm\s*-?\s*58"], 80000, 250000)
hobby("rode-nt1", "로드 NT1 마이크", "로드 NT1",
      [r"로드\b|rode", r"nt\s*-?\s*1\b|nt1"], 150000, 500000)
hobby("arturia-minilab", "아튜리아 미니랩", "아튜리아 미니랩",
      [r"아튜리아|arturia", r"미니\s*랩|minilab"], 100000, 300000)
hobby("novation-launchkey", "노베이션 런치키", "노베이션 런치키",
      [r"노베이션|novation", r"런치\s*키|launchkey"], 100000, 350000)
hobby("fender-acoustic", "펜더 어쿠스틱기타", "펜더 어쿠스틱",
      [r"펜더|fender", r"어쿠스틱|acoustic|cd-?\d+"], 150000, 800000)
hobby("epiphone-lespaul", "에피폰 레스폴", "에피폰 레스폴",
      [r"에피폰|epiphone", r"레스\s*폴|les\s*paul"], 300000, 1200000)
hobby("tama-drum", "타마 드럼세트", "타마 드럼",
      [r"타마|tama", r"드럼|drum"], 500000, 2500000)

# ==================================================================
#  취미 — 공구·프린터·펫·기타
# ==================================================================
hobby("bosch-impact", "보쉬 임팩트 드라이버", "보쉬 임팩트",
      [r"보쉬|bosch", r"임팩|impact"], 80000, 350000, deny=[r"비트만|배터리만|충전기만"])
hobby("makita-impact", "마끼다 임팩트 드라이버", "마끼다 임팩트",
      [r"마끼다|makita", r"임팩|impact"], 80000, 350000, deny=[r"비트만|배터리만|충전기만"])
hobby("dewalt-impact", "디월트 임팩트 드라이버", "디월트 임팩트",
      [r"디월트|dewalt", r"임팩|impact"], 100000, 400000, deny=[r"비트만|배터리만|충전기만"])
hobby("milwaukee-impact", "밀워키 임팩트 드라이버", "밀워키 임팩트",
      [r"밀워키|milwaukee", r"임팩|impact"], 120000, 450000, deny=[r"비트만|배터리만|충전기만"])
hobby("bosch-drill", "보쉬 전동드릴", "보쉬 드릴",
      [r"보쉬|bosch", r"드릴|drill"], 60000, 300000, deny=[r"비트만|배터리만"])
hobby("tool-set", "전동공구 세트", "공구세트",
      [r"공구\s*세트|공구세트|tool\s*set"], 60000, 500000)
hobby("ender3-3dprinter", "엔더3 3D프린터", "엔더3",
      [r"엔더\s*3|ender\s*3"], 100000, 400000)
hobby("prusa-3dprinter", "프루사 3D프린터", "프루사",
      [r"프루사|prusa"], 300000, 1500000)
hobby("lego-eiffel", "레고 에펠탑 10307", "레고 에펠탑",
      [r"레고|lego", r"에펠|eiffel"], 200000, 800000)
hobby("lego-titanic", "레고 타이타닉 10294", "레고 타이타닉",
      [r"레고|lego", r"타이타닉|titanic"], 300000, 1000000)
hobby("lego-falcon", "레고 밀레니엄 팔콘 75192", "레고 팔콘",
      [r"레고|lego", r"팔콘|falcon"], 400000, 1500000)
hobby("lego-technic", "레고 테크닉", "레고 테크닉",
      [r"레고|lego", r"테크닉\s*시리즈|technic"], 80000, 800000)
hobby("petkit-feeder", "펫킷 자동급식기", "펫킷 급식기",
      [r"펫킷|petkit", r"급식기|feeder"], 40000, 200000)
hobby("cat-tree", "캣타워", "캣타워",
      [r"캣\s*타워|cat\s*tower"], 40000, 300000)
hobby("dog-crate", "강아지 케이지", "강아지 케이지",
      [r"강아지\s*케이지|애견\s*케이지|독\s*케이지"], 40000, 250000)
hobby("boardgame-catan", "보드게임 카탄", "카탄",
      [r"카탄|catan"], 40000, 120000)
hobby("boardgame-splendor", "보드게임 스플렌더", "스플렌더",
      [r"스플렌더|splendor"], 40000, 100000)
hobby("tamiya-rc", "타미야 RC카", "타미야 RC",
      [r"타미야|tamiya", r"\brc\b|rc카"], 80000, 500000)

# ==================================================================
#  v8.2 보강 — PC 부품·카메라·모바일
# ==================================================================
mon("samsung-odyssey-g3-24", "삼성 오디세이 G3 24인치", "오디세이 G3 24",
    [r"오디세이|odyssey", r"g3", r"24|25"], 80000, 250000)
mon("samsung-odyssey-g5-32", "삼성 오디세이 G5 32인치", "오디세이 G5 32",
    [r"오디세이|odyssey", r"g5", r"32"], 150000, 450000)
mon("lg-27gl650", "LG 27GL650", "LG 27GL650",
    [r"27gl650|27gl\s*650"], 100000, 260000)
mon("lg-27ul550", "LG 27UL550 4K", "LG 27UL550",
    [r"27ul550|27ul\s*550"], 120000, 300000)
mon("lg-32un650", "LG 32UN650 4K", "LG 32UN650",
    [r"32un650|32un\s*650"], 200000, 450000)
mon("alphascan-27-qhd", "알파스캔 27인치 QHD 모니터", "알파스캔 27 QHD",
    [r"알파스캔|alphascan", r"27", r"qhd"], 100000, 280000)
mon("benq-xl2411k", "벤큐 XL2411K", "벤큐 XL2411K",
    [r"xl2411"], 80000, 240000)
mon("benq-gw2480", "벤큐 GW2480", "벤큐 GW2480",
    [r"gw2480"], 50000, 160000)
mon("dell-u2419h", "델 U2419H", "델 U2419H",
    [r"u2419"], 80000, 240000)
mon("dell-s2721", "델 S2721 모니터", "델 S2721",
    [r"s2721"], 100000, 280000)
mon("msi-g272qpf", "MSI G272QPF", "MSI G272",
    [r"g272|g\s*272"], 150000, 380000)
mon("gigabyte-m27q", "기가바이트 M27Q", "기가바이트 M27Q",
    [r"\bm27q\b"], 150000, 380000)
mon("samsung-c27f390", "삼성 C27F390 커브드", "삼성 C27F390",
    [r"c27f39|c27f390"], 50000, 180000)
mon("crossover-27", "크로스오버 27인치 모니터", "크로스오버 27",
    [r"크로스오버|crossover", r"27"], 60000, 200000)
mon("lg-24mp", "LG 24인치 모니터", "LG 24 모니터",
    [r"엘지|lg", r"24\s*인치|24mp|24mk|24mn"], 40000, 150000)
kb("logitech-g413", "로지텍 G413", "로지텍 G413",
   [r"g413"], 40000, 120000)
kb("corsair-k65", "커세어 K65", "커세어 K65",
   [r"\bk65"], 40000, 140000)
kb("razer-blackwidow", "레이저 블랙위도우", "블랙위도우",
   [r"블랙\s*위도우|black\s*widow"], 40000, 150000)
kb("keychron-k2", "키크론 K2", "키크론 K2",
   [r"키크론|keychron", r"\bk2\b"], 40000, 150000)
kb("keychron-k3", "키크론 K3", "키크론 K3",
   [r"키크론|keychron", r"\bk3\b"], 40000, 150000)
kb("leopold-fc750r", "레오폴드 FC750R", "레오폴드 FC750R",
   [r"fc750"], 60000, 180000)
kb("ducky-one2", "덕키 원2", "덕키 원2",
   [r"덕키|ducky", r"원\s*2|one\s*2|one2"], 40000, 140000)
kb("monstar-gear", "몬스타기어 키보드", "몬스타기어",
   [r"몬스타|monstar"], 40000, 140000)
kb("cox-keyboard", "콗스 키보드", "콗스 키보드",
   [r"콗스|\bcox\b", r"키보드|기계식"], 30000, 110000)
kb("varmilo-keyboard", "바밀로 키보드", "바밀로",
   [r"바밀로|varmilo"], 60000, 200000)
kb("hansung-gtune", "한성 GTune 키보드", "한성 GTune",
   [r"gtune"], 30000, 100000)
mouse("logitech-g102", "로지텍 G102", "로지텍 G102",
      [r"g102"], 20000, 70000)
mouse("logitech-g403", "로지텍 G403", "로지텍 G403",
      [r"g403"], 30000, 90000)
mouse("logitech-g903", "로지텍 G903", "로지텍 G903",
      [r"g903"], 40000, 130000)
mouse("razer-deathadder-v2", "레이저 데스에더 V2", "데스에더 V2",
      [r"데스에더|deathadder", r"v2"], 30000, 90000)
mouse("razer-viper-mini", "레이저 바이퍼 미니", "바이퍼 미니",
      [r"바이퍼|viper", r"미니|mini"], 30000, 90000)
mouse("steelseries-aerox", "스틸시리즈 에어록스", "에어록스",
      [r"에어\s*록스|aerox"], 40000, 130000)
mobo("mobo-b550m", "B550M 메인보드", "B550M",
     [r"b550m"], 50000, 180000)
mobo("mobo-b660", "B660 메인보드", "B660",
     [r"b660"], 70000, 220000)
mobo("mobo-b760m", "B760M 메인보드", "B760M",
     [r"b760m"], 90000, 260000)
mobo("mobo-z690", "Z690 메인보드", "Z690",
     [r"z690"], 150000, 400000)
mobo("mobo-z790", "Z790 메인보드", "Z790",
     [r"z790"], 200000, 500000)
mobo("mobo-x570", "X570 메인보드", "X570",
     [r"x570"], 120000, 350000)
mobo("mobo-a520", "A520 메인보드", "A520",
     [r"a520"], 40000, 130000)
mobo("mobo-h610", "H610 메인보드", "H610",
     [r"h610"], 50000, 150000)
mobo("mobo-b450m", "B450M 메인보드", "B450M",
     [r"b450m"], 40000, 130000)
psu("seasonic-650", "시소닉 650W 파워", "시소닉 650W",
    [r"시소닉|seasonic", r"650"], 50000, 150000)
psu("seasonic-750", "시소닉 750W 파워", "시소닉 750W",
    [r"시소닉|seasonic", r"750"], 60000, 180000)
psu("seasonic-1000", "시소닉 1000W 파워", "시소닉 1000W",
    [r"시소닉|seasonic", r"1000"], 100000, 280000)
psu("fsp-600", "FSP 600W 파워", "FSP 600W",
    [r"\bfsp\b", r"600"], 30000, 100000)
psu("micronics-500", "마이크로닉스 500W 파워", "마이크로닉스 500W",
    [r"마이크로닉스|micronics", r"500"], 20000, 80000)
psu("corsair-750", "커세어 750W 파워", "커세어 750W",
    [r"커세어|corsair", r"750"], 60000, 170000)
case("lianli-o11-evo", "리안리 O11 다이나빅 에보", "리안리 O11 에보",
     [r"o11\s*evod?|o11\s*에보|다이나빅|dynamic|에보"], 120000, 320000,
     deny=[r"팬만|수랭|배달"])
case("nzxt-h510", "NZXT H510", "NZXT H510",
     [r"h510|h5\s*flow"], 50000, 160000)
case("abko-case", "앱코 PC 케이스", "앱코 케이스",
     [r"앱코|abko", r"케이스"], 30000, 100000)
cool("nzxt-kraken-240", "NZXT 크라켄 240 수랭", "NZXT 크라켄 240",
     [r"크라켄|kraken", r"240"], 100000, 280000)
cool("thermalright-pa120", "써멀라이트 PA120", "써멀라이트 PA120",
     [r"pa\s*120|피어리스\s*에셴|써멀\s*라이트|thermalright"], 40000, 120000)
cool("deepcool-ls520", "딥쿨 LS520 수랭", "딥쿨 LS520",
     [r"ls520"], 70000, 180000)
cool("zalman-cnps", "잘만 CNPS 쿨러", "잘만 쿨러",
     [r"잘만|zalman", r"쿨러|cnps"], 20000, 90000)
gpu("gtx-1060-6gb", "GTX 1060 6GB", "GTX 1060 6GB",
    [r"1060", r"6g"], 50000, 150000, deny=[r"3g\b|3gb"])
gpu("gtx-1070", "GTX 1070 8GB", "GTX 1070",
    [r"1070(?!\s*ti)"], 70000, 190000, deny=[r"1070\s*ti|1070ti"])
gpu("gtx-1080", "GTX 1080 8GB", "GTX 1080",
    [r"1080(?!\s*ti)"], 90000, 230000, deny=[r"1080\s*ti|1080ti"])
gpu("rx-5700-xt", "RX 5700 XT 8GB", "RX 5700 XT",
    [r"5700\s*xt|5700xt"], 120000, 320000)
gpu("rx-580", "RX 580 8GB", "RX 580",
    [r"rx\s*580|rx580"], 40000, 120000)
gpu("arc-a770", "인텔 아크 A770 16GB", "아크 A770",
    [r"아크\s*a770|arc\s*a770"], 180000, 450000)
cpu("intel-i7-11700", "인텔 코어 i7-11700", "i7-11700",
    [r"11700"], 100000, 270000)
cpu("intel-i7-12700", "인텔 코어 i7-12700", "i7-12700",
    [r"12700"], 150000, 380000)
cpu("intel-i9-12900k", "인텔 코어 i9-12900K", "i9-12900K",
    [r"12900"], 250000, 600000)
cpu("ryzen-3900x", "라이젠 9 3900X", "라이젠 3900X",
    [r"3900"], 120000, 330000)
cpu("ryzen-3800x", "라이젠 7 3800X", "라이젠 3800X",
    [r"3800"], 90000, 250000)
cpu("intel-i3-10100", "인텔 코어 i3-10100", "i3-10100",
    [r"10100"], 40000, 110000)
drv("samsung-870-evo-1tb", "삼성 870 EVO 1TB", "870 EVO 1TB",
    [r"870\s*evo", r"1tb|1테라"], 50000, 140000, deny=[r"2tb|4tb|500gb"])
drv("samsung-860-evo-1tb", "삼성 860 EVO 1TB", "860 EVO 1TB",
    [r"860\s*evo", r"1tb|1테라"], 30000, 90000, deny=[r"2tb|500gb"])
drv("crucial-mx500-1tb", "크루셜 MX500 1TB", "MX500 1TB",
    [r"mx500|mx\s*500", r"1tb|1테라"], 40000, 110000, deny=[r"2tb"])
drv("samsung-970-evo-plus-2tb", "삼성 970 EVO Plus 2TB", "970 EVO+ 2TB",
    [r"970\s*evo\s*plus|970\s*evo\+", r"2tb|2테라"], 80000, 220000)
drv("samsung-990-pro-4tb", "삼성 990 PRO 4TB", "990 PRO 4TB",
    [r"990\s*pro|990pro", r"4tb|4테라"], 250000, 600000)
drv("wd-sn770-2tb", "WD SN770 2TB", "SN770 2TB",
    [r"sn\s*770|sn770", r"2tb|2테라"], 80000, 200000)
drv("sk-hynix-p31-2tb", "SK하이닉스 P31 2TB", "하이닉스 P31 2TB",
    [r"p31(?!\d)", r"2tb|2테라"], 80000, 200000)
ram("ddr5-48gb", "DDR5 48GB 램", "DDR5 48GB",
    [r"ddr5", r"48g"], 100000, 300000)

# ---- 카메라 보강
cam("canon-m200", "캐논 EOS M200", "캐논 M200",
    [r"m\s*-?200"], 300000, 800000, deny=[r"렌즈\s*킷만|바디만\s*아님"])
cam("canon-200d", "캐논 EOS 200D", "캐논 200D",
    [r"200d|200\s*d"], 250000, 700000, deny=[r"ii|2세대"])
cam("canon-80d", "캐논 EOS 80D", "캐논 80D",
    [r"\b80d\b"], 400000, 1000000)
cam("canon-70d", "캐논 EOS 70D", "캐논 70D",
    [r"\b70d\b"], 250000, 700000)
cam("nikon-z50", "니콘 Z50", "니콘 Z50",
    [r"z\s*-?50(?!\s*(ii|2))|z50(?!\s*(ii|2))"], 500000, 1300000)
cam("nikon-d5300", "니콘 D5300", "니콘 D5300",
    [r"d\s*-?5300"], 200000, 600000)
cam("nikon-d7500", "니콘 D7500", "니콘 D7500",
    [r"d\s*-?7500"], 500000, 1200000)
cam("nikon-d780", "니콘 D780", "니콘 D780",
    [r"d\s*-?780\b"], 1200000, 2500000)
cam("fuji-x-t20", "후지필름 X-T20", "후지 X-T20",
    [r"x\s*-?t20|x\s*-?t\s*20"], 400000, 1000000, deny=[r"t30|t3\b|t4"])
cam("fuji-x-a7", "후지필름 X-A7", "후지 X-A7",
    [r"x\s*-?a7|x\s*-?a\s*7"], 300000, 800000)
cam("fuji-x-s10", "후지필름 X-S10", "후지 X-S10",
    [r"x\s*-?s10|x\s*-?s\s*10"], 700000, 1600000)
cam("lumix-gx85", "파나소닉 GX85", "루믹스 GX85",
    [r"gx\s*-?85|gx85"], 300000, 800000)
cam("lumix-g9", "파나소닉 루믹스 G9", "루믹스 G9",
    [r"루믹스\s*g9|lumix\s*g9"], 600000, 1400000)
cam("olympus-em10", "올림푸스 E-M10", "올림푸스 E-M10",
    [r"e\s*-?m\s*-?10|em10"], 250000, 700000)
cam("olympus-em5", "올림푸스 E-M5", "올림푸스 E-M5",
    [r"e\s*-?m\s*-?5\b|em5"], 300000, 800000)
lens("tamron-28-200", "탐론 28-200mm F2.8-5.6", "탐론 28-200",
     [r"28\s*-\s*200"], 600000, 1300000)
lens("sigma-85-14", "시그마 85mm F1.4 DG DN", "시그마 85mm 1.4",
     [r"85\s*mm", r"1\.4"], 700000, 1500000)
lens("sigma-30-14", "시그마 30mm F1.4 DC DN", "시그마 30mm 1.4",
     [r"30\s*mm", r"1\.4"], 250000, 600000)
lens("canon-ef-24-70-28", "캐논 EF 24-70mm F2.8 L", "캐논 EF 24-70 2.8",
     [r"ef\s*24\s*-\s*70", r"2\.8"], 800000, 1800000)
lens("canon-ef-70-200-28", "캐논 EF 70-200mm F2.8 L", "캐논 EF 70-200 2.8",
     [r"ef\s*70\s*-\s*200", r"2\.8"], 900000, 2000000)
lens("sony-90mm-macro", "소니 FE 90mm F2.8 매크로", "소니 90mm 매크로",
     [r"90\s*mm", r"매크로|macro|f\s*2\.8"], 600000, 1300000)
act("insta360-go2", "인스타360 GO 2", "인스타360 GO2",
    [r"go\s*2\b|go2\b"], 150000, 400000, deny=[r"go\s*3"])

# ---- 모바일·노트북 보강
phone("galaxy-s10-plus", "갤럭시 S10+", "갤럭시 S10+",
      [r"s10\s*\+|s10\+|s10\s*플러스"], 50000, 150000, deny=[r"5g|s10e"])
phone("galaxy-s10e", "갤럭시 S10e", "갤럭시 S10e",
      [r"s10\s*e|s10e"], 40000, 120000)
phone("galaxy-note9", "갤럭시 노트9", "갤럭시 노트9",
      [r"노트\s*9|note\s*9"], 60000, 180000)
phone("galaxy-note10", "갤럭시 노트10", "갤럭시 노트10",
      [r"노트\s*10(?!\s*\+)|note\s*10(?!\s*\+|\s*plus)"], 70000, 200000,
      deny=[r"플러스|\+|plus"])
phone("galaxy-a24", "갤럭시 A24", "갤럭시 A24",
      [r"a24"], 80000, 200000)
phone("galaxy-a14", "갤럭시 A14", "갤럭시 A14",
      [r"a14"], 60000, 150000)
phone("galaxy-a33", "갤럭시 A33", "갤럭시 A33",
      [r"a33"], 80000, 200000)
phone("galaxy-a53", "갤럭시 A53", "갤럭시 A53",
      [r"a53"], 120000, 300000)
tab("galaxy-tab-s6", "갤럭시 탭 S6", "갤럭시 탭 S6",
    [r"탭\s*s6|tab\s*s6"], 150000, 450000, deny=[r"라이트|lite"])
tab("galaxy-tab-a7-lite", "갤럭시 탭 A7 라이트", "갤럭시 탭 A7 라이트",
    [r"a7\s*라이트|a7\s*lite"], 80000, 220000)
tab("ipad-mini-4", "아이패드 미니 4", "아이패드 미니 4",
    [r"미니\s*4|mini\s*4"], 150000, 400000, deny=[r"미니\s*[5-7]"])
tab("ipad-air-2", "아이패드 에어 2", "아이패드 에어 2",
    [r"에어\s*2|air\s*2"], 80000, 250000, deny=[r"에어\s*[3-9]"])
iph("iphone-xs-max", "아이폰 XS 맥스", "아이폰 XS 맥스",
    [r"xs\s*맥스|xs\s*max"], 150000, 420000)
iph("iphone-8-plus", "아이폰 8 플러스", "아이폰 8+",
    [r"8\s*\+|8\s*플러스|8\s*plus"], 80000, 230000)
iph("iphone-8", "아이폰 8", "아이폰 8",
    [r"아이폰\s*8(?!\s*\+|\s*플러스)|iphone\s*8(?!\s*\+|\s*plus)"], 70000, 200000)
iph("iphone-7", "아이폰 7", "아이폰 7",
    [r"아이폰\s*7|iphone\s*7"], 50000, 150000, deny=[r"8|plus|플러스"])
ap("macbook-air-2017", "맥북 에어 2017", "맥북 에어 2017",
   [r"에어|air", r"2017"], 250000, 700000)
ap("macbook-pro-15-2015", "맥북 프로 15 2015", "맥북 프로 15 2015",
   [r"프로|pro", r"15", r"2015"], 300000, 800000)
ap("macbook-12", "맥북 12인치", "맥북 12",
   [r"맥북|macbook", r"12\s*인치|retina\s*12"], 300000, 800000)
ap("apple-watch-s4", "애플워치 시리즈 4", "애플워치 4",
   [r"애플\s*워치|apple\s*watch", r"시리즈\s*4|s4\b|4\s*세대"], 80000, 220000)
ap("apple-watch-s3", "애플워치 시리즈 3", "애플워치 3",
   [r"애플\s*워치|apple\s*watch", r"시리즈\s*3|s3\b|3\s*세대"], 40000, 120000)
lap("galaxy-book3-15", "갤럭시북3 15.6인치", "갤럭시북3 15",
    [r"갤럭시\s*북\s*3|galaxy\s*book\s*3", r"15\.6|15"], 350000, 900000,
    deny=[r"프로|pro|360|16\s*인치"])
lap("galaxy-book2-15", "갤럭시북2 15.6인치", "갤럭시북2 15",
    [r"갤럭시\s*북\s*2|galaxy\s*book\s*2", r"15\.6|15"], 250000, 700000,
    deny=[r"프로|pro|360|16\s*인치"])
lap("lenovo-loq", "레노버 LOQ 게이밍", "레노버 LOQ",
    [r"\bloq\b"], 500000, 1300000)
lap("dell-g15", "델 G15 게이밍", "델 G15",
    [r"\bg15\b"], 400000, 1100000)
lap("msi-stealth-14", "MSI 스텔스 14", "MSI 스텔스 14",
    [r"스텔스|stealth", r"14"], 600000, 1600000)
lap("acer-aspire-5", "에이서 어스파이어 5", "어스파이어 5",
    [r"어스파이어|aspire", r"\b5\b"], 200000, 700000)
cons("rog-ally", "에이수스 ROG 앨리", "ROG 앨리",
     [r"앨리|ally(?!\s*x)"], 500000, 1100000)
aud("sony-wh-1000xm3", "소니 WH-1000XM3", "소니 XM3",
    [r"1000xm3|xm3"], 70000, 180000)
aud("bose-qc35", "보스 QC35", "보스 QC35",
    [r"qc\s*35|qc35"], 70000, 180000)
aud("sennheiser-hd560s", "젠하이저 HD560S", "HD560S",
    [r"hd\s*560"], 100000, 250000)
aud("marshall-stockwell", "마샬 스톡웰", "마샬 스톡웰",
    [r"스톡웰|stockwell"], 150000, 400000)
aud("kef-lsx", "KEF LSX", "KEF LSX",
    [r"\bkef\b", r"lsx"], 400000, 1000000)
aud("audioengine-a2", "오디오엔진 A2+", "오디오엔진 A2",
    [r"오디오\s*엔진|audioengine"], 80000, 250000)
aud("bose-revolve", "보스 사운드링크 리볼브", "보스 리볼브",
    [r"리볼브|revolve"], 80000, 220000)

# ==================================================================
#  v8.3 확장 — 패션 심화 (수요 많은 스니커즈·가방·시계·의류)
# ==================================================================
shoe("nike-air-max-1", "나이키 에어맥스 1", "에어맥스 1",
     [r"에어\s*맥스\s*1(?!\d)|air\s*max\s*1(?!\d)"], 50000, 180000)
shoe("nike-air-max-270", "나이키 에어맥스 270", "에어맥스 270",
     [r"270"], 60000, 180000)
shoe("nike-cortez", "나이키 코르테즈", "코르테즈",
     [r"코르테즈|cortez"], 40000, 130000)
shoe("jordan-13", "나이키 에어 조던 13", "조던 13",
     [r"조던\s*13|jordan\s*13"], 80000, 300000)
shoe("jordan-14", "나이키 에어 조던 14", "조던 14",
     [r"조던\s*14|jordan\s*14"], 80000, 300000)
shoe("jordan-2", "나이키 에어 조던 2", "조던 2",
     [r"조던\s*2|jordan\s*2"], 80000, 300000)
shoe("jordan-7", "나이키 에어 조던 7", "조던 7",
     [r"조던\s*7|jordan\s*7"], 80000, 300000)
shoe("jordan-spizike", "나이키 조던 스피지크", "스피지크",
     [r"스피지크|spizike"], 40000, 130000)
shoe("air-force-1-high", "나이키 에어포스 1 하이", "에어포스 하이",
     [r"에어\s*포스|air\s*force", r"하이|high"], 50000, 180000)
shoe("nike-blazer-mid", "나이키 블레이저 미드", "블레이저 미드",
     [r"블레이저|blazer"], 40000, 130000)
shoe("adidas-campus", "아디다스 캠퍼스", "아디다스 캠퍼스",
     [r"아디다스|adidas", r"캠퍼스|campus"], 50000, 180000)
shoe("adidas-nmd", "아디다스 NMD", "아디다스 NMD",
     [r"\bnmd\b"], 40000, 130000)
shoe("adidas-stan-smith", "아디다스 스탠스미스", "스탠스미스",
     [r"스탠\s*스미스|stan\s*smith"], 30000, 100000)
shoe("adidas-spezial", "아디다스 스페지알", "스페지알",
     [r"스페지알|spezial"], 60000, 180000)
shoe("nb-990v5", "뉴발란스 990v5", "뉴발란스 990v5",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"990\s*v\s*5|990v5"], 80000, 280000)
shoe("asics-gel-kayano-31", "아식스 젤 카야노 31", "젤 카야노 31",
     [r"아식스|asics", r"카야노|kayano", r"31"], 60000, 180000)
shoe("asics-gel-nimbus-25", "아식스 젤 님버스 25", "젤 님버스 25",
     [r"아식스|asics", r"님버스|nimbus", r"25"], 70000, 200000)
shoe("asics-gel-quantum-360", "아식스 젤 퀀텀 360", "젤 퀀텀",
     [r"아식스|asics", r"퀀텀|quantum"], 50000, 160000)
shoe("hoka-clifton-10", "호카 클리프톤 10", "호카 클리프톤 10",
     [r"호카|hoka", r"클리프톤|clifton", r"10"], 70000, 200000)
shoe("hoka-arahi", "호카 아라히", "호카 아라히",
     [r"호카|hoka", r"아라히|arahi"], 60000, 180000)
shoe("salomon-xa-pro", "살로몬 XA PRO 3D", "살로몬 XA PRO",
     [r"살로몬|salomon", r"xa\s*-?\s*pro"], 60000, 180000)
shoe("salomon-xt-4", "살로몬 XT-4", "살로몬 XT-4",
     [r"살로몬|salomon", r"xt\s*-?\s*4"], 70000, 200000)
shoe("on-cloudmonster", "온 러닝 클라우드몬스터", "클라우드몬스터",
     [r"온\s*러닝|on\s*running", r"클라우드\s*몬스터|cloudmonster"], 100000, 280000)
shoe("puma-suede", "푸마 수에디", "푸마 수에디",
     [r"푸마|puma", r"스웨이드|suede|수에디"], 30000, 100000)
shoe("vans-slip-on", "반스 슬립온", "반스 슬립온",
     [r"반스|vans", r"슬립\s*온|slip\s*on"], 30000, 100000)
shoe("converse-chuck-high", "컨버스 척테일러 하이", "척테일러 하이",
     [r"컨버스|converse", r"척\s*테일러|chuck\s*taylor", r"하이|high"], 30000, 100000)
shoe("common-projects", "커먼프로젝트 스니커즈", "커먼프로젝트",
     [r"커먼\s*프로젝트|common\s*projects"], 150000, 500000)
shoe("maison-margiela-replica", "메종 마르지엘라 레플리카", "마르지엘라 레플리카",
     [r"마르지엘라|margiela"], 200000, 700000)
shoe("balenciaga-speed", "발렌시아가 스피드", "발렌시아가 스피드",
     [r"발렌시아가|balenciaga", r"스피드|speed"], 250000, 800000)
shoe("dior-b23", "디올 B23 스니커즈", "디올 B23",
     [r"디올|dior", r"\bb23\b"], 400000, 1200000)
shoe("gucci-ace", "구찌 에이스 스니커즈", "구찌 에이스",
     [r"구찌|gucci", r"에이스|ace"], 150000, 600000)
shoe("birkenstock-boston", "버켄스탁 보스턴", "버켄스탁 보스턴",
     [r"버켄스탁|birkenstock", r"보스턴|boston"], 50000, 180000)
shoe("birkenstock-arizona", "버켄스탁 아리조나", "버켄스탁 아리조나",
     [r"버켄스탁|birkenstock", r"아리조나|arizona"], 40000, 150000)
bag("lv-keepall", "루이비통 킴올", "LV 킴올",
    [r"루이\s*비통|louis\s*vuitton|lv", r"킵\s*올|킴\s*올|keepall"], 600000, 2000000)
bag("lv-bumbag", "루이비통 범백", "LV 범백",
    [r"루이\s*비통|louis\s*vuitton|lv", r"범\s*백|범백|bumbag"], 800000, 2500000)
bag("lv-bandouliere", "루이비통 반둘리에르", "LV 반둘리에르",
    [r"루이\s*비통|louis\s*vuitton|lv", r"반\s*둘리에르|bandouli"], 700000, 2200000)
bag("gucci-dionysus", "구찌 디오니소스", "구찌 디오니소스",
    [r"구찌|gucci", r"디오니소스|dionysus"], 600000, 2000000)
bag("gucci-jackie", "구찌 재키", "구찌 재키",
    [r"구찌|gucci", r"재키|jackie"], 600000, 2000000)
bag("chanel-boy", "샤넬 보이백", "샤넬 보이백",
    [r"샤넬|chanel", r"보이\s*백|boy\s*bag"], 2500000, 8000000)
bag("chanel-255", "샤넬 2.55백", "샤넬 2.55",
    [r"샤넬|chanel", r"2\.?55"], 2500000, 9000000)
bag("chanel-gabrielle", "샤넬 가브리엘", "샤넬 가브리엘",
    [r"샤넬|chanel", r"가브리엘|gabrielle"], 1800000, 6000000)
bag("dior-montaigne", "디올 30 몽테뉴", "디올 몽테뉴",
    [r"디올|dior", r"몽\s*테뉴|montaigne"], 900000, 3000000)
bag("celine-ava", "셀린느 아바", "셀린느 아바",
    [r"셀린느|celine", r"아바|ava"], 600000, 1800000)
bag("celine-cabas", "셀린느 카바스", "셀린느 카바스",
    [r"셀린느|celine", r"카바스|cabas"], 700000, 2500000)
bag("loewe-puzzle", "로에베 퍼즐", "로에베 퍼즐",
    [r"로에베|loewe", r"퍼즐|puzzle"], 700000, 2500000)
bag("bottega-andiamo", "보테가 베네타 안디아모", "보테가 안디아모",
    [r"보테가|bottega", r"안디아모|andiamo"], 700000, 2500000)
bag("prada-re-edition", "프라다 리에디션 2005", "프라다 리에디션",
    [r"프라다|prada", r"리에디션|re-?\s*edition|2005"], 600000, 2000000)
bag("prada-nylon-shoulder", "프라다 나일론 숄더백", "프라다 나일론",
    [r"프라다|prada", r"나일론|nylon"], 300000, 1200000)
bag("balenciaga-le-cagole", "발렌시아가 르 카골", "르 카골",
    [r"발렌시아가|balenciaga", r"카골|cagole"], 600000, 2000000)
bag("givenchy-antigona", "지방시 안티고나", "지방시 안티고나",
    [r"지방시|givenchy", r"안티고나|antigona"], 500000, 1800000)
bag("fendi-peekaboo", "펜디 피카부", "펜디 피카부",
    [r"펜디|fendi", r"피카부|peekaboo"], 1200000, 4000000)
bag("burberry-camera-bag", "버버리 카메라백", "버버리 카메라백",
    [r"버버리|burberry", r"카메라\s*백|camera\s*bag"], 300000, 1200000)
bag("coach-willow", "코치 윌로우", "코치 윌로우",
    [r"코치|coach", r"윌로우|willow"], 100000, 400000)
bag("tory-burch", "토리버치 가방", "토리버치",
    [r"토리\s*버치|tory\s*burch"], 80000, 350000)
bag("marc-jacobs-snapshot", "마크제이콥스 스냅샷", "마크제이콥스",
    [r"마크\s*제이콥스|marc\s*jacobs"], 80000, 300000)
bag("mcm-stark", "MCM 스타크 백팩", "MCM 스타크",
    [r"\bmcm\b", r"스타크|stark"], 150000, 600000)
bag("hermes-picotin", "에르메스 피코탄", "에르메스 피코탄",
    [r"에르메스|hermes", r"피코탄|picotin"], 2000000, 6000000)
bag("herschel-backpack", "허셜 백팩", "허셜 백팩",
    [r"허셜|herschel", r"백팩|배낭|backpack"], 40000, 150000)
watch("rolex-oyster-perpetual", "롤렉스 오이스터 퍼페츄얼", "롤렉스 오이스터",
      [r"롤렉스|rolex", r"오이스터|oyster"], 6000000, 20000000)
watch("omega-constellation", "오메가 컨스텔레이션", "오메가 컨스텔레이션",
      [r"오메가|omega", r"컨스텔레이션|constellation"], 1000000, 4000000)
watch("omega-planet-ocean", "오메가 플래닛 오션", "플래닛 오션",
      [r"오메가|omega", r"플래닛\s*오션|planet\s*ocean"], 2500000, 8000000)
watch("tag-heuer-formula1", "태그호이어 포뮬러 1", "태그 포뮬러1",
      [r"태그\s*호이어|tag\s*heuer", r"포뮬러|formula"], 800000, 3000000)
watch("longines-master", "롱진스 마스터 컬렉션", "롱진스 마스터",
      [r"롱진스|longines", r"마스터|master"], 800000, 2800000)
watch("seiko-presage", "세이코 프레사주", "세이코 프레사주",
      [r"세이코|seiko", r"프레사주|presage"], 300000, 1000000)
watch("seiko-alpinist", "세이코 알피니스트", "세이코 알피니스트",
      [r"세이코|seiko", r"알피니스트|alpinist"], 400000, 1200000)
watch("casio-edifice", "카시오 에디피스", "카시오 에디피스",
      [r"카시오|casio", r"에디피스|edifice"], 40000, 150000)
watch("garmin-fenix-8", "가민 피닉스 8", "가민 피닉스 8",
      [r"가민|garmin", r"피닉스|페닉스|fenix", r"8\b"], 800000, 1600000)
watch("garmin-instinct-2", "가민 인스팅트 2", "가민 인스팅트2",
      [r"가민|garmin", r"인스팅트|instinct"], 150000, 450000)
watch("garmin-venu", "가민 베뉴", "가민 베뉴",
      [r"가민|garmin", r"베뉴|venu"], 100000, 350000)
watch("citizen-eco-drive", "시티즌 에코드라이브", "시티즌 에코드라이브",
      [r"시티즌|citizen", r"에코\s*드라이브|eco-?\s*drive"], 80000, 400000)
watch("hamilton-jazzmaster", "해밀턴 재즈마스터", "해밀턴 재즈마스터",
      [r"해밀턴|hamilton", r"재즈\s*마스터|jazzmaster"], 200000, 700000)
watch("tissot-gentleman", "티쏘 젠틀맨", "티쏘 젠틀맨",
      [r"티쏘|tissot", r"젠틀\s*맨|gentleman"], 300000, 900000)
fash("patagonia-better-sweater", "파타고니아 베터 스웨터", "파타고니아 베터",
     [r"파타고니아|patagonia", r"베터|better"], 80000, 300000)
fash("patagonia-nano-puff", "파타고니아 나노퍼프", "나노퍼프",
     [r"파타고니아|patagonia", r"나노\s*퍼프|nano\s*puff"], 100000, 350000)
fash("arcteryx-beta-ar", "아크테릭스 베타 AR", "아크테릭스 베타 AR",
     [r"아크테릭스|arcteryx", r"베타|beta", r"\bar\b"], 300000, 900000)
fash("arcteryx-cerium", "아크테릭스 세리움", "아크테릭스 세리움",
     [r"아크테릭스|arcteryx", r"세리움|cerium"], 250000, 800000)
fash("stone-island-jacket", "스톤아일랜드 자켓", "스톤아일랜드 자켓",
     [r"스톤\s*아일랜드|stone\s*island", r"자켓|재킷|점퍼"], 250000, 900000)
fash("carhartt-detroit", "칼하트 디트로이트 자켓", "칼하트 디트로이트",
     [r"칼하트|carhartt", r"디트로이트|detroit"], 100000, 400000)
fash("polo-oxford-shirt", "폴로 랄프로렌 옥스포드 셔츠", "폴로 셔츠",
     [r"폴로|polo", r"셔츠|shirt"], 40000, 150000)
fash("lacoste-polo", "라코스테 카라티", "라코스테 카라티",
     [r"라코스테|lacoste"], 30000, 120000)
fash("tnf-denali", "노스페이스 데날리 플리스", "노스페이스 데날리",
     [r"노스\s*페이스|north\s*face", r"데날리|denali"], 80000, 250000)
fash("descente-padding", "데상트 패딩", "데상트 패딩",
     [r"데상트|descente", r"패딩|다운|구스"], 60000, 250000)
fash("nike-tech-fleece", "나이키 테크 플리스", "나이키 테크플리스",
     [r"나이키|nike", r"테크\s*플리스|tech\s*fleece"], 40000, 150000)
fash("rayban-clubmaster", "레이밴 클럽마스터", "레이밴 클럽마스터",
     [r"레이\s*밴|ray-?ban", r"클럽\s*마스터|clubmaster"], 60000, 200000)
fash("rayban-wayfarer", "레이밴 웨이페어러", "레이밴 웨이페어러",
     [r"레이\s*밴|ray-?ban", r"웨이\s*페어러|wayfarer"], 60000, 200000)
fash("oakley-holbrook", "오클리 홀브룩", "오클리 홀브룩",
     [r"오클리|oakley", r"홀브룩|holbrook"], 60000, 180000)
fash("tiffany-necklace", "티파니 목걸이", "티파니 목걸이",
     [r"티파니|tiffany", r"목걸이|necklace"], 80000, 400000)
fash("cartier-ring", "카르티에 반지", "카르티에 반지",
     [r"카르티에|cartier", r"반지|ring"], 300000, 1500000)
fash("burberry-sunglasses", "버버리 선글라스", "버버리 선글라스",
     [r"버버리|burberry", r"선글라스|안경"], 80000, 300000)

# ==================================================================
#  v8.3 확장 — 생활가전·스포츠·취미
# ==================================================================
home("dyson-v8-slim", "다이슨 V8 슬림", "다이슨 V8 슬림",
     [r"다이슨|dyson", r"v\s*8", r"슬림|slim"], 120000, 400000)
home("roborock-s6", "로보락 S6 로봇청소기", "로보락 S6",
     [r"로보\s*락|roborock", r"\bs6\b"], 100000, 350000)
home("roborock-e5", "로보락 E5", "로보락 E5",
     [r"로보\s*락|roborock", r"\be5\b"], 80000, 250000)
home("lg-aerotower", "LG 퓨리케어 에어로타워", "LG 에어로타워",
     [r"에어로\s*타워|aerotower"], 250000, 800000)
home("samsung-bluesky", "삼성 블루스카이 공기청정기", "삼성 블루스카이",
     [r"블루\s*스카이|blue\s*sky"], 80000, 300000)
home("xiaomi-miair-pro", "샤오미 미에어 프로", "미에어 프로",
     [r"미에어|miair|mi\s*air", r"프로|pro"], 80000, 300000)
home("coway-noble", "코웨이 노블 공기청정기", "코웨이 노블",
     [r"코웨이|coway", r"노블|noble"], 150000, 600000)
home("tineco-floor-one", "티네코 플로어원", "티네코 플로어원",
     [r"플로어\s*원|floor\s*one"], 200000, 600000)
home("lg-induction", "LG 디오스 인덕션", "디오스 인덕션",
     [r"디오스|dios|lG|엘지", r"인덕션"], 250000, 1000000)
home("samsung-induction", "삼성 비스포크 인덕션", "비스포크 인덕션",
     [r"비스포크|bespoke|삼성", r"인덕션"], 250000, 1000000)
home("lg-lightwave-oven", "LG 디오스 광파오븐", "광파오븐",
     [r"광파\s*오븐|광파오븐"], 80000, 400000)
home("coffee-grinder", "커피 그라인더", "커피 그라인더",
     [r"커피\s*그라인더|coffee\s*grinder"], 50000, 500000,
     deny=[r"원두만|캡슐만"])
home("ice-maker", "제빙기", "제빙기",
     [r"제빙기|ice\s*maker"], 100000, 500000)
home("wine-cellar", "와인셀러", "와인셀러",
     [r"와인\s*셀러|wine\s*cellar"], 150000, 800000)
home("kimchi-fridge", "김치냉장고", "김치냉장고",
     [r"김치\s*냉장고|김치냉장"], 200000, 1500000)
home("electric-blanket", "전기요", "전기요",
     [r"전기\s*요|전기장판"], 40000, 200000)
home("hot-water-mat", "온수매트", "온수매트",
     [r"온수\s*매트"], 50000, 250000)
home("air-heater", "온풍기", "온풍기",
     [r"온풍기"], 50000, 250000)
home("steam-iron", "스팀다리미", "스팀다리미",
     [r"스팀\s*다리미"], 40000, 200000)
home("food-dryer", "식품건조기", "식품건조기",
     [r"식품\s*건조기|식품건조"], 40000, 200000)
home("door-lock", "디지털 도어락", "도어락",
     [r"도어\s*락|도어록"], 40000, 250000)
home("home-camera", "홈캠 CCTV", "홈캠",
     [r"홈\s*캠|홈캠|cctv"], 30000, 150000)
home("lg-tv-55", "LG TV 55인치", "LG TV 55",
     [r"엘지|lg", r"\btv\b", r"55"], 200000, 1000000,
     deny=[r"oled|올레드|qned|모니터"])
home("samsung-tv-55", "삼성 TV 55인치", "삼성 TV 55",
     [r"삼성|samsung", r"\btv\b", r"55"], 200000, 1000000,
     deny=[r"oled|올레드|큐led|qled|모니터"])
home("sony-tv", "소니 브라비아 TV", "소니 TV",
     [r"소니|sony", r"브라비아|bravia"], 300000, 2000000)
home("portable-ac", "이동식 에어컨", "이동식 에어컨",
     [r"이동식\s*에어컨|이동식\s*에어콘"], 200000, 700000)
home("skmagic-water", "SK매직 정수기", "SK매직 정수기",
     [r"sk\s*매직|skmagic", r"정수기"], 80000, 400000)
home("cuckoo-water", "쿠쿠 정수기", "쿠쿠 정수기",
     [r"쿠쿠|cuckoo", r"정수기"], 80000, 400000)
home("mijia-robot", "샤오미 미지아 로봇청소기", "미지아 로봇",
     [r"미지아|mijia|샤오미", r"로봇\s*청소기"], 80000, 350000)
home("ecovacs-t30", "에코벡스 디봇 T30", "에코벡스 T30",
     [r"에코\s*벡스|ecovacs|디봇|deebot", r"t30"], 350000, 900000)
golf("titleist-vokey", "타이틀리스트 보키 웨지", "보키 웨지",
     [r"보키|vokey"], 80000, 300000)
golf("callaway-paradym-irons", "캘러웨이 패러다임 아이언", "패러다임 아이언",
     [r"캘러웨이|callaway", r"패러다임|paradym", r"아이언|iron"], 400000, 1200000)
golf("taylormade-qi10-irons", "테일러메이드 Qi10 아이언", "Qi10 아이언",
     [r"테일러\s*메이드|taylormade", r"qi\s*-?\s*10", r"아이언|iron"], 500000, 1300000)
golf("mizuno-jpx921", "미즈노 JPX 921 아이언", "미즈노 JPX921",
     [r"미즈노|mizuno", r"jpx\s*-?\s*921"], 400000, 1200000)
golf("yamaha-rmx", "야마하 RMX 드라이버", "야마하 RMX",
     [r"야마하|yamaha", r"rmx"], 150000, 500000)
golf("honma-beres", "혼마 베레스", "혼마 베레스",
     [r"혼마|honma", r"베레스|beres"], 800000, 4000000)
golf("maruman-driver", "마루망 드라이버", "마루망",
     [r"마루망|maruman"], 200000, 900000)
golf("bridgestone-golf", "브리지스톤 골프클럽", "브리지스톤",
     [r"브리지스톤|bridgestone"], 150000, 800000)
golf("cobra-aerojet", "코브라 에어로젯", "코브라 에어로젯",
     [r"코브라|cobra", r"에어로\s*젯|aerojet"], 200000, 600000)
golf("odyssey-2ball", "오디세이 2볼 퍼터", "오디세이 2볼",
     [r"오디세이|odyssey", r"2\s*볼|2-?\s*ball"], 100000, 350000)
golf("ping-anser", "핑 앤서 퍼터", "핑 앤서",
     [r"핑\b|ping", r"앤서|anser"], 100000, 350000)
golf("scotty-super-select", "스카티 카메론 슈퍼 셀렉트", "슈퍼 셀렉트",
     [r"스카티|scotty", r"슈퍼\s*셀렉트|super\s*select"], 400000, 1200000)
golf("rangefinder-general", "골프 거리측정기", "거리측정기",
     [r"거리\s*측정기|레이저\s*측정기"], 60000, 500000,
     deny=[r"부시넬|보이스캐디|골프버디|줄자"])
golf("golf-bag-general", "골프백", "골프백",
     [r"골프\s*백|캐디백|스탠드백"], 40000, 350000)
golf("golf-shoes-general", "골프화", "골프화",
     [r"골프화"], 40000, 250000, deny=[r"에코|ecco|풋조이|footjoy"])
golf("footjoy-shoes", "풋조이 골프화", "풋조이",
     [r"풋조이|footjoy"], 40000, 200000)
golf("iron-set-general", "아이언 세트", "아이언 세트",
     [r"아이언\s*세트|iron\s*set"], 200000, 1500000,
     deny=[r"타이틀리스트|테일러|캘러웨이|핑|미즈노|코브라"])
golf("wedge-general", "골프 웨지", "웨지",
     [r"웨지|wedge"], 40000, 250000,
     deny=[r"보키|vokey|sm\s*-?\s*(9|10)|조스|jaws|rtx"])
golf("putter-general", "골프 퍼터", "퍼터",
     [r"퍼터|putter"], 40000, 400000,
     deny=[r"스카티|오디세이|핑\s*앤서|테일러\s*메이드\s*스파이더"])
camp("camping-lantern", "캠핑 랜턴", "캠핑 랜턴",
     [r"랜턴|lantern"], 40000, 200000,
     deny=[r"스노우피크|골제로|루메나|펫츠|충전기만"])
camp("camping-burner", "캠핑 버너", "캠핑 버너",
     [r"버너|burner|스토브"], 40000, 200000,
     deny=[r"콜맨|코베아|스노우피크|캠핑문|가스만"])
camp("camping-hammock", "캠핑 해먹", "해먹",
     [r"해먹|hammock"], 40000, 150000)
camp("camping-wagon", "캠핑 웨곤", "캠핑 웨곤",
     [r"웨곤|웨건|wagon"], 50000, 300000, deny=[r"유아|아기|키즈"])
camp("camping-kitchen", "캠핑 조리도구", "캠핑 조리도구",
     [r"캠핑\s*(조리|쿠커|냄비|그릴)"], 40000, 250000)
camp("car-camping-mat", "차박 매트", "차박 매트",
     [r"차박|카\s*캠핑"], 50000, 300000)
camp("roof-box", "루프박스", "루프박스",
     [r"루프\s*박스|roof\s*box"], 200000, 800000)
camp("camping-light", "캠핑 조명", "캠핑 조명",
     [r"캠핑\s*조명|캠핑\s*라이트"], 30000, 150000)
sport("tennis-wilson-prostaff", "율슨 프로스태프 테니스", "율슨 프로스태프",
      [r"율슨|wilson", r"프로\s*스태프|pro\s*staff"], 80000, 300000)
sport("tennis-babolat-aero", "바볼랫 퓨어에어로", "퓨어에어로",
      [r"바볼랫|babolat", r"퓨어\s*에어로|pure\s*aero"], 80000, 300000)
sport("tennis-head-radical", "헤드 라디칼 테니스", "헤드 라디칼",
      [r"헤드\b|head", r"라디칼|radical"], 60000, 250000)
sport("badminton-victor", "빅터 배드민턴 라켓", "빅터 라켓",
      [r"빅터|victor", r"배드민턴|라켓"], 50000, 200000)
sport("badminton-lining", "리닝 배드민턴 라켓", "리닝 라켓",
      [r"리닝|lining", r"배드민턴|라켓"], 40000, 180000)
sport("tennis-racket-general", "테니스 라켓", "테니스 라켓",
      [r"테니스\s*라켓"], 30000, 250000,
      deny=[r"율슨|바볼랫|요넥스|헤드"])
sport("badminton-racket-general", "배드민턴 라켓", "배드민턴 라켓",
      [r"배드민턴\s*라켓"], 30000, 150000, deny=[r"요넥스|빅터|리닝"])
sport("table-tennis-racket", "탁구 라켓", "탁구 라켓",
      [r"탁구\s*라켓|탁구채"], 30000, 150000)
sport("stepper", "스텝퍼", "스텝퍼",
      [r"스텝퍼|stepper"], 50000, 250000)
sport("bench-press", "벤치프레스", "벤치프레스",
      [r"벤치\s*프레스|bench\s*press"], 50000, 300000)
sport("barbell-set", "바벨 세트", "바벨 세트",
      [r"바벨|barbell", r"세트|set"], 50000, 300000)
sport("punching-bag", "복싱 샌드백", "샌드백",
      [r"샌드\s*백|sandbag|샌드백"], 50000, 250000)
sport("boxing-gloves", "복싱 글러브", "복싱 글러브",
      [r"복싱|권투|boxing", r"글러브|gloves"], 30000, 150000)
sport("road-bike-general", "로드바이크", "로드바이크",
      [r"로드\s*바이크|road\s*bike"], 200000, 1500000,
      deny=[r"자이언트|트렉|스페셜라이즈드|메리다|첼로|비앙키|캐논데일"])
sport("mtb-general", "MTB 산악자전거", "MTB",
      [r"\bmtb\b|산악\s*자전거"], 150000, 1200000)
sport("hybrid-bike", "하이브리드 자전거", "하이브리드 자전거",
      [r"하이브리드\s*자전거|hybrid\s*bike"], 100000, 800000)
sport("electric-bike-general", "전기자전거", "전기자전거",
      [r"전기\s*자전거|전동\s*자전거"], 300000, 1500000,
      deny=[r"알톤|삼천리|샤오미"])
sport("kickboard-general", "전동킥보드", "전동킥보드",
      [r"전동\s*킥\s*보드|전동킥보드"], 150000, 900000,
      deny=[r"나인봇|샤오미|세그웨이"])
sport("bike-helmet", "자전거 헬멧", "자전거 헬멧",
      [r"자전거\s*헬멧|bike\s*helmet"], 30000, 150000)
sport("bike-trainer", "자전거 스마트 트레이너", "스마트 트레이너",
      [r"스마트\s*트레이너|바이크\s*트레이너|trainer"], 100000, 500000)
sport("lure-rod", "루어 낚시대", "루어낚시대",
      [r"루어"], 30000, 300000, deny=[r"릴만|가방만"])
sport("freshwater-rod", "민물 낚시대", "민물낚시대",
      [r"민물|붕어|잉어"], 30000, 300000, deny=[r"릴만|가방만|낚시터"])
sport("fishing-chair", "낚시 의자", "낚시 의자",
      [r"낚시\s*의자|낚시\s*체어"], 30000, 150000)
sport("egi-rod", "에깅 낚시대", "에깅대",
      [r"에깅|egi"], 50000, 300000)
sport("ski-goggles", "스키 고글", "스키 고글",
      [r"스키\s*고글|보드\s*고글|고글"], 30000, 150000)
sport("ski-wear", "스키복·보드복", "스키복",
      [r"스키복|보드복"], 50000, 300000)
sport("snowboard-binding", "스노보드 바인딩", "스노보드 바인딩",
      [r"바인딩|binding"], 50000, 250000)
hobby("stroller-general", "유모차", "유모차",
      [r"유모차"], 100000, 800000,
      deny=[r"리안|오이스터|맥클린|실버크로스|스토케|베이비젠|부가부|조이\b|커버만|액세서리"])
hobby("carseat-general", "카시트", "카시트",
      [r"카시트|카\s*시트"], 80000, 500000,
      deny=[r"다이치|브라이택스|페도라|조이\b|리안"])
hobby("carrier-general", "아기띠", "아기띠",
      [r"아기\s*띠|아기띠"], 40000, 250000, deny=[r"에르고|포그내|베이비뵨|사이벡스"])
hobby("sterilizer-general", "젖병소독기", "젖병소독기",
      [r"젖병\s*소독기|소독기"], 40000, 200000, deny=[r"유팡|스펙트라"])
hobby("highchair-general", "하이체어", "하이체어",
      [r"하이\s*체어|하이체어"], 50000, 300000, deny=[r"스토케|조이\b"])
hobby("baby-monitor", "아기 모니터", "아기 모니터",
      [r"아기\s*모니터|베이비\s*모니터"], 50000, 250000)
hobby("tricycle", "세발자전거", "세발자전거",
      [r"세발\s*자전거|트라이\s*시클"], 30000, 120000)
hobby("kids-bike", "유아 자전거", "유아 자전거",
      [r"유아\s*자전거|어린이\s*자전거|키즈\s*자전거"], 30000, 150000)
hobby("yamaha-p515", "야마하 P-515", "야마하 P-515",
      [r"야마하|yamaha", r"p\s*-?\s*515"], 600000, 1500000)
hobby("roland-fp60x", "롤랜드 FP-60X", "롤랜드 FP-60X",
      [r"롤랜드|roland", r"fp\s*-?\s*60"], 500000, 1200000)
hobby("casio-px870", "카시오 PX-870", "카시오 PX-870",
      [r"카시오|casio", r"px\s*-?\s*870"], 400000, 1000000)
hobby("yamaha-dgx670", "야마하 DGX-670", "야마하 DGX-670",
      [r"야마하|yamaha", r"dgx\s*-?\s*670"], 400000, 1000000)
hobby("martin-guitar", "마틴 기타", "마틴 기타",
      [r"마틴|martin", r"기타|guitar"], 300000, 2000000)
hobby("gretsch-guitar", "그레치 기타", "그레치",
      [r"그레치|gretsch"], 400000, 1500000)
hobby("squier-bass", "스콰이어 베이스", "스콰이어 베이스",
      [r"스콰이어|squier", r"베이스|bass"], 150000, 500000)
hobby("ibanez-bass", "아이바네즈 베이스", "아이바네즈 베이스",
      [r"아이바네즈|ibanez", r"베이스|bass"], 250000, 800000)
hobby("marshall-amp", "마샬 기타앰프", "마샬 앰프",
      [r"마샬|marshall", r"앰프|amp"], 100000, 600000)
hobby("fender-blues-junior", "펜더 블루스 주니어", "블루스 주니어",
      [r"블루스\s*주니어|blues\s*junior"], 200000, 600000)
hobby("boss-gt100", "보스 GT-100 멀티이펙터", "보스 GT-100",
      [r"보스|boss", r"gt\s*-?\s*100"], 150000, 450000)
hobby("drum-set", "드럼 세트", "드럼 세트",
      [r"드럼\s*세트|drum\s*set"], 300000, 2000000)
hobby("electric-drum", "전자드럼", "전자드럼",
      [r"전자\s*드럼|electric\s*drum"], 200000, 1500000,
      deny=[r"롤랜드|야마하|아로이스"])
hobby("electric-guitar", "일렉기타", "일렉기타",
      [r"일렉\s*기타|일렉기타"], 100000, 800000,
      deny=[r"펜더|깁슨|아이바네즈|스콰이어|에피폰|그레치"])
hobby("acoustic-guitar", "통기타", "통기타",
      [r"통기타|어쿠스틱\s*기타"], 80000, 500000,
      deny=[r"야마하|펜더|테일러|마틴"])
hobby("bass-guitar", "베이스 기타", "베이스 기타",
      [r"베이스\s*기타"], 100000, 600000, deny=[r"펜더|스콰이어|아이바네즈"])
hobby("saxophone", "색소폰", "색소폰",
      [r"색소폰|saxophone"], 200000, 2000000)
hobby("violin", "바이올린", "바이올린",
      [r"바이올린|violin"], 100000, 1000000)
hobby("flute", "플루트", "플루트",
      [r"플루트|flute"], 100000, 800000)
hobby("trumpet", "트럼펫", "트럼펫",
      [r"트럼펫|trumpet"], 100000, 800000)
hobby("lego-starwars", "레고 스타워즈", "레고 스타워즈",
      [r"레고|lego", r"스타\s*워즈|star\s*wars"], 50000, 500000)
hobby("lego-harrypotter", "레고 해리포터", "레고 해리포터",
      [r"레고|lego", r"해리\s*포터|harry\s*potter"], 50000, 400000)
hobby("lego-city", "레고 시티", "레고 시티",
      [r"레고|lego", r"시티|city"], 30000, 300000)
hobby("lego-ninjago", "레고 닌자고", "레고 닌자고",
      [r"레고|lego", r"닌자\s*고|ninjago"], 30000, 200000)
hobby("gunpla-mg", "건프라 MG", "건프라 MG",
      [r"건프라|건담|gunpla", r"\bmg\b|마스터\s*그레이드"], 40000, 250000)
hobby("gunpla-rg", "건프라 RG", "건프라 RG",
      [r"건프라|건담|gunpla", r"\brg\b|리얼\s*그레이드"], 40000, 200000)
hobby("gunpla-pg", "건프라 PG", "건프라 PG",
      [r"건프라|건담|gunpla", r"\bpg\b|퍼펙트\s*그레이드"], 150000, 600000)
hobby("nendoroid", "넨도로이드", "넨도로이드",
      [r"넨도로이드|nendoroid"], 40000, 200000)
hobby("cat-litter-auto", "고양이 자동 화장실", "자동 화장실",
      [r"자동\s*화장실|자동\s*배변"], 150000, 700000)
hobby("dog-stroller", "강아지 유모차", "강아지 유모차",
      [r"강아지\s*유모차|애견\s*유모차"], 80000, 400000)
hobby("puzzle", "직소 퍼즐", "직소 퍼즐",
      [r"직소\s*퍼즐|jigsaw"], 30000, 150000)

# ==================================================================
#  v8.4 확장 — 반응 좋은 카테고리 심화 (패션·카메라·모바일)
# ==================================================================
shoe("jordan-8", "나이키 에어 조던 8", "조던 8",
     [r"조던\s*8|jordan\s*8"], 80000, 300000)
shoe("jordan-9", "나이키 에어 조던 9", "조던 9",
     [r"조던\s*9|jordan\s*9"], 80000, 300000)
shoe("jordan-10", "나이키 에어 조던 10", "조던 10",
     [r"조던\s*10|jordan\s*10"], 80000, 300000)
shoe("jordan-11-low", "나이키 에어 조던 11 로우", "조던 11 로우",
     [r"조던\s*11|jordan\s*11", r"로우|low"], 100000, 400000)
shoe("nike-zoom-vomero-5", "나이키 줌 보메로 5", "줌 보메로 5",
     [r"보메로|vomero", r"5"], 70000, 220000)
shoe("nike-air-max-98", "나이키 에어맥스 98", "에어맥스 98",
     [r"에어\s*맥스\s*98|air\s*max\s*98"], 80000, 280000)
shoe("nike-air-trainer", "나이키 에어 트레이너", "에어 트레이너",
     [r"에어\s*트레이너|air\s*trainer"], 70000, 250000)
shoe("onitsuka-mexico-66", "오니츠카타이거 멕시코 66", "멕시코 66",
     [r"오니츠카|onitsuka", r"멕시코|mexico"], 40000, 150000)
shoe("crocs-classic", "크록스 클래식 클로그", "크록스",
     [r"크록스|crocs"], 30000, 100000)
shoe("vans-authentic", "반스 어센틱", "반스 어센틱",
     [r"반스|vans", r"어센틱|authentic"], 30000, 100000)
shoe("converse-runstar", "컨버스 런스타", "런스타",
     [r"런\s*스타|runstar"], 40000, 130000)
shoe("nb-550", "뉴발란스 550", "뉴발란스 550",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"550"], 60000, 200000)
shoe("nb-1400", "뉴발란스 1400", "뉴발란스 1400",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"1400"], 80000, 250000)
shoe("asics-gel-kayano-29", "아식스 젤 카야노 29", "젤 카야노 29",
     [r"아식스|asics", r"카야노|kayano", r"29"], 50000, 160000)
shoe("hoka-kaha-2", "호카 카하 2", "호카 카하",
     [r"호카|hoka", r"카하|kaha"], 80000, 220000)
shoe("salomon-speedcross-6", "살로몬 스피드크로스 6", "스피드크로스 6",
     [r"살로몬|salomon", r"스피드\s*크로스|speedcross", r"6"], 70000, 200000)
shoe("puma-palermo", "푸마 팔레르모", "푸마 팔레르모",
     [r"푸마|puma", r"팔레르모|palermo"], 40000, 150000)
shoe("balenciaga-runner", "발렌시아가 러너", "발렌시아가 러너",
     [r"발렌시아가|balenciaga", r"러너|runner"], 300000, 900000)
shoe("gucci-screener", "구찌 스크리너", "구찌 스크리너",
     [r"구찌|gucci", r"스크리너|screener"], 200000, 700000)
shoe("balenciaga-track", "발렌시아가 트랙", "발렌시아가 트랙",
     [r"발렌시아가|balenciaga", r"트랙|track"], 350000, 1000000)
shoe("nike-dunk-low-og", "나이키 덩크 로우 OG", "덩크 로우 OG",
     [r"덩크|dunk", r"로우|low", r"og|오지"], 100000, 400000)
shoe("jordan-1-low-og", "나이키 조던 1 로우 OG", "조던 1 로우 OG",
     [r"조던\s*1|jordan\s*1", r"로우|low", r"og|오지"], 100000, 400000)
bag("lv-palace", "루이비통 팔라스 백팩", "LV 팔라스",
    [r"루이\s*비통|louis\s*vuitton|lv", r"팔라스|palace"], 800000, 2500000)
bag("gucci-marmont-mini", "구찌 마몬트 미니 체인백", "구찌 마몬트 미니",
    [r"구찌|gucci", r"마몬트|marmont"], 500000, 1800000)
bag("saint-laurent-loulou", "입생로랑 루루", "입생로랑 루루",
    [r"입생\s*로랑|saint\s*laurent|ysl", r"루루|loulou"], 700000, 2500000)
bag("saint-laurent-cardcase", "입생로랑 지갑", "입생로랑 지갑",
    [r"입생\s*로랑|saint\s*laurent|ysl", r"지갑|카드"], 200000, 800000)
bag("prada-galleria", "프라다 갤러리아", "프라다 갤러리아",
    [r"프라다|prada", r"갤러리아|galleria"], 500000, 1800000)
bag("fendi-montresor", "펜디 몬트레조", "펜디 몬트레조",
    [r"펜디|fendi", r"몬트레조|montresor"], 400000, 1500000)
bag("loewe-gate", "로에베 게이트", "로에베 게이트",
    [r"로에베|loewe", r"게이트|gate"], 500000, 1800000)
bag("celine-cabas-phi", "셀린느 카바스 피", "셀린느 카바스 피",
    [r"셀린느|celine", r"카바스|cabas"], 700000, 2500000)
bag("chloe-tess", "끌로에 테스", "끌로에 테스",
    [r"끌로에|chloe|chloé", r"테스|tess"], 300000, 1200000)
bag("givenchy-tote", "지방시 토트백", "지방시 토트",
    [r"지방시|givenchy", r"토트|tote"], 300000, 1200000)
bag("coach-teri", "코치 테리", "코치 테리",
    [r"코치|coach", r"테리|teri"], 80000, 350000)
watch("rolex-milgauss", "롤렉스 밀가우스", "롤렉스 밀가우스",
      [r"롤렉스|rolex", r"밀가우스|milgauss"], 8000000, 20000000)
watch("omega-de-ville", "오메가 드빌", "오메가 드빌",
      [r"오메가|omega", r"드\s*빌|de\s*ville"], 800000, 3500000)
watch("tissot-seastar", "티쏘 씨스타", "티쏘 씨스타",
      [r"티쏘|tissot", r"씨\s*스타|sea\s*star"], 300000, 800000)
watch("seiko-5-sports", "세이코5 스포츠", "세이코5 스포츠",
      [r"세이코|seiko", r"스포츠|sports"], 80000, 300000)
watch("casio-ga110", "카시오 지샥 GA-110", "지샥 GA-110",
      [r"지샥|g-?shock", r"ga\s*-?\s*110"], 40000, 130000)
watch("casio-gwm5610", "카시오 지샥 GWM-5610", "지샥 5610",
      [r"지샥|g-?shock", r"5610"], 60000, 200000)
watch("garmin-forerunner-255", "가민 포러너 255", "가민 255",
      [r"가민|garmin", r"255"], 150000, 400000)
watch("garmin-forerunner-955", "가민 포러너 955", "가민 955",
      [r"가민|garmin", r"955"], 250000, 600000)
watch("citizen-promaster", "시티즌 프로마스터", "시티즌 프로마스터",
      [r"시티즌|citizen", r"프로\s*마스터|promaster"], 150000, 500000)
watch("jungle-tissot-gentleman", "티쏘 르로크 클래식", "티쏘 클래식",
      [r"티쏘|tissot", r"클래식|classic"], 200000, 700000)
fash("tnf-hint", "노스페이스 힌트", "노스페이스 힌트",
     [r"노스\s*페이스|north\s*face", r"힌트|hint"], 80000, 300000)
fash("patagonia-r1", "파타고니아 R1", "파타고니아 R1",
     [r"파타고니아|patagonia", r"\br1\b"], 80000, 300000)
fash("arcteryx-squamish", "아크테릭스 스퀴미시", "아크테릭스 스퀴미시",
     [r"아크테릭스|arcteryx", r"스퀴미시|squamish"], 150000, 450000)
fash("canada-goose-sherbrooke", "캐나다구스 쉐르브룩", "캐나다구스 쉐르브룩",
     [r"캐나다\s*구스|canada\s*goose", r"쉐르\s*브룩|sherbrooke"], 500000, 1500000)
fash("polo-cardigan", "폴로 랄프로렌 가디건", "폴로 가디건",
     [r"폴로|polo", r"가디건|cardigan"], 50000, 200000)
fash("stone-island-padding", "스톤아일랜드 패딩", "스톤아일랜드 패딩",
     [r"스톤\s*아일랜드|stone\s*island", r"패딩|다운|크링클"], 300000, 1000000)
fash("supreme-tee", "슈프림 티셔츠", "슈프림 티셔츠",
     [r"슈프림|supreme", r"티셔츠|티\b|tee"], 50000, 250000)
fash("stussy-tee", "스투시 티셔츠", "스투시 티셔츠",
     [r"스투시|stussy|stüssy", r"티셔츠|티\b|tee"], 40000, 180000)
fash("hermes-scarf", "에르메스 스카프", "에르메스 스카프",
     [r"에르메스|hermes", r"스카프|scarf"], 300000, 1200000)
fash("chanel-earrings", "샤넬 귀걸이", "샤넬 귀걸이",
     [r"샤넬|chanel", r"귀걸이|이어링|earring"], 100000, 500000)
fash("dior-earrings", "디올 귀걸이", "디올 귀걸이",
     [r"디올|dior", r"귀걸이|이어링|earring"], 100000, 500000)
fash("tiffany-ring", "티파니 반지", "티파니 반지",
     [r"티파니|tiffany", r"반지|ring"], 100000, 600000)
fash("bvlgari-necklace", "불가리 목걸이", "불가리 목걸이",
     [r"불가리|bvlgari", r"목걸이|necklace"], 200000, 1000000)
cam("canon-5d-mark3", "캐논 EOS 5D Mark III", "캐논 5D Mark3",
    [r"5d\s*mark\s*(3|iii)|5d3|5d\s*iii"], 600000, 1500000)
cam("canon-6d", "캐논 EOS 6D", "캐논 6D",
    [r"\b6d\b"], 400000, 1000000, deny=[r"mark|ii"])
cam("nikon-d3500", "니콘 D3500", "니콘 D3500",
    [r"d\s*-?3500"], 250000, 700000)
cam("nikon-d7200", "니콘 D7200", "니콘 D7200",
    [r"d\s*-?7200"], 400000, 1000000)
cam("nikon-d810", "니콘 D810", "니콘 D810",
    [r"d\s*-?810\b"], 700000, 1600000)
cam("fuji-x100s", "후지필름 X100S", "후지 X100S",
    [r"x\s*-?100\s*s|x100s"], 500000, 1300000, deny=[r"t\b|f\b|v\b"])
cam("fuji-x-t10", "후지필름 X-T10", "후지 X-T10",
    [r"x\s*-?t10|x\s*-?t\s*10"], 300000, 800000)
cam("fuji-x-t2", "후지필름 X-T2", "후지 X-T2",
    [r"x\s*-?t\s*2\b|x\s*-?t2"], 500000, 1300000)
cam("lumix-g85", "파나소닉 G85", "파나소닉 G85",
    [r"\bg85\b|g\s*8[05]"], 300000, 900000)
cam("lumix-lx100", "파나소닉 LX100", "파나소닉 LX100",
    [r"lx\s*-?100"], 300000, 900000)
cam("sony-rx100", "소니 RX100", "소니 RX100",
    [r"rx\s*-?100(?!\s*m)|rx100(?!\s*m)"], 150000, 500000,
    deny=[r"m[2-7]|mark"])
cam("sony-rx100m5", "소니 RX100 Mark V", "소니 RX100M5",
    [r"rx\s*-?100\s*m5|rx100m5|rx\s*-?100\s*mark\s*(5|v)"], 500000, 1200000)
cam("canon-g7x", "캐논 G7X", "캐논 G7X",
    [r"g7x"], 300000, 900000, deny=[r"mark|iii|2|ii"])
lens("tamron-17-70", "탐론 17-70mm F2.8", "탐론 17-70",
     [r"17\s*-\s*70", r"2\.8"], 400000, 900000)
lens("sony-16-35-f4", "소니 FE 16-35mm F4 ZA", "소니 16-35 F4",
     [r"16\s*-\s*35", r"f\s*4\b"], 500000, 1200000)
lens("sony-24-70-f4", "소니 FE 24-70mm F4 ZA", "소니 24-70 F4",
     [r"24\s*-\s*70", r"f\s*4\b"], 300000, 800000)
lens("canon-rf-35-18", "캐논 RF 35mm F1.8", "캐논 RF 35 1.8",
     [r"rf\s*35", r"1\.8"], 300000, 700000)
lens("canon-rf-85-2", "캐논 RF 85mm F2", "캐논 RF 85 F2",
     [r"rf\s*85", r"f\s*2\b|2\b"], 400000, 900000)
lens("nikon-z-40-2", "니콘 Z 40mm F2", "니콘 Z 40 F2",
     [r"40\s*mm", r"f\s*2\b"], 200000, 500000)
lens("fuji-18-55", "후지논 18-55mm F2.8-4", "후지 18-55",
     [r"18\s*-\s*55"], 250000, 700000)
lens("sigma-18-35-18", "시그마 18-35mm F1.8", "시그마 18-35",
     [r"18\s*-\s*35", r"1\.8"], 400000, 900000)
act("dji-osmo-action-5", "DJI 오즈모 액션 5 프로", "오즈모 액션5",
    [r"액션\s*5|action\s*5"], 300000, 700000)
act("gopro-hero-8", "고프로 히어로 8 블랙", "고프로 히어로8",
    [r"히어로\s*8|hero\s*8|hero8"], 100000, 300000)
cam("dji-air-2s", "DJI 에어 2S 드론", "DJI 에어2S",
    [r"에어\s*2s|air\s*2s"], 400000, 1100000)
cam("dji-mini-2", "DJI 미니 2 드론", "DJI 미니2",
    [r"미니\s*2|mini\s*2"], 200000, 600000, deny=[r"se|미니\s*3|mini\s*4"])
cam("dji-avata-2", "DJI 아바타 2 FPV", "DJI 아바타2",
    [r"아바타\s*2|avata\s*2"], 500000, 1300000)
act("dji-rs4", "DJI RS 4 정벌", "DJI RS4",
    [r"rs\s*-?\s*4\b"], 350000, 800000)
phone("galaxy-s8", "갤럭시 S8", "갤럭시 S8",
      [r"s8(?!\d)"], 40000, 130000, deny=[r"\+|플러스|plus|울트라|s8\s*fe"])
phone("galaxy-s8-plus", "갤럭시 S8+", "갤럭시 S8+",
      [r"s8\s*\+|s8\+|s8\s*플러스"], 50000, 150000)
phone("galaxy-s9-plus", "갤럭시 S9+", "갤럭시 S9+",
      [r"s9\s*\+|s9\+|s9\s*플러스"], 50000, 150000)
phone("galaxy-note8", "갤럭시 노트8", "갤럭시 노트8",
      [r"노트\s*8|note\s*8"], 40000, 130000)
phone("galaxy-a52s", "갤럭시 A52s", "갤럭시 A52s",
      [r"a52s"], 100000, 250000)
phone("galaxy-a32", "갤럭시 A32", "갤럭시 A32",
      [r"a32"], 60000, 180000)
phone("galaxy-quantum2", "갤럭시 퀘텀2", "갤럭시 퀘텀2",
      [r"퀘텀\s*2|quantum\s*2"], 30000, 90000)
tab("ipad-pro-12-9-2020", "아이패드 프로 12.9 2020", "아이패드 프로 12.9 2020",
    [r"아이패드|ipad", r"12\.9|12\s*인치", r"2020|4세대"], 400000, 1200000)
tab("ipad-7", "아이패드 7세대", "아이패드 7",
    [r"아이패드|ipad", r"7\s*세대|7세대"], 150000, 450000)
cons("ps5-slim-digital", "플레이스테이션 5 슬림 디지털", "PS5 슬림 디지털",
     [r"ps5\s*(슬림|slim)", r"디지털|digital"], 400000, 850000)
cons("xbox-series-x-1tb", "엑스박스 시리즈 X", "엑스박스 시리즈X",
     [r"시리즈\s*x|series\s*x"], 400000, 900000, deny=[r"디지털|digital|원\s*x|one\s*x|패드만"])
cons("nintendo-switch-game", "닌텐도 스위치 게임 타이틀", "스위치 게임",
     [r"스위치|switch", r"게임|타이틀|칩"], 30000, 120000,
     deny=[r"본체|독|조이콘|프로\s*컨"])

# ==================================================================
#  v8.5 확장 — 스포츠·취미·음향·생활가전 마무리
# ==================================================================
golf("callaway-wood", "캘러웨이 우드", "캘러웨이 우드",
     [r"캘러웨이|callaway", r"우드|페이웨이|유틸"], 100000, 400000)
golf("taylormade-hybrid", "테일러메이드 유틸리티", "테일러 유틸",
     [r"테일러\s*메이드|taylormade", r"유틸|하이브리드|hybrid"], 80000, 300000)
golf("titleist-hybrid", "타이틀리스트 유틸리티", "타이틀리스트 유틸",
     [r"타이틀리스트|titleist", r"유틸|하이브리드"], 80000, 300000)
golf("ping-irons-general", "핑 아이언", "핑 아이언",
     [r"핑\b|ping", r"아이언|iron"], 300000, 1200000, deny=[r"g430|g425"])
golf("mizuno-irons-general", "미즈노 아이언", "미즈노 아이언",
     [r"미즈노|mizuno", r"아이언|iron"], 300000, 1200000, deny=[r"jpx\s*-?\s*9"])
golf("titleist-ts2-driver", "타이틀리스트 TS2 드라이버", "타이틀리스트 TS2",
     [r"타이틀리스트|titleist", r"ts\s*-?\s*2"], 100000, 350000)
golf("titleist-917-driver", "타이틀리스트 917 드라이버", "타이틀리스트 917",
     [r"타이틀리스트|titleist", r"917"], 100000, 300000)
golf("srixon-irons", "슬릭슨 아이언", "슬릭슨 아이언",
     [r"슬릭슨|srixon", r"아이언|iron"], 250000, 900000)
golf("cleveland-irons", "클리브랜드 아이언", "클리브랜드 아이언",
     [r"클리브랜드|cleveland", r"아이언|iron"], 200000, 700000)
golf("golf-club-fullset", "골프 클럽 풀세트", "골프 풀세트",
     [r"풀\s*세트|full\s*set"], 300000, 2000000, deny=[r"공구|수공구|드라이버\s*세트"])
golf("golf-shaft", "골프 샤프트", "골프 샤프트",
     [r"샤프트|shaft"], 50000, 300000, deny=[r"아이언\s*세트"])
golf("golf-swing-trainer", "골프 스윙 연습기", "스윙 연습기",
     [r"스윙\s*연습|연습기"], 30000, 150000)
golf("callaway-wedge", "캘러웨이 웨지", "캘러웨이 웨지",
     [r"캘러웨이|callaway", r"웨지|wedge"], 60000, 250000)
golf("taylormade-wedge", "테일러메이드 웨지", "테일러메이드 웨지",
     [r"테일러\s*메이드|taylormade", r"웨지|wedge"], 60000, 250000)
golf("ping-wedge", "핑 웨지", "핑 웨지",
     [r"핑\b|ping", r"웨지|wedge"], 60000, 250000)
camp("coleman-chair", "콜맨 캠핑의자", "콜맨 체어",
     [r"콜맨|coleman", r"체어|의자|chair"], 40000, 150000)
camp("camping-grill", "캠핑 그릴·바베큐", "캠핑 그릴",
     [r"그릴|grill|바베큐|bbq"], 40000, 300000, deny=[r"숯만|가스만"])
camp("camping-heater", "캠핑 히터·난로", "캠핑 난로",
     [r"캠핑\s*(난로|히터)|히터|난로"], 40000, 250000, deny=[r"전기요|온수매트"])
camp("camping-water-jug", "캠핑 워터저그", "워터저그",
     [r"워터\s*저그|water\s*jug"], 30000, 150000)
camp("camping-sleeping-pad", "캠핑 에어매트", "에어매트",
     [r"에어\s*매트|air\s*mat"], 40000, 250000, deny=[r"침대매트|아기"])
camp("camping-storage", "캠핑 수납박스", "캠핑 수납",
     [r"캠핑\s*수납|수납\s*박스|컨테이너\s*박스"], 30000, 150000)
camp("camping-folding-chair", "접이식 캠핑의자", "접이식 의자",
     [r"접이식\s*(의자|체어)"], 30000, 120000, deny=[r"헬리녹스|스노우피크|콜맨"])
camp("snowpeak-mug", "스노우피크 티타늄 머그", "스노우피크 머그",
     [r"스노우\s*피크|snow\s*peak", r"머그|mug|컵"], 40000, 120000)
camp("helinox-ground-chair", "헬리녹스 그라운드 체어", "그라운드 체어",
     [r"헬리녹스|helinox", r"그라운드|ground"], 80000, 250000)
camp("kovea-chair", "코베아 캠핑의자", "코베아 체어",
     [r"코베아|kovea", r"체어|의자"], 30000, 120000)
sport("tennis-shoes", "테니스화", "테니스화",
      [r"테니스\s*화"], 40000, 150000)
sport("badminton-shoes", "배드민턴화", "배드민턴화",
      [r"배드민턴\s*화"], 40000, 150000)
sport("yonex-badminton-general", "요넥스 배드민턴 라켓", "요넥스 라켓",
      [r"요넥스|yonex", r"배드민턴"], 60000, 250000)
sport("hiking-boots-general", "등산화", "등산화",
      [r"등산화|트레킹\s*화"], 40000, 200000, deny=[r"살로몬|라스포르티바"])
sport("hiking-backpack-general", "등산 배낭", "등산 배낭",
      [r"등산\s*배낭|백패킹\s*배낭"], 40000, 250000, deny=[r"오스프리|그레고리"])
sport("hiking-pole-general", "등산스틱", "등산스틱",
      [r"등산\s*스틱|등산\s*폴"], 30000, 150000, deny=[r"블랙\s*다이아몬드"])
sport("camp-stove-msr", "MSR 스토브", "MSR 스토브",
      [r"\bmsr\b"], 50000, 200000)
sport("ski-plate", "스키 플레이트", "스키 플레이트",
      [r"스키\s*플레이트|ski\s*plate"], 50000, 200000)
sport("snowboard-boots", "스노보드 부츠", "보드 부츠",
      [r"보드\s*부츠|스노보드\s*부츠"], 50000, 250000)
sport("climbing-chalk", "클라이밍 초크백", "초크백",
      [r"초크\s*백|chalk\s*bag"], 30000, 100000)
sport("fishing-bag", "낚시 가방", "낚시 가방",
      [r"낚시\s*가방|태클\s*박스"], 30000, 150000)
sport("fishing-reel-general", "낚시 릴", "낚시 릴",
      [r"릴|reel"], 40000, 300000, deny=[r"시마노|다이와|릴\s*대"])
sport("fitness-bike-general", "실내 운동 자전거", "실내 자전거",
      [r"실내\s*자전거|스피닝\s*바이크"], 80000, 500000)
sport("treadmill-general", "러닝머신", "러닝머신",
      [r"런닝\s*머신|러닝\s*머신"], 200000, 1500000)
hobby("rian-carseat", "리안 카시트", "리안 카시트",
      [r"리안|rian", r"카시트|카\s*시트"], 100000, 400000)
hobby("stroller-fedora", "페도라 유모차", "페도라 유모차",
      [r"페도라|fedora", r"유모차"], 100000, 500000)
hobby("baby-food-maker", "이유식 마스터기", "이유식 마스터기",
      [r"이유식"], 40000, 200000)
hobby("baby-bottle-warmer", "젖병 보온기", "젖병 보온기",
      [r"젖병\s*보온|분유\s*보온"], 30000, 120000)
hobby("baby-play-gym", "아기 챔바이·바운서", "아기 바운서",
      [r"챔바이|바운서|bouncer"], 30000, 150000)
hobby("yamaha-psr", "야마하 PSR 신디사이저", "야마하 PSR",
      [r"야마하|yamaha", r"psr"], 50000, 300000)
hobby("korg-kross", "코르그 KROSS", "코르그 KROSS",
      [r"코르그|korg", r"kross"], 300000, 800000)
hobby("guitar-pedal", "기타 이펙터", "기타 이펙터",
      [r"이펙터|페달|pedal"], 30000, 300000, deny=[r"피아노|서스테인"])
hobby("audio-interface-general", "오디오 인터페이스", "오디오 인터페이스",
      [r"오디오\s*인터페이스|audio\s*interface"], 50000, 400000,
      deny=[r"포커스라이트|스칼렛|uad|볼트"])
hobby("condenser-mic", "콘덴서 마이크", "콘덴서 마이크",
      [r"콘덴서\s*마이크|condenser"], 40000, 400000,
      deny=[r"슈어|shure|로드\b|rode"])
hobby("cello", "첼로", "첼로",
      [r"첼로|cello"], 200000, 1500000)
hobby("clarinet", "클라리넷", "클라리넷",
      [r"클라리넷|clarinet"], 100000, 800000)
hobby("lego-friends", "레고 프렌즈", "레고 프렌즈",
      [r"레고|lego", r"프렌즈|friends"], 30000, 150000)
hobby("lego-marvel", "레고 마벨", "레고 마벨",
      [r"레고|lego", r"마벨|marvel|어벤저"], 30000, 200000)
hobby("gunpla-hg", "건프라 HG", "건프라 HG",
      [r"건프라|건담|gunpla", r"\bhg\b|하이\s*그레이드"], 20000, 100000)
hobby("figure-general", "피규어", "피규어",
      [r"피규어|figure"], 30000, 300000, deny=[r"넨도로이드|건프라|건담"])
hobby("pokemon-card", "포켓몬 카드", "포켓몬 카드",
      [r"포켓몬\s*카드|pokemon\s*card"], 20000, 300000)
hobby("onepiece-card", "원피스 카드", "원피스 카드",
      [r"원피스\s*카드|one\s*piece\s*card"], 20000, 300000)
hobby("makita-grinder", "마끼다 그라인더", "마끼다 그라인더",
      [r"마끼다|makita", r"그라인더|grinder"], 40000, 200000)
hobby("bosch-hammer", "보쉬 함마드릴", "보쉬 함마",
      [r"보쉬|bosch", r"함마|hammer"], 60000, 300000)
hobby("pet-water-fountain", "펫 자동급수기", "자동급수기",
      [r"자동\s*급수|급수기|water\s*fountain"], 30000, 120000)
hobby("cat-wheel", "고양이 캣쉘", "캣쉘",
      [r"캣\s*쉘|cat\s*wheel"], 80000, 400000)
aud("sony-linkbuds", "소니 링크버즈", "링크버즈",
    [r"링크\s*버즈|linkbuds"], 50000, 150000)
aud("jbl-tune-520", "JBL 튠 520BT", "JBL 튠520",
    [r"튠\s*520|tune\s*520"], 20000, 80000)
aud("marshall-major", "마샬 메이저", "마샬 메이저",
    [r"메이저\s*[2-5]|major\s*[2-5]"], 60000, 200000)
aud("sennheiser-accentum", "젠하이저 액센텀", "액센텀",
    [r"액센텀|accentum"], 50000, 180000)
aud("bose-qc-earbuds-2", "보스 QC 이어버즈 2", "QC 이어버즈2",
    [r"이어\s*버즈|earbuds", r"2\b"], 150000, 400000)
aud("sony-wf-c500", "소니 WF-C500", "소니 C500",
    [r"c500"], 30000, 100000)
ap("apple-tv-4k", "애플 TV 4K", "애플 TV",
   [r"애플\s*tv|apple\s*tv"], 80000, 300000)
ap("ipad-smart-keyboard", "아이패드 스마트 키보드", "스마트 키보드",
   [r"스마트\s*키보드|매직\s*키보드\s*폴리오"], 80000, 350000)

# ==================================================================
#  v8.6 마무리 확장
# ==================================================================
shoe("nike-air-max-720", "나이키 에어맥스 720", "에어맥스 720",
     [r"에어\s*맥스\s*720|air\s*max\s*720"], 50000, 180000)
shoe("nike-pegasus-40", "나이키 페가수스 40", "페가수스 40",
     [r"페가수스|pegasus", r"40"], 50000, 160000)
shoe("yeezy-slide", "아디다스 이지 슬라이드", "이지 슬라이드",
     [r"이지|yeezy", r"슬라이드|slide"], 50000, 180000)
shoe("nb-990v2", "뉴발란스 990v2", "뉴발란스 990v2",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"990\s*v\s*2|990v2"], 80000, 280000)
shoe("nb-2002r-gtx", "뉴발란스 2002R 고어텍스", "2002R 고어텍스",
     [r"2002", r"고어\s*텍스|gore-?tex"], 100000, 300000)
shoe("vans-knu-skool", "반스 Knu Skool", "Knu Skool",
     [r"knu\s*skool|크누\s*스쿨"], 40000, 130000)
shoe("nike-sb-dunk", "나이키 SB 덩크", "SB 덩크",
     [r"\bsb\b", r"덩크|dunk"], 80000, 350000)
shoe("offwhite-out-of-office", "오프화이트 아웃오브오피스", "오프화이트 스니커",
     [r"오프\s*화이트|off-?white"], 200000, 800000)
shoe("golden-goose-superstar", "골든구스 슈퍼스타", "골든구스 슈퍼스타",
     [r"골든\s*구스|golden\s*goose", r"슈퍼\s*스타|superstar"], 150000, 500000)
shoe("birkenstock-zurich", "버켄스탁 취리히", "버켄스탁 취리히",
     [r"버켄스탁|birkenstock", r"취리히|zurich"], 60000, 200000)
bag("lv-capucines", "루이비통 카퓌신", "LV 카퓌신",
    [r"루이\s*비통|louis\s*vuitton|lv", r"카퓌신|capucines"], 1800000, 6000000)
bag("lv-pochette-accessoires", "루이비통 포쉐트 악세수아", "포쉐트 악세수아",
    [r"루이\s*비통|louis\s*vuitton|lv", r"포쉐트|pochette"], 300000, 1200000)
bag("chanel-coco-handle", "샤넬 코코핸들", "샤넬 코코핸들",
    [r"샤넬|chanel", r"코코\s*핸들|coco\s*handle"], 2000000, 7000000)
bag("dior-caro", "디올 카로", "디올 카로",
    [r"디올|dior", r"카로|caro"], 600000, 2000000)
bag("celine-besace", "셀린느 베사스", "셀린느 베사스",
    [r"셀린느|celine", r"베사스|besace"], 600000, 2000000)
bag("loewe-basket", "로에베 바스킷", "로에베 바스킷",
    [r"로에베|loewe", r"바스킷|basket"], 400000, 1500000)
bag("hermes-evelyne", "에르메스 에블린", "에르메스 에블린",
    [r"에르메스|hermes", r"에블린|evelyne"], 1000000, 4000000)
bag("miu-miu-bag", "미우미우 가방", "미우미우",
    [r"미우\s*미우|miu\s*miu"], 400000, 1500000)
bag("chloe-woody", "끌로에 우디", "끌로에 우디",
    [r"끌로에|chloe", r"우디|woody"], 200000, 800000)
watch("nomos-tangente", "노모스 탕겐테", "노모스",
      [r"노모스|nomos"], 1000000, 4000000)
fash("lemaire-jacket", "르메르 자켓", "르메르",
     [r"르메르|lemaire"], 200000, 900000)
fash("maison-kitsune-sweat", "메종키츠네 맨투맨", "메종키츠네",
     [r"메종\s*키츠네|maison\s*kitsune"], 80000, 300000)
fash("acne-studios", "아크네 스튜디오", "아크네",
     [r"아크네|acne\s*studios"], 150000, 600000)
fash("juunj-jacket", "준지 자켓", "준지",
     [r"준지|juun\.?\s*j"], 100000, 500000)
fash("wooyoungmi", "우영미 맨투맨", "우영미",
     [r"우영미|wooyoungmi"], 100000, 500000)
fash("comme-des-garcons", "꼼데가르송", "꼼데가르송",
     [r"꼼데|comme\s*des"], 80000, 400000)
fash("swarovski-necklace", "스와로브스키 목걸이", "스와로브스키",
     [r"스와로브스키|swarovski", r"목걸이|necklace"], 30000, 150000)
fash("pandora-bracelet", "판도라 팔찌", "판도라",
     [r"판도라|pandora", r"팔찌|bracelet"], 30000, 120000)
golf("callaway-irons-general", "캘러웨이 아이언", "캘러웨이 아이언",
     [r"캘러웨이|callaway", r"아이언|iron"], 300000, 1200000)
golf("taylormade-irons-general", "테일러메이드 아이언", "테일러 아이언",
     [r"테일러\s*메이드|taylormade", r"아이언|iron"], 300000, 1300000,
     deny=[r"p790|p770|p7mb|p7mc"])
golf("titleist-wood", "타이틀리스트 우드", "타이틀리스트 우드",
     [r"타이틀리스트|titleist", r"우드|페어웨이|유틸"], 100000, 400000)
golf("ping-wood", "핑 우드", "핑 우드",
     [r"핑\b|ping", r"우드|페어웨이|유틸"], 100000, 400000)
golf("putting-mat", "골프 퍼팅 연습기", "골프 퍼팅 연습",
     [r"퍼팅\s*연습|퍼터\s*매트|퍼팅\s*매트"], 30000, 150000)
golf("golf-glove", "골프 장갑", "골프 장갑",
     [r"골프\s*장갑"], 20000, 80000)
camp("tent-general", "캠핑 텐트", "캠핑 텐트",
     [r"텐트|tent"], 50000, 600000,
     deny=[r"콜맨|kzm|케이지엠|코베아|노르디스크|msr|스노우피크|어메니티|랜드락"])
camp("camping-cutlery", "캠핑 수저 세트", "캠핑 수저",
     [r"캠핑\s*(수저|커트러리|식기)"], 20000, 80000)
camp("camping-tote", "캠핑 토트백", "캠핑 토트",
     [r"캠핑\s*토트|루트\s*토트"], 30000, 120000)
camp("camping-table-one", "원테이블", "원테이블",
     [r"원\s*테이블|one\s*table"], 50000, 250000)
camp("camping-cart-general", "캠핑 카트", "캠핑 카트",
     [r"캠핑\s*카트|폴딩\s*카트"], 40000, 200000)
lens("sony-85-14-gm", "소니 FE 85mm F1.4 GM", "소니 85 GM",
     [r"85\s*mm", r"1\.4", r"\bgm\b|지엠"], 800000, 1800000)
lens("sony-70-200-f4", "소니 FE 70-200mm F4 G", "소니 70-200 F4",
     [r"70\s*-\s*200", r"f\s*4\b"], 700000, 1500000)
lens("canon-rf-15-35", "캐논 RF 15-35mm F2.8 L", "캐논 RF 15-35",
     [r"rf\s*15\s*-\s*35", r"2\.8"], 1500000, 3000000)
lens("fuji-33-14", "후지논 33mm F1.4", "후지 33mm 1.4",
     [r"33\s*mm", r"1\.4"], 400000, 900000)
lens("fuji-90-2", "후지논 90mm F2", "후지 90mm F2",
     [r"90\s*mm", r"f\s*2\b"], 400000, 900000)
lens("sigma-100-400", "시그마 100-400mm DG DN", "시그마 100-400",
     [r"100\s*-\s*400"], 700000, 1500000)
act("dji-om5", "DJI OM 5 스마트폰 정벌", "DJI OM5",
    [r"\bom\s*-?\s*5\b"], 50000, 150000)
tab("ipad-pro-10-5", "아이패드 프로 10.5", "아이패드 프로 10.5",
    [r"아이패드|ipad", r"10\.5|10\s*인치"], 200000, 600000)
tab("ipad-pro-9-7", "아이패드 프로 9.7", "아이패드 프로 9.7",
    [r"아이패드|ipad", r"9\.7"], 150000, 450000)
tab("ipad-mini-3", "아이패드 미니 3", "아이패드 미니 3",
    [r"미니\s*3|mini\s*3"], 100000, 300000, deny=[r"미니\s*[4-7]"])
iph("iphone-se1", "아이폰 SE 1세대", "아이폰 SE1",
    [r"se\s*1세대|se1|se\s*1\b"], 40000, 120000)
ap("airpods-1", "에어팟 1세대", "에어팟 1",
   [r"에어팟|airpods", r"1\s*세대"], 30000, 90000, deny=[r"프로|pro|2세대|3세대"])
ap("macbook-pro-14-m2", "맥북 프로 14 M2 Pro", "맥북 프로 14 M2",
   [r"프로|pro", r"14", r"m2"], 1000000, 2400000,
   deny=[r"m1|m3|m4|16\s*인치"], sd=[r"512|1tb|맥스|max"])
hobby("baby-potty", "유아 변기", "유아 변기",
      [r"유아\s*변기|아기\s*변기"], 30000, 100000)
hobby("drum-cymbal", "드럼 심벌", "드럼 심벌",
      [r"심벌|cymbal"], 40000, 300000)
hobby("harmonica", "하모니카", "하모니카",
      [r"하모니카|harmonica"], 30000, 150000)
hobby("lego-creator", "레고 크리에이터", "레고 크리에이터",
      [r"레고|lego", r"크리에이터|creator"], 30000, 200000)
hobby("lego-speed-champions", "레고 스피드 챔프언스", "레고 스피드",
      [r"레고|lego", r"스피드\s*챔프언스|speed\s*champions"], 30000, 150000)
hobby("pokemon-figure", "포켓몬 피규어", "포켓몬 피규어",
      [r"포켓몬", r"피규어|figure"], 20000, 150000)

# ==================================================================
#  v8.7 미세 확장
# ==================================================================
shoe("nike-air-huarache", "나이키 에어 허라치", "에어 허라치",
     [r"허라치|huarache"], 40000, 150000)
shoe("nike-court-vision", "나이키 코트 비전", "코트 비전",
     [r"코트\s*비전|court\s*vision"], 30000, 100000)
shoe("nb-996", "뉴발란스 996", "뉴발란스 996",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"996"], 50000, 200000)
shoe("nb-1500", "뉴발란스 1500", "뉴발란스 1500",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"1500"], 80000, 250000)
shoe("asics-gel-kayano-26", "아식스 젤 카야노 26", "젤 카야노 26",
     [r"아식스|asics", r"카야노|kayano", r"26"], 50000, 150000)
shoe("asics-gel-cumulus", "아식스 젤 쿠마루스", "젤 쿠마루스",
     [r"아식스|asics", r"쿠마루스|cumulus"], 40000, 140000)
shoe("hoka-rincon", "호카 린콘", "호카 린콘",
     [r"호카|hoka", r"린콘|rincon"], 50000, 160000)
shoe("salomon-sense-ride", "살로몬 센스 라이드", "센스 라이드",
     [r"살로몬|salomon", r"센스|sense"], 60000, 180000)
shoe("on-cloud-swift", "온 러닝 클라우드 스윙프트", "클라우드 스윙프트",
     [r"온\s*러닝|on\s*running", r"스윙\s*프트|swift"], 80000, 220000)
shoe("puma-clyde", "푸마 클라이드", "푸마 클라이드",
     [r"푸마|puma", r"클라이드|clyde"], 40000, 130000)
shoe("vans-era", "반스 에라", "반스 에라",
     [r"반스|vans", r"에라|era"], 30000, 90000)
shoe("dr-martin-jadon", "닥터마틴 제이든", "닥터마틴 제이든",
     [r"닥터\s*마틴|dr\.?\s*martin", r"제이든|jadon"], 80000, 250000)
bag("prada-camera-bag", "프라다 카메라백", "프라다 카메라백",
    [r"프라다|prada", r"카메라\s*백|camera\s*bag"], 300000, 1200000)
bag("gucci-tote", "구찌 토트백", "구찌 토트",
    [r"구찌|gucci", r"토트|tote"], 300000, 1200000)
bag("burberry-backpack", "버버리 백팩", "버버리 백팩",
    [r"버버리|burberry", r"백팩|배낭|backpack"], 200000, 800000)
bag("coach-backpack", "코치 백팩", "코치 백팩",
    [r"코치|coach", r"백팩|배낭|backpack"], 80000, 300000)
watch("garmin-approach", "가민 어프로치 골프시계", "가민 어프로치",
      [r"가민|garmin", r"어프로치|approach"], 150000, 500000)
fash("tnf-windbreaker", "노스페이스 바람막이", "노스페이스 바람막이",
     [r"노스\s*페이스|north\s*face", r"바람막이|윈드브래이커|windbreaker"], 40000, 180000)
fash("nike-windbreaker", "나이키 바람막이", "나이키 바람막이",
     [r"나이키|nike", r"바람막이|윈드브래이커|windbreaker"], 30000, 150000)
fash("adidas-track-jacket", "아디다스 트렉탑", "아디다스 트렉탑",
     [r"아디다스|adidas", r"트렉\s*탑|트랙\s*탑|track\s*top"], 30000, 120000)
sport("tennis-bag", "테니스 라켓 가방", "테니스 가방",
      [r"테니스\s*가방|라켓\s*가방"], 30000, 120000)
sport("badminton-bag", "배드민턴 라켓 가방", "배드민턴 가방",
      [r"배드민턴\s*가방"], 30000, 100000)
sport("surfboard", "서프보드", "서프보드",
      [r"서프\s*보드|서핑\s*보드|surfboard"], 150000, 800000)
sport("yoga-mat", "요가 매트", "요가매트",
      [r"요가\s*매트|yoga\s*mat"], 20000, 90000)
sport("pullup-bar", "철봉", "철봉",
      [r"철봉|풀업\s*바"], 30000, 120000)
sport("camping-cooler-bag", "캠핑 쿨러백", "쿨러백",
      [r"쿨러\s*백|cooler\s*bag"], 20000, 100000)
lens("sony-16-50", "소니 E 16-50mm PZ", "소니 16-50",
     [r"16\s*-\s*50"], 40000, 150000)
lens("sony-28-70", "소니 FE 28-70mm", "소니 28-70",
     [r"28\s*-\s*70"], 80000, 250000)
lens("canon-ef-50-14", "캐논 EF 50mm F1.4", "캐논 50 1.4",
     [r"50\s*mm", r"1\.4"], 150000, 400000)
lens("canon-ef-85-18", "캐논 EF 85mm F1.8", "캐논 85 1.8",
     [r"85\s*mm", r"1\.8"], 150000, 400000)
lens("nikon-35-18", "니콘 AF-S 35mm F1.8", "니콘 35 1.8",
     [r"35\s*mm", r"1\.8"], 100000, 300000)
act("gopro-hero-7", "고프로 히어로 7 블랙", "고프로 히어로7",
    [r"히어로\s*7|hero\s*7|hero7"], 80000, 250000)
act("dji-rs3-pro", "DJI RS 3 프로", "DJI RS3 프로",
    [r"rs\s*-?\s*3\s*프로|rs3\s*pro"], 300000, 800000)

# ==================================================================
#  v8.8 마감 보강
# ==================================================================
shoe("nike-air-max-plus", "나이키 에어맥스 플러스", "에어맥스 플러스",
     [r"에어\s*맥스\s*플러스|air\s*max\s*plus"], 60000, 200000)
shoe("nb-998", "뉴발란스 998", "뉴발란스 998",
     [r"뉴발|new\s*balance|newbalance|\bnb\b", r"998"], 60000, 200000)
shoe("adidas-forum-mid", "아디다스 포럼 미드", "포럼 미드",
     [r"아디다스|adidas", r"포럼|forum"], 40000, 130000)
shoe("asics-gel-kayano-28", "아식스 젤 카야노 28", "젤 카야노 28",
     [r"아식스|asics", r"카야노|kayano", r"28"], 50000, 150000)
shoe("hoka-clifton-8", "호카 클리프톤 8", "호카 클리프톤 8",
     [r"호카|hoka", r"클리프톤|clifton", r"8"], 50000, 160000)
shoe("nike-air-zoom-tempo", "나이키 에어줌 템포", "에어줌 템포",
     [r"에어\s*줌|air\s*zoom", r"템포|tempo"], 60000, 200000)
shoe("puma-rsx", "푸마 RS-X", "푸마 RS-X",
     [r"푸마|puma", r"rs\s*-?\s*x"], 30000, 100000)
bag("chanel-mini-flap", "샤넬 미니 플랩백", "샤넬 미니 플랩",
    [r"샤넬|chanel", r"미니\s*플랩|mini\s*flap"], 2000000, 6000000)
bag("lv-speedy-bandouliere", "루이비통 스피디 반둘리에르", "스피디 반둘리에르",
    [r"루이\s*비통|louis\s*vuitton|lv", r"스피디|speedy", r"반\s*둘리에르|bandouli"], 600000, 2200000)
bag("gucci-ophidia-mini", "구찌 오피디아 미니", "오피디아 미니",
    [r"구찌|gucci", r"오피디아|ophidia", r"미니|mini"], 300000, 1000000)
bag("dior-bobby", "디올 바비", "디올 바비",
    [r"디올|dior", r"바비|bobby"], 800000, 2500000)
bag("celine-classic-box", "셀린느 클래식 박스", "셀린느 박스백",
    [r"셀린느|celine", r"박스|box"], 800000, 2500000)
watch("casio-gbd200", "카시오 지샥 GBD-200", "지샥 GBD-200",
      [r"지샥|g-?shock", r"gbd\s*-?\s*200"], 60000, 200000)
watch("garmin-vivosmart", "가민 비보스맛트", "가민 비보스맛트",
      [r"가민|garmin", r"비보\s*스맛트|vivosmart"], 30000, 120000)
fash("arcteryx-beta-sv", "아크테릭스 베타 SV", "아크테릭스 베타 SV",
     [r"아크테릭스|arcteryx", r"베타|beta", r"\bsv\b"], 350000, 1000000)
fash("tnf-fleece-jacket", "노스페이스 플리스 자켓", "노스페이스 플리스",
     [r"노스\s*페이스|north\s*face", r"플리스|fleece"], 50000, 200000)
fash("columbia-padding", "컬럼비아 패딩", "컬럼비아 패딩",
     [r"컬럼비아|columbia", r"패딩|다운|구스"], 40000, 180000)
fash("nike-club-hoodie", "나이키 클럽 후디", "나이키 클럽 후디",
     [r"나이키|nike", r"클럽|club", r"후디|후드|hoodie"], 30000, 120000)
fash("adidas-firebird", "아디다스 파이어버드 져지", "아디다스 파이어버드",
     [r"아디다스|adidas", r"파이어\s*버드|firebird"], 30000, 120000)

# ==================================================================
#  엔트리 빌더
# ==================================================================
# 애플 액세서리 정의에 맥북용 제외어를 그대로 상속하면서
# 제품 자신을 가리키는 제외어(예: 맥미니 정의에 '맥미니')가 같이 들어가는 것을 막는다.
SELF_DENY_FIX = {
    "mac-mini-": [r"맥\s*미니"],
    "imac-": [r"아이맥"],
    "mac-studio-": [r"맥\s*스튜디오"],
    "apple-watch-": [r"아이맥", r"맥\s*미니", r"맥\s*스튜디오", r"상판", r"키캡", r"팜레스트", r"맥북"],
    "airpods-": [r"아이맥", r"맥\s*미니", r"맥\s*스튜디오", r"상판", r"키캡", r"팜레스트", r"맥북"],
    "homepod-": [r"아이맥", r"맥\s*미니", r"맥\s*스튜디오", r"상판", r"키캡", r"팜레스트", r"맥북"],
    "apple-pencil-": [r"아이맥", r"맥\s*미니", r"맥\s*스튜디오", r"상판", r"키캡", r"팜레스트", r"맥북"],
    "magic-keyboard": [r"아이맥", r"맥\s*미니", r"맥\s*스튜디오", r"상판", r"키캡", r"팜레스트", r"맥북"],
}


def build():
    """ROWS → spec._entry 형식 모델 목록(중복·정규식 검증 포함)."""
    out, seen = [], {m["slug"] for m in spec.MODELS}
    for r in ROWS:
        if r["slug"] in seen:
            continue
        must = r["must"]
        deny = r["deny"]
        for _prefix, _drop in SELF_DENY_FIX.items():
            if r["slug"].startswith(_prefix):
                deny = [p for p in deny if p not in _drop]
                break
        for pat in must + deny:
            try:
                re.compile(pat)
            except re.error as exc:  # 잘못된 정규식은 빌드 단계에서 바로 드러낸다
                raise ValueError(f"{r['slug']}: 잘못된 정규식 {pat!r} — {exc}") from None
        out.append({
            "slug": r["slug"], "name": r["name"], "short": r["short"],
            "category": r["category"],
            "category_name": spec.CATEGORY_LABELS[r["category"]],
            "queries": r["queries"],
            "must": must, "deny": deny,
            "min": r["min"], "max": r["max"],
            "stats_deny": r["stats_deny"],
            "new_query": r["new_query"],
        })
        seen.add(r["slug"])
    return out
