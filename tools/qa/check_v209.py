#!/usr/bin/env python3
"""v11.209 점검 — 9가지 수정
1 명언 제작소 크게 보기에서 댓글을 열어도 명언이 가운데  2 읽기 설정 창이 명언 상자 바로 아래까지만
3 알림 시간 마지막 하나를 지우면 알림 꺼짐  4 사진 저장 전 확인 창  5 첫 로그인 기본 모양(사진·나눔명조·아이콘 기본)
6 검색은 '단어'부터, 키보드 자동으로 안 뜸  7 '오늘의 한 걸음' 제목 가운데  8 로그아웃·탈퇴 앱 확인 창  9 제작소 카드에 동그라미 프로필 없음

사용법:  python3 tools/qa/check_v209.py [html 경로]
"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'src', 'geuljaguk.html')
fails = 0
def check(name, ok):
    global fails
    print(('✓' if ok else '✗'), name, flush=True); fails += (0 if ok else 1)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://' + SRC)
    pg.evaluate("localStorage.clear(); localStorage.setItem('coachDone2','1'); localStorage.setItem('communityTermsAgreed','1'); localStorage.setItem('nickname','점검'); localStorage.setItem('boardIntroSeen','1'); localStorage.setItem('postDailyInfoSeen','1'); localStorage.setItem('boardFirstPostDone','1')")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    W = 390
    # 5 첫 로그인 기본 모양 — 다른 모양으로 바꿔 둔 뒤 적용
    pg.evaluate("()=>{ localStorage.setItem('bgStyleMode','notepad'); localStorage.setItem('appFont','dokdo'); setIconDock(true); currentBgStyle='notepad'; currentFont='dokdo'; closeSettingsPanel(); applyFirstLoginLook(); }"); pg.wait_for_timeout(500)
    check('5 첫 로그인 기본: 사진·나눔명조·아이콘 기본', pg.evaluate("localStorage.getItem('bgStyleMode')==='image' && localStorage.getItem('appFont')==='myeongjo' && localStorage.getItem('iconDock')==='0' && !document.body.classList.contains('icon-dock')"))
    check('5 처음 가입(프로필 만들기) 뒤에도 기본 모양을 적용', 'hideGate(); applyFirstLoginLook();' in open(SRC, encoding='utf-8').read())
    # 2 읽기 설정 높이
    pg.evaluate("()=>{const ac=document.getElementById('appContainer'); ac.scrollTo(0, ac.clientHeight)}"); pg.wait_for_timeout(800)
    pg.evaluate("openReadSettings()"); pg.wait_for_timeout(900)
    gap = pg.evaluate("""(()=>{const s=document.querySelectorAll('.quote-slide')[currentSlideIndex()]; const w=s.querySelector('.quote-box-wrapper').getBoundingClientRect(); const p=document.getElementById('settingsPanel').getBoundingClientRect(); return Math.round(p.top - w.bottom)})()""")
    check(f'2 읽기 설정 창이 명언 상자 아래에서 시작 (틈 {gap}px)', 0 <= gap <= 30)
    pg.evaluate("closeSettingsPanel()"); pg.wait_for_timeout(400)
    # 7 한 걸음 제목 가운데
    check('7 오늘의 한 걸음 제목 가운데', pg.evaluate("getComputedStyle(document.querySelector('.interpretation-title')).justifyContent") == 'center')
    # 3 알림 마지막 하나 지우기
    pg.evaluate("()=>{ notiTimes=['08:00']; saveNotiTimes(); isNotificationEnabled=true; localStorage.setItem('appNotification', true); openSettingsModal('noti'); }"); pg.wait_for_timeout(400)
    pg.evaluate("removeNotiTime('08:00')"); pg.wait_for_timeout(500)
    check('3 마지막 알림 시간을 지우면 알림 꺼짐', pg.evaluate("!isNotificationEnabled && notiTimes.length===0 && localStorage.getItem('appNotification')==='false' && !!document.querySelector('.nt-empty')"))
    pg.evaluate("closeSettingsPanel()"); pg.wait_for_timeout(300)
    # 6 검색
    pg.evaluate("openSearchModal()"); pg.wait_for_timeout(600)
    check('6 검색은 단어 탭부터', pg.evaluate("searchTab==='word' && !!document.querySelector('.s-tabs button.on') && document.querySelector('.s-tabs button.on').textContent==='단어'"))
    check('6 검색을 열어도 키보드(입력칸 포커스) 없음', pg.evaluate("document.activeElement!==document.getElementById('searchInput')"))
    pg.evaluate("setSearchTab('author'); closeModal(); openSearchModal()"); pg.wait_for_timeout(400)
    check('6 다시 열면 또 단어부터', pg.evaluate("searchTab==='word'"))
    pg.evaluate("closeModal()")
    # 4 사진 저장 확인
    qid = pg.evaluate("baseQuotes[0].id")
    pg.evaluate(f"saveQuoteImage({qid})"); pg.wait_for_timeout(300)
    check('4 사진 저장 전 확인 창', pg.evaluate("!!document.querySelector('.app-confirm') && document.querySelector('.app-confirm').innerText.includes('사진을 저장할까요')"))
    pg.evaluate("closeMemoConfirm()")
    # 8 로그아웃·탈퇴
    pg.evaluate("askLogout()"); pg.wait_for_timeout(300)
    check('8 로그아웃 앱 확인 창', pg.evaluate("!!document.querySelector('.app-confirm') && document.querySelector('.app-confirm').innerText.includes('로그아웃할까요')"))
    pg.evaluate("closeMemoConfirm(); askDeleteAccount()"); pg.wait_for_timeout(300)
    check('8 회원 탈퇴 앱 확인 창(명언 제작소 글 삭제 안내)', pg.evaluate("!!document.querySelector('.app-confirm') && document.querySelector('.app-confirm').innerText.includes('명언 제작소 글')"))
    pg.evaluate("closeMemoConfirm()")
    # 9·1 명언 제작소
    pg.evaluate("openBoard()"); pg.wait_for_timeout(1200)
    pg.evaluate("(async()=>{openBoardCompose(); await new Promise(r=>setTimeout(r,10500)); document.getElementById('bpText').value='천천히 가도 괜찮아요'; await submitPost()})()"); pg.wait_for_timeout(12500)
    check('9 제작소 카드에 동그라미 프로필 없음', pg.locator('.bp-card').count() > 0 and pg.locator('.bk-seal').count() == 0)
    pid = pg.evaluate("boardPosts[0] && boardPosts[0].id")
    pg.evaluate(f"openPostViewer('{pid}')"); pg.wait_for_timeout(700)
    pg.evaluate(f"openPostComments('{pid}')"); pg.wait_for_timeout(1000)
    pg.set_viewport_size({'width': 700, 'height': 900}); pg.wait_for_timeout(500)   # 넓은 화면(폴드·태블릿)에서 왼쪽으로 붙던 오류
    lr = pg.evaluate("(()=>{const c=document.querySelector('.pv-slide .pv-card').getBoundingClientRect(); return [Math.round(c.left), Math.round(innerWidth-c.right)]})()")
    check(f'1 넓은 화면에서 댓글을 열어도 명언이 가운데 (왼쪽 {lr[0]} · 오른쪽 {lr[1]})', abs(lr[0] - lr[1]) <= 2)
    check('페이지 오류 없음', not errs)
    b.close()
print(f'\n실패 {fails}개'); sys.exit(1 if fails else 0)
