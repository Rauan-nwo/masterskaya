# Мерки головы с листа сами: где виды, макушка, подбородок, воротник, уши, линия челюсти, черты профиля, край причёски.
# python -X utf8 razmetka.py <папка героя> [лысый.png] [с_волосами.png] [--pishi]   без --pishi только печатает и рисует _s/razmetka.png: сначала посмотреть глазами, верно ли легли линии
# С --pishi пишет mery.json, cherty.json, низ челюсти в lico.json и виды с краем волос в pricheska.json. Поправить число руками можно потом в самих файлах.
import sys,os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter1d as gl,binary_fill_holes,label,distance_transform_edt as edt
A=[a for a in sys.argv[1:] if a[:2]!='--']; PISHI='--pishi' in sys.argv; G=A[0].rstrip('/')+'/'; L=A[1] if len(A)>1 else 'refs/k1b_m.png' if os.path.exists(G+'refs/k1b_m.png') else 'refs/k1b.png'; LV=A[2] if len(A)>2 else 'refs/k1.png'; U=4; HH,TOP=.286,1.900
IM={}
def otkr(f):
    im=Image.open(G+f).convert('RGB'); a=np.asarray(im).astype(int); bg=np.median(a[:60].reshape(-1,3),0); q=np.asarray(im.resize((im.width*U,im.height*U),Image.BICUBIC)).astype(int); IM[f]=im; return a,q,np.abs(q-bg).max(2)>40,bg
def vidy(m): # четыре самые широкие группы столбцов
    c=m.any(0).astype(int); e=np.flatnonzero(np.diff(np.r_[0,c,0])); r=sorted(sorted([(e[i],e[i+1]) for i in range(0,len(e),2)],key=lambda t:t[0]-t[1])[:4]); assert len(r)==4 and min(b-a for a,b in r)>60*U,('на листе не нашлось четырёх отдельных видов',r); return r
a,q,m,bg=otkr(L); lum=q@np.array([.3,.59,.11]); V={}; NM=['pered','pol','bok','zad']; pr=[]
def kray(m,x0,x1):
    s=binary_fill_holes(m[:,x0:x1]); l,n=label(s); s=l==1+np.argmax(np.bincount(l.ravel())[1:]); ok=s.any(1); y=np.arange(len(s)); LL=np.where(ok,s.argmax(1),-1)+x0; R=np.where(ok,x1-x0-s[:,::-1].argmax(1),-1)+x0; return ok,LL.astype(float),R.astype(float)
E={n:kray(m,x0-2,x1+2) for n,(x0,x1) in zip(NM,vidy(m))}; X={n:(int(x0),int(x1)) for n,(x0,x1) in zip(NM,vidy(m))}
verh={n:float(np.flatnonzero(E[n][0])[0])/U+.3 for n in NM}
ink=lum<95
# ---------- воротник: первая строка, где у края не кожа (кожа светлая и тёплая)
def vorot(n): # отдельно слева и справа: сбоку и вполоборота воротник сзади выше, чем под подбородком
    ok,LL,R=E[n]; y0=int(verh[n]*U+.72*ok.sum()); o=[]
    for s,EE in ((1,LL),(-1,R)):
        for y in range(y0,len(ok)-20*U):
            if ok[y]:
                p=q[y,np.clip((EE[y]+s*np.arange(5*U,9*U)).astype(int),0,q.shape[1]-1)].mean(0)
                if p[0]-p[2]<45 and p.mean()<150:
                    if all((lambda c:c.mean()<165 and c[0]-c[2]<45)(q[y+d,np.clip((EE[y+d]+s*np.arange(5*U,9*U)).astype(int),0,q.shape[1]-1)].mean(0)) for d in range(0,10*U,U)): o.append(y); break # тень на шее тоже тёмная, но тёплая
    return [q/U for q in o] if len(o)==2 else [(o+[y0+.10*ok.sum()])[0]/U]*2
vorLR={n:vorot(n) for n in NM}; vor={n:min(v) for n,v in vorLR.items()}
# ---------- подбородок. Сбоку и вполоборота край лица резко уходит назад; спереди - тушь поперёк шеи
def podb_bok(n):
    ok,LL,R=E[n]; lo,hi=int((verh[n]+.62*(vor[n]-verh[n]))*U),int((vor[n]+12)*U); d=LL[lo+4*U:hi]-LL[lo:hi-4*U]; i=int(np.argmax(d)) # самый большой уход назад - под подбородком; у носа и губ он меньше
    while i>0 and d[i-1]>7*U: i-=1
    return (lo+i+4*U)/U
