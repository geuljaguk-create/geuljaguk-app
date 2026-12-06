#!/usr/bin/env python3
"""v11.178 점검 — 아이콘 모아 보기: 읽기 설정 → 아이콘 탭 → '한곳에 모아 보기' → 오른쪽 아래 버튼 하나, 누르면 한 줄로 펼침

사용법:  python3 tools/qa/check_icon_dock.py [html 경로] [--shots 폴더]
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
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.evaluate("localStorage.clear(); localStorage.setItem('coachDone2','1')"); pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    pg.evaluate("()=>{const ac=document.getElementById('appContainer'); ac.scrollTo(0, ac.clientHeight*2)}"); pg.wait_for_timeout(1000)
    shot=lambda n: SHOTS and pg.screenshot(path=os.path.join(SHOTS,n+'.png'))
    cur="(()=>[...document.querySelectorAll('.quote-slide')].find(e=>{const r=e.getBoundingClientRect();return Math.abs(r.top)<60}))()"
    vis=lambda sel: pg.evaluate(f"()=>{{const s={cur}; const el=s&&s.querySelector('{sel}'); return !!el && getComputedStyle(el).display!=='none' && el.getBoundingClientRect().width>0}}")
    check('처음엔 따로 보기 (메모 버튼 보임, 모음 버튼 없음)', vis('.memo-btn') and not vis('.dock-toggle'))
    pg.evaluate("()=>{openReadSettings(); readTab='icon'; openSettingsModal('main');}"); pg.wait_for_timeout(500); shot('1-읽기설정-아이콘')
    check('읽기 설정에 아이콘 탭', '한곳에 모아 보기' in pg.inner_text('#settingsBody'))
    pg.evaluate("()=>[...document.querySelectorAll('.dock-opt')][1].click()"); pg.wait_for_timeout(400)
    check('모아 보기 저장', pg.evaluate("()=>localStorage.getItem('iconDock')==='1' && document.body.classList.contains('icon-dock')"))
    pg.evaluate("()=>closeSettingsPanel()"); pg.wait_for_timeout(500); shot('2-모은상태')
    check('홈·설정·메모·공유·좋아요·댓글 숨김', not vis('.header-left-group>.icon-circle-btn') and not vis('.header-right-group') and not vis('.memo-btn') and not vis('.comment-btn'))
    check('카테고리·오늘의 한 걸음은 그대로', vis('.header-category-badge') and vis('.guide-btn'))
    check('오른쪽 아래 모음 버튼', vis('.dock-toggle') and pg.evaluate(f"()=>{{const r={cur}.querySelector('.dock-toggle').getBoundingClientRect(); return r.right>300 && r.bottom>700}}"))
    pg.evaluate(f"()=>{cur}.querySelector('.dock-toggle').click()"); pg.wait_for_timeout(600); shot('3-펼친상태')
    check('누르면 6개 펼쳐짐', pg.evaluate(f"()=>{{const rows=[...{cur}.querySelectorAll('.dock-row')]; return rows.length===6 && rows.every(r=>getComputedStyle(r).opacity==='1')}}"))
    check('한 줄로 세로 정렬', pg.evaluate(f"()=>{{const bs=[...{cur}.querySelectorAll('.dock-btn')].map(b=>b.getBoundingClientRect()); return bs.every(r=>Math.abs(r.left-bs[0].left)<2) && bs.every((r,i)=>i===0||r.top<bs[i-1].top)}}"))
    pg.evaluate(f"()=>{cur}.querySelector('.dock-like').click()"); pg.wait_for_timeout(400)
    check('좋아요 누르면 저장·표시', pg.evaluate(f"()=>{{const s={cur}; return bookmarks.includes(+s.querySelector('.dock').dataset.qid) && s.querySelector('.dock-like').classList.contains('active')}}"))
    check('고르면 접힘', not pg.evaluate(f"()=>{cur}.querySelector('.dock').classList.contains('open')"))
    pg.evaluate(f"()=>{cur}.querySelector('.dock-toggle').click()"); pg.wait_for_timeout(300)
    pg.mouse.click(195, 300); pg.wait_for_timeout(300)
    check('바깥을 누르면 접힘', not pg.evaluate(f"()=>{cur}.querySelector('.dock').classList.contains('open')"))
    pg.evaluate(f"()=>{cur}.querySelector('.dock-toggle').click()"); pg.wait_for_timeout(300)
    pg.evaluate(f"()=>{cur}.querySelector('.dock-set').click()"); pg.wait_for_timeout(500)
    check('설정 아이콘 → 읽기 설정 열림', pg.evaluate("()=>document.getElementById('settingsPanel').classList.contains('open')"))
    pg.evaluate("()=>{readTab='icon'; openSettingsModal('main'); [...document.querySelectorAll('.dock-opt')][0].click(); closeSettingsPanel();}"); pg.wait_for_timeout(400)
    check('따로 보기로 되돌리기', vis('.memo-btn') and not vis('.dock-toggle'))
    check('페이지 오류 없음', not errs)
    if errs: print(errs[:3])
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
