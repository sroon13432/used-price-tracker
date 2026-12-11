# -*- coding: utf-8 -*-
"""번개장터 공개 검색 API에서 실제 중고 매물을 수집한다.

- 모델당 검색어 최대 2페이지(60건 단위) → 60~200건, 요청 사이 0.3~0.5초 대기.
- 원본은 data/raw/{slug}.json 에 남기고(근거 보존), 필터·통계는 원본에서 재계산 가능.
- 체크포인트: data/raw/{slug}.json 이 최근(SKIP_HOURS 이내) 것이면 재사용하고 건너뛴다.
  --force 를 주면 다시 받는다.
- 통계는 '중고' 매물만: 미개봉·새제품 표기, 상위 구성(고용량), 한정판은 목록에는
  남기되 중고 시세 계산에서는 뺀다(stats_deny).

사용:
  python3 collect.py                 # 전체 모델(최근 수집분은 건너뜀)
  python3 collect.py --force         # 전체 다시 수집
  python3 collect.py sony-rx10m3     # 특정 모델만 다시 수집
  python3 collect.py --pages 3       # 페이지 수 조정
"""
import json
import os
import random
import re
import statistics
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec import MODELS, NEW_WORDS, GLOBAL_DENY  # noqa: E402

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
KST = timezone(timedelta(hours=9))

API = "https://api.bunjang.co.kr/api/search/v8/web/search"
# 2026-12: api 호스트는 CloudFront가 UA를 보고 403을 돌려준다. 통과하는 UA가 시기에 따라
# 바뀌므로(12-09까지 모바일 UA → 12-10부터 일반 UA) 403이면 두 UA를 번갈아 시도한다.
UA_MAIN = os.environ.get("BUNJANG_UA", "Mozilla/5.0")
UA_ALT = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
          "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
          "Mobile/15E148 Safari/604.1")
HEADERS = {
    "User-Agent": UA_MAIN,
    "Referer": "https://m.bunjang.co.kr/",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9",
}
PAGES = int(os.environ.get("BUNJANG_PAGES", "2"))
SIZE = 60
DELAY_MIN = float(os.environ.get("BUNJANG_DELAY_MIN", "0.3"))
DELAY_MAX = float(os.environ.get("BUNJANG_DELAY_MAX", "0.5"))
SKIP_HOURS = float(os.environ.get("BUNJANG_SKIP_HOURS", "12"))
LISTING_URL = "https://m.bunjang.co.kr/products/{pid}"

TAGS = [
    ("풀박스", r"풀박|풀\s*박스|full\s*box"),
    ("박스있음", r"박스"),
    ("배터리효율", r"배터리"),
    ("AS/보증", r"\bas\b|보증|무상"),
    ("급처", r"급처|급매|급전"),
    ("직거래", r"직거래"),
    ("미개봉/새것", "|".join(NEW_WORDS)),
]

_state = {"consecutive_fail": 0}


def sleep_a_bit():
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


def fetch_page(q, cursor=None, tries=3):
    params = {"q": q, "policyKey": "pw.product.keyword", "size": SIZE, "sort": "date"}
    if cursor:
        params["cursor"] = cursor
    for attempt in range(tries):
        try:
            r = requests.get(API, params=params, headers=HEADERS, timeout=25)
            if r.status_code == 200:
                _state["consecutive_fail"] = 0
                return r.json()["data"]["responses"]["mainGrid"]["searchResponse"]
            print(f"  ! HTTP {r.status_code} {q!r} (attempt {attempt+1})")
            if r.status_code == 403:  # UA 판정이면 다음 시도에서 다른 UA로
                HEADERS["User-Agent"] = (UA_ALT if HEADERS["User-Agent"] == UA_MAIN
                                         else UA_MAIN)
                time.sleep(3.0 * (attempt + 1))
            elif r.status_code == 429:
                time.sleep(20.0 * (attempt + 1))
            else:
                time.sleep(3.0)
        except Exception as e:  # noqa: BLE001
            print(f"  ! {type(e).__name__}: {e} ({q!r}, attempt {attempt+1})")
            time.sleep(3.0)
    _state["consecutive_fail"] += 1
    return None


def collect_query(q):
    items, cursor, total = [], None, None
    for _ in range(PAGES):
        resp = fetch_page(q, cursor)
        if not resp:
            break
        total = resp.get("totalCount")
        batch = [it for it in resp.get("data", []) if it.get("type") == "PRODUCT"]
        for it in batch:
            items.append({
                "pid": it["pid"],
                "name": it.get("name", ""),
                "price": it.get("price"),
                "status": it.get("status"),
                "updated_at": it.get("updatedAt"),
                "ad": bool(it.get("ad")),
                "favorites": it.get("favoriteCount"),
                "uid": (it.get("shop") or {}).get("uid"),
                "query": q,
            })
        cursor = resp.get("nextCursor")
        # 한 페이지 응답에는 광고·비상품(type != PRODUCT)이 섞여 들어온다. 60건 중 PRODUCT가
        # 53건인 날에는 len(batch) < SIZE 조건이 참이 되어 2페이지를 못 받고 멈췄다(12-11 확인).
        # 페이지가 찼는지는 응답 전체 건수로 보고, 다음 페이지는 nextCursor 유무로만 판단한다.
        if not cursor or not resp.get("data"):
            break
        sleep_a_bit()
    return items, total


