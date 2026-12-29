# Чистая голова героя: форма - 14 срезов + сглаженный остаток, сетка - кольца и столбцы с разрезом рта, мимика - 57 выражений ICT-FaceKit (MIT), перенесённые по точкам лица.
# python -X utf8 golova.py hero.glb srezy.npz ICT/FaceXModel out.bin
import sys,os,io,json,numpy as np,open3d as o3d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb; from srezy import scene,cast,dirs,C0,FS,TH,YB,HH,TOP
from scipy.interpolate import RBFInterpolator,RegularGridInterpolator
from scipy.ndimage import gaussian_filter
hero,srez,ict,out=sys.argv[1:5]; S=np.load(srez)
# мерки лица в долях высоты головы: по умолчанию белый герой, для другого - CHERTY=merki.json (глаза, кончик, низ_носа, губа_верх, рот, губа_низ, крыло, рот_пол, глаз_от, глаз_до, бровь; челюсть - высота угла челюсти в метрах, подбородок - вынос вперёд)
c_=dict(глаза=.5685,кончик=.735,низ_носа=.775,губа_верх=.808,рот=.838,губа_низ=.876,крыло=.045,рот_пол=.078,глаз_от=.060,глаз_до=.252,бровь=.506,челюсть=1.659,подбородок=.112)
if os.environ.get('CHERTY'): c_.update(json.load(open(os.environ['CHERTY'],encoding='utf8')))
BT=bool(os.environ.get('BEZ_TELA')) # новый герой без готовой модели: шея своя, кости две - Neck и Head (их создаёт three/lib/lico.js)
if BT: YB=float(os.environ.get('NIZ_SHEI','1.572')) # низ шеи: под ворот героя
W0=c_['рот_пол']; YM=TOP-c_['рот']*HH; JY,JZ=c_['челюсть'],c_['подбородок']
# поверхность: срезы держат форму, сглаженный остаток возвращает нос и подбородок
svoya='R' in S # своя голова (po_snimkam.py, po_konturam.py): модель нужна только для костей и шва с телом
if svoya:
    R_=S['R']; a,b=R_.shape; g_=RegularGridInterpolator((np.linspace(FS[0],FS[-1],a),np.arange(b+1)/b*2*np.pi),np.c_[R_,R_[:,:1]]); M=g_(np.stack(np.meshgrid(FS,TH,indexing='ij'),-1)); M=(M+M[:,(-np.arange(len(TH)))%len(TH)])/2; M[-1]=M[-1].mean()
else: A0,Qs=S['A'],S['Qs']; D=np.pad(Qs-A0,((0,0),(16,16)),'wrap'); D=gaussian_filter(D,(1.3,1.0))[:,16:-16]; M=A0+D; M[-1]=M[-1].mean()
surf=RegularGridInterpolator((FS,np.r_[TH,2*np.pi]),np.c_[M,M[:,:1]],bounds_error=False,fill_value=None); rad=lambda th,fi:surf(np.stack(np.broadcast_arrays(np.clip(fi,FS[0],FS[-1]),np.mod(th,2*np.pi)),-1)); at_=lambda th,fi:C0+dirs(*np.broadcast_arrays(th,fi))*rad(th,fi)[...,None]
fg=np.linspace(FS[0],FS[-1]-1e-4,3000)
ZADR=float(os.environ.get('NIZ_SHEI_ZAD','0')) # насколько сзади низ шеи выше, чем спереди: ворот наклонён
yb=lambda t:YB+(ZADR*(1-np.cos(t))/2 if BT else .026*np.clip(.5-np.cos(t),0,1.5)/1.5) # сзади шея переходит в спину выше
def level(t,y): # угол веера, где столбец t проходит высоту y (снизу - первая встреча: шея)
    Y=at_(np.full_like(fg,t),fg)[:,1]; k=int(np.argmax(Y>=y)); return fg[max(k-1,0)]+(fg[1]-fg[0])*np.clip((y-Y[max(k-1,0)])/(Y[k]-Y[max(k-1,0)]+1e-12),0,1)
tm=np.linspace(0,.5,120); xm=np.array([at_(np.array([t]),np.array([level(t,YM)]))[0,0] for t in tm]); tc=float(np.interp(W0*HH,xm,tm)); half=np.r_[np.linspace(0,tc,17),tc+np.cumsum(np.linspace(.0155,.06,200))]; half=half[half<np.pi-.03]; th=np.r_[half,np.pi,-half[1:][::-1]]; nt=len(th); print('столбцов',nt,'угол рта',round(np.degrees(tc),1))
def spread(n,L,a,b): # n+1 рядов: у рта шаг a мм, дальше b мм
    d=a+(b-a)*np.clip(np.linspace(0,1,n)*2.2-.25,0,1); return np.r_[0,np.cumsum(d)]/d.sum()
