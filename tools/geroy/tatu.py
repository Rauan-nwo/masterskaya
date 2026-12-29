# Татуировка на лице: python -X utf8 tools/geroy/tatu.py <папка героя>   Зовёт golova.sh, если в lico_pravki.json есть "тату".
# "тату":{"текст":"Пельмени","рисунок":"пельмень","x":0,"y":.31,"w":.34,"цвет":"#33474f","сила":.9}   x, y - середина, w - ширина, всё в долях высоты головы от макушки вниз; рисунок можно не писать; "рост" - во сколько раз рисунок выше букв (1.05), "толще" - толщина его линий (1)
import sys,json,base64,io,numpy as np; from PIL import Image,ImageDraw,ImageFont
G=sys.argv[1].rstrip('/')+'/'; f=G+'lico.json'; L=json.load(open(f,encoding='utf8')); Q=L.get('тату')
if not Q: sys.exit()
TO=float(Q.get('толще',1))
def polosa(D,p,w): # линия с круглыми концами, к концам тоньше
    p=np.array(p,float); n=len(p); w=w*TO
    for i,(x,y) in enumerate(p): r=w/2*(.55+.45*np.sin(np.pi*(i+.5)/n)); D.ellipse((x-r,y-r,x+r,y+r),fill=255)
def pelmen(R=210): # лепёшка, сложенная ушком: круглый бок с начинкой, защипы по краю, пар
    I=Image.new('L',(R*4,R*4),0); D=ImageDraw.Draw(I); c=np.array([R*2,R*2.55]); u=lambda a,b,n=260:np.linspace(np.deg2rad(a),np.deg2rad(b),n)
    a=u(158,382); z=1+.035*np.cos(a*17); k=np.stack([c[0]+np.cos(a)*R*1.16*z,c[1]+np.sin(a)*R*.98*z],1); polosa(D,k,26)                          # край с защипами
    a=u(168,372); polosa(D,np.stack([c[0]+np.cos(a)*R*.80,c[1]+R*.10+np.sin(a)*R*.66],1),18)                                                      # начинка
    a=u(12,168); polosa(D,np.stack([c[0]+np.cos(a)*R*1.09,c[1]+R*.16+np.sin(a)*R*.62],1),26)                                                      # низ
    for d in range(190,360,17): q=np.deg2rad(d); e=np.array([np.cos(q),np.sin(q)]); s=np.linspace(0,1,40)[:,None]; polosa(D,c+e*[R*.90,R*.74]*(1-s)+e*[R*1.10,R*.92]*s,13)
    for x,h in ((-.45,.42),(0,.55),(.45,.42)): t=np.linspace(0,1,120); polosa(D,np.stack([c[0]+R*(x+.09*np.sin(t*2*np.pi)),c[1]-R*(1.18+h*t)],1),17)     # пар
    return I.crop(I.getbbox())
RIS={'пельмень':pelmen}
F=ImageFont.truetype('C:/Windows/Fonts/'+Q.get('шрифт','segoescb.ttf'),300); t=Image.new('L',(3000,900),0); ImageDraw.Draw(t).text((200,200),Q['текст'],font=F,fill=255); t=t.crop(t.getbbox()); r=RIS[Q['рисунок']]() if Q.get('рисунок') else None
if r: ro=Q.get('рост',1.05); r=r.resize((round(r.width*t.height*ro/r.height),round(t.height*ro)),Image.LANCZOS)
P=24; W=t.width+2*P; H=t.height+2*P+(r.height+18 if r else 0); I=Image.new('L',(W,H),0); I.paste(t,(P,H-P-t.height))
if r: I.paste(255,((W-r.width)//2,P),r)
I=I.resize((1024,round(1024*H/W)),Image.LANCZOS); b=io.BytesIO(); I.save(b,'PNG'); Q['h']=round(Q['w']*H/W,4); Q['png']='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode(); open(f,'w',encoding='utf8',newline='\n').write(json.dumps(L,ensure_ascii=False)+'\n')
I.save(G+'_s/tatu.png'); print('тату:',Q['текст'],'| ширина',Q['w'],'высота',Q['h'],'| сверху',round(Q['y']-Q['h']/2,3),'снизу',round(Q['y']+Q['h']/2,3))
