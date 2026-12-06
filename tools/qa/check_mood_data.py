#!/usr/bin/env python3
"""v11.191 점검 — 오늘의 마음·오늘의 한 줄·카테고리 연결이 끊긴 곳이 없는지

- 오늘의 마음 항목마다 고른 명언 목록(MOOD_PICKS)이 있고, 그 명언이 실제로 있는지 (3개 이상)
- 오늘의 한 줄 문구 111개가 모두 분위기(LINE_MOOD)에 연결돼 있고, 그 분위기에 명언이 있는지
- 분위기가 쓰는 카테고리(MOOD_CATS)가 실제 명언 카테고리인지
- 카테고리를 고르면 그 카테고리 명언만 나오는지
사용법:  python3 tools/qa/check_mood_data.py [html 경로]
"""
import os, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(ROOT,'src','geuljaguk.html')
fails=0
def check(name, ok, extra=''):
    global fails
    print(('✓' if ok else '✗'), name, extra, flush=True); fails += (0 if ok else 1)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto('file://'+SRC); pg.evaluate("localStorage.setItem('coachDone2','1')"); pg.reload(); pg.wait_for_timeout(2200)
    r=pg.evaluate("""()=>{
      const cats=new Set(baseQuotes.map(q=>q.cat));
      const opts=[]; MOOD_SETS.forEach(s=>(s.opts||[]).concat(s.need||[]).forEach(o=>opts.push(o)));
      const thinPicks=opts.filter(o=>(MOOD_PICKS[o.k]||[]).filter(id=>getQuote(id)).length<3).map(o=>o.k);
      const badPickIds=Object.values(MOOD_PICKS).flat().filter(id=>!getQuote(id));
      const lines=[]; TIME_SLOTS.forEach(v=>[v[3],v[4]].forEach(a=>(a||[]).forEach(l=>lines.push(l))));
      const noMood=lines.filter(l=>!LINE_MOOD[l]);
      const emptyMood=[...new Set(Object.values(LINE_MOOD))].filter(m=>!(MOOD_QUOTES[m]||[]).length);
      const badCats=Object.entries(MOOD_CATS).flatMap(([k,cs])=>cs.filter(c=>!cats.has(c)).map(c=>k+':'+c));
      const optBadMood=opts.filter(o=>o.mood && !MOOD_CATS[o.mood]).map(o=>o.k);
      return {n:opts.length,thinPicks,badPickIds,lines:lines.length,noMood,emptyMood,badCats,optBadMood};
    }""")
    check(f"오늘의 마음 {r['n']}개 항목 모두 명언 3개 이상", not r['thinPicks'], r['thinPicks'])
    check('고른 명언 번호가 모두 실제 명언', not r['badPickIds'], r['badPickIds'][:5])
    check(f"오늘의 한 줄 문구 {r['lines']}개 모두 분위기 연결", not r['noMood'], r['noMood'][:3])
    check('분위기마다 명언이 있음', not r['emptyMood'], r['emptyMood'])
    check('분위기가 쓰는 카테고리가 실제로 있음', not r['badCats'], r['badCats'])
    check('오늘의 마음 항목의 분위기 이름이 맞음', not r['optBadMood'], r['optBadMood'])
    # 오늘의 마음 고르기 → 고른 명언이 그 항목 목록 안
    ok=pg.evaluate("""()=>{ let bad=[]; MOOD_QS.forEach(q=>{ moodQ=q; q.opts.forEach(o=>{ moodPick={opt:o.k,quoteId:0}; for(let i=0;i<5;i++){ const id=pickByMood(); const pool=(MOOD_PICKS[o.k]||[]); if(pool.length>=3 && !pool.includes(id)) bad.push(o.k+':'+id); } }); }); return bad; }""")
    check('오늘의 마음에서 고른 항목의 명언만 나옴', not ok, ok[:5])
    pg.evaluate("()=>document.getElementById('intro').classList.add('gone')")
    for c in pg.evaluate("()=>[...new Set(baseQuotes.map(q=>q.cat))]")[:9]:
        res=pg.evaluate(f"()=>{{ const id=baseQuotes[0].id; pickCategory('{c}', id); return quotes.every(q=>q.cat==='{c}') && quotes.length===baseQuotes.filter(q=>q.cat==='{c}').length }}")
        check(f'#{c} 고르면 {c} 명언만', res)
    pg.evaluate("()=>pickCategory('', baseQuotes[0].id)")
    check('전체로 돌아가면 모든 명언', pg.evaluate("()=>quotes.length===baseQuotes.length"))
    check('페이지 오류 없음', not errs, errs[:2])
    b.close()
print('실패', fails); sys.exit(1 if fails else 0)