def hit_global_deny(name):
    low = name.lower()
    for m in GLOBAL_DENY:
        if re.search(m, low):
            return m
    return None


def missing_must(model, name):
    """must 조건 중 빠진 것이 있으면 그 패턴을 돌려준다."""
    low = name.lower()
    for m in model.get("must", []):
        if not re.search(m, low):
            return m
    return None


def hit_deny(model, name):
    """deny 조건에 걸리면 그 패턴을 돌려준다."""
    low = name.lower()
    for m in model.get("deny", []):
        if re.search(m, low):
            return m
    return None


def tags_of(title):
    return [label for label, pat in TAGS if re.search(pat, title.lower())]


def stats_from(prices):
    prices = sorted(p for p in prices if p > 0)
    n = len(prices)
    if n == 0:
        return {"count": 0, "median": None, "mean": None, "p25": None, "p75": None}
    if n < 6:
        return {
            "count": n,
            "median": int(statistics.median(prices)),
            "mean": int(round(statistics.mean(prices))),
            "p25": int(prices[0]),
            "p75": int(prices[-1]),
            "min": int(prices[0]),
            "max": int(prices[-1]),
            "small_sample": True,
        }
    q1, _, q3 = statistics.quantiles(prices, n=4)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    kept = [p for p in prices if lo <= p <= hi]
    return {
        "count": len(kept),
        "count_before_iqr": n,
        "median": int(statistics.median(kept)),
        "mean": int(round(statistics.mean(kept))),
        "p25": int(statistics.quantiles(kept, n=4)[0]),
        "p75": int(statistics.quantiles(kept, n=4)[2]),
        "min": int(kept[0]),
        "max": int(kept[-1]),
    }


def filter_items(model, dedup, collected_at):
    """중복 제거된 원본 매물 → 필터 통과 매물 + 통계 표본."""
    listings, stats_prices = [], []
    new_count = variant_count = 0
    for it in dedup:
        title = it["name"]
        if it["ad"]:
            continue
        if it["status"] != "SELLING":
            continue
        if hit_global_deny(title):
            continue
        if missing_must(model, title):
            continue
        if hit_deny(model, title):
            continue
        price = it["price"] or 0
        if price < model["min"] or price > model["max"]:
            continue

        is_new = bool(re.search("|".join(NEW_WORDS), title.lower()))
        is_variant = False
        if model.get("stats_deny"):
            is_variant = bool(re.search("|".join(model["stats_deny"]), title.lower()))
        if is_new:
            new_count += 1
        elif is_variant:
            variant_count += 1
        else:
            stats_prices.append(price)

        listings.append({
            "pid": it["pid"],
            "title": title,
            "price": price,
            "status": it["status"],
            "updated_at": it["updated_at"],
            "url": LISTING_URL.format(pid=it["pid"]),
            "favorites": it["favorites"],
            "tags": tags_of(title),
            "condition": "미개봉/새제품" if is_new else ("상위구성" if is_variant else "중고"),
        })
    listings.sort(key=lambda x: x["updated_at"] or "", reverse=True)
    return listings, stats_prices, new_count, variant_count


def entry_of(model, raw):
    """raw 결과(dict) → models_raw.json 에 들어갈 모델 요약."""
    return {
        "slug": model["slug"],
        "name": model["name"],
        "short": model["short"],
        "category": model["category"],
        "category_name": model["category_name"],
        "new_query": model.get("new_query"),
        "search_totals": raw["search_totals"],
        "fetched": raw["fetched"],
        "unique": raw["unique"],
        "kept": raw["kept"],
        "used_for_stats": raw["used_for_stats"],
        "excluded_new": raw["excluded_new"],
        "excluded_variant": raw["excluded_variant"],
        "stats": raw["stats"],
        "listings": raw["listings"],
        "collected_at": raw["collected_at"],
    }


def is_fresh(path):
    if not path.exists():
        return False
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        t = datetime.fromisoformat(d["collected_at"])
        if t.tzinfo is None:
            t = t.replace(tzinfo=KST)
        age_h = (datetime.now(KST) - t).total_seconds() / 3600
        # 표본 0건이어도 검색 자체가 0건이면(진짜 매물 없음) 최근 수집분을 재사용한다.
        # 그렇지 않으면 그런 모델을 매 실행마다 다시 긁어 수집 예산을 낭비한다.
        empty_search = not any((d.get("search_totals") or {}).values())
        return age_h <= SKIP_HOURS and (d.get("fetched", 0) > 0 or empty_search)
    except Exception:  # noqa: BLE001
        return False


