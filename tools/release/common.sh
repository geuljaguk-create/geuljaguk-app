# 공통: 저장소 루트로 이동, 버전 읽기
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
ROOT="$PWD"
APP_VER=$(grep -o "APP_BUILD = 'v[0-9.]*'" src/geuljaguk.html | grep -o "v[0-9.]*" | head -1)
VCODE=$(grep -oE "versionCode [0-9]+" android/app/build.gradle | grep -oE "[0-9]+")
UPLOAD_SHA1="C0:BF:7D:9F:B2:93:AA:67:EE:5E:96:7A:DB:06:94:97:F8:4F:17:72"
say() { printf '\n▶ %s\n' "$*"; }
die() { printf '\n✗ %s\n' "$*" >&2; exit 1; }
bump_vcode() {
  local n=$((VCODE + 1))
  sed -i -E "s/versionCode [0-9]+/versionCode $n/" android/app/build.gradle
  VCODE=$n; say "versionCode → $n"
}
run_qa() {
  if [ "${SKIP_QA:-}" = 1 ]; then say "점검 건너뜀 (SKIP_QA=1)"; return; fi
  say "전체 점검 (tools/qa/run_all.sh)"
  bash tools/qa/run_all.sh | tail -n 3 | grep -q "모두 통과" || die "점검 실패 — 빌드하지 않음. bash tools/qa/run_all.sh 로 확인"
  echo "  모두 통과"
}
