# замена плоского объекта целиком: out = M*L*warp(new) + (1-M)*frame
# L — локальный множитель освещения blur(frame)/blur(warp(ref)); M — грубая маска «щит не перекрыт»
import cv2,numpy as np,json
class Planar:
    def __init__(s,corners,refs,new,alpha=None,occl=True,thr=(28,55),freeze=None,sig=4):
        s.C={int(k):np.float32(v) for k,v in json.load(open(corners)).items()}
        s.refs=refs; s.new=new.astype(np.float32); s.alpha=alpha or {}; s.occl=occl; s.thr=thr
        s.freeze=freeze or {}; s.Mc={}; s.Lc={}; s.sig=sig
        h,w=new.shape[:2]; s.src=np.float32([[0,0],[w,0],[w,h],[0,h]])
    def ref_for(s,i):
        for a,b,r in s.refs:
            if a<=i<=b: return r
        return s.refs[0][2]
    def apply(s,i,f):
        best=None
        for mb in getattr(s,'mbs',(0.0,0.3,0.6)):
            s.mblur=mb; o=s._apply(i,f)
            if o is f: return f
            sc=float((s.Mc[i]*s._q).sum())
            if best is None or sc>best[0]: best=(sc,o,s.Mc[i],s.Lc[i])
        s.Mc[i]=best[2]; s.Lc[i]=best[3]
        return best[1]
    def _apply(s,i,f):
        if i not in s.C: return f
        H=cv2.getPerspectiveTransform(s.src,s.C[i]); Ht,Wd=f.shape[:2]
        ref=s.ref_for(i)
        wr=cv2.warpPerspective(ref,H,(Wd,Ht),flags=cv2.INTER_LINEAR)
        wn=cv2.warpPerspective(s.new,H,(Wd,Ht),flags=cv2.INTER_LINEAR)
        mb=getattr(s,'mblur',1.0)
        if mb>0:
            pv=s.C.get(i-1,s.C[i]); nx=s.C.get(i+1,s.C[i])
            v=((nx-pv)/(2 if (i-1 in s.C and i+1 in s.C) else 1)).mean(0)*mb
            Lk=float(np.hypot(*v))
            if Lk>1.5:
                n=int(np.ceil(Lk))|1; K=np.zeros((n*2+1,n*2+1),np.float32)
                c=n; 
                for t in np.linspace(-0.5,0.5,4*n+1):
                    K[int(round(c+v[1]*t)),int(round(c+v[0]*t))]+=1
                K/=K.sum(); wr=cv2.filter2D(wr,-1,K); wn=cv2.filter2D(wn,-1,K)
        q=cv2.warpPerspective(np.ones(ref.shape[:2],np.float32),H,(Wd,Ht),flags=cv2.INTER_LINEAR)
        q=cv2.GaussianBlur(cv2.erode(q,np.ones((3,3),np.uint8)),(0,0),0.8)
        ff=f.astype(np.float32); s._q=q
        if i in s.freeze and s.freeze[i] in s.Mc:
            M=s.Mc[s.freeze[i]]; L=s.Lc[s.freeze[i]]; s.Mc[i]=M; s.Lc[i]=L
        else:
            k=(0,0); qb=cv2.GaussianBlur(q,k,s.sig)+1e-3
            bf=cv2.GaussianBlur(ff*q[...,None],k,s.sig)/qb[...,None]
            br=cv2.GaussianBlur(wr*q[...,None],k,s.sig)/qb[...,None]
            inq=q>0.99
            g=np.median(bf[inq],0)/np.maximum(np.median(br[inq],0),1)
            if s.occl:
                d=np.abs(bf-br*g).max(2)
                t0,t1=getattr(s,'thr_at',{}).get(i,s.thr)
                M=np.clip((t1-d)/(t1-t0),0,1)
                M=cv2.erode(M,np.ones((5,5),np.uint8)); M=cv2.GaussianBlur(M,(0,0),1.5)
            else: M=np.ones(q.shape,np.float32)
            # локальный свет: сильнее размытое отношение, где щит открыт
            k2=10; mm=(M*q)[...,None]
            nf=cv2.GaussianBlur(bf*mm,(0,0),k2); nr=cv2.GaussianBlur(br*mm,(0,0),k2); nm=(cv2.GaussianBlur(mm[...,0],(0,0),k2)+1e-3)[...,None]
            L=np.where(nm>0.05,(nf/nm)/np.maximum(nr/nm,1),g)
            L=np.clip(L,0.3,3.0)
            s.Mc[i]=M; s.Lc[i]=L
        a=s.alpha.get(i,1.0)
        A=(M*q*a)[...,None]
        out=A*(wn*L)+(1-A)*ff
        return np.clip(out,0,255).astype(np.uint8)

