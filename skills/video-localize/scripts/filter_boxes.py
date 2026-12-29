import json,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from job import N
B={int(k):v for k,v in json.load(open('capboxes_raw.json')).items()}
C=json.load(open('chunks_en.json'))
refs=[]
for c in C:
    bb=[b for i in range(c['a'],c['b']+1) for b in B.get(i,[])]
    ref=np.median([(b[1]+b[3])/2 for b in bb]); near=[b for b in bb if abs((b[1]+b[3])/2-ref)<35]
    refs.append((c['a'],c['b'],ref,np.median([b[2]-b[0] for b in near])))
out={i:[] for i in range(N)}
for i in range(N):
    rr=[r for r in refs if r[0]-3<=i<=r[1]+3]
    if not rr: continue
    bi=B.get(i,[])
    near=[b for b in bi if any(abs((b[1]+b[3])/2-ref)<35 for _,_,ref,_ in rr)]
    # совпадение по ширине — только для переезжающей подписи, когда рядом с обычным местом подписи нет
    out[i]=near if near else [b for b in bi if any(abs((b[2]-b[0])-rw)<0.15*rw for _,_,_,rw in rr)]
# переезд подписи: кадр без рамок между кадрами с подписью той же ширины — берём сырые рамки той же ширины
for i in range(N):
    if out[i] or not B.get(i): continue
    nb=[b for k in range(max(0,i-4),min(N,i+5)) if k!=i for b in out.get(k,[])]
    keep=[b for b in B[i] if any(abs((b[2]-b[0])-(c[2]-c[0]))<0.15*(c[2]-c[0])+8 for c in nb)]
    if keep: out[i]=keep
json.dump(out,open('capboxes.json','w'))
print(out[1234],out[1232])
