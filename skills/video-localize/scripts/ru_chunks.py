import json,re
C=json.load(open('chunks_en.json')); L=json.load(open('ru_synth.json',encoding='utf-8'))
SHORT={'у','в','и','а','с','к','о','до','на','по','из','за','от','не','как','что','он','его','свой','—'}
def toks(t):
    w=t.split(); r=[];i=0
    while i<len(w):
        if w[i]=='—' and i+1<len(w): r.append('— '+w[i+1]); i+=2
        else: r.append(w[i]); i+=1
    return r
# короткие фрагменты (<10 кадров) — склеить с соседом той же фразы
changed=True
while changed:
    changed=False
    for j,c in enumerate(C):
        if c['b']-c['a']+1>=10: continue
        nb=[k for k in (j+1,j-1) if 0<=k<len(C) and C[k]['sent']==c['sent'] and abs((C[k]['a'] if k>j else C[k]['b'])-(c['b'] if k>j else c['a']))<=2]
        if not nb: continue
        k=nb[0]; big=C[k]
        big['a']=min(big['a'],c['a']); big['b']=max(big['b'],c['b']); C.pop(j); changed=True; break
bys={}
for idx,c in enumerate(C): bys.setdefault(c['sent'],[]).append(idx)
for s,ids in bys.items():
    ws=toks(L[s]['sub']); k=len(ids)
    if k>len(ws): # больше фрагментов, чем слов — лишние фрагменты повторяют соседний текст
        pass
    a0=C[ids[0]]['a']; b1=C[ids[-1]]['b']+1
    tg=[(C[j]['b']+1-a0)/(b1-a0) for j in ids]   # доля фразы к концу каждого фрагмента
    tot=sum(len(x)+1 for x in ws); cut=[]; acc=0; wi=0
    for n,t in enumerate(tg):
        if n==k-1: cut.append(len(ws)); break
        best=None
        for e in range(wi+1,len(ws)-(k-1-n)+1):
            frac=sum(len(x)+1 for x in ws[:e])/tot
            pen=abs(frac-t)+(0.06 if ws[e-1].lower().strip('«»,.:!?') in SHORT else 0)
            if best is None or pen<best[0]: best=(pen,e)
        e=best[1] if best else min(len(ws),wi+1); cut.append(e); wi=e
    st=0
    for j,e in zip(ids,cut):
        C[j]['ru']=' '.join(ws[st:e]) if e>st else ' '.join(ws[max(0,st-1):st]); st=e
json.dump(C,open('chunks.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
for c in C: print(f"{c['a']/30:5.1f}-{(c['b']+1)/30:5.1f} s{c['sent']:2d} y{(c['box'][1]+c['box'][3])/2:5.0f} | {c['ru']}")
