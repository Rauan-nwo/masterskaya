"""Замена короткой надписи по покадровой рамке текста (из det_all.json) — для титров/лент, которые меняют форму
(разворачиваются, въезжают), где трекинг всей плашки не работает.
job.json: "textboxes":[{"frames":[282,342],"region":[380,40,720,130],"text":"РЕАЛЬНАЯ ИСТОРИЯ, 1813",
                         "font":"C:/Windows/Fonts/bahnschrift.ttf","variation":"Bold Condensed","full":[292,335]}]
Внутри рамки светлые пиксели текста закрашиваются (Telea по фону), сверху рисуется русский текст цветом исходного,
шириной полной надписи (если рамка обрезана краем кадра), со смазом по скорости рамки."""
import cv2,numpy as np,json
from PIL import Image,ImageDraw,ImageFont
class TextBox:
    def __init__(s,cfg,det):
        s.a,s.b=cfg['frames']; x0,y0,x1,y1=cfg['region']; s.cfg=cfg
        s.box={}
        for i in range(s.a,s.b+1):
            bs=[q for q in det.get(str(i),[]) if min(p[0] for p in q)>=x0-5 and max(p[1] for p in q)<=y1 and min(p[1] for p in q)>=y0]
            if bs:
                xs=[p[0] for q in bs for p in q]; ys=[p[1] for q in bs for p in q]
                s.box[i]=[min(xs),min(ys),max(xs),max(ys)]
        fa,fb=cfg.get('full',[s.a,s.b])
        full=[s.box[i] for i in range(fa,fb+1) if i in s.box]
        s.W=float(np.median([b[2]-b[0] for b in full])) if full else 0; s.Hh=float(np.median([b[3]-b[1] for b in full])) if full else 0
        s.col=np.array(cfg['color_bgr'],np.float32) if cfg.get('color_bgr') else None
    def render(s,h,col):
        S=4; f=ImageFont.truetype(s.cfg.get('font','C:/Windows/Fonts/bahnschrift.ttf'),int(h*S*1.25))
        if s.cfg.get('variation'):
            try: f.set_variation_by_name(s.cfg['variation'])
            except Exception: pass
        bb=ImageDraw.Draw(Image.new('L',(1,1))).textbbox((0,0),s.cfg['text'],font=f)
        L=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8),0); ImageDraw.Draw(L).text((-bb[0]+4,-bb[1]+4),s.cfg['text'],font=f,fill=255)
        a=np.array(L).astype(np.float32)/255
        a=cv2.resize(a,(max(4,int(s.W*0.97)),max(4,int(h*0.78))),interpolation=cv2.INTER_AREA)
        return a
    def apply(s,i,f):
        if i not in s.box: return f
        x0,y0,x1,y1=[int(round(v)) for v in s.box[i]]
        Hf,Wf=f.shape[:2]
        X0,Y0,X1,Y1=max(0,x0-4),max(0,y0-3),min(Wf,x1+5),min(Hf,y1+4)
        roi=f[Y0:Y1,X0:X1]; lum=roi.astype(np.float32).mean(2)
        if s.cfg.get('dark_text'): thr=np.percentile(lum,45); txt=(lum<thr).astype(np.uint8)
        else: thr=np.percentile(lum,60); txt=(lum>thr).astype(np.uint8)
        if s.col is None: s.col=np.percentile(roi[txt>0],90,axis=0)
        M=np.zeros(f.shape[:2],np.uint8); M[Y0:Y1,X0:X1]=cv2.dilate(txt,np.ones((3,3),np.uint8))
        out=cv2.inpaint(f,M*255,4,cv2.INPAINT_TELEA).astype(np.float32)
        out_u8=None
        if not s.cfg.get('text'): return np.clip(out,0,255).astype(np.uint8)   # только стереть
        a=s.render(y1-y0,s.col)
        # смаз по скорости рамки
        pv=s.box.get(i-1,s.box[i]); nx=s.box.get(i+1,s.box[i]); vx=((nx[0]-pv[0])/2)
        if abs(vx)>1.5:
            n=int(abs(vx)*0.3)|1; K=np.ones((1,n),np.float32)/n; a=cv2.filter2D(a,-1,K)
        h,w=a.shape; ty=int((y0+y1)/2-h/2); tx=x0+int((x1-x0-w)/2) if x1<Wf-3 else x0
        if x1>=Wf-3 or x0<=3: tx=x0 if x1>=Wf-3 else x1-w
        ax0,ay0=max(0,tx),max(0,ty); ax1,ay1=min(Wf,tx+w),min(Hf,ty+h)
        if ax1>ax0 and ay1>ay0:
            aa=a[ay0-ty:ay1-ty,ax0-tx:ax1-tx][...,None]
            out[ay0:ay1,ax0:ax1]=out[ay0:ay1,ax0:ax1]*(1-aa)+s.col*aa
        return np.clip(out,0,255).astype(np.uint8)
