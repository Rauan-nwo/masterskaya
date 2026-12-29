# Обвести глаз и бровь с листа (спереди и сбоку) -> кривые лица в lico.json. python -X utf8 obvodka.py <папка героя> [--pishi] [--glaz=L|R]
# L, R - какой глаз на рисунке спереди обводить (слева или справа от зрителя): брать тот, где нет шрама, пряди и тени. Нужен mery.json (razmetka.py --pishi).
# С --pishi записывает lico.json (кривые, место черт), cherty.json, glubina.json и виды с краем волос в pricheska.json. Чего на листе не видно (складка, тени, шов закрытого глаза), берётся у образца P010 с поправкой на размер глаза.
# Картинка для проверки - _s/obvodka.png: красное - бровь, синее - ресницы, зелёное - раскрытие глаза, жёлтое - складка. Не легло - поправить точки в lico.json руками.
import sys,os,json,numpy as np
from PIL import Image,ImageDraw; from scipy.ndimage import label,binary_fill_holes,binary_opening,binary_closing,gaussian_filter1d as gl
G=sys.argv[1].rstrip('/')+'/'; PI='--pishi' in sys.argv; ST=next((a[-1] for a in sys.argv if a[:7]=='--glaz='),'R'); M=json.load(open(G+'mery.json',encoding='utf8')); V=M['vidy']; K=8; im=Image.open(G+M['list']).convert('RGB'); RZ=json.load(open(G+'_s/razmetka.json',encoding='utf8'))['C']
def snyat(vid):
    v=V[vid]; h=v['podb']-v['verh']
    if vid=='pered': o=M['os_lica']; zn=1 if ST=='R' else -1; X=lambda a:o+zn*a*h
    else: # сбоку: a - на сколько долей высоты глубже кончика носа
        o=min_x; zn=1; X=lambda a:o+a*h
    a0,a1=(.03,.36) if vid=='pered' else (.10,.46); y0,y1=v['verh']+.34*h,v['verh']+.68*h; xa,xb=sorted((X(a0),X(a1))); B=im.crop((int(xa),int(y0),int(xb)+1,int(y1)+1)); q=np.asarray(B.resize((B.width*K,B.height*K),Image.BICUBIC)).astype(float); q=q if zn>0 else q[:,::-1]; w=q.shape[1]
    lum=q@np.array([.3,.59,.11]); sat=q.max(2)-q.min(2); ax=lambda i:((np.asarray(i)+.5)/K+(int(xa)-o if zn>0 else o-int(xb)-1))/h; ay=lambda j:((np.asarray(j)+.5)/K+int(y0)-v['verh'])/h
    iris=(sat>108)&(lum>40); l,n=label(binary_opening(iris,np.ones((5,5)))); gy=RZ['глаза']*1000; cy=[abs(ay(np.where(l==k)[0].mean())*1000-gy)-.02*(l==k).sum()**.5*0 if (l==k).sum()>30*K else 1e9 for k in range(1,n+1)]; k=1+int(np.argmin(cy)); ir=l==k; iy,ix=np.where(ir)
    belok=(sat<42)&(lum>105); otk=binary_closing(belok|iris,np.ones((3,3))); l,n=label(otk); near=np.unique(l[max(iy.min()-2*K,0):iy.max()+2*K,max(ix.min()-3*K,0):ix.max()+3*K]); otk=np.isin(l,[t for t in near if t and (l==t).sum()>12*K]); otk=binary_fill_holes(otk|((lum<60)&(np.indices(lum.shape)[0]>iy.min())&(np.indices(lum.shape)[0]<iy.max())&(np.indices(lum.shape)[1]>ix.min())&(np.indices(lum.shape)[1]<ix.max())))
    dark=lum<92; l,n=label(dark); sz=np.bincount(l.ravel()); c=[(np.where(l==t)[0].mean(),t) for t in range(1,n+1) if sz[t]>25*K]; oy=np.where(otk)[0]; ot=np.where(otk.any(0))[0]
    tm=None # ресницы: тёмное пятно, которое касается верха раскрытия
    for r in range(1,4*K):
        s=np.zeros_like(dark); 
        for i in ot[::4]: j=np.where(otk[:,i])[0][0]-r; s[max(j,0),i]=1
        t=np.unique(l[s&dark]); t=[a for a in t if a and sz[a]>25*K]
        if t: tm=max(t,key=lambda a:sz[a]); break
    br=[(a,t) for a,t in c if t!=tm and a<np.where(l==tm)[0].mean()-1.2*K and sz[t]>60*K]; bt=max(br,key=lambda a:sz[a[1]])[1] if br else tm
    def kr(m,verh,shag=9):
        co=np.where(m.any(0))[0]; y=np.array([(np.where(m[:,i])[0][0] if verh else np.where(m[:,i])[0][-1]+1) for i in co],float); y=gl(y,K*.35); i=np.unique(np.linspace(0,len(co)-1,shag).round().astype(int)); return [[float(ax(co[t])),float(ay(y[t]-.5))] for t in i]
    LS=(l==tm); yy_,xx_=np.mgrid[-9:10,-9:10]; BR=binary_opening(l==bt,yy_**2+xx_**2<=81); BR=(l==bt)&BR if (BR.sum()>.5*(l==bt).sum()) else l==bt
    c1=np.where(BR.any(0))[0][-1]; j1=np.where(BR[:,c1])[0].mean(); BR=BR|((l==bt)&(np.arange(dark.shape[1])[None]>c1)) # хвост брови тоньше кисти - вернуть
    for t in range(1,n+1): # шрам или блик разрезал бровь: продолжение сразу за ней на той же высоте - тоже бровь
        jj,cc=np.where(l==t)
        if t not in (bt,tm) and sz[t]>15*K and 0<cc.min()-np.where(BR.any(0))[0][-1]<7*K and abs(jj[cc<cc.min()+K].mean()-np.where(BR[:,np.where(BR.any(0))[0][-1]-K])[0].mean())<5*K: BR=BR|(l==t)
     # тонкая складка, слитая с бровью, отрезана
    # низ ресниц над раскрытием - верх раскрытия; снаружи раскрытия - низ пятна
    co=np.where(LS.any(0))[0]; nz=[]
    for i in co: j=np.where(LS[:,i])[0]; e=np.where(otk[:,i])[0]; nz.append(e[0] if len(e) and e[0]>j[0] else j[0]+next((k for k in range(1,len(j)) if j[k]!=j[k-1]+1),len(j)))
    kol=np.zeros(len(co),bool); ii=np.where(ir.any(0))[0]; vn=(co>ii.min()-4.5*K)&(co<ii.max()+4.5*K); nz=np.array(nz,float); g_=~vn
    if g_.sum()>8: nz=np.interp(co,co[g_],nz[g_]) # у радужки край ресниц не виден: ведём от белка к белку
    nz=gl(nz,K*.8); i=np.unique(np.linspace(0,len(co)-1,12).round().astype(int)); vk=[[float(ax(co[t])),float(ay(nz[t]-.5))] for t in i]
    sk=(lum<150)&~dark; # складка: тонкая черта между бровью и ресницами
    def niz_():
        c=np.where(otk.any(0))[0]; y=np.array([np.where(otk[:,i])[0][-1]+1 for i in c],float); g=(c<ii.min()-.6*K)|(c>ii.max()+.6*K); y=np.where(g,y,np.maximum(y,np.interp(c,c[g],y[g]))) if g.sum()>8 else y; y=gl(y,K*.8); t=np.unique(np.linspace(0,len(c)-1,11).round().astype(int)); return [[float(ax(c[a])),float(ay(y[a]-.5))] for a in t]
    R={'бровь_верх':kr(BR,1),'бровь_низ':kr(BR,0),'ресницы':kr(LS,1,12),'веко':vk,'низ':niz_(),'раскр_верх':kr(otk,1,9)}
    ce=[float(ax((ix.min()+ix.max())/2)),float(ay(iy.max()))]; inf=dict(радужка_рад=float((ix.max()-ix.min())/2/K/h),радужка_низ=ce[1],зрачок=ce[0],угол=float(ax(co[0])),кончик=float(ax(co[-1])),раскр=[float(ax(ot[0])),float(ax(ot[-1]))]); return R,inf,h
