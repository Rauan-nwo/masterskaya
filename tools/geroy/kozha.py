# Рисунок на коже с листа: нос, губы, тени у глаз, усы и щетина -> картинки внутри lico.json (карта, щетина). python -X utf8 tools/geroy/kozha.py <папка героя>   Зовёт golova.sh, если у героя есть kozha.json.
# kozha.json: "os" - середина лица на листе (пиксель), "glaznicy", "nos", "guba_v", "guba_n" - контуры теней и губ точками листа (по lupa.py; свет на листе справа), "tush" - линии [толщина, точки],
# "usy": сила, "shchetina": сила, "chelyust_ugol" считается сам. Усы и щетина рисуются волосками, места - в долях лица, поэтому подходят любому герою.
import sys,json,base64,io,math,random,numpy as np; from PIL import Image,ImageDraw; from scipy.interpolate import CubicSpline; from scipy.ndimage import gaussian_filter
G=sys.argv[1].rstrip('/')+'/'; import os
if not os.path.exists(G+'kozha.json'): sys.exit()
Q=json.load(open(G+'kozha.json',encoding='utf8')); f=G+'lico.json'; L=json.load(open(f,encoding='utf8')); M=json.load(open(G+'mery.json',encoding='utf8')); V=M['vidy']['pered']; H=V['podb']-V['verh']; C=json.load(open(G+'cherty.json',encoding='utf8'))
def png(a): b=io.BytesIO(); Image.fromarray(a).save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
# ---------- карта лица: смотрит прямо спереди
X0,X1,Y0,Y1=-.36,.36,.34,.88; W,HP=2048,1536; SS=2; px=lambda p:(((p[0]-Q['os'])/H-X0)/(X1-X0)*W*SS,((p[1]-V['verh'])/H-Y0)/(Y1-Y0)*HP*SS)
def gladko(t,zam=True): # между углами плавно, в острых углах - угол
    q=np.array(t,float); n=len(q)
    if not zam: l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T)**.5)]; return CubicSpline(l,q)(np.linspace(0,l[-1],24*n))
    a=q-np.roll(q,1,0); b=np.roll(q,-1,0)-q; co=(a*b).sum(1)/(np.hypot(*a.T)*np.hypot(*b.T)+1e-9); ug=[i for i in range(n) if co[i]<.55] or [0]; o=[]
    for i,u in enumerate(ug):
        w=ug[(i+1)%len(ug)]; r=[(u+k)%n for k in range((w-u)%n+1 or n+1)]; p=q[r]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T)**.5)]; s=np.linspace(0,l[-1],14*len(r)); o.append((CubicSpline(l,p,bc_type='natural')(s) if len(p)>2 else np.stack([np.linspace(p[0][k],p[-1][k],len(s)) for k in (0,1)],1))[:-1])
    return np.concatenate(o)
def sloy(kont=(),lin=()):
    I=Image.new('L',(W*SS,HP*SS),0); D=ImageDraw.Draw(I)
    for t in kont: D.polygon([px(p) for p in gladko(t)],fill=255)
    for w,t in lin:
        p=gladko(t,False)
        for i,(x,y) in enumerate(p): r=w/2/H/(X1-X0)*W*SS*math.sin(math.pi*(.12+.80*i/(len(p)-1)))**.6; x,y=px((x,y)); D.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return gaussian_filter(np.asarray(I.resize((W,HP),Image.BOX)).astype(float),1.5).astype('u1')
A=np.stack([sloy(Q.get('glaznicy',[])),sloy(Q.get('nos',[])),sloy(lin=Q.get('tush',[]))],-1); B=np.stack([sloy(Q.get('guba_v',[])),sloy(Q.get('guba_n',[])),sloy(lin=Q.get('brov',[]))],-1)
L['карта']={'png':png(np.concatenate([A,B])),'x':[X0,X1],'y':[Y0,Y1],'губа_в':Q.get('cvet_guby_v','#cf9484'),'губа_н':Q.get('cvet_guby_n','#ebb4a2')}
if Q.get('sheya'): # шея: тень под подбородком и жилы
    _d=(X0,X1,Y0,Y1,W,HP); Y0,Y1,W,HP=.70,1.28,1024,824; S_=np.stack([sloy(Q['sheya'].get('ten',[])),sloy(lin=Q['sheya'].get('zhily',[]))],-1); L['шея_рис']={'png':png(np.concatenate([S_,S_[...,:1]*0],-1)),'x':[X0,X1],'y':[Y0,Y1]}; X0,X1,Y0,Y1,W,HP=_d
