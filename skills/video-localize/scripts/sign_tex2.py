import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
refA=cv2.imread('sign/refA.png').astype(np.float32); h,w=refA.shape[:2]
R,G=refA[...,2],refA[...,1]
cream=(G>115)
zone=np.zeros((h,w),bool); zone[5:98,18:388]=1; zone[98:196,100:322]=1; zone[196:288,16:388]=1
# поле крема нормализованной свёрткой (только крем ВНЕ букв)
m=(cream).astype(np.float32)
def nc(img,s):
    k=(0,0)
    num=cv2.GaussianBlur(img*m[...,None],k,s); den=cv2.GaussianBlur(m,k,s)[...,None]
    return num/np.maximum(den,1e-3)
field=nc(refA,18)
# мелкая фактура досок: высокочастотная часть крема, усреднённая по строкам
base=refA.copy()
zf=cv2.GaussianBlur(zone.astype(np.float32),(0,0),3)[...,None]
zf=np.where(zone[...,None],np.maximum(zf,0.5),zf)
zf=cv2.GaussianBlur(zf,(0,0),2)[...,None] if zf.ndim==2 else zf
base=refA*(1-zf)+field*zf
# линии досок (в оригинале тонкие горизонтали ~y=97 и ~y=195) — берём строки из краёв щита
for y0 in (96,194):
    for yy in range(y0-2,y0+3):
        rowsrc=refA[yy,14:24].mean(0); rowfield=field[yy,14:24].mean(0)
        base[yy,zone[yy]]=field[yy,zone[yy]]*(rowsrc/np.maximum(rowfield,1))
base=np.clip(base,0,255).astype(np.uint8)
cv2.imwrite('sign/base.png',base)
S=4
im=Image.fromarray(cv2.cvtColor(cv2.resize(base,(w*S,h*S),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB)).convert('RGBA')
fill=(190,40,12); stroke=(120,18,4)
def put(text,box,font='C:/Windows/Fonts/ariblk.ttf',sx=1.0):
    x0,y0,x1,y1=[v*S for v in box]
    fs=600; sw=4*S
    while True:
        f=ImageFont.truetype(font,fs)
        tmp=ImageDraw.Draw(Image.new('L',(10,10)))
        bb=tmp.textbbox((0,0),text,font=f,stroke_width=sw)
        tw,th=bb[2]-bb[0],bb[3]-bb[1]
        if th<=y1-y0: break
        fs-=6
    sx=min(1.0,(x1-x0)/tw)
    layer=Image.new('RGBA',(tw+8,th+8),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    ld.text((-bb[0]+4,-bb[1]+4),text,font=f,fill=fill+(255,),stroke_width=sw,stroke_fill=stroke+(255,))
    layer=layer.resize((int(layer.width*sx),layer.height),Image.LANCZOS)
    im.alpha_composite(layer,(int((x0+x1-layer.width)/2),int((y0+y1-layer.height)/2)))
put('ГЛЯДИ,',(30,10,380,94),sx=1.0)
put('СТЕНА',(104,104,318,188),sx=1.0)
put('РАСТЁТ!',(24,200,384,282),sx=1.0)
out=cv2.cvtColor(np.array(im.convert('RGB')),cv2.COLOR_RGB2BGR); out=cv2.resize(out,(w,h),interpolation=cv2.INTER_AREA)
# лёгкая мягкость как у исходника
out=cv2.GaussianBlur(out,(0,0),0.6)
# вернуть стрелку/росток/рамку вне зоны без изменений
cv2.imwrite('sign/newA.png',out)
cv2.imwrite('sign/check.png',cv2.resize(np.hstack([refA.astype(np.uint8),base,out]),None,fx=1.5,fy=1.5))
