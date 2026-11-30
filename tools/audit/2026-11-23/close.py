#!/usr/bin/env python3
"""close.py <닫기.json> — 덱감사.json 의 줄을 닫는다(2026-11-30 · 가 선 고치기).
닫기.json = [{"과","구간","부호","근거앞","상태","까닭"}] — 근거앞 = 근거의 첫 20자(같은 과 · 구간 줄을 가르려고).
상태 = 「닫힘 — 고침」(이번에 글 · 그림을 고침) / 「닫힘 — 이미 풀림」(뒤의 결정 · 고침으로 풀림) / 「넘김 — 그림」(그림 단계로).
덱감사.md 는 mkmd.py 로 다시 만든다."""
import json, sys, datetime, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '덱감사.json')
d = json.load(open(P, encoding='utf-8'))
todo = json.load(open(sys.argv[1], encoding='utf-8'))
today = datetime.date.today().isoformat(); n = 0
for t in todo:
    hit = [z for z in d['줄'] if z['과'] == t['과'] and z['구간'] == t['구간'] and z['부호'] == t['부호'] and z['근거'].startswith(t['근거앞'])]
    if len(hit) != 1: sys.exit(f"줄을 하나로 못 찾음({len(hit)}): {t['과']} {t['구간']} {t['근거앞']}")
    hit[0]['상태'] = t['상태']; hit[0]['닫은 까닭'] = t['까닭']; hit[0]['닫은 날'] = today; n += 1
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('닫음', n)
