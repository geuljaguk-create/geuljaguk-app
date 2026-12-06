#!/usr/bin/env python3
"""v11.198 점검: 위젯 데이터·위젯 6종 등록 (한 걸음 도장·하늘 위젯 포함)"""
import os, re, json, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(R, 'android', 'app', 'src', 'main')
bad = 0
def ok(c, m):
    global bad
    print(('✓ ' if c else '✗ ') + m); bad += (not c)
h = open(os.path.join(R, 'src', 'geuljaguk.html'), encoding='utf-8').read()
ids = [int(x) for x in re.findall(r'\{ id: (\d+), cat:', h)]
w = json.load(open(os.path.join(A, 'res', 'raw', 'widget_data.json'), encoding='utf-8'))
q = w['quotes']
ok([x['id'] for x in q] == ids, f'위젯 명언 {len(q)}개 = 앱 명언 순서·번호')
ok(all(x.get('guide') for x in q), '모든 명언에 오늘의 한 걸음(guide)')
ok(all(x.get('step') and len(x['step']) <= 60 for x in q), '한 걸음 위젯용 한 문장(step) 60자 이내')
ok(all(s['lines'] for s in w['slots']), f"시간대 {len(w['slots'])}개 모두 한 줄 있음")
man = open(os.path.join(A, 'AndroidManifest.xml'), encoding='utf-8').read()
for k in ['LineSmallWidget', 'LineWideWidget', 'QuoteSmallWidget', 'QuoteWideWidget', 'StepWidget', 'SkyWidget']:
    ok(f'.widget.{k}"' in man and os.path.exists(os.path.join(A, 'java', 'com', 'geuljaguk', 'app', 'widget', k + '.java')), f'{k} 등록·코드 있음')
for f in ['layout/widget_step.xml', 'layout/widget_sky.xml', 'xml/widget_step_info.xml', 'xml/widget_sky_info.xml', 'drawable/w_stamp_on.xml', 'drawable/w_btn.xml']:
    ok(os.path.exists(os.path.join(A, 'res', f)), f'res/{f}')
base = open(os.path.join(A, 'java', 'com', 'geuljaguk', 'app', 'widget', 'BaseWidget.java'), encoding='utf-8').read()
ok('StepWidget.class' in base and 'SkyWidget.class' in base, '앱을 닫을 때 새 위젯도 새로 그림(refreshAll)')
print(f'실패 {bad}'); sys.exit(1 if bad else 0)
