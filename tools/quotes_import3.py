#!/usr/bin/env python3
"""명언 엑셀(1차 등록용 형식)을 앱 데이터로 넣기 — v11.195

엑셀 '전체 목록' 시트: 번호·구분·주제·카테고리·문장·오늘의 한 걸음·인물·출처·원문·원전·사망연도·출처 확인·…·사용 여부·이전 파일·이전 번호
- '사용 여부'가 '사용'인 줄만, 엑셀 순서 그대로(앱이 섞어서 보여 줌)
- 번호(id): 지금 앱에 같은 문장(거의 같은 문장 포함)이 있으면 그 번호를 그대로 → 보관함·메모·댓글·공유 링크가 이어짐.
  새 문장은 3000 + 엑셀 번호 (다음 파일은 4000·5000번대 등으로 겹치지 않게 --base 로 바꿈)
- 주제 → 앱 카테고리 (가족→관계, 행복→일상은 앱의 CAT_ALIAS가 바꿈)
- '글자국 문장'은 인물 '글자국', 원전·출처 확인 칸 비움
- 위젯 데이터(android/.../widget_data.json)의 quotes도 같이 바꿈
사용법:  python3 tools/quotes_import3.py 엑셀.xlsx  (예: 글자국_1_1차등록용_324개.xlsx) [--base 3000] [--dry]
"""
import os, re, sys, json, difflib
import openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'src', 'geuljaguk.html')
WIDGET = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'raw', 'widget_data.json')
args = sys.argv[1:]
BASE = 3000
if '--base' in args: i = args.index('--base'); BASE = int(args[i + 1]); del args[i:i + 2]
DRY = '--dry' in args; args = [a for a in args if a != '--dry']
XLSX = args[0]
CATS = ['위로', '용기', '희망', '마음', '관계', '사랑', '시간', '성장', '지혜', '일상']
ALIAS = {'가족': '관계', '행복': '일상'}

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
ws = wb['전체 목록']
rows = list(ws.iter_rows(values_only=True))
head = [str(h or '').strip() for h in rows[0]]
col = lambda name: head.index(name)
C = {k: col(k) for k in ['번호', '구분', '주제', '문장', '오늘의 한 걸음', '인물·출처', '원전', '출처 확인', '사용 여부']}
rows = [r for r in rows[1:] if r[C['번호']] and str(r[C['사용 여부']] or '').strip() == '사용']

s = open(HTML, encoding='utf-8').read()
a = s.index('const rawQuotesData = [')
b = s.index('\n];', a)
old = {int(m.group(1)): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: (\d+), cat: "[^"]*", text: "((?:[^"\\]|\\.)*)", author: "([^"]*)"', s[a:b])}
norm = lambda t: re.sub(r'[\s.,!?·…\'"‘’“”]', '', t)
oldn = {norm(t): i for i, (t, au) in old.items()}

def clean(v): return re.sub(r'\s+', ' ', str(v or '')).strip()
out, used, kept = [], set(), 0
for r in rows:
    no = int(r[C['번호']]); kind = clean(r[C['구분']]); text = clean(r[C['문장']])
    author = clean(r[C['인물·출처']]) or ('글자국' if kind == '글자국 문장' else '')
    oid = oldn.get(norm(text))
    if oid is None:   # 조금 다듬은 문장(같은 인물, 거의 같은 글)
        for i, (t, au) in old.items():
            if au == author and difflib.SequenceMatcher(None, norm(t), norm(text)).ratio() > 0.75: oid = i; break
    if oid in used: oid = None
    qid = oid or BASE + no
    if qid in used: sys.exit(f'번호 겹침: {qid}')
    used.add(qid); kept += bool(oid)
    cat = clean(r[C['주제']]); app_cat = ALIAS.get(cat, cat)
    if app_cat not in CATS: sys.exit(f'{no}번: 모르는 주제 {cat}')
    q = {'id': qid, 'cat': cat, 'text': text, 'author': author,
         'src': clean(r[C['원전']]) if kind == '명언' else '', 'status': clean(r[C['출처 확인']]) if kind == '명언' else '',
         'guide': clean(r[C['오늘의 한 걸음']])}
    if not q['guide']: sys.exit(f'{no}번: 오늘의 한 걸음이 비어 있음')
    out.append((q, app_cat))

def step_line(g):   # v11.198: 한 걸음 위젯용 한 문장 — '…해 보세요'처럼 실천을 권하는 첫 문장, 없으면 마지막 문장
    ss = [x.strip() for x in re.split(r'(?<=[.!?])\s+', g) if x.strip()]
    c = [x for x in ss if re.search(r'(세요|봐요|봅시다|해요)[.!]?$', x)]
    return c[0] if c else (ss[-1] if ss else g)

J = lambda v: json.dumps(v, ensure_ascii=False)
lines = [f'  {{ id: {q["id"]}, cat: {J(q["cat"])}, text: {J(q["text"])}, author: {J(q["author"])}, src: {J(q["src"])}, status: {J(q["status"])}, guide: {J(q["guide"])} }},' for q, _ in out]
lines[-1] = lines[-1].rstrip(',')
name = os.path.basename(XLSX)
from datetime import datetime, timezone, timedelta
ver = datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%d-%H%M') + f'-{len(out)}'
print(f'{len(out)}개 (예전 번호 그대로 {kept}개, 새 번호 {len(out) - kept}개), 빠지는 예전 명언 {len(set(old) - used)}개')
if DRY: sys.exit(0)
s = s[:a] + 'const rawQuotesData = [\n' + '\n'.join(lines) + s[b:]
s = re.sub(r"const QUOTES_VERSION = '[^']*';[^\n]*", f"const QUOTES_VERSION = '{ver}';   /* {name}에서 {len(out)}개 (예전 문장은 번호 그대로, 새 문장 = {BASE} + 엑셀 번호) */", s, count=1)
open(HTML, 'w', encoding='utf-8').write(s)
w = json.load(open(WIDGET, encoding='utf-8'))
w['quotes'] = [{'id': q['id'], 'text': q['text'], 'author': re.sub(r'\s*\([^)]*\)', '', q['author']).strip(), 'cat': c, 'guide': q['guide'], 'step': step_line(q['guide'])} for q, c in out]   # v11.198: 한 걸음 도장 위젯용
json.dump(w, open(WIDGET, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('앱·위젯 데이터 바꿈, QUOTES_VERSION', ver)
