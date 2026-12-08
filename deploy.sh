#!/usr/bin/env bash
# docs/ 폴더를 GitHub Pages 배포 브랜치(gh-pages)로 올립니다.
# 사이트 주소: https://sroon13432.github.io/used-price-tracker/
#
# 사용법:
#   python3 collect.py && python3 build.py   # 1) 데이터 수집 후 사이트 재빌드
#   git add -A && git commit -m "..."        # 2) 변경 커밋
#   ./deploy.sh                              # 3) main 푸시 + gh-pages 배포
set -euo pipefail
cd "$(dirname "$0")"

REPO="sroon13432/used-price-tracker"
BRANCH="gh-pages"
URL="https://sroon13432.github.io/used-price-tracker/"

if [ -n "$(git status --porcelain docs)" ]; then
  echo "docs/ 에 커밋되지 않은 변경이 있습니다. 먼저 커밋한 뒤 다시 실행하세요." >&2
  exit 1
fi

git push origin main
SPLIT=$(git subtree split --prefix docs main)
git push --force origin "$SPLIT:refs/heads/$BRANCH"

echo "배포 요청 완료: $URL (빌드 1~3분)"
echo -n "상태 확인: "
gh api "repos/$REPO/pages" --jq '.status' 2>/dev/null || echo "(gh CLI 없음)"
