#!/usr/bin/env python3
"""v11.173 점검 — 15분 넘게 백그라운드에 있다가 돌아오면 첫 화면으로, 쓰던 글이 있으면 그대로

사용법:  python3 tools/qa/resume_reset.py [html 경로]
"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(ROOT,'src','geuljaguk.html')
fails=0
def check(name, ok):
    global fails
    print(('✓' if ok else '✗'), name); fails += (0 if ok else 1)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':820})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone'); document.querySelectorAll('.coach-skip').forEach(e=>e.remove());}")
    def away(minutes):
        pg.evaluate(f"()=>{{hiddenAt=Date.now()-{minutes}*60*1000; Object.defineProperty(document,'hidden',{{value:false,configurable:true}}); document.dispatchEvent(new Event('visibilitychange'));}}")
        pg.wait_for_timeout(300)
    is_open=lambda sel,cls: pg.evaluate(f"()=>document.getElementById('{sel}').classList.contains('{cls}')")
    pg.evaluate("()=>openSettingsModal('main')"); pg.wait_for_timeout(400)
    away(5);  check('5분 뒤: 설정 창 그대로', is_open('settingsPanel','open'))
    away(16); check('16분 뒤: 설정 창 닫힘', not is_open('settingsPanel','open'))
    pg.evaluate("()=>openLibraryModal('memos')"); pg.wait_for_timeout(400)
    away(16); check('16분 뒤: 보관함 닫힘', not is_open('infoModal','show'))
    pg.evaluate("()=>{document.getElementById('commentSheet').classList.add('open'); document.getElementById('commentInput').value='쓰는 중';}")
    away(16); check('쓰던 댓글이 있으면 그대로', is_open('commentSheet','open'))
    check('페이지 오류 없음', not errs)
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
