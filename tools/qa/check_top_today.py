#!/usr/bin/env python3
"""v11.191 점검 — 홈 '가장 많이 공감한 명언'은 한국 시간 오늘 받은 공감만 셈 (밤 12시 초기화)

사용법:  python3 tools/qa/check_top_today.py [html 경로]
"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(ROOT,'src','geuljaguk.html')
fails=0
def check(name, ok):
    global fails
    print(('✓' if ok else '✗'), name, flush=True); fails += (0 if ok else 1)
SEED="""(()=>{const today=Math.floor((Date.now()+9*3600000)/86400000);
 localStorage.setItem('boardPosts', JSON.stringify([
  {id:'old',text:'예전에 공감 많이 받은 글',author:'가',authorUid:'u1',at:Date.now()-5*864e5,likedBy:['a','b','c','d','e','f','g','h','i','j']},
  {id:'yday',text:'어제 공감 몰린 글',author:'나',authorUid:'u2',at:Date.now()-2*864e5,likedBy:['a','b','c','d','e'],dayKey:today-1,dayLikedBy:['a','b','c','d','e']},
  {id:'new',text:'오늘 공감받을 글',author:'다',authorUid:'u3',at:Date.now()-3*864e5,likedBy:['x']}]));
 localStorage.setItem('coachDone2','1');})()"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.evaluate("localStorage.clear()"); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{document.getElementById('intro').classList.add('gone')}")
    top=lambda: pg.evaluate("async()=>{await renderTopComment(); return document.getElementById('topComment').innerText}")
    t=top(); check('오늘 공감이 없으면 예전·어제 공감 많은 글도 안 나옴', '아직 없어요' in t)
    pg.evaluate("async()=>{boardPosts=(await LocalBoard.load()).map(x=>LocalBoard.norm(x)); await likePost('old');}"); pg.wait_for_timeout(300)
    t=top(); check('예전 글에 오늘 공감 → 그 글이 1위, 오늘 공감 수 1', '예전에 공감 많이 받은 글' in t and '1' in t.split('\n')[-1] and '11' not in t)
    pg.evaluate("async()=>{boardPosts=(await LocalBoard.load()).map(x=>LocalBoard.norm(x)); await likePost('old');}"); pg.wait_for_timeout(300)
    t=top(); check('공감 취소하면 다시 비어 있음', '아직 없어요' in t)
    pg.evaluate("async()=>{boardPosts=(await LocalBoard.load()).map(x=>LocalBoard.norm(x)); await likePost('yday');}"); pg.wait_for_timeout(300)
    t=top(); check('어제 공감 5개는 버리고 오늘 1개부터', '어제 공감 몰린 글' in t and t.strip().endswith('1'))
    check('자정 기준이 한국 시간', pg.evaluate("()=>kstDayNum(Date.UTC(2026,0,1,15,0,1)) === kstDayNum(Date.UTC(2026,0,2,0,0,0)) && kstDayNum(Date.UTC(2026,0,1,14,59,59)) !== kstDayNum(Date.UTC(2026,0,1,15,0,1))"))
    check('이용 팁에 안내', pg.evaluate("()=>{openTipsModal(); return document.getElementById('modalContent').innerText.includes('밤 12시에 새로 뽑혀요')}"))
    check('페이지 오류 없음', not errs)
    if errs: print(errs[:3])
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