v=V['bok']; a=np.asarray(im).astype(int); bg=np.median(a[:60].reshape(-1,3),0); r=MK=np.abs(a-bg).max(2)>40; h=v['podb']-v['verh']; ys=range(int(v['verh']+(RZ['кончик']-.02)*h),int(v['verh']+(RZ['кончик']+.02)*h)); min_x=min(int(np.where(r[y,v['x'][0]:v['x'][1]])[0][0])+v['x'][0] for y in ys)
P,ip,hp=snyat('pered'); B,ib,hb=snyat('bok'); print('спереди',{k:np.round(q,3).tolist() for k,q in ip.items()}); print('сбоку  ',{k:np.round(q,3).tolist() for k,q in ib.items()})
json.dump(dict(P=P,ip=ip,B=B,ib=ib,nos_px=min_x),open(G+'_s/obvodka.json','w',encoding='utf8'),ensure_ascii=False)
W=[]; Q=6
for vid,R in (('pered',P),('bok',B)):
    v=V[vid]; h=v['podb']-v['verh']; o,zn=(M['os_lica'],1 if ST=='R' else -1) if vid=='pered' else (min_x,1); xs=[p[0] for k in R.values() for p in k]; xa=sorted((o+zn*(min(xs)-.03)*h,o+zn*(max(xs)+.03)*h)); y0,y1=v['verh']+.36*h,v['verh']+.66*h; C=im.crop((int(xa[0]),int(y0),int(xa[1]),int(y1))); C2=C.resize((C.width*Q,C.height*Q),3); D=ImageDraw.Draw(C2)
    for k,c in (('бровь_верх','red'),('бровь_низ','red'),('ресницы','blue'),('веко','#00c0ff'),('низ','#00b000'),('раскр_верх','#00ff60')):
        if k in R: p=[((o+zn*x*h-int(xa[0]))*Q,(v['verh']+y*h-int(y0))*Q) for x,y in R[k]]; D.line(p,fill=c,width=2); [D.ellipse((x-3,y-3,x+3,y+3),outline=c) for x,y in p]
    W.append(C2)
