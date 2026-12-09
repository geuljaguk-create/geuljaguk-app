#!/usr/bin/env python3
"""v11.215 점검 — 알림음: 매일 명언 = 칼림바(gj_kalimba), 댓글·공감 = 편지 도착(gj_letter)
원본·서버 함수·매니페스트·소리 파일이 서로 맞는지 글자로 확인 (기기에서 실제 소리는 APK로 확인)"""
import os, re, sys, subprocess, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(ROOT, 'src/geuljaguk.html'), encoding='utf-8').read()
fn = open(os.path.join(ROOT, 'firebase/functions/index.js'), encoding='utf-8').read()
man = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
raw = os.path.join(ROOT, 'android/app/src/main/res/raw')
fails = 0
def check(name, ok):
    global fails; print(('✓' if ok else '✗'), name); fails += 0 if ok else 1
def dur(p):
    try: return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip())
    except Exception: return None
for f in ('gj_kalimba.ogg', 'gj_letter.ogg'):
    p = os.path.join(raw, f); d = dur(p) if os.path.exists(p) else None
    check(f'소리 파일 {f} 있음(1.5초 이하)', os.path.exists(p) and (d is None or d <= 1.5))
check('매일 명언 채널 daily_line_v4 + 칼림바', "NOTI_CHANNEL = 'daily_line_v4', NOTI_SOUND = 'gj_kalimba.ogg'" in src and 'sound: NOTI_SOUND });' in src)
check('예약 알림마다 소리 지정(안드로이드 7용)', src.count('sound: NOTI_SOUND, smallIcon') >= 2)
check('예전 명언 채널 daily_line_v3 정리', "'daily_line_v3'" in src)
check('댓글 채널 comment_alerts_v3 + 편지 도착', "id: 'comment_alerts_v3'" in src and "sound: 'gj_letter.ogg'" in src)
check('서버도 comment_alerts_v3 · gj_letter', "channelId: 'comment_alerts_v3', sound: 'gj_letter'" in fn)
check('매니페스트 기본 채널 comment_alerts_v3', 'android:value="comment_alerts_v3"' in man)
check('소리 파일 지워지지 않게 keep.xml', os.path.exists(os.path.join(raw, 'keep.xml')) and '@raw/gj_kalimba' in open(os.path.join(raw, 'keep.xml')).read())
print(f'\n실패 {fails}개'); sys.exit(1 if fails else 0)