r1,r2=52,104; s1=1-spread(r1-1,0,.8,2.4)[::-1]; s2=spread(r2-1,0,.8,3.2); A=np.zeros((r1,nt,3)); B=np.zeros((r2,nt,3))
def ryad(): # высота рта по столбцам идёт непрерывно от лица к затылку: где под челюстью шея, прыжка нет
    f=[level(0.,YM)]
    for a,t in zip(half[:-1],half[1:]): Y=at_(np.full_like(fg,t),fg)[:,1]-YM; i=np.where(Y[:-1]*Y[1:]<=0)[0]; g=fg[i[np.argmin(np.abs(fg[i]-f[-1]))]] if len(i) else f[-1]; f.append(f[-1]+np.clip(g-f[-1],-1.1*(t-a),1.1*(t-a)))
    f=np.array(f); return np.r_[f,f[-1],f[1:][::-1]]
FM_=ryad()
for k,t in enumerate(th):
    fm=FM_[k]; fb=level(t,yb(t))
    for G_,lo_,hi_,sp in ((A,fb,fm,s1),(B,fm,FS[-1]-.012,s2)): f=np.linspace(lo_,hi_,700); X=at_(np.full_like(f,t),f); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; G_[:,k]=at_(np.full(len(sp),t),np.interp(sp*l[-1],l,f))
A[-1]=B[0]; n1=r1*nt; P=np.vstack([A.reshape(-1,3),B.reshape(-1,3),[C0+[0,rad(np.array([0.]),np.array([FS[-1]]))[0],0]]]); T=np.r_[np.tile(th,r1+r2),0]; side=np.r_[-np.ones(n1),np.ones(r2*nt+1)]
def strip(o,r): a=np.arange(r-1)[:,None]*nt+np.arange(nt)[None]+o; b=np.arange(r-1)[:,None]*nt+(np.arange(nt)+1)%nt+o; return np.concatenate([np.stack([a,b,b+nt],-1).reshape(-1,3),np.stack([a,b+nt,a+nt],-1).reshape(-1,3)])
I=[strip(0,r1),strip(n1,r2)]; top=len(P)-1; l=n1+(r2-1)*nt; I.append(np.stack([l+np.arange(nt),l+(np.arange(nt)+1)%nt,np.full(nt,top)],-1)); I=np.concatenate(I)
# шов рта: вне углов нижний и верхний ряд - одна и та же вершина
L=(r1-1)*nt+np.arange(nt); U=n1+np.arange(nt); at=np.abs(np.where(th>np.pi,th-2*np.pi,th)); shut=at>=tc-1e-6; mp=np.arange(len(P)); mp[L[shut]]=U[shut]; I=mp[I]
# ---------- мимика ICT
def obj(n):
    return np.array([l.split()[1:4] for l in open(f'{ict}/{n}.obj') if l[:2]=='v '],float)
