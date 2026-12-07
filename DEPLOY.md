# 배포 절차 (GitHub Pages)

현재 상태: **저장소 생성이 GitHub App 권한으로 막혀 있어 배포 전 단계까지 준비됨.**

```
gh repo create sroon13432/used-price-tracker --public
→ GraphQL: Resource not accessible by integration (createRepository)
```

빌드 산출물은 `docs/`에 완성되어 있고, 이 폴더는 그대로 푸시하면 Pages로 서비스되는 구조입니다.

---

## A. Pickle GitHub 앱 권한을 넓혔을 때 (권장)

1. https://github.com/apps/pickle/installations/new 에서 `sroon13432` 계정에 대해
   **All repositories**(또는 새 저장소 포함)로 승인
2. 아래 명령 실행 (Pickle에 배포를 맡길 경우 이 단계는 Pickle이 수행)

```bash
cd projects/used-price-tracker
gh repo create sroon13432/used-price-tracker --public \
  --description "IT·PC부품·카메라·애플기기 중고 시세 & 새제품 최저가 비교 트래커"
git remote add origin https://github.com/sroon13432/used-price-tracker.git
git push -u origin main

# GitHub Pages 활성화 (main 브랜치 /docs 폴더)
gh api -X POST repos/sroon13432/used-price-tracker/pages \
  -f "source[branch]=main" -f "source[path]=/docs"

# 빌드 완료 확인
gh api repos/sroon13432/used-price-tracker/pages --jq '.status,.html_url'
curl -o /dev/null -s -w "%{http_code}\n" https://sroon13432.github.io/used-price-tracker/
```

3. 첫 빌드는 1~3분 걸립니다. `status`가 `built`가 되면 라이브 URL:
   **https://sroon13432.github.io/used-price-tracker/**

## B. 마스터가 GitHub에서 직접 저장소를 만들었을 때

1. GitHub에서 빈 **public** 저장소 `used-price-tracker` 생성
2. Pickle GitHub 연결 화면에서 그 저장소를 추가(또는 앱 설치에 저장소 포함)
3. 그러면 A의 `git remote add` 이후 명령만 실행하면 됩니다.

## C. 로컬 확인

```bash
cd projects/used-price-tracker
python3 -m http.server 8000 --directory docs
# http://localhost:8000
```
`docs/`는 외부 의존성 없는 정적 파일이라 어떤 정적 호스팅(S3, Netlify, Cloudflare Pages)에도 그대로 올릴 수 있습니다.

---

## 배포 후 할 일

- [ ] `build.py`의 `SITE_BASE_URL`을 실제 도메인에 맞추기 (커스텀 도메인을 붙일 경우)
- [ ] Google Search Console / 네이버 서치어드바이저에 사이트 등록 후 `sitemap.xml` 제출
- [ ] 매일 자동 갱신: `collect.py` → `build.py` → commit/push 를 스케줄 액션으로 등록
      (수집이 순차 요청으로 5~6분 걸리므로 새벽 시간대 권장)
- [ ] 쿠팡파트너스 상품별 딥링크 생성 후 `data/new_prices.json`의 `coupang_deeplink`(추가 예정) 또는
      `build.py`의 `coupang_url()` 교체
