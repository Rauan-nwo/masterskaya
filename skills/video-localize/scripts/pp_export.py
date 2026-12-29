# нарезка сегментов для ProPainter: полоса вокруг масок подписей, разрыв по сменам плана (2 прохода)
import cv2,numpy as np,json,os,sys,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from job import J
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import capfill
OUT='pp'; shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
info={}; cuts=set(J['cuts'])  # кадры склеек: ffmpeg select='gt(scene,0.2)'; prev=None
for i,f in enumerate(capfill.frames('src/in.mp4')):
    s=cv2.resize(f,(90,160)).astype(int)
    prev=s
    if capfill.B.get(i):
        M=capfill.capmask(i,f)
        if M.any():
            ys=np.where(M.any(1))[0]; info[i]=(int(ys.min()),int(ys.max()))
segs=[];cur=None
for i in sorted(info):
    y0,y1=info[i]
    if cur and (i in cuts or any(c in cuts for c in range(cur['b']+1,i+1)) or max(cur['y1'],y1)-min(cur['y0'],y0)>400 or i-cur['b']>3 or i-cur['a']>=110):
        segs.append(cur); cur=None
    if cur is None: cur={'a':i,'b':i,'y0':y0,'y1':y1}
    cur['b']=i; cur['y0']=min(cur['y0'],y0); cur['y1']=max(cur['y1'],y1)
if cur: segs.append(cur)
for k,s in enumerate(segs):
    cy=(s['y0']+s['y1'])//2; H=max(256,((s['y1']-s['y0']+96)//8+1)*8)
    s['Y0']=int(np.clip(cy-H//2,0,1280-H)); s['H']=H; s['dir']=f'{OUT}/s{k:03d}'
    os.makedirs(s['dir']+'/img'); os.makedirs(s['dir']+'/mask')
fi={}
for k,s in enumerate(segs):
    for i in range(s['a'],s['b']+1): fi[i]=k
for i,f in enumerate(capfill.frames('src/in.mp4')):
    if i not in fi: continue
    s=segs[fi[i]]; n=i-s['a']; Y0,H=s['Y0'],s['H']
    M=capfill.capmask(i,f) if capfill.B.get(i) else np.zeros((1280,720),np.uint8)
    cv2.imwrite(f"{s['dir']}/img/{n:05d}.png",f[Y0:Y0+H]); cv2.imwrite(f"{s['dir']}/mask/{n:05d}.png",M[Y0:Y0+H]*255)
json.dump(segs,open(f'{OUT}/segs.json','w'))
print(len(segs),'segments', sum(s['b']-s['a']+1 for s in segs),'frames', max(s['H'] for s in segs),'maxH')
