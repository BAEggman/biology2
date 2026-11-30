#!/usr/bin/env python3
"""supersede.py <batch> "<까닭>" L34c|s7 … — 녹음된 구간의 글(say)을 고친 뒤(2026-11-30 · c194a8c 와 같은 걸음).
① manifest · heard.json(사용자가 들은 표시)에서 그 구간을 빼고 lesson/audio/reviews/<batch>.json 에 옛 글 · 새 글을 적는다(파일은 음성 저장소에 남음)
② 잠긴 구간이면 locked.json 「잠김」의 글 해시를 새 say 로 바꾸고 「다시_녹음」에 올린다.
그림이 바뀐 구간에는 쓰지 않는다(그림이 바뀌면 다시 판정 — run/lock_stops.py)."""
import json, sys, hashlib, datetime
R = __file__.rsplit('/tools/', 1)[0]
batch, why, keys = sys.argv[1], sys.argv[2], sys.argv[3:]
MP, LP = f'{R}/lesson/audio/manifest.json', f'{R}/tools/audio/locked.json'
HP = f'{R}/lesson/audio/heard.json'; hd_raw = open(HP, encoding='utf-8').read(); hd = json.loads(hd_raw)
man = json.load(open(MP, encoding='utf-8')); lk = json.load(open(LP, encoding='utf-8'))
today = datetime.date.today().isoformat(); clips = []
for k in keys:
    L, s = k.split('|')
    say = [x for x in json.load(open(f'{R}/lessons/{L}.json', encoding='utf-8'))['stops'] if x['sid'] == s][0]['say']
    e = man['lessons'].get(L, {}).pop(s, None)
    if e is None: sys.exit(f'manifest 에 없음: {k}')
    if not man['lessons'][L]: del man['lessons'][L]
    clips.append(dict(lesson=L, sid=s, src=e['src'], sha256=e.get('sha256'), file_kept=True, why=why, old_text=e['text'], new_text=say))
    if s in hd.get(L, []):
        hd[L].remove(s); clips[-1]['was_heard'] = True
        if not hd[L]: del hd[L]
    z = lk['잠김'].get(L)
    if z and s in z['구간']:
        z['구간'][s] = hashlib.sha256(say.encode('utf-8')).hexdigest()[:12]
        z['근거'] += f' · {today} {why} → {s} 새 해시로 다시 잠금'
    lk['다시_녹음'].setdefault(L, {})[s] = f'{today} {why} · 옛 녹음 {e["src"].rsplit("/", 1)[1]} · 검수 기록 lesson/audio/reviews/{batch}.json'
rp = f'{R}/lesson/audio/reviews/{batch}.json'
json.dump(dict(batch=batch, status='superseded_by_text_change', date=today, by='Claude — supersede.py', rule='tools/plan/2026-11-20/명세_낭독_제작_검수.md §1 — manifest 에서 빼고 파일은 남긴다. 다시 만들 목록 = tools/audio/locked.json 「다시_녹음」.', clips=clips), open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(MP, 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False, indent=2) + '\n')
open(LP, 'w', encoding='utf-8').write(json.dumps(lk, ensure_ascii=False, indent=1) + '\n')
open(HP, 'w', encoding='utf-8').write(json.dumps(hd, ensure_ascii=False, indent=1 if '\n ' in hd_raw[:4] else 2) + ('\n' if hd_raw.endswith('\n') else ''))
print('뺌', len(clips), '→', rp)
