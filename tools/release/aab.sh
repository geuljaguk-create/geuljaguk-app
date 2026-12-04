#!/usr/bin/env bash
# 출시용 AAB 만들기 — 점검 → versionCode +1 → 빌드 → 서명·내용 확인 → out/글자국-v1.0-<번호>-출시용.aab
# 사용법:  GJ_KEYSTORE_PASSWORD='…' bash tools/release/aab.sh
#   (비밀번호는 사용자에게 받아 환경변수로만 넘김 — 파일에 적지 않음)
source "$(dirname "$0")/common.sh"
[ -n "${GJ_KEYSTORE_PASSWORD:-}" ] || die "업로드 키 비밀번호가 없음: GJ_KEYSTORE_PASSWORD 를 넣어 실행 (사용자에게 물어볼 것)"
export GJ_KEYSTORE_PATH="${GJ_KEYSTORE_PATH:-/home/claude/release/geuljaguk-upload-2026.jks}"
export GJ_KEY_ALIAS="${GJ_KEY_ALIAS:-upload}" GJ_KEY_PASSWORD="${GJ_KEY_PASSWORD:-$GJ_KEYSTORE_PASSWORD}"
[ -f "$GJ_KEYSTORE_PATH" ] || die "업로드 키 파일이 없음: $GJ_KEYSTORE_PATH (사용자 PC 백업본을 받아 이 위치에 두기)"
grep -q "const ADMIN_BUILD = false;" src/geuljaguk.html || die "원본이 운영자용(ADMIN_BUILD=true)으로 되어 있음"
run_qa
bump_vcode
say "빌드 (몇 분 걸림)"
GRADLE="${GRADLE:-gradle}" bash tools/build.sh release > out/build.log 2>&1 || { tail -30 out/build.log; die "빌드 실패 (out/build.log)"; }
OUT="out/글자국-v1.0-$VCODE-출시용.aab"
rm -f out/글자국-v1.0-*-출시용.aab; mv "out/글자국-출시용.aab" "$OUT"
say "확인"
TMP=$(mktemp -d); cp "$OUT" "$TMP/a.aab"
SHA=$(keytool -printcert -jarfile "$TMP/a.aab" 2>/dev/null | grep -m1 "SHA1:" | awk '{print $2}')
[ "$SHA" = "$UPLOAD_SHA1" ] && echo "  ✓ 업로드 키로 서명됨" || die "서명이 업로드 키와 다름: $SHA"
unzip -p "$TMP/a.aab" base/assets/public/index.html > "$TMP/i.html"
grep -q "const ADMIN_BUILD = false;" "$TMP/i.html" && echo "  ✓ 사용자용(운영자 기능 없음)" || die "AAB 안이 운영자용"
grep -q "$APP_VER" "$TMP/i.html" && echo "  ✓ 앱 버전 $APP_VER 포함"
rm -rf "$TMP"
sed -i -E "s/다음 versionCode [0-9]+/다음 versionCode $((VCODE + 1))/" CLAUDE.md
git add android/app/build.gradle CLAUDE.md
git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "출시용 AAB $VCODE ($APP_VER)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q || echo "  (커밋·푸시는 직접 확인)"
say "완료: $OUT  (versionCode $VCODE · $APP_VER) — 지난 AAB 이후 바뀐 내용은 docs/CHANGELOG.md 에서 출시 노트로"
