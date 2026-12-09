# 배포 절차 (GitHub Pages)

**현재 상태: 라이브** — https://sroon13432.github.io/used-price-tracker/

| 항목 | 값 |
| --- | --- |
| 저장소 | `sroon13432/used-price-tracker` (Public) |
| Pages 소스 | 브랜치 `gh-pages` / 루트(`/`) |
| 배포 대상 폴더 | 로컬 `docs/` (빌드 산출물) |
| HTTPS | 강제 사용 |

## 일상 배포 (데이터 갱신할 때)

```bash
cd projects/used-price-tracker
python3 collect.py          # 번개장터 수집 (5~6분)
python3 build.py            # docs/ 재빌드
git add -A && git commit -m "시세 갱신 $(date +%F)"
./deploy.sh                 # main 푸시 + docs/ → gh-pages 배포
```

`./deploy.sh`는 `docs/`를 `gh-pages` 브랜치 루트로 밀어 넣습니다
(`git subtree split --prefix docs main`). 빌드는 1~3분 뒤 반영됩니다.

```bash
gh api repos/sroon13432/used-price-tracker/pages --jq '.status,.html_url'
curl -o /dev/null -s -w "%{http_code}\n" https://sroon13432.github.io/used-price-tracker/
```

## 왜 `main` / `/docs` 가 아니라 `gh-pages` 인가

처음에는 브리프대로 `main` / `/docs` 소스를 쓰려 했지만, Pickle의 GitHub 앱 설치에
Pages 권한이 없어 두 API가 모두 403으로 막혔습니다.

```
POST repos/sroon13432/used-price-tracker/pages  → 403 Resource not accessible by integration
PUT  repos/sroon13432/used-price-tracker/pages  → 403 Resource not accessible by integration
```

대신 `gh-pages` 브랜치를 푸시하면 GitHub Pages가 자동으로 켜지고
(소스 = `gh-pages` / 루트) 그대로 배포되었습니다. 사이트 URL·페이지 내용은
`main` / `/docs` 로 배포했을 때와 동일합니다(내부 링크가 모두 상대경로).

- 나중에 `main` / `/docs` 소스로 바꾸고 싶으면 GitHub 저장소 **Settings → Pages**에서
  Source를 `Deploy from a branch` → `main` / `/docs`로 바꾸면 됩니다.
  단, `gh-pages` 브랜치를 지우면 Pages가 꺼질 수 있으므로 브랜치는 남겨 두세요.
- Pickle GitHub 앱 설치(https://github.com/apps/pickle/installations/new)에서
  `used-price-tracker` 저장소 접근을 허용해 두면, 이후 푸시·배포는 Pickle이 처리할 수 있습니다.

## 배포 후 할 일

- [ ] Google Search Console / 네이버 서치어드바이저에 사이트 등록 후 `sitemap.xml` 제출
- [ ] 매일 자동 갱신: `collect.py` → `build.py` → commit → `deploy.sh` 를 스케줄 액션으로 등록
      (수집이 순차 요청으로 5~6분 걸리므로 새벽 시간대 권장)
- [ ] 커스텀 도메인을 붙일 경우 `build.py`의 `SITE_BASE_URL` 수정 후 재빌드
- [ ] 쿠팡파트너스 상품별 딥링크 생성 후 `build.py`의 `coupang_url()` 교체

## 로컬 확인

```bash
cd projects/used-price-tracker
python3 -m http.server 8000 --directory docs
# http://localhost:8000
```

`docs/`는 외부 의존성 없는 정적 파일이라 S3·Netlify·Cloudflare Pages에도 그대로 올릴 수 있습니다.

## 쿠팡파트너스 링크 (`data/coupang_links.json`)

- 형식: `{"partner_id":"AF8120266","links":{"<slug>":"https://link.coupang.com/a/<code>"},"targets":{...}}`
- 생성 경로: 파트너스 로그인 → 링크 생성 → **간편 링크 만들기**에 `https://www.coupang.com/np/search?q=<모델명>`을 넣고 `링크 생성`(1건씩만 가능, 오픈 API는 최종 승인=누적 15만원 이후).
- `build.py`는 `links[slug]`가 있으면 그 링크를, 없으면 `https://www.coupang.com/np/search?q=<모델명>`을 CTA에 쓴다.
- **`?lptag=AF8120266`만 붙인 URL은 추적되지 않는다.** 실제 착지 URL에 클릭마다 `traceid`·`mcid`·`sig`가 붙고 추적 쿠키(`trac_lptag`)는 `link.coupang.com` 리다이렉트에서만 발급되기 때문. 반드시 간편 링크 만들기로 생성한 `link.coupang.com/a/…` 링크만 쓸 것.
- `collect.py`·`collect_new_prices.py`는 이 파일을 건드리지 않으므로 매일 05:30 자동 갱신에서도 유지된다.
- 진행 상황(2026-12-09): 1,349 라이브 모델 중 **156종** 공식 링크 완료 / 1,193종 남음.

### 남은 링크를 이어서 만들 때 (1건씩 생성 파이프라인)

```bash
# 1) 대기열 생성 — 아직 링크 없는 모델을 매물 수 많은 순으로
cd projects/used-price-tracker
python3 - <<'PY'
import json, urllib.parse
s = json.load(open('data/summary.json'))
links = json.load(open('data/coupang_links.json'))
done = set(links['links'])
ms = [m for m in s['models'] if m['slug'] not in done]
ms.sort(key=lambda m: (-(m.get('listings_after_filter') or 0), -(m.get('samples') or 0)))
with open('data/gen_queue.tsv','w') as f:
    for m in ms:
        f.write(f"{m['slug']}\t{m['name']}\thttps://www.coupang.com/np/search?q={urllib.parse.quote(m['name'])}\n")
print(len(ms))
PY
# 2) 브라우저로 partners.coupang.com/#affiliate/ws/link-to-any-page 에서 gen_queue.tsv의 URL을
#    한 건씩 입력 → 링크 생성 → 나온 link.coupang.com/a/<code>를 data/gen_new.tsv에 "slug<TAB>code"로 적는다.
#    (한 탭에서 순차적으로, 10~20건마다 저장)
# 3) 병합 → 검증(착지 URL의 q= 와 lptag=AF8120266 확인) → 재빌드 → 배포
python3 merge_links.py && python3 verify_links.py && python3 build.py && git add -A && git commit -m "v10.x: 쿠팡 링크 +N" && ./deploy.sh
```

- `verify_links.py`는 `link.coupang.com`이 이 환경 IP를 403으로 막아 `r.jina.ai` 경유로 착지 URL을 읽는다. `BAD`가 나오면 그 코드를 옮겨 적다 틀린 것이므로 해당 모델만 다시 생성해 `data/gen_new.tsv`에 넣으면 된다(참고: `rtx-4060`은 기존 링크의 착지 검색어가 `RTX 4060`으로 target 메타의 `RTX 4060 8GB`와 달라 매번 BAD로 표시되지만 정상 동작).
- `data/coupang_codes.tsv`(slug↔코드 원장), `data/gen_archive.tsv`(생성 이력), `data/verify_report.json`(검증 결과)은 재개용 기록이다.