# ---------- усы и щетина: развёртка вокруг лица, по горизонтали угол, по вертикали доля высоты
if Q.get('usy') or Q.get('shchetina'):
    U0,U1,T0,T1=-100.,100.,.60,1.02; w,h=2560,640; K=2; R=.105*math.pi/180/.286 # градус в долях высоты
    cp=sorted(np.array(V['chelyust'],float)[:,::-1].tolist()); cb=np.array(C['челюсть_бок'],float); par=[]
    for y in np.linspace(cb[0,1]+.02,.997,24): z=np.interp(y,cb[:,1],cb[:,0]); x=np.interp(y*1000,[a for a,_ in cp],[b for _,b in cp])*.286; par.append((math.degrees(math.atan2(x,z)),y))
    par=np.array(sorted(par)); yk=lambda a:np.interp(np.abs(a),par[:,0],par[:,1]) # где край челюсти под этим углом
    a,y=np.meshgrid(U0+(np.arange(w)+.5)/w*(U1-U0),T0+(np.arange(h)+.5)/h*(T1-T0)); ab=np.abs(a); st=lambda e0,e1,x:np.clip((x-e0)/(e1-e0),0,1)**2*(3-2*np.clip((x-e0)/(e1-e0),0,1))
    rot,nn,gn=C['рот'],C['низ_носа'],C['губа_низ']; ru=math.degrees(math.atan2(C['рот_пол']*286,100)); xr=ab/ru # xr=1 - угол рта
    d=yk(a)-y; shir=np.interp(ab,[0,18,40,70,95],[.105,.085,.060,.060,.085]); krug=st(-.018,.004,d)*(1-st(shir*.35,shir,d)); krug*=1-.45*np.exp(-((ab-8)/7)**2*1.)*(y<.93)
    us=np.exp(-((y-(nn+(rot-nn)*(.36+.20*np.clip(xr,0,1.5)**1.6)))/(.0145+.004*xr))**4)*st(.16,.42,xr)*(1-st(1.18,1.50,xr)); us=np.maximum(us,Q.get('usy_vniz',.3)*np.exp(-((xr-1.36)/.13)**2)*np.exp(-((y-(rot+.012))/.040)**4)); us*=y>nn+.006
    kl=np.exp(-(xr/.20)**4-((y-(gn+.030))/.020)**4)*.8
    pl=np.clip(np.maximum(us*Q.get('usy',0),np.maximum(krug*Q.get('shchetina',0),kl*Q.get('shchetina',0))),0,1.6); pl=gaussian_filter(pl,4)
    G_=random.Random(5); I=Image.new('L',(w*K,h*K),0); D=ImageDraw.Draw(I); n=0; ex=w/(U1-U0)/R; ey=h/(T1-T0) # точек на долю высоты вдоль и поперёк
    for _ in range(52000):
        i,j=G_.randrange(w),G_.randrange(h)
        if G_.random()*1.5>pl[j,i]: continue
        u,v=a[j,i],y[j,i]; m=us[j,i]>.25 and v<rot+.05; s=1 if u>0 else -1; q=abs(u)/ru
        g=(math.radians(76-30*min(q,1.2)) if m and q<1.2 else math.radians(78) if abs(u)<30 else math.radians(66))+G_.gauss(0,.20); l=(G_.uniform(.008,.015) if m else G_.uniform(.006,.012)); dx,dy=s*math.cos(g)*l*ex,math.sin(g)*l*ey; r=(.75 if m else .62)*K*G_.uniform(.8,1.25)
        x_,y_=i*K,j*K; p=[(x_+dx*K*t+s*(t*t)*dy*.10*K,y_+dy*K*t) for t in (0,.35,.7,1)]; D.line(p,fill=G_.randrange(170,256),width=max(1,round(r*1.4))); n+=1
    S=np.asarray(I.resize((w,h),Image.BOX)); T=(np.clip(gaussian_filter(pl,7),0,1)*255).astype('u1'); L['щетина']={'png':png(np.stack([S,T,T*0],-1)),'u':[U0,U1],'y':[T0,T1],'цвет':Q.get('cvet_volos','#4a3b32')}; Image.fromarray(np.concatenate([S,T])).save(G+'_s/shchetina.png'); print('волосков',n)
Image.fromarray(np.concatenate([A,B])).resize((W//2,HP),Image.BOX).save(G+'_s/karta.png'); open(f,'w',encoding='utf8',newline='\n').write(json.dumps(L,ensure_ascii=False)+'\n'); print('кожа записана в lico.json, МБ',round(os.path.getsize(f)/1e6,2))