O=Image.new('RGB',(sum(w.width for w in W)+10,max(w.height for w in W)),'white'); x=0
for w in W: O.paste(w,(x,0)); x+=w.width+10
O.save(G+'_s/obvodka.png')

# ---------- линия челюсти сбоку: по туши от подбородка к уху
v=V['bok']; h=v['podb']-v['verh']; U=4; big=np.asarray(im.resize((im.width*U,im.height*U),Image.BICUBIC)).astype(float)@np.array([.3,.59,.11]); a_=np.asarray(im).astype(int); fon=np.abs(a_-bg).max(2)<=40
kozha=np.median(big[int((v['verh']+.18*h)*U):int((v['verh']+.26*h)*U),int((min_x+.35*h)*U):int((min_x+.45*h)*U)]); teplo=np.asarray(im.resize((im.width*U,im.height*U),Image.BICUBIC)).astype(int); svet=(np.abs(big-kozha)<16)&(teplo[...,0]-teplo[...,2]>25) # серый фон по яркости как кожа, но не тёплый
# щека светлая, под ней тень или тушь: граница и есть челюсть
x0=next(x for x in range(min_x,v['x'][1]) if not fon[int(v['podb']-3),x]); st=int((v['verh']+.62*h)*U); cel=[]
for c in range(int((x0+.05*h)*U),int((min_x+.85*h)*U)): # от подбородка назад: первое место под щекой, где кожа перестаёт быть светлой
    t=~svet[st:int((v['podb']+3)*U),c]; j=np.where(t[:-3]&t[1:-2]&t[2:-1]&t[3:])[0]
    if c<(min_x+.30*h)*U: q_=np.where(~t)[0]; j=q_[-1:]+1 # спереди мешают рот и губа: берём самую нижнюю светлую точку, шеи там ещё нет
    if not len(j): continue
    y=(st+j[0])/U+.6
    if cel and (cel[-1][1]-y>6 or y>min(q[1] for q in cel)+1.5): break # дальше уже ухо
    cel.append((c/U,y))
