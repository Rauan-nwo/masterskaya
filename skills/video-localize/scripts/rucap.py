import cv2,numpy as np,json,re
from PIL import Image,ImageDraw,ImageFont
FONT='fonts/Nunito-Black.ttf'
C=json.load(open('chunks.json',encoding='utf-8'))
B={int(k):v for k,v in json.load(open('capboxes.json')).items()}
ACCENT=(10,214,255)   # жёлтый (BGR: кадр идёт из cv2) для слов в *звёздочках* (акценты, как в оригинале)
def render(text,target_h,min_w,max_w=660):
    S=2
    parts=re.split(r'(\*[^*]+\*)',text); text=text.replace('*','')
    def mk(fs):
        f=ImageFont.truetype(FONT,fs*S); d=ImageDraw.Draw(Image.new('L',(1,1)))
        bb=d.textbbox((0,0),text,font=f,stroke_width=4*S); return f,bb
    # кегль по высоте строчных+прописных
    fs=40
    while True:
        f,_=mk(fs); hb=ImageDraw.Draw(Image.new('L',(1,1))).textbbox((0,0),'АУДу',font=f)
        if (hb[3]-hb[1])/S>=target_h or fs>90: break
        fs+=1
    f,bb=mk(fs); w=(bb[2]-bb[0])/S
    if w<min_w: 
        fs2=min(int(fs*1.25),int(fs*min_w/max(w,1))); f,bb=mk(fs2); fs=fs2; w=(bb[2]-bb[0])/S
    while w>max_w and fs>20: fs-=1; f,bb=mk(fs); w=(bb[2]-bb[0])/S
    pad=30*S; Wd=bb[2]-bb[0]+2*pad; Ht=bb[3]-bb[1]+2*pad
    txt=Image.new('L',(Wd,Ht),0); ImageDraw.Draw(txt).text((pad-bb[0],pad-bb[1]),text,font=f,fill=255)
    stk=Image.new('L',(Wd,Ht),0); ImageDraw.Draw(stk).text((pad-bb[0],pad-bb[1]),text,font=f,fill=255,stroke_width=4*S,stroke_fill=255)
    t=np.array(txt).astype(np.float32)/255; s=np.array(stk).astype(np.float32)/255
    sh=np.zeros_like(s); dy,dx=4*S,3*S; sh[dy:,dx:]=s[:-dy,:-dx]
    halo=cv2.GaussianBlur(cv2.dilate(s,np.ones((9*S,9*S),np.uint8)),(0,0),7*S)*0.5
    # слои: ореол -> тень -> обводка -> заливка
    rgb=np.zeros((Ht,Wd,3),np.float32); a=np.zeros((Ht,Wd),np.float32)
    def over(col,al):
        nonlocal rgb,a
        rgb=rgb*(1-al[...,None])+np.array(col,np.float32)*al[...,None]; a=a*(1-al)+al
    over((0,0,0),halo); over((10,8,6),sh*0.6); over((22,16,12),s); over((255,255,255),t)
    if len(parts)>1:
        acc=Image.new('L',(Wd,Ht),0); da=ImageDraw.Draw(acc); x=0.0
        for p in parts:
            seg=p.strip('*')
            if p.startswith('*'): da.text((pad-bb[0]+x,pad-bb[1]),seg,font=f,fill=255)
            x+=f.getlength(seg)
        over(ACCENT,np.minimum(np.array(acc).astype(np.float32)/255,t))
    rgb=cv2.resize(rgb,(Wd//S,Ht//S),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(Wd//S,Ht//S),interpolation=cv2.INTER_AREA)
    return rgb,a
class RuCaps:
    def __init__(s):
        s.ev=[]
        for c in C:
            mid=(c['a']+c['b'])//2; bs=B.get(mid) or [c['box']]
            cb=c['box']; bx=min(bs,key=lambda b:(abs((b[1]+b[3])/2-(cb[1]+cb[3])/2)>25, -(b[2]-b[0])))
            cy=(bx[1]+bx[3])/2; h=bx[3]-bx[1]; ew=bx[2]-bx[0]
            rgb,a=render(c['ru'],target_h=0.80*h,min_w=0.92*ew)
            # покадровая позиция: центр рамки, ближайшей по ширине к рамке фрагмента; сглаживание ±2
            ys={}
            for i in range(c['a'],c['b']+1):
                bi=B.get(i) or []
                bi=[b for b in bi if abs((b[2]-b[0])-ew)<0.3*ew+20]
                if bi:
                    bb=min(bi,key=lambda b:abs((b[1]+b[3])/2-cy)); ys[i]=(bb[1]+bb[3])/2   # ближайшая по высоте (многострочные титры)
            path={}
            for i in range(c['a'],c['b']+1):
                v=[ys[k] for k in range(i-2,i+3) if k in ys]
                path[i]=float(np.median(v)) if v else cy
            s.ev.append((c['a'],c['b'],path,rgb,a))
    def apply(s,i,f):
        out=f.astype(np.float32)
        for a0,b0,path,rgb,al in s.ev:
            if not (a0<=i<=b0): continue
            cy=path[i]
            k=i-a0; sc=[0.82,0.92,0.98][k] if k<3 else 1.0
            r,A=rgb,al
            if sc<1: r=cv2.resize(rgb,None,fx=sc,fy=sc); A=cv2.resize(al,None,fx=sc,fy=sc)
            h,w=A.shape; x0=int(360-w/2); y0=int(cy-h/2)
            X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(720,x0+w),min(1280,y0+h)
            rr=r[Y0-y0:Y1-y0,X0-x0:X1-x0]; aa=A[Y0-y0:Y1-y0,X0-x0:X1-x0][...,None]
            out[Y0:Y1,X0:X1]=out[Y0:Y1,X0:X1]*(1-aa)+rr*aa
        return np.clip(out,0,255).astype(np.uint8)
