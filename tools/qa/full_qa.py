#!/usr/bin/env python3
"""글자국 전체 기능 점검 — 좋아요·메모·검색·설정·댓글·명언 제작소·운영자까지 실제로 눌러 봄 (로컬 모드)

사용법:  python3 tools/qa/full_qa.py [html 경로] [admin]
  - 경로를 빼면 src/geuljaguk.html
  - admin 을 붙이면 운영자 메뉴까지 점검 (ADMIN_BUILD=true 인 파일에)
끝에 '실패 0'이면 통과. 실패가 있으면 종료 코드 1.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARGS=[a for a in sys.argv[1:] if a!='admin']
SRC=os.path.abspath(ARGS[0]) if ARGS else os.path.join(ROOT,'src','geuljaguk.html')
ADMIN='admin' in sys.argv[1:]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':360,'height':740})
        await ctx.grant_permissions(['clipboard-read','clipboard-write'])
        pg=await ctx.new_page()
        errs=[]; toasts=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m: errs.append('console: '+m.text) if m.type=='error' and 'unsplash' not in m.text and 'ERR_' not in m.text else None)
        await pg.route('**/images.unsplash.com/**', lambda r: r.abort())
        await pg.goto('file://'+SRC)
        await pg.evaluate("localStorage.clear(); localStorage.setItem('coachDone2','1'); localStorage.setItem('communityTermsAgreed','1'); localStorage.setItem('boardIntroSeen','1'); localStorage.setItem('postDailyInfoSeen','1'); localStorage.setItem('nickname','점검')")
        await pg.reload(); await pg.wait_for_timeout(2500)
        await pg.evaluate("""(()=>{const o=window.showToast; window.__t=[]; window.showToast=(m,...a)=>{window.__t.push(String(m)); return o(m,...a)};})()""")
        res=[]
        async def step(name, js, check=None, wait=600):
            try:
                await pg.evaluate("window.__t=[]")
                await asyncio.wait_for(pg.evaluate(f"(async()=>{{ {js} }})()"), 15); await pg.wait_for_timeout(wait)
                t=await pg.evaluate("window.__t")
                ok=True; info=''
                if check:
                    v=await pg.evaluate(f"(()=>{{ {check} }})()"); ok=bool(v); info=str(v)[:80]
                res.append((ok,name,info,t)); print(('✓' if ok else '✗'),name,info if not ok else '',t,flush=True)
                if not ok: print('   buttons:', await pg.evaluate('window.__btns||null'))
            except Exception as e:
                print('✗',name,repr(e)[:120],flush=True)
                res.append((False,name,str(e).splitlines()[0][:120],[]))
        q="baseQuotes[0].id"
        await step('좋아요 추가', f"toggleBookmark({q})", f"return bookmarks.includes({q})")
        await step('좋아요 빼기', f"toggleBookmark({q})", f"return !bookmarks.includes({q})")
        await step('다시 좋아요', f"toggleBookmark({q})", f"return bookmarks.includes({q})")
        await step('보관함(좋아요) 열기', "openLibraryModal('likes')", "return document.body.innerText.includes(baseQuotes[0].text.slice(0,8))")
        await step('보관함(공유) 열기', "closeModal(); openLibraryModal('shared')", "return true")
        await step('메모 열기', f"closeModal(); openMemo({q})", "return !!document.getElementById('memoInput')")
        await step('메모 저장', f"document.getElementById('memoInput').value='오늘 메모'; saveMemo({q})", f"return JSON.stringify(localStorage).includes('오늘 메모')")
        await step('메모 지우기', f"openMemo({q}); await new Promise(r=>setTimeout(r,300)); deleteMemo({q}); await new Promise(r=>setTimeout(r,300)); confirmDeleteMemo({q})", "return !JSON.stringify(localStorage).includes('오늘 메모')")
        await step('검색', "closeModal&&closeModal(); openSearchModal(); await new Promise(r=>setTimeout(r,300)); searchFor('공자')", "return document.body.innerText.includes('개의 문장')")
        await step('검색 결과 없음', "searchFor('쀍쀍쀍')", "return document.body.innerText.includes('검색 결과가 없습니다')")
        await step('배경 바꾸기(메모장)', "closeModal(); changeBgStyle('notepad')", "return currentBgStyle==='notepad'")
        await step('배경 바꾸기(기본)', "changeBgStyle('book')", "return currentBgStyle==='book'")
        await step('글씨체 바꾸기', "changeFont(Object.keys(FONTS)[1])", "return currentFont===Object.keys(FONTS)[1]")
        await step('글씨 색 바꾸기', "changeTextColor('#333333')", "return true")
        await step('읽기 설정', "openReadSettings()", "return document.body.innerText.includes('배경 스타일')")
        await step('알림 설정 화면', "closeSettingsPanel(); openSettingsModal('noti')", "return document.body.innerText.includes('알림 시간')")
        await step('알림 시간 추가', "await addNotiTime('09:30')", "return notiTimes.includes('09:30')")
        await step('알림 시간 지우기', "await removeNotiTime('09:30')", "return !notiTimes.includes('09:30')")
        await step('알림 켜기(웹)', "toggleNotification()", "return true", 900)
        await step('이용 팁', "closeSettingsPanel(); openTipsModal()", "return document.getElementById('infoModal').textContent.includes('명언 제작소')")
        await step('공유 창', f"closeModal(); openShareModal({q})", "return !!document.querySelector('#sharePrev') && document.querySelectorAll('.share-pick').length===3")
        await step('글 복사', f"await copyQuote({q})", "return window.__t.join().includes('복사')", 900)
        await step('댓글 열기', f"closeModal(); openComments({q})", "return !!document.getElementById('commentInput')")
        await step('댓글 쓰기', "document.getElementById('commentInput').value='좋은 글이에요'; await submitComment()", "return document.getElementById('commentSheet').innerText.includes('좋은 글이에요')", 900)
        await step('(10초 제한 확인)', "document.getElementById('commentInput').value='한 번 더'; await submitComment()", "return window.__t.join().includes('10초')")
        await step('댓글 공감', "const c=[...document.querySelectorAll('[data-cid]')][0]; window.__cid=c&&c.dataset.cid; if(window.__cid) await likeComment(window.__cid)", "return !!window.__cid")
        await step('답글 쓰기', "await new Promise(r=>setTimeout(r,10500)); startReply(window.__cid); document.getElementById('commentInput').value='저도요'; await submitComment()", "return document.getElementById('commentSheet').innerText.includes('저도요')", 900)
        await step('댓글 고치기', "startEdit(window.__cid); document.getElementById('commentInput').value='좋은 글이네요'; const pr=submitComment(); await new Promise(r=>setTimeout(r,400)); window.__btns=[...document.querySelectorAll('#memoConfirm button')].map(b=>b.innerText); [...document.querySelectorAll('#memoConfirm button')].find(b=>/예|수정|네/.test(b.innerText)).click(); await pr", "return document.getElementById('commentSheet').innerText.includes('좋은 글이네요')", 900)
        await step('부적절 댓글 막기', "document.getElementById('commentInput').value='병신'; await submitComment()", "return window.__t.join().includes('댓글이 제한됩니다')")
        await step('댓글 지우기', "document.getElementById('commentInput').value=''; deleteComment(window.__cid); await new Promise(r=>setTimeout(r,300)); await confirmDeleteComment(window.__cid)", "return !document.getElementById('commentSheet').innerText.includes('좋은 글이네요')", 900)
        await step('댓글 닫기', "closeComments()", "return true")
        await step('게시판 열기', "openBoard()", "return document.body.innerText.includes('명언 제작소')")
        await step('명언 쓰기 창', "openBoardCompose()", "return !!document.getElementById('bpText')")
        await step('특수문자 막기', "document.getElementById('bpText').value='좋아요★'; await submitPost()", "return window.__t.join().includes('특수문자')")
        await step('명언 올리기', "await new Promise(r=>setTimeout(r,10500)); document.getElementById('bpText').value='천천히 가도 괜찮아요'; document.getElementById('bpNote').value='오늘 들은 말'; await submitPost()", "return boardPosts.some(x=>x.text==='천천히 가도 괜찮아요')", 900)
        await step('하루 한 번 제한', "openBoardCompose()", "return window.__t.join().includes('하루에 한 번')")
        await step('명언 크게 보기', "const p=boardPosts[0]; openPostViewer(p.id)", "return document.body.innerText.includes('천천히 가도 괜찮아요')")
        await step('명언 공감', "await likePost(boardPosts[0].id)", "return true")
        await step('크게 보기 닫기', "closePostViewer()", "return true")
        await step('내 명언 메뉴', "openPostMenu(boardPosts[0].id)", "return document.body.innerText.includes('삭제')")
        await step('내 명언 지우기', "closeMemoConfirm(); await deletePost(boardPosts[0].id); await new Promise(r=>setTimeout(r,300)); const b=[...document.querySelectorAll('#memoConfirm button')].find(x=>x.innerText.includes('삭제')); if(b) b.click(); await new Promise(r=>setTimeout(r,500));", "return !boardPosts.some(x=>x.text==='천천히 가도 괜찮아요')", 900)
        await step('게시판 닫기', "closeMemoConfirm(); closeBoard()", "return true")
        await step('오늘의 마음', "openMoodCheck(); await new Promise(r=>setTimeout(r,300)); chooseMood(moodQ.opts[1].k)", "return true", 900)
        await step('설정 메인', "closeModal&&closeModal(); openSettingsModal('main')", "return document.body.innerText.includes('도움말')")
        if ADMIN:
            await step('운영자 메뉴', "openSettingsModal('admin')", "return document.body.innerText.includes('오늘')", 900)
            for t in ['words','pick','log','reports','today']:
                await step('운영자 탭 '+t, f"setAdminTab('{t}')", "return true", 600)
        else:
            await step('사용자용엔 운영자 메뉴 없음', "openSettingsModal('main')", "return !document.getElementById('settingsBody').innerText.includes('운영자 관리')")
        await step('로그아웃', "closeSettingsPanel(); await doLogout()", "return true", 900)
        await b.close()
    bad=0
    for ok,n,info,t in res:
        if not ok: bad+=1
        print(('✓' if ok else '✗'),n, ('' if ok else info), ('| '+' / '.join(x.replace('\n',' ') for x in t) if t else ''))
    print('페이지 오류:', errs[:8]); print('실패', bad)
    return bad + (1 if errs else 0)
sys.exit(1 if asyncio.run(main()) else 0)
