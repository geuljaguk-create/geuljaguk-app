#!/usr/bin/env python3
"""v11.174 점검 — 시작 화면의 로그인 버튼이 접근성 정보(화면 낭독기·자동 테스트)에 보이는지

사용법:  python3 tools/qa/a11y_intro.py [html 경로]
"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(ROOT,'src','geuljaguk.html')
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':820})
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); i.classList.remove('gone','hide'); i.classList.add('gate'); window.needLogin=()=>true; renderGate();}")
    pg.wait_for_timeout(500)
    snap=pg.locator('#intro').aria_snapshot()
    b.close()
fails=0
for name, ok in [('시작 화면이 그림 한 장(img)으로 묶이지 않음', '- img' not in snap.splitlines()[0] if snap else False),
                 ('카카오 버튼이 읽힘', 'button "카카오로 시작하기"' in snap),
                 ('Google 버튼이 읽힘', 'button "Google로 시작하기"' in snap)]:
    print(('✓' if ok else '✗'), name); fails += (0 if ok else 1)
print('실패', fails); sys.exit(1 if fails else 0)
