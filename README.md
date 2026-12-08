# 중고시세 랩 (used-price-tracker)

PC부품·애플·스마트폰·노트북·태블릿·카메라·콘솔·음향에 생활가전·패션·시계·스포츠·캠핑·취미·육아까지 더한 **341개 모델**의 중고 시세와 새제품 최저가를 한 화면에서 비교하는 정적 pSEO 사이트입니다.
실제 중고 매물 검색 결과에서 중앙값·분포·표본을 계산하고, 가격비교 검색 결과로 새제품 최저가를 확인합니다. 모델 정의는 376개이고 그중 표본 3건 이상인 341개만 페이지로 만듭니다.

- 사이트: **https://sroon13432.github.io/used-price-tracker/** (빌드 산출물 `docs/` → `./deploy.sh`로 `gh-pages` 브랜치에 배포)
- 데이터 갱신: `python3 collect.py` → `python3 build.py`
- 가짜 데이터 없음: 방문자 수, 리뷰, 매물, 새제품 가격을 지어내지 않습니다.

## 구조

```
collect.py        번개장터 수집 (requests, 순차 요청·0.3~0.5초 간격, 모델당 2페이지, 체크포인트)
spec.py           추적 모델·필터 규칙(필수어/제외어/가격범위/통계 제외 조건)
build.py          정적 사이트 빌더 (index, models/{slug}.html, sitemap, robots)
data/raw/*.json   모델별 수집 원본 + 필터 결과 + 제외 사유 샘플 (근거 보존)
data/models_raw.json  전 모델 통합본 (빌드 입력)
data/new_prices.json  새제품 최저가 (다나와, 확인 시각·제품명·몰 수 기록)
data/summary.json     빌드 시 생성되는 요약 (보고용)
docs/             빌드 산출물 = GitHub Pages 배포 대상
```

## 수집 방식

- 엔드포인트: `https://api.bunjang.co.kr/api/search/v8/web/search?q={검색어}&policyKey=pw.product.keyword&size=60&sort=date`
  (번개장터 모바일 웹이 실제로 쓰는 공개 검색 API. 별도 키·로그인 없음)
- 검색어당 최대 2페이지(60건×2), 커서 페이지네이션. 모델별 2~4개 검색어를 병합하고 `pid`로 중복 제거.
- 요청 사이 0.3~0.5초 대기. `data/raw/{slug}.json`이 12시간 이내 것이면 재사용하고 건너뛰므로(체크포인트)
  중간에 끊겨도 이어서 수집됩니다. 모델 하나가 끝날 때마다 `data/models_raw.json`을 원자적으로 저장합니다.
- 저장 필드: `pid, 제목, 가격, 판매상태, 등록시각, 링크(https://m.bunjang.co.kr/products/{pid}), 찜수, 판매자 uid, 검색어`

## 필터 규칙 (`spec.py`)

| 구분 | 내용 |
| --- | --- |
| 필수어(must) | 모델명 핵심 토큰. 세대는 '모델번호+프로/맥스' 인접 패턴으로 잡아 '배터리 90프로' 같은 표기를 배제 (예: `4070`+`super`, `15\s*-?\s*(프로|pro)`, `폴드\s*-?\s*6`) |
| 제외어(deny) | 부품·주변기기(팬, 쿨러, 케이스, 박스만, 케이블), 매입·구매글(삽니다, 구합니다, 매입, 렌탈), 다른 모델(4060 Ti, RX10M4, A7R/A7S, 울트라 3/4), PC 완제품(본체, 컴퓨터, 고사양, i5/i7) |
| 가격범위 | 모델별 정상 호가 상·하한 (벗어나면 완제품·오입력으로 보고 제외). 하한은 액세서리(5만원 이하) 배제용으로 낮게 잡음 |
| 통계 제외 | 미개봉·새제품 표기, 상위 구성(맥북 512GB·16GB, 아이패드 256GB, PS5 한정판) → 목록엔 남기고 통계에서만 제외 |
| 이상치 | 사분위 1.5 IQR 밖 값은 중앙값·평균 계산에서 제외 |
| 표본 부족 | 통계 표본 6건 미만 = "표본 부족" 배지, **3건 미만 = 시세 통계를 아예 내지 않고 실제 매물만 표시** |

## 새제품 최저가 (`data/new_prices.json`)

다나와 통합검색 인기상품순 결과에서 모델별 새제품 최저가·판매 몰 수를 확인해 기록합니다(확인 시각 포함).
판매처가 확인되지 않는 단종 모델은 **`price: null`** 로 두고 화면에 "새제품가 미확인"으로 표시합니다.

## 쿠팡파트너스 자리

상세 페이지의 "쿠팡에서 새제품 최저가 확인" 버튼은 실제로 동작하는 쿠팡 검색 URL입니다.

```
https://www.coupang.com/np/search?q={모델명}&channel=user
```

버튼에는 `data-partners="AF8120266"` 속성으로 파트너 ID를 실어 두었습니다.
수익이 붙으려면 쿠팡파트너스에서 **상품별 링크 생성** 후 나온 딥링크
(`https://link.coupang.com/re/AFFSDP?lptag=AF8120266&pageKey=...&itemId=...`)로 교체해야 합니다.
존재하지 않는 pageKey/itemId를 지어내면 404가 나므로, 빌드 단계에서 임의 값을 만들지 않습니다.

## 갱신

```bash
python3 collect.py                  # 전체 202개 모델 수집 (최근 수집분은 자동 재사용, 약 20분)
python3 collect.py --force          # 최근 수집분까지 전부 다시 수집
python3 collect.py --limit 60       # 이번 실행에서 새로 수집할 모델 수 제한(끊겨도 이어서 수집)
python3 collect.py rtx-4060         # 특정 모델만 다시 수집 (나머지는 기존 결과 유지)
python3 build.py                    # docs/ 재생성
```

`SITE_BASE_URL` 환경변수로 canonical/사이트맵 도메인을 바꿀 수 있습니다(기본: `https://sroon13432.github.io/used-price-tracker/`).

## 배포

`DEPLOY.md` 참고. GitHub 저장소 생성 권한이 막혀 있어 저장소·Pages 설정은 아직 되어 있지 않습니다.
