import json,sys
for v in sys.argv[1:]:
    d=json.load(open(f'vid/{v}.en-orig.json3',encoding='utf8')); W=[]
    for e in d['events']:
        for s in e.get('segs',[]):
            t=s['utf8'].strip()
            if t: W.append(((e['tStartMs']+s.get('tOffsetMs',0))/1000,t))
    out='';last=-99
    for t,w in W:
        if t-last>=15: out+=f'\n[{int(t//60)}:{int(t%60):02d}] '; last=t
        out+=w+' '
    open(f'{v}.txt','w',encoding='utf8').write(out); print(v,'слов',len(W),'слов/с',round(len(W)/W[-1][0],2))
