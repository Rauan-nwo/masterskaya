# подстановка результата ProPainter в кадр (полоса сегмента), запасной путь — Telea
import cv2,numpy as np,json,os
import capfill
S=json.load(open('pp/segs.json')); IDX={}
for s in S:
    for i in range(s['a'],s['b']+1): IDX[i]=s
def fill(i,f):
    if not capfill.B.get(i): return f
    M=capfill.capmask(i,f)
    if not M.any(): return f
    s=IDX.get(i); p=None
    if s:
        fn=f"{s['dir']}/res/img/frames/{i-s['a']:04d}.png"
        if os.path.exists(fn): p=cv2.imread(fn)
    if p is None:
        return cv2.inpaint(f,M*255,5,cv2.INPAINT_TELEA)
    Y0,H=s['Y0'],s['H']
    m=cv2.dilate(M[Y0:Y0+H],np.ones((5,5),np.uint8)).astype(np.float32)
    m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    out=f.copy(); band=f[Y0:Y0+H].astype(np.float32)
    out[Y0:Y0+H]=np.clip(band*(1-m)+p.astype(np.float32)*m,0,255).astype(np.uint8)
    # маска вне полосы (на всякий случай) — Telea
    rest=M.copy(); rest[Y0:Y0+H]=0
    # маска изменилась после прогона ProPainter (дочищали рамки) — новые пиксели закрашиваем Telea
    mfn=f"{s['dir']}/mask/{i-s['a']:05d}.png"
    if os.path.exists(mfn):
        pm=cv2.imread(mfn,0)>0; pm=cv2.dilate(pm.astype(np.uint8),np.ones((5,5),np.uint8))>0
        extra=(M[Y0:Y0+H]>0)&~pm; rest[Y0:Y0+H][extra]=1
    if rest.any(): out=cv2.inpaint(out,rest*255,5,cv2.INPAINT_TELEA)
    return out
