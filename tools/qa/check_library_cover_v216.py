#!/usr/bin/env python3
"""v11.216 점검 — 내 보관함 책 표지 카드 + 소개 문구 '오늘의 한 줄, 내일의 한 걸음'
카드: 갈색 테두리 없이 상아색 종이, 빨간 책갈피, 주제('― 용기')는 왼쪽 위에 작게, 명언·지은이 가운데
문구: 시작 화면·로딩 화면·소개·환영 창에 새 문구, 예전 문구 없음, 로고 글씨에 새 문구 글자가 모두 있음

사용법:  python3 tools/qa/check_library_cover_v216.py [html 경로]
"""
import os, sys, re, base64, io
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'src', 'geuljaguk.html')
NEW, OLD = '오늘의 한 줄, 내일의 한 걸음', '글 한 줄, 마음 한 걸음'
fails = 0
def check(name, ok):
    global fails
    print(('✓' if ok else '✗'), name, flush=True); fails += (0 if ok else 1)
html = open(SRC, encoding='utf-8').read()
check(f'새 문구 4곳 (시작·로딩·소개·환영)', html.count(NEW) == 4)
check('예전 문구 없음', OLD not in html)
try:
    from fontTools.ttLib import TTFont
    m = re.search(r"font-family:'GJ Pen';src:url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)", html)
    cm = TTFont(io.BytesIO(base64.b64decode(m.group(1)))).getBestCmap()
    miss = [c for c in NEW if c != ' ' and ord(c) not in cm]
    check(f'로고 글씨에 새 문구 글자가 모두 있음{" (빠짐: " + "".join(miss) + ")" if miss else ""}', not miss)
except ImportError:
    print('- 글씨 점검 건너뜀 (fontTools·brotli 없음)')
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://' + SRC)
    pg.evaluate("""localStorage.clear(); localStorage.setItem('coachDone2','1');
      const ids=baseQuotes.slice(0,3).map(q=>q.id), n=Date.now();
      localStorage.setItem('bookmarkedQuotes', JSON.stringify(ids));
      const at={likes:{}}; ids.forEach((id,i)=>at.likes[id]=n-i*1000); localStorage.setItem('libAt', JSON.stringify(at));
      const m={}; m[ids[1]]={text:'메모',created:n,at:n}; localStorage.setItem('memos', JSON.stringify(m))""")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(600)
    c = pg.locator('.lx-card').first
    check('카드 3장, 모두 책갈피', pg.locator('.lx-card').count() == 3 and pg.locator('.lx-card .lx-rib').count() == 3)
    bg = c.evaluate("e=>getComputedStyle(e).backgroundColor")
    check(f'갈색 테두리 없이 상아색 종이 ({bg})', bg == 'rgb(251, 250, 246)')
    cat = pg.evaluate("(()=>{const q=getQuote(JSON.parse(localStorage.getItem('bookmarkedQuotes'))[0]);return '― '+toAppCat(q.cat)})()")
    check(f"주제 표시 '{cat}'", c.locator('.lx-cat').inner_text().strip() == cat)
    box, cb, qb = c.bounding_box(), c.locator('.lx-cat').bounding_box(), c.locator('.lx-q').bounding_box()
    check('주제는 왼쪽 위 (명언보다 위, 카드 왼쪽 절반)', cb['y'] < qb['y'] and cb['x'] + cb['width'] < box['x'] + box['width'] / 2)
    check('주제 글씨가 명언보다 작음', float(c.locator('.lx-cat').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")) < float(c.locator('.lx-q').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")) * 0.75)
    check("메모 있는 명언에만 '✏️ 메모'", pg.locator('.lx-card .lx-tag').count() == 1)
    check('페이지 오류 없음', not errs)
    b.close()
print(f'\n실패 {fails}개'); sys.exit(1 if fails else 0)
