#!/usr/bin/env python3
"""v11.207 점검 — 닫힌 창이 화면을 덮지 않는지 + 위젯 레이아웃에 쓸 수 없는 뷰가 없는지

1) 내 보관함(책장)을 열고 책을 눌러 명언으로 가거나 그냥 닫은 뒤, 보관함이 보이지 않게 화면을 덮어
   버튼이 안 눌리고·슬라이드가 안 넘어가고·엉뚱하게 보관함이 열리던 오류(v11.201~v11.206)가 다시 생기지 않는지
2) 홈 화면 위젯 레이아웃(res/layout/widget_*.xml)에 RemoteViews가 못 쓰는 태그(View 등)가 없는지
   — 있으면 위젯이 '불러올 수 없음'으로 뜨고 미리보기도 안 나옴

사용법:  python3 tools/qa/check_closed_modal.py [html 경로]
"""
import os, re, sys, glob
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'src', 'geuljaguk.html')
fails = 0
def check(name, ok):
    global fails
    print(('✓' if ok else '✗'), name, flush=True); fails += (0 if ok else 1)

# 2) 위젯 레이아웃 — RemoteViews에서 쓸 수 있는 태그만
OK_TAGS = {'FrameLayout', 'LinearLayout', 'RelativeLayout', 'GridLayout', 'AnalogClock', 'Button', 'Chronometer', 'ImageButton',
           'ImageView', 'ProgressBar', 'TextView', 'ViewFlipper', 'ListView', 'GridView', 'StackView', 'AdapterViewFlipper',
           'TextClock', 'CheckBox', 'Switch', 'RadioButton', 'RadioGroup', 'ViewStub', 'include', 'merge'}
for f in sorted(glob.glob(os.path.join(ROOT, 'android/app/src/main/res/layout/widget_*.xml'))):
    tags = set(re.findall(r'<([A-Za-z][\w.]*)[\s>/]', open(f, encoding='utf-8').read())) - {'xml'}
    bad = sorted(t for t in tags if t not in OK_TAGS)
    check(f'위젯 레이아웃 {os.path.basename(f)} — 쓸 수 없는 태그 없음' + (f' (문제: {", ".join(bad)})' if bad else ''), not bad)

# 1) 닫힌 보관함이 화면을 덮지 않음
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://' + SRC)
    pg.evaluate("localStorage.clear(); localStorage.setItem('coachDone2','1'); localStorage.setItem('bookmarkedQuotes', JSON.stringify(baseQuotes.slice(0,5).map(q=>q.id)))")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const i=document.getElementById('intro'); if(i) i.classList.add('gone');}")
    covered = """(()=>{const pts=[[195,140],[195,422],[195,700],[60,500],[330,500]];
        return pts.filter(([x,y])=>{const e=document.elementFromPoint(x,y); return e && e.closest('#infoModal')}).length})()"""
    shown = "getComputedStyle(document.getElementById('infoModal')).display"
    # 가) 책을 눌러 명언으로
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(500)
    check('보관함 열림(책 보임)', pg.locator('.lib-letter').count() > 0 and pg.evaluate(shown) != 'none')
    pg.locator('.lib-letter').first.click(); pg.wait_for_timeout(1200)
    check('책을 눌러 명언으로 간 뒤 보관함이 사라짐', pg.evaluate(shown) == 'none')
    check('명언 화면을 덮는 보관함 없음', pg.evaluate(covered) == 0)
    # 나) 그냥 닫기
    pg.evaluate("openLibraryModal('memos')"); pg.wait_for_timeout(400); pg.evaluate("closeModal()"); pg.wait_for_timeout(500)
    check('보관함을 닫은 뒤 화면을 덮지 않음', pg.evaluate(shown) == 'none' and pg.evaluate(covered) == 0)
    # 다) 다른 창(검색)은 보관함 모양 없이 열림
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(300); pg.evaluate("closeModal(); openSearchModal()"); pg.wait_for_timeout(500)
    check('보관함 다음에 연 검색 창은 보관함 모양이 아님', not pg.evaluate("document.getElementById('infoModal').classList.contains('shelf-mode')"))
    pg.evaluate("closeModal()"); pg.wait_for_timeout(300)
    # 라) 명언 화면에서 읽기 설정 단추가 제대로 눌림
    pg.evaluate("()=>{const ac=document.getElementById('appContainer'); ac.scrollTo(0, ac.clientHeight)}"); pg.wait_for_timeout(800)
    pg.evaluate("openLibraryModal('likes')"); pg.wait_for_timeout(300); pg.locator('.lib-letter').first.click(); pg.wait_for_timeout(1200)
    bb = pg.evaluate("""(()=>{const s=document.querySelectorAll('.quote-slide')[currentSlideIndex()]; const btn=s&&[...s.querySelectorAll('[aria-label="읽기 설정"]')].find(x=>x.getBoundingClientRect().width>0);
        if(!btn) return null; const r=btn.getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2]})()""")
    if bb:
        pg.mouse.click(bb[0], bb[1]); pg.wait_for_timeout(700)
        check('읽기 설정 단추 → 읽기 설정이 열림(보관함 아님)', pg.evaluate("document.getElementById('settingsPanel').classList.contains('open') && !document.getElementById('infoModal').classList.contains('show')"))
    else:
        check('읽기 설정 단추 찾기', False)
    check('페이지 오류 없음', not errs)
    b.close()
print(f'\n실패 {fails}개'); sys.exit(1 if fails else 0)