pb={'bok':podb_bok('bok'),'pol':podb_bok('pol')}; h=pb['bok']-verh['bok']
def os_pered(): # ось лица: середина контура в верхней части головы
    ok,LL,R=E['pered']; y=np.arange(int((verh['pered']+.12*h)*U),int((verh['pered']+.42*h)*U)); return float(np.median((LL[y]+R[y])/2))/U
ox=os_pered(); C={}; ol=ox # ol - ось лица: у рисунка она бывает на 2-6 точек в стороне от середины черепа
# глаз спереди: радужка - самое насыщенное пятно; берём обе стороны
sat=q.max(2)-q.min(2); r0,r1=int((verh['pered']+.42*h)*U),int((verh['pered']+.64*h)*U); GZ=[]
for zn in (-1,1):
    x0=int((ox+zn*.155*h)*U); w=int(.085*h*U); S=sat[r0:r1,x0-w:x0+w]>105; l,n=label(S)
    if n: k=1+np.argmax(np.bincount(l.ravel())[1:]); ys,xs_=np.where(l==k); GZ.append(((xs_.min()+xs_.max())/2/U+(x0-w)/U,(ys.max()+r0)/U,(xs_.max()-xs_.min())/2/U))
if len(GZ)==2: rx=(GZ[0][2]+GZ[1][2])/2*1.12; C['радужка_x']=rx/h; C['глаза']=((GZ[0][1]+GZ[1][1])/2+.12*rx-1.09*rx-verh['pered'])/h; C['зрачок_от_оси']=abs(GZ[1][0]-GZ[0][0])/2/h; ol=(GZ[0][0]+GZ[1][0])/2 # радужка: снизу видна вся, сверху её режет веко, поэтому середину считаем от низа
else: pr.append('радужка спереди не нашлась (цвет неяркий): закрасить её на копии листа - tools/geroy/raduzhka.py')
y=np.arange(int((verh['pered']+.93*h)*U),int(min(vor['pered']-3,verh['pered']+1.10*h)*U)); s=np.array([lum[y,int((ol+d)*U)] for d in np.arange(-3,3.1,.5)]).mean(0); s=gl(s,1.5); pb['pered']=float(y[np.argmin(s)])/U+.5; pb['zad']=pb['pered']; H={n:pb[n]-verh[n] for n in NM}
if abs(H['pered']/h-1)>.06: pr.append(f"высота головы спереди {H['pered']:.0f} и сбоку {h:.0f} точек расходится: проверить подбородок")
# ---------- линия челюсти спереди: идём по туши от подбородка в обе стороны
def chel(zn):
    x,y=ol,pb['pered']; o=[]; k=0.
    ok,LL,R=E['pered']
    while True:
        x+=zn*.5; c=int(x*U); py=y+k*.5; r=np.arange(int((py-4)*U),int((py+2.5)*U)); v=lum[r,c]; j=int(np.argmin(gl(v.astype(float),1.2)))
        if v[j]>150: break
        ny=r[j]/U; k=.8*k+.2*(ny-y)/.5; y=ny; o.append((abs(x-ol),y))
        if min(abs(LL[r[j]]/U-x),abs(R[r[j]]/U-x))<2.5 or len(o)>400: break
    return np.array(o)
cl=[chel(1),chel(-1)]; assert all(len(c)>20 for c in cl),('линия челюсти спереди потерялась: подбородок',pb['pered'],'ось лица',ol,[len(c) for c in cl]); mx=min(c[-1,0] for c in cl); xs=np.linspace(0,mx,9); Yc=np.mean([np.interp(xs,np.r_[0,c[:,0]],np.r_[pb['pered'],c[:,1]]) for c in cl],0); T=lambda y,n:(np.asarray(y,float)-verh[n])/H[n]*1000
chelyust=[[round(float(a/H['pered']*1000)),round(float(b))] for a,b in zip(xs,T(Yc-1.3,'pered'))][::-1]
# ---------- уши спереди и сзади: край головы ломается внутрь там, где ухо начинается и кончается
def uho(n,st):
    ok,LL,R=E[n]; y=np.arange(int((verh[n]+.30*H[n])*U),int((verh[n]+.86*H[n])*U)); w=gl(((R if st=='R' else -LL)[y]).astype(float),U*.8); d=U*4; k=np.full(len(y),-9.); k[d:-d]=w[2*d:]+w[:-2*d]-2*w[d:-d]; f=(y/U-verh[n])/H[n]; i=np.argmax(np.where((f>.34)&(f<.62),k,-9)); j=np.argmax(np.where((f>f[i]+.10)&(f<.84),k,-9)); return [round(float(y[i]/U)-3),round(float(y[j]/U)+9),st] if k[i]>U*.8 and k[j]>U*.8 else None
