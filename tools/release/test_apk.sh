#!/usr/bin/env bash
# 테스트 APK 두 개(사용자용·운영자용) 만들기 — 점검 → versionCode +1 → 빌드 → out/글자국-v1.0-test<번호>-{사용자용,운영자용}.apk
# 사용법:  bash tools/release/test_apk.sh
# 테스트 키(android/test-key/debug.keystore)로 서명 — 폰에 직접 설치해 확인하는 용도. Play에는 올리지 않음.
source "$(dirname "$0")/common.sh"
run_qa
bump_vcode
N=$((VCODE + 1))   # 이름 규칙: test 번호 = versionCode + 1 (예: versionCode 83 → test84)
say "빌드 (몇 분 걸림)"
GRADLE="${GRADLE:-gradle}" bash tools/build.sh > out/build.log 2>&1 || { tail -30 out/build.log; die "빌드 실패 (out/build.log)"; }
rm -f out/글자국-v1.0-test*-*.apk
mv "out/글자국-사용자용.apk" "out/글자국-v1.0-test$N-사용자용.apk"
mv "out/글자국-운영자용.apk" "out/글자국-v1.0-test$N-운영자용.apk"
for k in 사용자용 운영자용; do
  f="out/글자국-v1.0-test$N-$k.apk"; TMP=$(mktemp -d); unzip -p "$f" assets/public/index.html > "$TMP/i.html"
  want=false; [ $k = 운영자용 ] && want=true
  grep -q "const ADMIN_BUILD = $want;" "$TMP/i.html" && echo "  ✓ $k (ADMIN_BUILD=$want)" || die "$k 내용이 다름"; rm -rf "$TMP"
done
git add android/app/build.gradle
git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "테스트 APK test$N ($APP_VER) — versionCode $VCODE" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q || true
say "완료: out/글자국-v1.0-test$N-사용자용.apk, out/글자국-v1.0-test$N-운영자용.apk"