def collect_model(model, collected_at):
    slug = model["slug"]
    raw_items, totals = [], {}
    for q in model["queries"]:
        items, total = collect_query(q)
        totals[q] = total
        print(f"  - {q!r}: {len(items)}건 (검색결과 {total})")
        raw_items.extend(items)
        sleep_a_bit()

    seen, seen_sig, dedup = set(), set(), []
    for it in raw_items:
        if it["pid"] in seen:
            continue
        sig = (it.get("uid"), it["name"].strip(), it["price"])  # 같은 판매자의 같은 글 중복 제거
        if sig in seen_sig:
            continue
        seen.add(it["pid"])
        seen_sig.add(sig)
        dedup.append(it)

    listings, stats_prices, new_count, variant_count = filter_items(model, dedup, collected_at)
    st = stats_from(stats_prices)
    raw = {
        "slug": slug,
        "queries": model["queries"],
        "search_totals": totals,
        "fetched": len(raw_items),
        "unique": len(dedup),
        "kept": len(listings),
        "used_for_stats": len(stats_prices),
        "excluded_new": new_count,
        "excluded_variant": variant_count,
        "dropped": len(dedup) - len(listings),
        "stats": st,
        "listings": listings,
        "collected_at": collected_at,
    }
    (RAW / f"{slug}.json").write_text(
        json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    return raw


def save(models_out):
    order = [m["slug"] for m in MODELS]
    known = {m["slug"] for m in MODELS}
    models_out = [m for m in models_out if m["slug"] in known]
    models_out.sort(key=lambda m: order.index(m["slug"]))
    dest = ROOT / "data" / "models_raw.json"
    tmp = dest.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps({"collected_at": datetime.now(KST).isoformat(timespec="seconds"),
                    "source": "bunjang", "models": models_out},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(dest)
    return models_out


def main(argv):
    force = "--force" in argv
    limit = None
    only = set()
    args = [a for a in argv[1:] if a != "--force"]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--pages":
            globals()["PAGES"] = int(args[i + 1])
            i += 2
            continue
        if a == "--limit":
            limit = int(args[i + 1])
            i += 2
            continue
        if a in ("--min-delay", "--max-delay"):
            globals()["DELAY_MIN" if a == "--min-delay" else "DELAY_MAX"] = float(args[i + 1])
            i += 2
            continue
        if a.startswith("--"):
            i += 1
            continue
        only.add(a)
        i += 1

    RAW.mkdir(parents=True, exist_ok=True)
    collected_at = datetime.now(KST).isoformat(timespec="seconds")
    prev_path = ROOT / "data" / "models_raw.json"
    pool = {}
    if prev_path.exists():  # 이미 수집된 모델은 결과를 유지
        for m in json.loads(prev_path.read_text(encoding="utf-8"))["models"]:
            pool[m["slug"]] = m

    models_out = []
    done = reused = 0
    for idx, model in enumerate(MODELS, 1):
        slug = model["slug"]
        if only and slug not in only:
            if slug in pool:
                models_out.append(pool[slug])
            continue
        raw_path = RAW / f"{slug}.json"
        if not force and is_fresh(raw_path):
            raw = json.loads(raw_path.read_text(encoding="utf-8"))
            models_out.append(entry_of(model, raw))
            reused += 1
            print(f"[{idx}/{len(MODELS)}] {slug} — 최근 수집분 재사용 "
                  f"({raw['collected_at']}, 중고 {raw['stats'].get('count')}건)")
            continue
        print(f"[{idx}/{len(MODELS)}] {slug}")
        try:
            raw = collect_model(model, collected_at)
        except KeyboardInterrupt:
            print("중단 — 지금까지 수집분 저장")
            save(models_out + [pool[s] for s in pool if s not in {m['slug'] for m in models_out}])
            raise
        models_out.append(entry_of(model, raw))
        done += 1
        st = raw["stats"]
        med = st.get("median")
        print(f"  => 중고 {st.get('count')}건 / 중앙값 {med:,}원" if med else "  => 표본 없음")
        save(models_out + [pool[s] for s in pool if s not in {m['slug'] for m in models_out}])
        if limit and done >= limit:
            print(f"--limit {limit} 도달: 여기까지 저장하고 멈춥니다(다음 실행에서 이어감).")
            break
        if _state["consecutive_fail"] >= 8:
            print("연속 요청 실패가 많아 중단합니다. 잠시 후 다시 실행하면 이어서 수집합니다.")
            break
        sleep_a_bit()

    final = save(models_out + [pool[s] for s in pool if s not in {m['slug'] for m in models_out}])
    zero = [m["slug"] for m in final if not (m["stats"].get("count") or 0)]
    print(f"\n저장: data/models_raw.json — {len(final)}개 모델 "
          f"(신규 수집 {done}, 재사용 {reused}, 표본 0건 {len(zero)})")
    if zero:
        print("표본 0건:", ", ".join(zero))


if __name__ == "__main__":
    main(sys.argv)
