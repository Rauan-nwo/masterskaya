"""Отсев находок verify_en.py, которые на самом деле наши русские надписи (OCR читает кириллицу латиницей).
python verify_filter.py verify.json  -> печатает оставшиеся находки (кадр, текст, y)"""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from job import J
h=json.load(open(sys.argv[1],encoding='utf-8')); C=json.load(open('chunks.json',encoding='utf-8'))
B={int(k):v for k,v in json.load(open('capboxes.json')).items()}
Q={}
for p in J.get('planar',[])+J.get('overlays',[]):
    for k,v in json.load(open(p['corners'])).items(): Q.setdefault(int(k),[]).append(v)
rest=[]
for i,t,sc,y0,y1 in h:
    ok=False
    for c in C:
        if c['a']<=i<=c['b']:
            bs=B.get(i) or B.get((c['a']+c['b'])//2) or [c['box']]
            if any(y0<b[3]+50 and y1>b[1]-50 for b in bs): ok=True
    for q in Q.get(i,[]):
        ys=[p[1] for p in q]
        if y0<max(ys)+10 and y1>min(ys)-10: ok=True
    if not ok: rest.append((i,t,sc,y0,y1))
sys.stdout.reconfigure(encoding='utf-8')
print(len(rest),'не объяснённых находок')
for r in rest: print(r)
