# стирание вшитых подписей: маска по рамкам детектора + заполнение из соседних кадров, остаток — Telea
import cv2,numpy as np,json,subprocess,collections,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
B={int(k):v for k,v in json.load(open('capboxes.json')).items()}
CLIP=json.load(open('job.json')).get('mask_clip',[]) if os.path.exists('job.json') else []   # [[a,b,y]]: в кадрах a..b маска не ниже y (игровое меню под подписью)
K1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))
RING=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))
def capmask(i,f):
    M=np.zeros(f.shape[:2],np.uint8)
    for x0,y0,x1,y1 in B.get(i,[]):
        x0=int(max(0,x0-10)); y0=int(max(0,y0-10)); x1=int(min(720,x1+10)); y1=int(min(1280,y1+12))
        roi=f[y0:y1,x0:x1].astype(np.int16)
        wht=((roi.min(2)>=175)&((roi.max(2)-roi.min(2))<60)).astype(np.uint8)
        wht|=((roi[...,2]>=170)&(roi[...,1]>=160)&(roi[...,0]<=110)).astype(np.uint8)  # жёлтое выделенное слово (BGR)
        M[y0:y1,x0:x1]|=cv2.dilate(wht,K1)
    if M.any():
        M=cv2.dilate(M,np.ones((3,3),np.uint8)); sh=np.zeros_like(M); sh[4:,3:]=M[:-4,:-3]; M|=sh
    for a,b,y in CLIP:
        if a<=i<=b: M[y:]=0
    return M
def frames(src,Wd=720,Ht=1280):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(Wd*Ht*3)
        if len(b)<Wd*Ht*3: return
        yield np.frombuffer(b,np.uint8).reshape(Ht,Wd,3)
def run(src,R=40,thr=10.0,only=None):
    """генератор (i, очищенный кадр, исходный кадр)"""
    buf=collections.OrderedDict(); it=enumerate(frames(src)); done=False; nxt=0
    def load_until(k):
        nonlocal done
        while not done and (not buf or max(buf)<k):
            try: j,f=next(it)
            except StopIteration: done=True; break
            buf[j]=(f,capmask(j,f) if B.get(j) else None)
    while True:
        load_until(nxt+R)
        if nxt not in buf: return
        for k in [k for k in buf if k<nxt-R]: del buf[k]
        f,M=buf[nxt]
        if only is not None and nxt not in only: nxt+=1; continue
        if M is None or not M.any(): yield nxt,f,f; nxt+=1; continue
        out=f.copy(); todo=M>0
        n,lab=cv2.connectedComponents(M)
        for c in range(1,n):
            comp=lab==c
            ys,xs=np.where(comp); y0,y1,x0,x1=max(0,ys.min()-12),ys.max()+13,max(0,xs.min()-12),xs.max()+13
            cm=comp[y0:y1,x0:x1]; ring=(cv2.dilate(cm.astype(np.uint8),RING)>0)&~(M[y0:y1,x0:x1]>0)
            if ring.sum()<20: continue
            fr=f[y0:y1,x0:x1].astype(np.float32)
            need=cm.copy()
            cands=sorted([k for k in buf if k!=nxt],key=lambda k:abs(k-nxt))
            for k in cands:
                g,Mk=buf[k]; gr=g[y0:y1,x0:x1].astype(np.float32)
                mk=Mk[y0:y1,x0:x1]>0 if Mk is not None else np.zeros_like(cm)
                rr=ring&~mk
                if rr.sum()<0.6*ring.sum(): continue
                if np.abs(fr[rr]-gr[rr]).mean()>thr: continue
                use=need&~mk
                if not use.any(): continue
                sub=out[y0:y1,x0:x1]; sub[use]=g[y0:y1,x0:x1][use]
                need&=~use; todo[y0:y1,x0:x1]&=~use
                if not need.any(): break
        if todo.any(): out=cv2.inpaint(out,todo.astype(np.uint8)*255,5,cv2.INPAINT_TELEA)
        yield nxt,out,f; nxt+=1
