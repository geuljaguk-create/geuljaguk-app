#!/usr/bin/env bash
# 미리보기 파일 만들기 — out/preview/index.html (제목 '글자국 미리보기')
# 그다음 Claude가 미리보기 아티팩트(slug f896c03a-0822-46bb-96c1-3c6a0d7bdd91)에 publish_files(mode patch, as index.html)로 올림
source "$(dirname "$0")/common.sh"
python3 tools/prepare_www.py > /dev/null
mkdir -p out/preview && cp www/index.html out/preview/index.html
sed -i 's#<title>[^<]*</title>#<title>글자국 미리보기</title>#' out/preview/index.html
grep -q "$APP_VER" out/preview/index.html && say "완료: out/preview/index.html ($APP_VER) — 이제 미리보기 아티팩트에 올리기"