class Overlay:
    """Плоская 2D-плашка поверх кадра (без перекрытий), с прозрачностью на появлении/исчезании.
    out = frame + a*mask*(warp(new)-warp(ref)), a — по контрасту «плашка/буквы»."""
    def __init__(s,corners,ref,new,mask,alpha=None,mblur=True):
        s.fixed_alpha=alpha; s.use_mblur=mblur
        s.C={int(k):np.float32(v) for k,v in json.load(open(corners)).items()}
        s.ref=ref.astype(np.float32); s.new=new.astype(np.float32)
        m=cv2.erode(mask,np.ones((5,5),np.uint8)).astype(np.float32)/255
        s.mask=cv2.GaussianBlur(m,(0,0),1.2)
        h,w=ref.shape[:2]; s.src=np.float32([[0,0],[w,0],[w,h],[0,h]])
        r=s.ref; lum=r.mean(2); inm=mask>0
        lo,hi=np.percentile(lum[inm],[30,70])   # светлые и тёмные пиксели плашки (буквы/фон в любом сочетании)
        s.cr=(lum>=hi)&inm; s.lt=(lum<=lo)&inm
        s.alog={}
    def apply(s,i,f):
        if i not in s.C: return f
        H=cv2.getPerspectiveTransform(s.src,s.C[i]); Ht,Wd=f.shape[:2]
        wr=cv2.warpPerspective(s.ref,H,(Wd,Ht)); wn=cv2.warpPerspective(s.new,H,(Wd,Ht))
        wm=cv2.warpPerspective(s.mask,H,(Wd,Ht))
        wc=cv2.warpPerspective(s.cr.astype(np.uint8),H,(Wd,Ht),flags=cv2.INTER_NEAREST)>0
        wl=cv2.warpPerspective(s.lt.astype(np.uint8),H,(Wd,Ht),flags=cv2.INTER_NEAREST)>0
        if s.use_mblur:   # смаз движения по скорости углов (плашка въезжает/уезжает)
            pv=s.C.get(i-1,s.C[i]); nx=s.C.get(i+1,s.C[i])
            v=((nx-pv)/(2 if (i-1 in s.C and i+1 in s.C) else 1)).mean(0)
            Lk=float(np.hypot(*v))
            if Lk>1.5:
                n=int(np.ceil(Lk))|1; K=np.zeros((n*2+1,n*2+1),np.float32)
                for t in np.linspace(-0.5,0.5,4*n+1): K[int(round(n+v[1]*t)),int(round(n+v[0]*t))]+=1
                K/=K.sum(); wr=cv2.filter2D(wr,-1,K); wn=cv2.filter2D(wn,-1,K); wm=cv2.filter2D(wm,-1,K)
        ff=f.astype(np.float32)
        if s.fixed_alpha is not None:
            out=ff+(s.fixed_alpha*wm)[...,None]*(wn-wr); return np.clip(out,0,255).astype(np.uint8)
        if wc.sum()<30 or wl.sum()<30: return f
        a=(ff[wc].mean()-ff[wl].mean())/max(1,(wr[wc].mean()-wr[wl].mean()))
        a=float(np.clip(a,0,1)); s.alog[i]=a
        out=ff+(a*wm)[...,None]*(wn-wr)
        return np.clip(out,0,255).astype(np.uint8)
