#!/usr/bin/env python3
"""v11.201 점검: 버퍼링 잉크 세 방울, 메모 일기장(감상 칩), 댓글 이어지는 실(답글 바로 아래), 보관함 책장, 검색 단어·작가·주제"""
import os, sys
from playwright.sync_api import sync_playwright
F = 'file://' + os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src', 'geuljaguk.html')
bad = 0
def ok(c, m):
    global bad
    print(('✓ ' if c else '✗ ') + m); bad += (not c)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 360, 'height': 640}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto(F); pg.evaluate("localStorage.setItem('coachDone2','1');localStorage.setItem('bookmarkedQuotes','[3057,3011]');localStorage.setItem('sharedQuotes','[3057]')"); pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('intro').classList.add('gone')")
    ok(pg.locator('#bufferScreen .bf-ink i').count() == 3, '버퍼링: 잉크 세 방울')
    pg.evaluate("openMemo(3057)"); pg.wait_for_timeout(400)
    ok(pg.locator('.memo-feel').count() == 0 and pg.locator('.memo-day').count() == 0 and pg.locator('.memo-wrap .memo-quote').count() == 1 and pg.locator('.memo-paper.memo-plain').count() == 1, '메모: 명언과 메모 칸만, 감상 단추·큰 날짜 없음 (v11.202)')
    pg.evaluate("document.getElementById('memoInput').value='오늘 생각'; saveMemo(3057)"); pg.wait_for_timeout(300)
    ok(pg.evaluate("memos[3057] && memos[3057].text==='오늘 생각'"), '메모 저장')
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(400)
    ok(pg.locator('.lib-stat').count() == 3 and pg.locator('.lib-book').count() == 2, '보관함: 숫자 카드 3개 + 책 2권')
    ok('간직했어요' in pg.inner_text('.lib-msg'), '보관함: 간직 문구')
    pg.evaluate("openLibraryModal('memos')"); pg.wait_for_timeout(300)
    ok(pg.locator('.lm-card').count() == 1 and pg.locator('.lib-book').count() == 0, '보관함 메모 칸: 명언+메모 간단 목록 (v11.202)')
    ok('오늘 생각' in pg.inner_text('.lm-card'), '메모 칸: 명언과 내가 쓴 메모')
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(300)
    ok('pressBook' in (pg.get_attribute('.lib-book', 'onclick') or ''), '책을 누르면 눌림 효과 뒤 바로 명언으로 (v11.202)')
    ok(pg.evaluate("getComputedStyle(document.querySelector('.lb-t')).writingMode") == 'vertical-lr', '책 글씨는 왼쪽 줄부터 (v11.202)')
    pg.evaluate("closeModal(); openSearchModal(); setSearchTab('author')"); pg.wait_for_timeout(400)
    n = pg.locator('.s-author').count(); ok(n > 50, f'검색 작가 목록 {n}명')
    pg.evaluate("setSearchInitial('ㄱ')"); pg.wait_for_timeout(200)
    ok(pg.evaluate("[...document.querySelectorAll('.s-author b')].every(b=>initialOf(b.textContent)==='ㄱ')"), '자음으로 좁히기')
    pg.evaluate("openAuthor('괴테')"); pg.wait_for_timeout(200)
    ok(pg.locator('.s-head').count() == 1 and pg.locator('#modalContent .modal-list-item').count() >= 1, '작가 누르면 그 작가 명언')
    pg.evaluate("setSearchTab('topic')"); pg.wait_for_timeout(200)
    ok(pg.locator('.s-topic').count() >= 9, '주제 목록')
    pg.evaluate("closeModal(); openComments(3057)"); pg.wait_for_timeout(800)
    pg.evaluate("commentCache=[{id:'a',quoteId:3057,author:'가',text:'첫 댓글',at:Date.now()-9e5,likes:1},{id:'b',quoteId:3057,parentId:'a',author:'나',text:'답글',at:Date.now()-5e5,likes:0},{id:'c',quoteId:3057,author:'다',text:'둘째',at:Date.now(),likes:0}]; renderComments()")
    ok(pg.evaluate("(()=>{const t=document.querySelector('.c-thread.has-kids'); return !!t && t.querySelector('.reply-list #ci-b') && t.querySelector('#ci-a')})()"), '댓글: 답글이 원래 댓글 바로 아래(접지 않음)')
    ok(not errs, '페이지 오류 없음 ' + ' '.join(errs[:2]))
    b.close()
print(f'실패 {bad}'); sys.exit(1 if bad else 0)
