#!/usr/bin/env python3
"""v11.211·v11.212 점검 (v11.212부터 책장 대신 편지 봉투) — 내 보관함 새 모양: 숫자 카드 순서 좋아요·메모·공유(아이콘), 한 칸에 세 권 + 선반, 책 아래 작가 이름, 메모 있으면 책갈피

사용법:  python3 tools/qa/check_library_v211.py [html 경로]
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
    pg.evaluate("localStorage.clear(); localStorage.setItem('coachDone2','1'); const ids=baseQuotes.slice(0,5).map(q=>q.id); localStorage.setItem('bookmarkedQuotes', JSON.stringify(ids)); const m={}; m[ids[0]]={text:'오늘 생각',at:Date.now()}; localStorage.setItem('memos', JSON.stringify(m))")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(600)
    check('숫자 카드 순서: 좋아요 · 메모 · 공유', pg.evaluate("[...document.querySelectorAll('.lib-stat span')].map(x=>x.textContent).join(',')") == '좋아요,메모,공유')
    check('숫자 카드마다 아이콘', pg.locator('.lib-stat .ls-ic').count() == 3)
    check('고른 칸(좋아요)은 갈색 + 흰 숫자', pg.evaluate("getComputedStyle(document.querySelector('.lib-stat.on b')).color") == 'rgb(255, 255, 255)')
    check('v11.212: 좋아요 5개 → 편지 봉투 5통', pg.locator('.lib-letter').count() == 5 and pg.locator('.lib-book').count() == 0)
    check('편지에 명언 전체 문장(잘리지 않음)', pg.evaluate("(()=>{const n=t=>t.replace(/\\s/g,'');const all=JSON.parse(localStorage.getItem('bookmarkedQuotes')).map(i=>n(getQuote(i).text));return [...document.querySelectorAll('.ll-q')].every(e=>all.includes(n(e.textContent)))})()"))
    check('지은이만(\'드림\'·\'오늘의 나에게\' 없음)', pg.evaluate("!document.querySelector('.lib-letters').textContent.includes('드림') && !document.querySelector('.lib-letters').textContent.includes('오늘의 나에게')"))
    check('글씨체 나눔명조', 'Nanum Myeongjo' in pg.evaluate("getComputedStyle(document.querySelector('.ll-q')).fontFamily"))
    check('밀랍 도장·주제 표시', pg.locator('.ll-wax').count() == 5 and pg.locator('.ll-tag').count() == 5)
    check('v11.213: 밀랍 도장 색이 여러 가지', pg.evaluate("new Set([...document.querySelectorAll('.ll-wax')].map(e=>getComputedStyle(e).backgroundImage)).size") >= 3)
    check('메모 있는 편지에만 메모 표시 1개', pg.locator('.ll-memo').count() == 1)
    pg.locator('.lib-stat').nth(1).click(); pg.wait_for_timeout(500)
    check('가운데 카드(메모)를 누르면 메모 목록', pg.locator('.lm-card').count() == 1)
    check('페이지 오류 없음', not errs)
    b.close()
print(f'\n실패 {fails}개'); sys.exit(1 if fails else 0)
