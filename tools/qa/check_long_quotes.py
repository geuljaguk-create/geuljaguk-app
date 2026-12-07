#!/usr/bin/env python3
"""v11.197 점검: 긴 명언·긴 오늘의 한 걸음이 작은 화면(360x640)·글씨 150%·모든 글씨체에서 아래 버튼과 겹치지 않는지, 사라진 글귀 기록·링크 처리"""
from playwright.sync_api import sync_playwright
import json
import os,sys
F='file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'src','geuljaguk.html')
fonts=['myeongjo','sunflower','dongle','handwriting','yeonsung','dokdo']
import re   # v11.206: 명언이 바뀌어도 되도록 가장 긴 명언 5개·가장 긴 한 걸음 3개를 원본에서 골라 씀
_src=open(F[7:],encoding='utf-8').read()
_qs=[(int(m.group(1)),json.loads(m.group(2)),json.loads(m.group(3))) for m in re.finditer(r'\{ id: (\d+), cat: "[^"]*", text: ("(?:[^"\\]|\\.)*"), author: .*?guide: ("(?:[^"\\]|\\.)*") \}',_src)]
long_q=[i for i,t,g in sorted(_qs,key=lambda x:-len(x[1]))[:5]]; long_g=[i for i,t,g in sorted(_qs,key=lambda x:-len(x[2]))[:3]]
assert len(_qs)>100, len(_qs)
res=[]; errs=[]
with sync_playwright() as p:
  b=p.chromium.launch()
  for vw,vh in [(360,640),(412,915)]:
    pg=b.new_page(viewport={'width':vw,'height':vh},device_scale_factor=1); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/images.unsplash.com/**', lambda r: r.abort())
    pg.goto(F); pg.evaluate("localStorage.setItem('coachDone2','1');localStorage.setItem('bookmarkedQuotes',JSON.stringify([2001,3057,2025]));localStorage.setItem('sharedQuotes',JSON.stringify([2002,3057]))"); pg.reload(); pg.wait_for_timeout(2500)
    if vw==360:
      res.append(('보관함 정리', pg.evaluate("localStorage.getItem('bookmarkedQuotes')+' / '+localStorage.getItem('sharedQuotes')")))
      pg.evaluate("handleDeepLink('https://geuljaguk-e0920.web.app/q/2001/')"); pg.wait_for_timeout(500)
      res.append(('없어진 글귀 링크(2001)', '오류 없이 무시' ))
      pg.evaluate("handleDeepLink('https://geuljaguk-e0920.web.app/q/3057/')"); pg.wait_for_timeout(1500)
      res.append(('새 글귀 링크(3057)', pg.evaluate("(()=>{const s=[...document.querySelectorAll('.quote-slide')].find(e=>{const r=e.getBoundingClientRect();return r.top>-5&&r.top<50});return s?s.id:'-'})()")))
    pg.evaluate("document.getElementById('intro')&&document.getElementById('intro').classList.add('gone')")
    for f in fonts:
      pg.evaluate(f"localStorage.setItem('appFont','{f}');localStorage.setItem('fontScale','150')")
      pg.evaluate(f"currentFont='{f}'; fontScale=150; applyFontClass(); document.querySelectorAll('.quote-slide').forEach(e=>{{delete e.dataset.filled}})")
      for i in long_q+long_g:
        pg.evaluate(f"scrollToQuote({i})"); pg.wait_for_timeout(450)
        if i in long_g: pg.evaluate(f"toggleGuide(+document.getElementById('quote-slide-{i}').dataset.idx)"); pg.wait_for_timeout(450)
        r=pg.evaluate(f"""(()=>{{const s=document.getElementById('quote-slide-{i}'); if(!s) return 'no slide';
          const box=s.querySelector('.quote-box').getBoundingClientRect(), ft=s.querySelector('.card-footer').getBoundingClientRect(), hd=s.querySelector('.card-header')?.getBoundingClientRect();
          const g=s.querySelector('.interpretation-box'); const gb=g&&getComputedStyle(g).display!='none'?g.getBoundingClientRect():null;
          const ov=[]; if(box.bottom>ft.top+2) ov.push('글이 아래 버튼과 겹침 '+Math.round(box.bottom-ft.top)+'px'); if(hd&&box.top<hd.bottom-2) ov.push('글이 위 버튼과 겹침');
          if(gb&&(gb.bottom>ft.top+2)) ov.push('한 걸음 상자가 버튼과 겹침 '+Math.round(gb.bottom-ft.top));
          return ov.join(', ')||'ok';}})()""")
        if r!='ok': res.append((f'{vw}x{vh} {f} 150% #{i}',r))
        if i in long_g: pg.evaluate(f"toggleGuide(+document.getElementById('quote-slide-{i}').dataset.idx)")
    pg.close()
    if vw==360:
      pg2=None
  b.close()
bad=[r for r in res if '겹침' in str(r[1])]
ok=lambda c,m: print(('✓ ' if c else '✗ ')+m)
ok(res[0][1]=='[3057,2025] / [3057]','사라진 글귀의 보관함·공유 기록 정리, 남은 글귀는 그대로')
ok(res[2][1]=='quote-slide-3057','새 글귀 링크로 바로 이동')
for r in bad: ok(False, f'{r[0]}: {r[1]}')
ok(not bad,'긴 명언·한 걸음이 버튼과 겹치지 않음 (360x640·412x915, 글씨체 6개, 150%)')
ok(not errs,'페이지 오류 없음')
n=len(bad)+(0 if not errs else 1)+(res[0][1]!='[3057,2025] / [3057]')+(res[2][1]!='quote-slide-3057')
print(f'실패 {n}'); sys.exit(1 if n else 0)