cel=np.array(cel); i=int(np.argmin(cel[:,1])); nk=np.r_[(cel[2*U:,1]-cel[:-2*U,1])/2,np.zeros(2*U)]; kr_=np.where(nk<-1.5)[0]
if len(kr_): i=next((k for k in range(kr_[0],len(nk)) if nk[k]>-.35),i) # после крутого подъёма линия легла - это уже мочка
cel=np.c_[cel[:,0],np.minimum.accumulate(cel[:,1])][:i+1]; UG=cel[-1] # UG - где мочка уха переходит в челюсть
mid=np.mean([np.mean(np.where(~fon[y_,v['x'][0]:v['x'][1]])[0][[0,-1]])+v['x'][0] for y_ in range(v['os']-8,v['os']+8)]); kb=.286/h; z=lambda x:M['os_z']+(mid-np.asarray(x,float))*kb; z_nos=float(z(min_x)); fr=lambda y:(np.asarray(y,float)-v['verh'])/h
l_=np.r_[0,np.cumsum(np.hypot(*np.diff(cel,axis=0).T))]; t=[int(np.argmin(abs(l_-q))) for q in np.linspace(0,l_[-1],11)]; ch_b=[[round(float(z(cel[i,0]))*1000,1),round(float(fr(cel[i,1]-.8)),3)] for i in t][::-1]; print('кончик носа вперёд, мм',round(z_nos*1000,1),'| челюсть сбоку [глубина мм, высота]:',ch_b)
# ---------- ухо: рамка на виде сбоку (тушь, которая начинается у мочки), вынос вбок - с вида спереди
y0,y1=M['vidy']['pered']['uho'][0][:2] if M['vidy']['pered'].get('uho') else (v['verh']+.45*h,v['verh']+.76*h); q0,q1=int((UG[1]-.36*h)*U),int((UG[1]+4)*U); c0,c1=int((UG[0]-.10*h)*U),int((UG[0]+.32*h)*U); T_=big[q0:q1,c0:c1]<100; l,n=label(T_); cx,cy=int(UG[0]*U)-c0,int(UG[1]*U)-q0; w=l[max(cy-5*U,0):cy+4*U,max(cx-4*U,0):cx+6*U]; w=np.bincount(w[w>0]).argmax() if (w>0).any() else 0
ys_,xs_=np.where(l==w); g_=ys_<cy; UR=[(xs_[g_].min()+c0)/U,(ys_.min()+q0)/U,(xs_[g_].max()+c0)/U,(ys_.max()+q0)/U]; print('ухо сбоку, рамка px',np.round(UR,1).tolist(),'мочка',np.round(UG,1).tolist())
D=ImageDraw.Draw(big_:=im.crop((min_x-10,int(v['verh']+.4*h),v['x'][1],int(v['podb']+20))).resize(((v['x'][1]-min_x+10)*4,(int(v['podb']+20)-int(v['verh']+.4*h))*4),3)); sd=lambda x,y:((x-min_x+10)*4,(y-int(v['verh']+.4*h))*4); D.line([sd(x,y) for x,y in cel],fill='red',width=2); D.rectangle((*sd(UR[0],UR[1]),*sd(UR[2],UR[3])),outline='blue'); big_.save(G+'_s/obvodka_chel.png')
if PI:
    OB=os.path.abspath(__file__).replace('\\','/').rsplit('/tools/',1)[0]+'/production/P010-novyy-geroy/'; O=json.load(open(OB+'lico.json',encoding='utf8')); OK=O['кривые']; wr=lambda f,o:open(G+f,'w',encoding='utf8',newline='\n').write(json.dumps(o,ensure_ascii=False)+'\n')
    # место глаза: угол и кончик ресниц -> общие координаты .078 и .305
    xi,xo=ip['угол'],ip['кончик']; sx=.227/(xo-xi); fx=lambda x:.078+(x-xi)*sx; zi,zo=z_nos-ib['угол']*.286,z_nos-ib['кончик']*.286; sb=.227/(zi-zo); bx=lambda a:.078+(zi-(z_nos-a*.286))*sb
    rx=ip['радужка_рад']*1.28; ry=rx*1.094; gy=ip['радужка_низ']+.0075*ry/.0465-ry; dy=.539-gy; C=RZ
    inter=lambda q,x:float(np.interp(x,[p[0] for p in q],[p[1] for p in q])); T=lambda q:[[round(a*1000,1),round(b*1000,1)] for a,b in q]
    def nabor(R,f,sf,vk):
        q={k:sorted([f(a),b+dy] for a,b in R[k]) for k in ('бровь_верх','бровь_низ','ресницы','веко','низ')}; o={k:[[a/1000,b/1000] for a,b in OK[k+sf]] for k in ('ресницы','веко','низ','складка','шов','клин','бровь_низ')}
        s=(max(b for a,b in q['низ'])-min(b for a,b in q['веко'] if a<.25))/(max(b for a,b in o['низ'])-min(b for a,b in o['веко'])); K_={}
        e=q['веко']; ot=max(a for a,b in q['низ']); K_['веко']=[p for p in e if p[0]<=ot]+[[ot+.002,inter(e,ot)],[.305,inter(e,ot)]]; K_['ресницы']=q['ресницы']; K_['низ']=q['низ']+[[ot+.003,inter(e,ot)]]; K_['клин']=[[max(a for a,b in q['низ'])-.03,inter(q['низ'],max(a for a,b in q['низ'])-.03)]]+[p for p in e if p[0]>ot]; K_['бровь_верх'],K_['бровь_низ']=q['бровь_верх'],q['бровь_низ']
        K_['складка']=[[a,inter(q['ресницы'],a)+(b-inter(o['ресницы'],a))*s] for a,b in o['складка']]; K_['шов']=[[a,inter(e,a)+.90*(inter(q['низ'],a)-inter(e,a)) if a<ot-.01 else inter(e,a)] for a in np.linspace(.08,.303,9)]; return {k+sf:T(v_) for k,v_ in K_.items()},s
    N1,s1=nabor(P,fx,'',ip); N2,s2=nabor(B,bx,'_б',ib); cv=dict(OK); cv.update(N1); cv.update(N2); bn=[[a/1000,b/1000] for a,b in OK['бровь_низ']]; nb=[[a/1000,b/1000] for a,b in N1['бровь_низ']]
    # бровь заметно длиннее глаза: у неё своя шкала, иначе концы срезаны (lico.js читает лицо.бровь_x)
    ba=[f_(a) for R_,f_ in ((P,fx),(B,bx)) for k in ('бровь_верх','бровь_низ') for a,b in R_[k]]; BX=None
    if min(ba)<.030 or max(ba)>.330:
        kr_b=lambda R_:(min(a for k in ('бровь_верх','бровь_низ') for a,b in R_[k]),max(a for k in ('бровь_верх','бровь_низ') for a,b in R_[k])); (p0,p1),(b0,b1)=kr_b(P),kr_b(B); BX=[round(p0,4),round(p1,4),round(z_nos-b0*.286,5),round(z_nos-b1*.286,5)]
        for R_,e0,e1,sf in ((P,p0,p1,''),(B,b0,b1,'_б')):
            for k in ('бровь_верх','бровь_низ'): cv[k+sf]=T(sorted([.054+(a-e0)*.24/(e1-e0),b+dy] for a,b in R_[k]))
        print('бровь длиннее глаза, своя шкала:',BX)
    for k in ('тень_верх','тень_низ'): cv[k]=T([[a/1000,inter(nb,a/1000)+(b/1000-inter(bn,a/1000))*s1] for a,b in OK[k]])
    cl=M['vidy']['pered']['chelyust'][::-1]; cv['челюсть_п']=cl+[[min(cl[-1][0]+25,310),cl[-1][1]-60],[319,cl[-1][1]-70]]; MK_=min(1.,.300/((ch_b[-1][0]-ch_b[0][0])/286)); cv['челюсть']=[[round(12+(a-ch_b[0][0])/.286*MK_,1),round(b*1000)] for a,b in ch_b if a>=ch_b[0][0]]+[[319,1000]]; cv['чёлка_п']=cv['чёлка_л']=[[0,0],[319,0]]
    L={'уши':True,'тень_от_волос':False,'лицо':dict(спереди=[round(xi,4),round(xo,4)],сбоку=[round(zi,5),round(sb,3)],глаз_y=round(gy,4),зрачок=[round(fx(ip['зрачок']),4),round(bx(ib['зрачок']),4)],радужка=[round(rx*sx,4),round(ry,4)],точка=[round(.0092/.0425*rx*sx,4),round(.0145/.0465*ry,4)],реснички=1,нос_y=[round(C['низ_носа']-.159*(C['низ_носа']-gy)/.218,3),round(C['низ_носа'],3)],нос_x=1,нос_тень=1,губа_y=round(C['губа_низ']-.012,3),шея_y=round(M['vidy']['pered']['chelyust'][0][1]/1000,3),уголок=0,мочка=[round(ch_b[0][0]/1000,4),ch_b[0][1],round(MK_,4)]),'низ_носа':round(C['низ_носа'],3),'цвета':{},'кривые':cv}
    px=lambda x,y,r=1:'#%02x%02x%02x'%tuple(np.median(np.asarray(im)[int(y)-r:int(y)+r+1,int(x)-r:int(x)+r+1].reshape(-1,3),0).astype(int)); vp=V['pered']; hp=vp['podb']-vp['verh']; yb=np.mean([b for a,b in P['бровь_верх'][3:6]+P['бровь_низ'][3:6]]); xb=np.mean([a for a,b in P['бровь_верх'][3:6]]); zn=1 if ST=='R' else -1
    L['цвета']={'кожа':px(M['os_lica'],vp['verh']+.2*hp,4),'бровь':px(M['os_lica']+zn*xb*hp,vp['verh']+yb*hp)}
    if BX: L['лицо']['бровь_x']=BX
    wr('lico.json',L); yr=C['рот_спереди'] if 'рот_спереди' in C else C['рот']
    q=np.array(ch_b)*[1/286,1]; d_=(q[-1]-q[0])/np.hypot(*(q[-1]-q[0])); ugl=float(q[np.argmax(abs((q-q[0])@np.array([-d_[1],d_[0]]))),1]) # угол челюсти - самая далёкая точка от прямой мочка-подбородок
    wr('cherty.json',{'глаза':round(gy,3),'кончик':round(C['кончик'],3),'низ_носа':round(C['низ_носа'],3),'губа_верх':round(C['губа_верх'],3),'рот':round(yr,3),'губа_низ':round(C['губа_низ'],3),'крыло':.036,'рот_пол':round(C['рот_пол'],4),'глаз_от':round(ip['раскр'][0],3),'глаз_до':round(ip['раскр'][1],3),'бровь':round(yb,3),'челюсть':round(1.9-ugl*.286,4),'подбородок':round(ch_b[-1][0]/1000-.0023,4),'челюсть_бок':ch_b})
    kon=P['бровь_верх'][-1]; kob=B['бровь_верх'][-1]; g=[[ip['зрачок'],gy,ib['зрачок']],[ip['раскр'][1],inter(sorted(P['веко']),ip['раскр'][1]),ib['раскр'][1]],[xo,inter(sorted(P['ресницы']),xo),ib['кончик']],[max(a for a,b in P['бровь_верх']),kon[1],max(a for a,b in B['бровь_верх'])]]; wr('glubina.json',[[round(a*286),round(b,3),round((z_nos-c*.286)*1000)] for a,b,c in g])
    R0=json.load(open(G+'_s/razmetka.json',encoding='utf8')); f=lambda n:.286/(V[n]['podb']-V[n]['verh']); J=json.load(open(G+'pricheska.json',encoding='utf8')); J['vidy']={'pered':{'os':M['os_lica'],'verh':vp['verh'],'k':round(f('pered'),7)},'siluet':{'os':round(R0['os_volos'],1),'verh':vp['verh'],'k':round(f('pered'),7)},'bok':{'nos':min_x,'z':round(z_nos,4),'verh':v['verh'],'k':round(kb,7)},'zad':{'os':round((V['zad']['x'][0]+V['zad']['x'][1])/2,1),'verh':V['zad']['verh'],'k':round(f('zad'),7)}}
    OU=json.load(open(OB+'uho.json',encoding='utf8')); om=[OU['ot'][0]+min(p[0] for p in OU['kray'])/10,OU['ot'][1]+min(p[1] for p in OU['kray'])/10,OU['ot'][0]+max(p[0] for p in OU['kray'])/10,OU['ot'][1]+max(p[1] for p in OU['kray'])/10]
    sx_,sy_=(UR[2]-UR[0])/(om[2]-om[0]),(UR[3]-UR[1])/(om[3]-om[1]); pt=lambda q:[[round(((OU['ot'][0]+a/10-om[0])*sx_+UR[0]-UR[0])*10+100),round(((OU['ot'][1]+b/10-om[1])*sy_)*10+100)] for a,b in q]; U2={'_':'ухо: форма от образца P010, растянута по рамке уха с вида сбоку; вынос вбок снят с вида спереди. Другая форма - снять точки kray, kren, linii, teni по линейке','ot':[round(UR[0]-10,2),round(UR[1]-10,2)],'del':10,'mera':[v['verh'],round(kb,7),min_x,round(z_nos,4)]}
    vp=V['pered']; hp=vp['podb']-vp['verh']; vy_=[]
    for t in np.linspace(0,1,11):
        yp=vp['verh']+(float(fr(UR[1]))+(float(fr(UR[3]))-float(fr(UR[1])))*t)*hp; e=np.where(MK[int(yp),vp['x'][0]:vp['x'][1]])[0]; vy_.append([round((yp-vp['verh'])/hp,3),round((e[-1]-e[0]+1)/2*.286/hp*1000,1)])
    iy=int(np.argmax([b[1]-a[1] for a,b in zip(vy_[:4],vy_[1:5])])); vy_=[[a,vy_[iy+1][1]-6+4*i/max(iy,1)] if i<=iy else [a,b] for i,(a,b) in enumerate(vy_)] if vy_[iy+1][1]-vy_[iy][1]>7 else vy_ # выше уха край - это уже череп
    U2.update(kray=pt(OU['kray']),kren=pt(OU['kren']),vyhod=vy_,linii=[{'w':q['w'],'t':pt(q['t'])} for q in OU['linii']],teni=[{'g':q['g'],'t':pt(q['t'])} for q in OU['teni']]); wr('uho.json',U2); print('вынос уха [высота, мм]:',vy_)
    J.update(shirina=R0['shirina'],pered_z=R0['pered_z'],shcheka_z=R0['pered_z'],zad_z=R0['zad_z']); wr('pricheska.json',J); print('записано: lico.json, cherty.json, glubina.json, в pricheska.json - виды и край (пряди ещё от образца)')
