import json,sys,glob,os
for f in glob.glob('sub/*-orig.json3'):
    b=os.path.basename(f); v=b.rsplit('.',2)[0]; l=b.split('.')[-2]
    if l not in('en-orig','fr-orig'): continue
    if l=='fr-orig' and os.path.exists(f'sub/{v}.en-orig.json3') and not os.path.exists(f'meta/toi.{v}.json'): continue
    if l=='en-orig' and os.path.exists(f'meta/toi.{v}.json'): continue
    W=[]
    for e in json.load(open(f,encoding='utf8'))['events']:
        for s in e.get('segs',[]):
            t=s['utf8'].strip()
            if t: W.append(((e['tStartMs']+s.get('tOffsetMs',0))/1000,t))
    out='';last=-99
    for t,w in W:
        if t-last>=20: out+=f'\n[{int(t//60)}:{int(t%60):02d}] '; last=t
        out+=w+' '
    open(f'txt/{v}.txt','w',encoding='utf8').write(out)
