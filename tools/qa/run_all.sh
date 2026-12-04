#!/usr/bin/env bash
# 글자국 점검 한 번에 — 기본 점검 + 전체 기능 점검(사용자용·운영자용) + 개별 기능 점검
# 사용법:  bash tools/qa/run_all.sh        (끝에 '모두 통과'가 나오면 OK)
set -u
cd "$(dirname "$0")/../.."
TMP=$(mktemp -d); ADMIN_HTML="$TMP/admin.html"
sed 's/const ADMIN_BUILD = false;/const ADMIN_BUILD = true;/' src/geuljaguk.html > "$ADMIN_HTML"
fail=0
run() { echo; echo "=== $1 ==="; shift; "$@" 2>&1 | grep -v -E 'agent-proxy|unsplash|Allowed domains|Use the Read|oldest .* not shown|^- images' | tail -n 60; [ "${PIPESTATUS[0]}" -eq 0 ] || fail=$((fail+1)); }
run "기본 점검" python3 tools/smoke_test.py
run "전체 기능 (사용자용)" python3 tools/qa/full_qa.py src/geuljaguk.html
run "전체 기능 (운영자용)" python3 tools/qa/full_qa.py "$ADMIN_HTML" admin
for t in tools/qa/check_*.py tools/qa/resume_reset.py tools/qa/a11y_intro.py; do [ -f "$t" ] && run "$(basename "$t")" python3 "$t"; done
rm -rf "$TMP"
echo; if [ $fail -eq 0 ]; then echo "모두 통과"; else echo "실패한 점검 $fail개"; exit 1; fi
