# -*- coding: utf-8 -*-
"""번개장터 공개 검색 API에서 실제 중고 매물을 수집한다.

- 대량 요청 없이: 검색어당 최대 3페이지(60건 단위), 요청 사이 1.6~2.4초 대기.
- 원본은 data/raw/{slug}.json 에 남기고(근거 보존), 필터·통계는 원본에서 재계산 가능.
- 통계는 '중고' 매물만: 미개봉·새제품 표기, 상위 구성(고용량), 한정판은 목록에는
  남기되 중고 시세 계산에서는 뺀다(stats_deny).
"""
import json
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
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"),
    "Referer": "https://m.bunjang.co.kr/",
    "Accept": "application/json, text/plain, */*",
}
PAGES = 4
SIZE = 60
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


def sleep_a_bit():
    time.sleep(random.uniform(1.6, 2.4))


def fetch_page(q, cursor=None, tries=2):
    params = {"q": q, "policyKey": "pw.product.keyword", "size": SIZE, "sort": "date"}
    if cursor:
        params["cursor"] = cursor
    for attempt in range(tries):
        try:
            r = requests.get(API, params=params, headers=HEADERS, timeout=25)
            if r.status_code == 200:
                return r.json()["data"]["responses"]["mainGrid"]["searchResponse"]
            print(f"  ! HTTP {r.status_code} {q!r} (attempt {attempt+1})")
        except Exception as e:  # noqa: BLE001
            print(f"  ! {type(e).__name__}: {e} ({q!r}, attempt {attempt+1})")
        time.sleep(3.0)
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
        if not cursor or len(batch) < SIZE:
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


def main(argv):
    only = set(argv[1:])          # 특정 모델만 다시 수집할 때: python3 collect.py sony-rx10m3
    RAW.mkdir(parents=True, exist_ok=True)
    now = datetime.now(KST)
    collected_at = now.isoformat(timespec="seconds")
    out = {"collected_at": collected_at, "source": "bunjang", "models": []}
    prev_path = ROOT / "data" / "models_raw.json"
    if only and prev_path.exists():   # 다시 돌리지 않은 모델은 기존 결과를 그대로 유지
        for m in json.loads(prev_path.read_text(encoding="utf-8"))["models"]:
            if m["slug"] not in only:
                out["models"].append(m)

    for model in MODELS:
        slug = model["slug"]
        if only and slug not in only:
            continue
        print(f"[{slug}]")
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

        listings, dropped = [], []
        stats_prices = []
        new_count = variant_count = 0
        for it in dedup:
            title = it["name"]
            if it["ad"]:
                dropped.append({**it, "reason": "광고"})
                continue
            if it["status"] != "SELLING":
                dropped.append({**it, "reason": "판매종료"})
                continue
            why = hit_global_deny(title)
            if why:
                dropped.append({**it, "reason": f"구매/매입글({why})"})
                continue
            why = missing_must(model, title)
            if why:
                dropped.append({**it, "reason": f"필수조건 불일치({why})"})
                continue
            why = hit_deny(model, title)
            if why:
                dropped.append({**it, "reason": f"제외어({why})"})
                continue
            price = it["price"] or 0
            if price < model["min"] or price > model["max"]:
                dropped.append({**it, "reason": f"가격범위 밖({price:,}원)"})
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
        st = stats_from(stats_prices)

        (RAW / f"{slug}.json").write_text(json.dumps({
            "slug": slug,
            "queries": model["queries"],
            "search_totals": totals,
            "fetched": len(raw_items),
            "unique": len(dedup),
            "kept": len(listings),
            "used_for_stats": len(stats_prices),
            "excluded_new": new_count,
            "excluded_variant": variant_count,
            "dropped": len(dropped),
            "stats": st,
            "listings": listings,
            "dropped_samples": dropped[:40],
            "collected_at": collected_at,
        }, ensure_ascii=False, indent=1), encoding="utf-8")

        out["models"].append({
            "slug": slug,
            "name": model["name"],
            "short": model["short"],
            "category": model["category"],
            "category_name": model["category_name"],
            "new_query": model["new_query"],
            "search_totals": totals,
            "fetched": len(raw_items),
            "unique": len(dedup),
            "kept": len(listings),
            "used_for_stats": len(stats_prices),
            "excluded_new": new_count,
            "excluded_variant": variant_count,
            "stats": st,
            "listings": listings,
            "collected_at": collected_at,
        })
        med = st["median"]
        print(f"  => 중고 {len(stats_prices)}건 / 중앙값 {med:,}원" if med else "  => 표본 없음")
        sleep_a_bit()

    order = [m["slug"] for m in MODELS]
    out["models"].sort(key=lambda m: order.index(m["slug"]))
    (ROOT / "data" / "models_raw.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("저장: data/models_raw.json")


if __name__ == "__main__":
    main(sys.argv)