def faces(n):
    f=[]; 
    for l in open(f'{ict}/{n}.obj'):
        if l[:2]=='f ': q=[int(x.split('/')[0])-1 for x in l.split()[1:]]; f+=[[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
    return np.array(f)
N=obj('generic_neutral_mesh'); Q=faces('generic_neutral_mesh'); skin=Q[(Q<11248).all(1)]
LM=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
H=lambda x,p:(x*HH,TOP-p*HH) # точка лица героя: доли высоты -> метры
eyeR=[(-.252,.545),(-.200,.535),(-.110,.545),(-.060,.572),(-.110,.592),(-.200,.590)]; brow=[(-.276,.486),(-.217,.480),(-.158,.492),(-.099,.515),(-.040,.549)]
mo=[(-.078,.838),(-.050,.820),(-.018,.808),(0,.812),(.018,.808),(.050,.820),(.078,.838),(.050,.862),(.022,.874),(0,.876),(-.022,.874),(-.050,.862)]
tgt={**{17+i:brow[i] for i in range(5)},**{22+i:(-brow[4-i][0],brow[4-i][1]) for i in range(5)},27:(0,.560),28:(0,.620),29:(0,.680),30:(0,.735),31:(-.045,.762),33:(0,.775),35:(.045,.762),**{36+i:eyeR[i] for i in range(6)},42:(.060,.572),43:(.110,.545),44:(.200,.535),45:(.252,.545),46:(.200,.590),47:(.110,.592),**{48+i:mo[i] for i in range(12)},62:(0,.838),7:(-.10,.985),8:(0,1.0),9:(.10,.985)}
fy=lambda y:float(np.interp(y,[0,.506,.545,.592,.735,.775,.808,.838,.876,1],[0,c_['бровь'],c_['глаза']-.0235,c_['глаза']+.0235,c_['кончик'],c_['низ_носа'],c_['губа_верх'],c_['рот'],c_['губа_низ'],1])); fx=lambda x:float(np.sign(x)*np.interp(abs(x),[0,.060,.252,1],[0,c_['глаз_от'],c_['глаз_до'],1]))
if os.environ.get('CHERTY'): tgt={k:((x*W0/.078 if k>=48 else x*c_['крыло']/.045 if k in (31,35) else fx(x) if 17<=k<=26 or 36<=k<=47 else x),fy(y)) for k,(x,y) in tgt.items()}
ks=sorted(tgt); hp=np.array([H(*tgt[k]) for k in ks]); ip=N[[LM[k] for k in ks]]; ic=np.array([0,.9,1.5]) # середина головы ICT
sph=lambda X,c:np.stack([np.arctan2(X[:,0]-c[0],X[:,2]-c[2]),np.arctan2(X[:,1]-c[1],np.hypot(X[:,0]-c[0],X[:,2]-c[2]))],1)
from scipy.spatial import cKDTree
fr=np.where((P[:,2]>.03))[0]; kd=cKDTree(P[fr][:,:2]); h3=P[fr][kd.query(hp)[1]]; h3[:,:2]=hp; tt=np.where(T>np.pi,T-2*np.pi,T); own=sph(P,C0); own[:,0]=tt
warp=RBFInterpolator(sph(h3,C0),sph(ip,ic),kernel='thin_plate_spline',smoothing=1e-5); q=np.concatenate([warp(own[i:i+8000]) for i in range(0,len(own),8000)]); near_=np.exp(-((P[:,1]-YM)/.004)**2)*(np.abs(P[:,0])<W0*HH*1.02)*(P[:,2]>.05)
qi=q[:,1]+.016*side*near_; s=scene(N,skin); _,r=cast(s,np.clip(q[:,0],-np.pi,np.pi),np.clip(qi,-1.3,1.55),c=ic,R=45.); pid=r['primitive_ids'].numpy(); uv=r['primitive_uvs'].numpy(); hit=np.isfinite(r['t_hit'].numpy()); tri=skin[np.where(hit,pid,0)]; bw=np.stack([1-uv.sum(1),uv[:,0],uv[:,1]],1); sc=(hp[:,1].max()-hp[:,1].min())/(ip[:,1].max()-ip[:,1].min()); print('масштаб ICT: 1 ед. =',round(sc*1000,2),'мм; попало',round(hit.mean()*100,1),'%')
NB={k:[] for k in range(1)}
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); E=np.unique(np.sort(E,1),axis=0)
from scipy.sparse import coo_matrix,diags
n=len(P); K=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); K=diags(1/np.maximum(1,np.asarray(K.sum(1)).ravel()))@K
fade=np.clip((np.cos(tt)-.05)/.35,0,1)*np.clip((P[:,1]-1.606)/.012,0,1); fade=fade*fade*(3-2*fade)
ln=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)+1e-5; LW=coo_matrix((np.r_[1/ln**2,1/ln**2],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); dg=np.asarray(LW.sum(1)).ravel(); cnt=np.maximum(1,np.bincount(E.ravel(),minlength=n)); from scipy.sparse.linalg import splu
LAP=diags(4/cnt)@(diags(dg)-LW); from scipy.sparse import identity
SM={l:splu((identity(n)+LAP*l*l).tocsc()) for l in (.0035,.0070)} # сглаживание на 3.5 и 7 мм по коже, через разрез рта не перетекает
names=['jawOpen','jawForward','browDown_L','browDown_R','browInnerUp_L','browInnerUp_R','browOuterUp_L','browOuterUp_R','cheekSquint_L','cheekSquint_R','cheekPuff_L','cheekPuff_R','eyeSquint_L','eyeSquint_R','noseSneer_L','noseSneer_R','mouthSmile_L','mouthSmile_R','mouthFrown_L','mouthFrown_R','mouthPucker','mouthFunnel','mouthShrugLower','mouthShrugUpper','mouthStretch_L','mouthStretch_R','mouthUpperUp_L','mouthUpperUp_R','mouthLowerDown_L','mouthLowerDown_R','mouthPress_L','mouthPress_R','mouthRollLower','mouthRollUpper','mouthDimple_L','mouthDimple_R','jawLeft','jawRight']
mov=[]
for nm in names:
    d=obj(nm)-N; v=(d[tri]*bw[...,None]).sum(1)*sc*hit[:,None]*fade[:,None]
    v=SM[.0070 if nm=='jawOpen' else .0035].solve(v)
    v[mp!=np.arange(n)]=v[mp[mp!=np.arange(n)]]; mov.append(v)
mov=np.array(mov); vn=np.zeros_like(P); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); [np.add.at(vn,I[:,a],fn) for a in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; vn[mp!=np.arange(n)]=vn[mp[mp!=np.arange(n)]]; jaw=mov[0]; nor=(mov*vn[None]).sum(2); print('сдвиг, мм:',{a:round(float(np.linalg.norm(v,axis=1).max()*1000),1) for a,v in zip(names,mov) if a[-2:]!='_R'})
# ---------- кожа головы: веса костей и рисунок с модели
def zapis(P,n0,o,ww,Zm,png):
    f=lambda a:np.asarray(a,'<f4').tobytes(); u4=lambda a:np.asarray(a,'<u4').tobytes(); chunks=[('P',f(P)),('I',u4(I)),('T',f(tt)),('side',f(side)),('mp',u4(mp)),('jaw',f(jaw)),('nor',f(nor)),('n0',f(n0)),('J',u4(o)),('W',f(ww)),('Z',f(Zm)),('png',png)]
    hd={'n':n,'names':names,'nt':nt,'r1':r1,'n1':n1,'tc':tc,'W0':W0,'YM':YM,'YB':YB,'JY':JY,'JZ':JZ,'F0':float(FS[0]),'F1':float(FS[-1]),'z':[za[0],za[-1],121,zy[0],zy[-1],108],'ch':{}}; off=0
    for k,b in chunks: hd['ch'][k]=[off,len(b)]; off+=len(b)+(-len(b))%4
    h=json.dumps(hd,ensure_ascii=False).encode(); h+=b' '*((-len(h))%4)
    with open(out,'wb') as fo: fo.write(np.uint32(len(h)).tobytes()+h); [fo.write(b+b'\0'*((-len(b))%4)) for _,b in chunks]
    print('вершин',n,'треуг',len(I),'файл МБ',round(os.path.getsize(out)/1e6,1))
def karta_gub(): # карта глубины лица: чтобы губы скользили по голове, а не сквозь неё
    za=np.linspace(-1.5,1.5,121); zy=np.linspace(1.606,1.74,108); ZA,ZY=np.meshgrid(za,zy); own_s=scene(P,I); dd=np.stack([np.sin(ZA),0*ZA,np.cos(ZA)],-1); oo=np.stack([0*ZA,ZY,0*ZA+C0[2]],-1); rz=own_s.cast_rays(o3d.core.Tensor(np.concatenate([oo+dd*.3,-dd],-1).astype('f4'))); Zm=.3-rz['t_hit'].numpy(); print('карта губ, пустых',int((~np.isfinite(Zm)).sum()))
    for i in range(len(zy)-2,-1,-1): Zm[i]=np.where(np.isfinite(Zm[i]),Zm[i],Zm[i+1])
    return za,zy,gaussian_filter(Zm,1.0)
mr=np.concatenate([(np.r_[np.arange(nt)[:1],np.arange(1,nt)[::-1]]+k*nt) for k in range(r1+r2)]+[[n-1]])
if BT:
    from PIL import Image
    n0=vn+vn[mr]*[-1,1,1]; n0/=np.linalg.norm(n0,axis=1,keepdims=True)+1e-9; jw=JY+(TOP-1.004*HH-JY)*np.clip(P[:,2]/JZ,0,1); k=np.clip((P[:,1]-(jw-.030))/.030,0,1); k=k*k*(3-2*k); ww=np.stack([k,1-k,0*k,0*k],1); o=np.tile([1,0,0,0],(n,1)); buf=io.BytesIO(); Image.new('RGB',(4,4),(255,255,255)).save(buf,'PNG'); za,zy,Zm=karta_gub(); zapis(P,n0,o,ww,Zm,buf.getvalue()); sys.exit()
j,acc=glb(hero); m=j['meshes'][0]['primitives'][0]; hP=acc(m['attributes']['POSITION']); hI=acc(m['indices']).reshape(-1,3).astype(int); ok=((hP[hI][:,:,1]>1.57)&(abs(hP[hI][:,:,0])<.15)).all(1); hI=hI[ok]; hs=scene(hP,hI)
def near(X): r=hs.compute_closest_points(o3d.core.Tensor(X.astype('f4'))); u=r['primitive_uvs'].numpy(); return hI[r['primitive_ids'].numpy()],np.stack([1-u.sum(1),u[:,0],u[:,1]],1),r['points'].numpy()
tr,bb,cp=near(P)
if svoya: # у самого шва своя шея плавно приходит к шее тела
    jw=JY+(TOP-1.004*HH-JY)*np.clip(P[:,2]/JZ,0,1); k_=np.clip((np.maximum(yb(tt)+.020,jw-.003)-P[:,1])/.018,0,1); # шея принадлежит телу: ниже челюсти берём её у тела
    k_= (k_*k_*(3-2*k_))[:,None]; P=P*(1-k_)+cp*k_
dist=np.linalg.norm(cp-P,axis=1)*1000; print('чистая голова к модели, мм: медиана %.2f, 95%% %.2f, макс %.2f'%tuple(np.percentile(dist,[50,95,100])))
J=acc(m['attributes']['JOINTS_0']).astype(int); W=acc(m['attributes']['WEIGHTS_0']).astype(float); W=W/W.sum(1,keepdims=True); nj=J.max()+1; full=np.zeros((n,nj)); 
for a in range(3):
    for b in range(4): np.add.at(full,(np.arange(n),J[tr[:,a],b]),bb[:,a]*W[tr[:,a],b])
nx_=acc(m['attributes']['NORMAL']); n0=(nx_[tr]*bb[...,None]).sum(1); n0/=np.linalg.norm(n0,axis=1,keepdims=True)+1e-9; n0=n0+n0[mr]*[-1,1,1]; n0/=np.linalg.norm(n0,axis=1,keepdims=True)+1e-9
if svoya:
    vn=np.zeros_like(P); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); [np.add.at(vn,I[:,a],fn) for a in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; vn[mp!=np.arange(n)]=vn[mp[mp!=np.arange(n)]]
    if 'N' in S: gN=RegularGridInterpolator((FS,np.r_[TH,2*np.pi]),np.concatenate([S['N'],S['N'][:,:1]],1),bounds_error=False,fill_value=None); f_=np.arctan2(P[:,1]-C0[1],np.hypot(P[:,0],P[:,2]-C0[2])); vn=gN(np.stack([np.clip(f_,FS[0],FS[-1]),np.mod(tt,2*np.pi)],1))
    vn=vn+vn[mr]*[-1,1,1]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9; n0=n0*k_+vn*(1-k_); n0/=np.linalg.norm(n0,axis=1,keepdims=True)+1e-9
o=np.argsort(-full,1)[:,:4]; ww=np.take_along_axis(full,o,1); ww/=ww.sum(1,keepdims=True)
from PIL import Image
bv=j['bufferViews'][j['images'][0]['bufferView']]; raw=open(hero,'rb').read(); b0=20+int(np.frombuffer(raw[12:16],'<u4')[0])+8; img=np.asarray(Image.open(io.BytesIO(raw[b0+bv.get('byteOffset',0):][:bv['byteLength']])).convert('RGB')); uvh=acc(m['attributes']['TEXCOORD_0'])
tw,tH=1024,640; gf=FS[0]+(np.arange(tH)+.5)/tH*(FS[-1]-FS[0]); gt=(np.arange(tw)+.5)/tw*2*np.pi-np.pi; GT,GF=np.meshgrid(gt,gf); X=at_(GT.ravel(),GF.ravel()); k=np.unravel_index(np.argmax(dist),dist.shape)[0]; print('хуже всего: доля',round((TOP-P[k,1])/HH,3),'угол',round(np.degrees(tt[k]))); t2,b2,_=near(X); u=(uvh[t2]*b2[...,None]).sum(1)%1; px=img[(u[:,1]*img.shape[0]).astype(int)%img.shape[0],(u[:,0]*img.shape[1]).astype(int)%img.shape[1]].reshape(tH,tw,3); px=np.asarray(Image.open(sys.argv[5]).convert('RGB')) if len(sys.argv)>5 else px; buf=io.BytesIO(); Image.fromarray(px).save(buf,'PNG'); png=buf.getvalue()
za,zy,Zm=karta_gub()
# (зубы и язык - простые формы, их строит golova.js: в рисунке героя зубы - цельная белая полоса)
sink=.002*np.clip((yb(tt)+.0028-P[:,1])/.0026,0,1); P=P-n0*sink[:,None]; zapis(P,n0,o,ww,Zm,png)
