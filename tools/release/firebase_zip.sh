#!/usr/bin/env bash
# Firebase 배포 묶음 zip — 웹 앱 다시 만들기(--app-only) → zip → deploy-windows.bat 줄바꿈(CRLF) 확인
# 사용법:  bash tools/release/firebase_zip.sh [--full]   (--full: 명언이 바뀌어 글귀 페이지·그림까지 다시 만들 때, 10분+)
source "$(dirname "$0")/common.sh"
if [ "${1:-}" = "--full" ]; then say "웹 전체 다시 만들기"; python3 tools/build_web.py; else say "웹 앱만 다시 만들기"; python3 tools/build_web.py --app-only; fi
file firebase/deploy-windows.bat | grep -q CRLF || die "deploy-windows.bat 줄바꿈이 CRLF가 아님 — 고친 뒤 다시"
OUT="out/글자국-Firebase-설정-$APP_VER.zip"
rm -f out/글자국-Firebase-설정-*.zip
zip -qr "$OUT" firebase -x "firebase/functions/node_modules/*" "firebase/.firebase/*" "*.log"
unzip -l "$OUT" | grep -q "firebase/firestore.rules" || die "zip 안에 보안 규칙이 없음"
say "완료: $OUT — 사용자는 압축을 풀고 deploy-windows.bat 실행"
