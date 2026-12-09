#!/usr/bin/env python3
"""v11.214 점검 — 내 보관함 한 줄 목록 + 날짜별
탭 순서 좋아요·메모·공유, 날짜 묶음(오늘·어제·'12월 3일 수요일'·날짜 없는 예전 글은 맨 아래), 날짜 옆 선 없음,
명언·지은이, 메모 있으면 '✏️ 메모', 메모 칸은 내 메모를 아래에, 누르면 그 명언으로

사용법:  python3 tools/qa/check_library_v214.py [html 경로]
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
    pg.evaluate("""localStorage.clear(); localStorage.setItem('coachDone2','1');
      const ids=baseQuotes.slice(0,6).map(q=>q.id), D=864e5, n=Date.now();
      localStorage.setItem('bookmarkedQuotes', JSON.stringify(ids));
      const at={likes:{},shared:{}}; [0,0,1,6].forEach((d,i)=>at.likes[ids[i]]=n-d*D-i*1000);
      localStorage.setItem('libAt', JSON.stringify(at));
      const m={}; m[ids[1]]={text:'천천히라도 오늘 한 걸음.',created:n,at:n}; localStorage.setItem('memos', JSON.stringify(m))""")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(600)
    check('탭 순서: 좋아요 · 메모 · 공유', pg.evaluate("[...document.querySelectorAll('.lx-tab')].map(x=>x.firstChild.textContent).join(',')") == '좋아요,메모,공유')
    days = pg.evaluate("[...document.querySelectorAll('.lx-day')].map(x=>x.firstChild.textContent)")
    check(f'날짜 묶음 오늘 → 어제 → 날짜 → 예전 ({", ".join(days)})', len(days) == 4 and days[0] == '오늘' and days[1] == '어제' and days[3] == '예전에 간직한 글')
    check('오늘 묶음에 2줄, 예전 묶음에 2줄', pg.evaluate("(()=>{const r=[];let c=-1;document.querySelectorAll('.lx-list > *').forEach(e=>{if(e.classList.contains('lx-day')){r.push(0);c++}else r[c]++});return r.join(',')})()") == '2,1,1,2')
    check('날짜 옆 선 없음', pg.evaluate("getComputedStyle(document.querySelector('.lx-day'),'::after').content") in ('none', 'normal', ''))
    check('명언 카드 6장, 지은이 표시', pg.locator('.lx-item').count() == 6 and pg.locator('.lx-card .lx-by').count() >= 6)
    check("메모 있는 명언에만 '✏️ 메모'", pg.locator('.lx-card .lx-tag').count() == 1)
    pg.locator('.lx-tab').nth(1).click(); pg.wait_for_timeout(500)
    check('메모 칸: 명언 아래 내 메모', pg.locator('.lx-item').count() == 1 and '천천히라도' in pg.inner_text('.lx-memo'))
    pg.locator('.lx-tab').nth(2).click(); pg.wait_for_timeout(500)
    check('공유 칸 비었을 때 안내', pg.locator('.lx-item').count() == 0 and '공유한 한 줄이 없어요' in pg.inner_text('#modalContent'))
    pg.locator('.lx-tab').nth(0).click(); pg.wait_for_timeout(400)
    first = pg.evaluate("JSON.parse(localStorage.getItem('bookmarkedQuotes'))[0]")
    pg.locator('.lx-item').first.click(); pg.wait_for_timeout(1300)
    check('누르면 보관함이 닫히고 그 명언으로', pg.evaluate("getComputedStyle(document.getElementById('infoModal')).display") == 'none' and pg.evaluate(f"getQuote(+document.querySelectorAll('.quote-slide')[currentSlideIndex()].dataset.id||0)?.id") in (first, None))
    check('페이지 오류 없음', not errs)
    b.close()
print(f'\n실패 {fails}개'); sys.exit(1 if fails else 0)
