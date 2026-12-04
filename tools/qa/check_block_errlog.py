#!/usr/bin/env python3
"""v11.175 점검 — 차단(댓글·명언 메뉴 → 확인 → 숨김 → 설정에서 해제)과 오류 기록(문의사항에서 보기·복사·지우기)

사용법:  python3 tools/qa/check_block_errlog.py [html 경로] [--shots 폴더]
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
SEED = """(()=>{
  const q=String(baseQuotes[0].id);
  localStorage.setItem('comments', JSON.stringify({[q]:[
    {id:'c1',author:'바람소리',authorUid:'u-wind',text:'바람 같은 하루였어요',at:Date.now()-60000},
    {id:'c2',author:'아침햇살',authorUid:'u-sun',text:'좋은 말씀 감사합니다',at:Date.now()-30000}]}));
  localStorage.setItem('boardPosts', JSON.stringify([
    {id:'p1',text:'천천히 가도 늦지 않아요',by:'',note:'',author:'바람소리',authorUid:'u-wind',at:Date.now()-50000,likedBy:[]},
    {id:'p2',text:'오늘도 수고했어요',by:'',note:'',author:'아침햇살',authorUid:'u-sun',at:Date.now()-40000,likedBy:[]}]));
  localStorage.setItem('coachDone2','1'); localStorage.setItem('communityTermsAgreed','1'); localStorage.setItem('boardIntroSeen','1'); localStorage.setItem('nickname','점검');
})()"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':780}, device_scale_factor=2)
    ctx.grant_permissions(['clipboard-read','clipboard-write'])
    pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.evaluate("localStorage.clear()"); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    shot=lambda n: SHOTS and pg.screenshot(path=os.path.join(SHOTS,n))
    # 댓글 차단
    pg.evaluate("()=>openComments(baseQuotes[0].id)"); pg.wait_for_timeout(700)
    txt=lambda sel: pg.evaluate(f"()=>document.querySelector('{sel}')?.innerText||''")
    check('댓글 2개 보임', '바람 같은 하루' in txt('#commentSheet') and '좋은 말씀' in txt('#commentSheet'))
    pg.evaluate("()=>openCommentMenu('c1')"); pg.wait_for_timeout(400); shot('1-댓글메뉴.png')
    check('댓글 메뉴에 "이 사람 차단하기"', '이 사람 차단하기' in txt('#memoConfirm'))
    pg.evaluate("()=>[...document.querySelectorAll('#memoConfirm button')].find(b=>b.innerText.includes('차단하기')).click()"); pg.wait_for_timeout(300); shot('2-차단확인.png')
    check('차단 확인 창', '차단할까요' in txt('#memoConfirm'))
    pg.evaluate("()=>[...document.querySelectorAll('#memoConfirm button')].find(b=>b.innerText.includes('🚫 차단하기')).click()"); pg.wait_for_timeout(500)
    check('차단한 사람 댓글 숨김', '바람 같은 하루' not in txt('#commentSheet') and '좋은 말씀' in txt('#commentSheet'))
    check('차단 목록 저장', pg.evaluate("()=>JSON.parse(localStorage.getItem('blockedUsers')||'[]').some(b=>b.uid==='u-wind')"))
    pg.evaluate("()=>closeComments()"); pg.wait_for_timeout(300)
    # 명언 제작소: 차단한 사람 글 숨김 + 다른 사람 차단
    pg.evaluate("()=>openBoard()"); pg.wait_for_timeout(900)
    check('명언 제작소에서도 차단한 사람 글 숨김', '천천히 가도' not in txt('#boardList') and '오늘도 수고' in txt('#boardList'))
    pg.evaluate("()=>openPostMenu('p2')"); pg.wait_for_timeout(400); shot('3-명언메뉴.png')
    check('명언 메뉴에 "이 사람 차단하기"', '이 사람 차단하기' in txt('#memoConfirm'))
    pg.evaluate("()=>[...document.querySelectorAll('#memoConfirm button')].find(b=>b.innerText.includes('차단하기')).click()"); pg.wait_for_timeout(200)
    pg.evaluate("()=>[...document.querySelectorAll('#memoConfirm button')].find(b=>b.innerText.includes('🚫 차단하기')).click()"); pg.wait_for_timeout(500)
    check('명언 차단 후 숨김', '오늘도 수고' not in txt('#boardList'))
    pg.evaluate("()=>closeBoard()"); pg.wait_for_timeout(300)
    # 설정
    pg.evaluate("()=>openSettingsModal('main')"); pg.wait_for_timeout(500); shot('4-설정.png')
    check('설정에 "신고·차단 관리 · 차단 2명"', '신고·차단 관리' in txt('#settingsBody') and '차단 2명' in txt('#settingsBody'))
    pg.evaluate("()=>openSettingsModal('blocks')"); pg.wait_for_timeout(500); shot('5-차단관리.png')
    check('차단 목록에 두 사람', '바람소리' in txt('#settingsBody') and '아침햇살' in txt('#settingsBody'))
    pg.evaluate("()=>unblockUser('u-wind')"); pg.wait_for_timeout(500)
    check('차단 해제', '바람소리' not in txt('#settingsBody') and not pg.evaluate("()=>blockedUids.includes('u-wind')"))
    pg.evaluate("()=>closeSettingsPanel()"); pg.wait_for_timeout(300)
    pg.evaluate("()=>openComments(baseQuotes[0].id)"); pg.wait_for_timeout(700)
    check('해제하면 댓글이 다시 보임', '바람 같은 하루' in txt('#commentSheet'))
    pg.evaluate("()=>closeComments()")
    # 오류 기록
    pg.evaluate("()=>{clearErrLog(); logErr('점검', new Error('테스트 오류')); logErr('점검', new Error('테스트 오류')); setTimeout(()=>{throw new Error('화면 오류 테스트')},0);}"); pg.wait_for_timeout(1900)
    check('오류 기록 저장(같은 오류는 횟수)', pg.evaluate("()=>{const a=JSON.parse(localStorage.getItem('errLog')||'[]'); return a.some(x=>x.w==='점검'&&x.n===2) && a.some(x=>x.w==='화면')}"))
    pg.evaluate("()=>openContactModal()"); pg.wait_for_timeout(500); shot('6-문의사항-오류기록.png')
    check('문의사항에 오류 기록 상자', '앱 오류 기록 (2건)' in txt('#modalContent') and '이메일로 보내기' in txt('#modalContent'))
    pg.evaluate("()=>copyErrLog()"); pg.wait_for_timeout(400)
    clip=pg.evaluate("()=>navigator.clipboard.readText()")
    check('기록 복사 내용', '테스트 오류 (2번)' in clip and '[글자국 오류 기록]' in clip)
    pg.evaluate("()=>[...document.querySelectorAll('#modalContent button')].find(b=>b.innerText==='지우기').click()"); pg.wait_for_timeout(400)
    check('지우기 후 상자 사라짐', '앱 오류 기록' not in txt('#modalContent'))
    errs=[e for e in errs if '화면 오류 테스트' not in e]
    check('페이지 오류 없음', not errs)
    if errs: print(errs[:5])
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