UH={n:[u for u in (uho(n,'L'),uho(n,'R')) if u] for n in ('pered','zad')}
# ---------- профиль: кончик носа, низ носа, губы, рот - выступы и впадины края
ok,LL,R=E['bok']; yy=np.arange(int((verh['bok']+.40*h)*U),int((verh['bok']+.99*h)*U)); z=-gl(LL[yy],U*.45); f=(yy/U-verh['bok'])/h; pik=[i for i in range(3,len(z)-3) if z[i]==z[i-3:i+4].max() and z[i]>z[i-3]]; yam=[i for i in range(3,len(z)-3) if z[i]==z[i-3:i+4].min() and z[i]<z[i-3]]
def sosed(x): # соседние одинаковые точки - одна
    o=[]
    for i in x:
        if not o or i-o[-1]>U: o.append(i)
    return o
pik,yam=sosed(pik),sosed(yam); nos=max([i for i in pik if .55<f[i]<.82],key=lambda i:z[i]); posle=[i for i in yam if i>nos]; pp=[i for i in pik if i>nos]
C['кончик']=f[nos]; C['низ_носа']=f[next(i for i in range(nos,posle[0]+1) if z[nos]-z[i]>=.80*(z[nos]-z[posle[0]]))] if posle else f[nos]+.05
g=[i for i in pp if i>(posle[0] if posle else nos)][:2]
if len(g)==2: C['губа_верх']=f[g[0]]; C['рот']=f[min((i for i in range(g[0],g[1])),key=lambda i:z[i])]; y3=[i for i in posle if i>g[1]]; C['губа_низ']=(f[g[1]]+f[y3[0]])/2 if y3 else f[g[1]]+.02
else: pr.append('губы в профиль не разобрались: губа_верх, рот, губа_низ вписать руками по линейке')
# рот спереди: самая длинная тёмная черта у оси
if 'рот' in C:
    b=None; best=0
    for yv in np.arange(verh['pered']+(C['рот']-.05)*H['pered'],verh['pered']+(C['рот']+.05)*H['pered'],.5):
        r=lum[int(yv*U)]; c=int(ol*U); l=c; 
        while r[l]<170 and c-l<60*U: l-=1
        e=c
        while r[e]<170 and e-c<60*U: e+=1
        if e-l>best: best,b=e-l,yv
    C['рот_пол']=best/U/2/H['pered']; C['рот_спереди']=(b-verh['pered'])/H['pered'] if b else C['рот']
# вполоборота: кончик носа и угол поворота. Угол - по расстоянию от кончика носа до затылка: череп считаем овалом с ширины и длины
ok2,L2,R2=E['pol']; yn=int((verh['pol']+f[nos]*H['pol'])*U); nx=float(L2[yn-6*U:yn+6*U].min())/U; yc=lambda n:int((verh[n]+.35*H[n])*U); W2=(E['pered'][2][yc('pered')]-E['pered'][1][yc('pered')])/U/H['pered']/2; Ld=(R[yc('bok')]-LL[yc('bok')])/U/H['bok']/2; zc=((R[yc('bok')]+LL[yc('bok')])/2-LL[yy[nos]])/U/H['bok']; dl=(R2[yc('pol')]/U-nx)/H['pol']; ug=min(np.arange(20,61,.5),key=lambda a:abs(zc*np.sin(np.radians(a))+np.hypot(W2*np.cos(np.radians(a)),Ld*np.sin(np.radians(a)))-dl))
if not 28<=ug<=52: pr.append(f'угол вполоборота вышел {ug}: проверить')
# ---------- волосы: край причёски спереди, сбоку, сзади
a2,q2,m2,bg2=otkr(LV); XV=dict(zip(NM,vidy(m2))); KON=next((float(a[8:]) for a in sys.argv if a[:8]=='--konch='),0)
if KON: m2=binary_fill_holes(m2); m2=edt(~(edt(m2)>KON*U))<=KON*U # --konch=12: срезать торчащие кончики прядей уже 24 точек, остаётся объём причёски
EV={n:kray(m2,x0-2,x1+2) for n,(x0,x1) in XV.items()}; vv={n:float(np.flatnonzero(EV[n][0])[0])/U for n in NM}
off=[0,1,2.5,5,8,12,17,23,30,40,52,66,82,100,120,142,165,190,215,240,265,290,320,350]; niz=vor['pered']-2; st=lambda n:[vv[n]+o for o in off if vv[n]+o<niz]; ed=lambda n,y,w:float(EV[n][w][min(int((y+.5)*U),len(EV[n][0])-1)])/U
sh=[]; 
for y in st('pered'): l_,r_=ed('pered',y,1),ed('pered',y,2); sh.append([round(y,1),round((r_-l_)/2-1,1) if y>vv['pered'] else 0])
oxv=float(np.median([(ed('pered',y,1)+ed('pered',y,2))/2 for y in st('pered')[6:14]])); pz=[[round(y,1),round(ed('bok',y,1)+1,1)] for y in st('bok')]; zz=[[round(y,1),round(ed('bok',y,2)-1,1)] for y in st('bok')]
# ---------- картинка: всё, что нашли, поверх листа
B=IM[L].copy().resize((IM[L].width*2,IM[L].height*2),3); D=ImageDraw.Draw(B); D.font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
for n in NM:
    x0,x1=X[n][0]/U*2,X[n][1]/U*2
    for yv,c,t in ((verh[n],'#0050ff','макушка'),(pb[n],'#ff0000','подбородок'),(vor[n],'#a000ff','ворот')): D.line((x0-20,yv*2,x1+20,yv*2),fill=c,width=1); D.text((x1+4,yv*2-20),f'{t} {yv:.0f}',fill=c)
