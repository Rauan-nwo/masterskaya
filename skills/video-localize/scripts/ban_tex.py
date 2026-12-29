import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
specs={'D':('ban/f710.png',(0,185,720,330),'ДВОЙНАЯ ПОРЦИЯ'),'P':('ban/f1010.png',(0,175,720,340),'10 000 ГОРОШИН')}
for k,(fn,(x0,y0,x1,y1),text) in specs.items():
    f=cv2.imread(fn); ref=f[y0:y1,x0:x1].copy(); h,w=ref.shape[:2]
    cream=(ref.min(2)>200)
    n,lab,st,_=cv2.connectedComponentsWithStats(cream.astype(np.uint8))
    big=1+np.argmax(st[1:,cv2.CC_STAT_AREA])
    pm=(lab==big).astype(np.uint8)
    pm=cv2.morphologyEx(pm,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    cnts,_=cv2.findContours(pm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    rect=cv2.minAreaRect(max(cnts,key=cv2.contourArea))
    (cx,cy),(rw,rh),ang=rect
    if rw<rh: rw,rh=rh,rw; ang+=90
    if ang>45: ang-=90
    print(k,'plate',round(cx),round(cy),round(rw),round(rh),round(ang,2))
    col=np.median(ref[cream&(lab==big)],0)
    # внутренняя область плашки (без краёв 8px) — заливка цветом плашки
    pm=np.zeros_like(pm); cv2.drawContours(pm,[max(cnts,key=cv2.contourArea)],-1,1,-1)
    inner=cv2.erode(pm,np.ones((17,17),np.uint8)).astype(bool)
    base=ref.copy(); base[inner]=col.astype(np.uint8)
    # шрифт
    S=4; im=Image.fromarray(cv2.cvtColor(cv2.resize(base,(w*S,h*S),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB)).convert('RGBA')
    fill=(219,81,62); stroke=(66,32,26)
    th_target=int(rh*0.66*S); maxw=int((rw-44)*S)
    fs=th_target
    while True:
        fnt=ImageFont.truetype('C:/Windows/Fonts/Nunito-Black.ttf',fs)
        bb=ImageDraw.Draw(Image.new('L',(1,1))).textbbox((0,0),text,font=fnt,stroke_width=3*S)
        tw,th=bb[2]-bb[0],bb[3]-bb[1]
        if tw<=maxw and th<=th_target*1.15: break
        fs-=4
    L=Image.new('RGBA',(tw+20,th+20),(0,0,0,0)); ImageDraw.Draw(L).text((-bb[0]+10,-bb[1]+10),text,font=fnt,fill=fill+(255,),stroke_width=3*S,stroke_fill=stroke+(255,))
    L=L.rotate(-ang,resample=Image.BICUBIC,expand=True)
    im.alpha_composite(L,(int(cx*S-L.width/2),int(cy*S-L.height/2)))
    out=cv2.resize(cv2.cvtColor(np.array(im.convert('RGB')),cv2.COLOR_RGB2BGR),(w,h),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'ban/mask{k}.png',pm*255)
    cv2.imwrite(f'ban/ref{k}.png',ref); cv2.imwrite(f'ban/new{k}.png',out)
    cv2.imwrite(f'ban/chk{k}.png',np.vstack([ref,out]))
    open(f'ban/crop{k}.txt','w').write(f'{x0} {y0} {x1} {y1}')
