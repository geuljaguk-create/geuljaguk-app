#!/usr/bin/env python3
"""v11.176·v11.178·v11.194 점검 — 프로필 만들기(책의 지은이): 이름·도장 고르면 버튼이 켜지고, 한 번 더 확인 후 저장

사용법:  python3 tools/qa/check_profile_setup.py [html 경로] [--shots 폴더]
"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args=sys.argv[1:]; SHOTS=None
if '--shots' in args: i=args.index('--shots'); SHOTS=args[i+1]; del args[i:i+2]; os.makedirs(SHOTS, exist_ok=True)
SRC=os.path.abspath(args[0]) if args else os.path.join(ROOT,'src','geuljaguk.html')
fails=0
def check(name, ok):
    global fails
    print(('✓' if ok else '✗'), name, flush=True); fails += (0 if ok else 1)
OPEN="()=>{const i=document.getElementById('intro'); i.classList.remove('gone','hide'); i.classList.add('gate','gate-profile'); gp={avatar:'',photo:'',thumb:'',confirm:false}; renderProfileStep(document.getElementById('introGate'));}"
with sync_playwright() as p:
    b=p.chromium.launch()
    for (w,h,tag) in [(390,844,''),(360,640,'-작은화면')]:
        pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/images.unsplash.com/**', lambda r: r.abort())
        pg.goto('file://'+SRC); pg.wait_for_timeout(2200); pg.evaluate(OPEN); pg.wait_for_timeout(500)
        shot=lambda n: SHOTS and pg.screenshot(path=os.path.join(SHOTS,n+tag+'.png'))
        shot('1-처음')
        ready=lambda: pg.evaluate("()=>document.getElementById('gpGo').classList.contains('ready')")
        if not tag:
            check('처음엔 버튼 잠김', not ready())
            check('로고만(이름 글자 없음), 프로필 사진 선택 문구', pg.inner_text('.gpb-brand').strip()=='' and pg.locator('.gpb-brand img').count()==1 and '프로필 사진 선택' in pg.inner_text('#introGate') and '지은이' not in pg.inner_text('#introGate'))
        pg.fill('#gpNick','달빛산책'); pg.wait_for_timeout(200)
        pg.evaluate("()=>gpPick('🌙')"); pg.wait_for_timeout(500)
        if not tag:
            check('이름이 그대로 남음(도장 고른 뒤)', pg.input_value('#gpNick')=='달빛산책')
            check('도장에 고른 그림', pg.locator('.gpb-seal svg.av-art').count()==1)
            check('이름+도장이면 버튼 켜짐', ready())
        if not tag: check('도장 자리가 카드 왼쪽', pg.evaluate("()=>{const s=document.querySelector('.gpb-seal').getBoundingClientRect(), c=document.querySelector('.gpb-page').getBoundingClientRect(); return s.left < c.left + c.width/3}"))
        shot('2-입력')
        pg.evaluate("()=>gpSubmit()"); pg.wait_for_timeout(600)
        if not tag:
            check('한 번 더 확인', '정할까요' in pg.inner_text('#gpConfirm') and pg.inner_text('#gpGo')=='네, 이걸로 할게요')
        shot('3-확인')
        bottom=pg.evaluate("()=>{const r=document.querySelector('.gp-logout').getBoundingClientRect(); return r.bottom}")
        check(f'{w}x{h}: 화면 안에 다 들어옴 (아래 끝 {int(bottom)}px)', bottom <= h)
        pg.fill('#gpNick','달빛산책2'); pg.wait_for_timeout(200)
        if not tag: check('이름 고치면 확인 풀리고 버튼 글자 원래대로', pg.inner_text('#gpGo')=='첫 페이지 시작하기')
        pg.fill('#gpNick','ㅋㅋ!!'); pg.wait_for_timeout(1500)
        if not tag: check('잘못된 이름 안내', '사용 불가능한' in pg.inner_text('#gpBad') and not ready())
        check('페이지 오류 없음', not errs)
        pg.close()
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
