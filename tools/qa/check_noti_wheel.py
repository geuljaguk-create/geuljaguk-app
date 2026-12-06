#!/usr/bin/env python3
"""v11.180 점검 — 알림 설정: 큰 글씨 목록, '+ 알림 시간 추가' → 휠에서 고르기·빠른 버튼·추가·지우기

사용법:  python3 tools/qa/check_noti_wheel.py [html 경로] [--shots 폴더]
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
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2, has_touch=False)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.evaluate("localStorage.clear(); localStorage.setItem('coachDone2','1'); localStorage.setItem('notiTimes', JSON.stringify(['08:00'])); localStorage.setItem('notificationsEnabled','true')"); pg.reload(); pg.wait_for_timeout(2200)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone'); isNotificationEnabled=true;}")
    shot=lambda n: SHOTS and pg.screenshot(path=os.path.join(SHOTS,n+'.png'))
    pg.evaluate("()=>openSettingsModal('noti')"); pg.wait_for_timeout(500); shot('1-목록')
    body=lambda: pg.inner_text('#settingsBody')
    check('큰 글씨 목록에 오전 8:00', '8:00' in body() and pg.locator('.nt-big').count()==1)
    check('예전 시계 입력칸 없음', pg.locator('#notiTimeInput').count()==0)
    pg.click('.nt-addrow'); pg.wait_for_timeout(600); shot('2-휠')
    check('휠 창 열림', pg.locator('#ntSheet.show').count()==1)
    check('처음 값은 아직 없는 시간(오후 12:00)', pg.evaluate("()=>notiWheelValue()")=='12:00')
    pg.evaluate("()=>{const c=document.querySelector('#ntSheet .nw-m'); c.scrollTop=3*52;}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const c=document.querySelector('#ntSheet .nw-h'); c.scrollTop=8*52;}"); pg.wait_for_timeout(300)
    check('굴리면 값 바뀜 (오후 9:30)', pg.evaluate("()=>notiWheelValue()")=='21:30')
    shot('3-굴린뒤')
    pg.click('.nw-go'); pg.wait_for_timeout(700)
    check('추가되고 창 닫힘', pg.evaluate("()=>notiTimes.includes('21:30') && !document.getElementById('ntSheet')"))
    pg.click('.nt-addrow'); pg.wait_for_timeout(500)
    pg.click('.nw-quick button:nth-child(3)'); pg.wait_for_timeout(600)
    check('빠른 버튼(밤 10시)', pg.evaluate("()=>notiWheelValue()")=='22:00')
    pg.click('.nw-go'); pg.wait_for_timeout(700)
    pg.click('.nt-addrow'); pg.wait_for_timeout(500); pg.evaluate("()=>setNotiWheel('08:00', true)"); pg.wait_for_timeout(200)
    pg.click('.nw-go'); pg.wait_for_timeout(400)
    check('이미 있는 시간은 안 들어감', pg.evaluate("()=>notiTimes.filter(t=>t==='08:00').length===1 && !!document.getElementById('ntSheet')"))
    pg.click('.nw-cancel'); pg.wait_for_timeout(400)
    check('취소로 닫힘', pg.locator('#ntSheet').count()==0)
    shot('4-세개')
    pg.click('.nt-x >> nth=1'); pg.wait_for_timeout(600)
    check('✕로 지우기', pg.evaluate("()=>notiTimes.length===2"))
    check('페이지 오류 없음', not errs)
    if errs: print(errs[:3])
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