for n in ('pered','zad'):
    for u in UH[n]: xx=X[n][0 if u[2]=='L' else 1]/U*2; [D.line((xx-30,yv*2,xx+30,yv*2),fill='#00a000',width=2) for yv in u[:2]]
D.line((ox*2,verh['pered']*2-20,ox*2,vor['pered']*2),fill='#0050ff'); D.line((ol*2,verh['pered']*2+150,ol*2,vor['pered']*2),fill='#00a000')
for zn in (-1,1): D.line([((ol+zn*a/1000*H['pered'])*2,(verh['pered']+b/1000*H['pered'])*2) for a,b in chelyust],fill='#ff0000',width=2)
for k in ('кончик','низ_носа','губа_верх','рот','губа_низ'):
    if k in C: yv=(verh['bok']+C[k]*h)*2; D.line((X['bok'][0]/U*2-90,yv,X['bok'][0]/U*2+60,yv),fill='#00a000'); D.text((X['bok'][0]/U*2-150,yv-6),f'{k} {C[k]:.3f}',fill='#007000')
if 'глаза' in C: yv=(verh['pered']+C['глаза']*H['pered'])*2; [D.line(((ol+zn*C['зрачок_от_оси']*H['pered'])*2-6,yv,(ol+zn*C['зрачок_от_оси']*H['pered'])*2+6,yv),fill='#00ff00',width=3) for zn in (-1,1)]
os.makedirs(G+'_s',exist_ok=True); y0=int(min(verh.values())*2-40); y1=int(max(vor.values())*2+60); B.crop((0,y0,B.width,y1)).save(G+'_s/razmetka.png')
r1=lambda v:round(float(v),1); mery={'list':L,'list_volosy':LV,'os_z':.0085,'vidy':{n:{'x':[int(X[n][0]/U-12),int(X[n][1]/U+12)],'verh':r1(verh[n]),'podb':r1(pb[n]),'vorot':[round(q) for q in vorLR[n]],'os':round(verh[n]+.35*H[n])} for n in NM}}
mery['vidy']['pered'].update(uho=UH['pered'],chelyust=chelyust); mery['vidy']['zad'].update(uho=UH['zad']); mery['vidy']['pol'].update(ugol=float(ug),nos=r1(nx)); mery['os_cherepa']=r1(ox); mery['os_lica']=r1(ol)
print(json.dumps(mery,ensure_ascii=False)); print({k:round(float(v),3) for k,v in C.items()}); print('причёска: макушка',{n:round(v,1) for n,v in vv.items()},'ось',round(oxv,1),'полуширина наибольшая',max(s[1] for s in sh)); print('ПРОВЕРИТЬ:',*pr,sep='\n  ') if pr else print('замечаний нет')
if PISHI:
    wr=lambda f,o:open(G+f,'w',encoding='utf8',newline='\n').write(json.dumps(o,ensure_ascii=False,indent=1)+'\n'); wr('mery.json',mery); json.dump(dict(C=C,shirina=sh,pered_z=pz,zad_z=zz,os_volos=oxv,verh_volos=vv),open(G+'_s/razmetka.json','w',encoding='utf8'),ensure_ascii=False); print('записано: mery.json, _s/razmetka.json')
