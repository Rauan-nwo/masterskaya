# Голова по ТРЁМ контурам (спереди, сбоку, вполоборота), как с листа рисунков: берём среднюю голову человека (ICT-FaceKit, MIT), ставим черты на места по рисунку
# и мягко тянем форму, пока её края не лягут на контуры. Модель героя не открывается. python -X utf8 po_konturam.py снимки kamery.json ICT/FaceXModel out.npz
import sys,os,json,glob,time,numpy as np,open3d as o3d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from PIL import Image
from scipy.interpolate import RBFInterpolator; from scipy.sparse import coo_matrix,identity,kron,diags; from scipy.sparse.linalg import splu; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,gaussian_filter1d,zoom
C0=np.array([0,1.700,.022]); NT,NF=180,220; F0,F1=-1.43,np.pi/2; HH,TOP=.286,1.900; W0=.078; t0=time.time()
K=json.load(open(sys.argv[2])); S,C=K['S'],np.array(K['C']); fs=sorted(f for f in glob.glob(sys.argv[1]+'/*.png') if os.path.basename(f)[0].isdigit()); use=[k for k,v in enumerate(K['VI']) if v in ([0,0],[90,0],[270,0],[40,0],[320,0]) or v[0]%10]; cam={}
for k in use: a=np.radians(K['VI'][k][0]); cam[k]=(np.array([np.sin(a),0,np.cos(a)]),np.array([np.cos(a),0,-np.sin(a)]),np.asarray(Image.open(fs[k]).convert('RGB')).max(2)>12)
up=np.array([0,1.,0]); H=640
def contour(m): # край силуэта: точки в метрах и наружу
    g=gaussian_filter(m.astype(float),1.2); gy,gx=np.gradient(g); e=(g>.5)&~((np.roll(g,1,0)>.5)&(np.roll(g,-1,0)>.5)&(np.roll(g,1,1)>.5)&(np.roll(g,-1,1)>.5)); i,j=np.where(e); G=np.stack([-gx[i,j],gy[i,j]],1); l=np.linalg.norm(G,axis=1)+1e-9; off=(g[i,j]-.5)/l; G/=l[:,None]; P=np.stack([(j+.5)/H*2*S-S,S-(i+.5)/H*2*S+C[1]],1)+G*(off*2*S/H)[:,None]; return P,G
CT={k:contour(cam[k][2]) for k in use}
# профиль: насколько вперёд выходит лицо на каждой высоте
k90=[k for k in use if K['VI'][k][0]==90][0]; m=cam[k90][2]; ys=S-(np.arange(H)+.5)/H*2*S+C[1]; first=np.where(m.any(1),m.argmax(1),H//2); zf=C[2]-((first)/H*2*S-S); prof=lambda y:np.interp(y,ys[::-1],zf[::-1])
PERED=cam[[k for k in use if K['VI'][k][0]==0][0]][2]; hwid=lambda y:(PERED[int((S-(y-C[1]))/(2*S)*H)].sum()/H*S)
print('с рисунка: ширина головы мм',round(max(hwid(y) for y in np.arange(1.75,1.86,.005))*2000),'кончик носа вперёд',round(prof(np.arange(1.66,1.72,.001)).max()*1000,1))
def verts(n): return np.array([l.split()[1:4] for l in open(f'{sys.argv[3]}/{n}.obj') if l[:2]=='v '],float)
N=verts('generic_neutral_mesh'); Q=[]
for l in open(f'{sys.argv[3]}/generic_neutral_mesh.obj'):
    if l[:2]=='f ': q=[int(x.split('/')[0])-1 for x in l.split()[1:]]; Q+=[[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
Q=np.array(Q); Q=Q[(Q<11248).all(1)]; N=N[:11248]
LM=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
eyeR=[(-.252,.545),(-.200,.535),(-.110,.545),(-.060,.572),(-.110,.592),(-.200,.590)]; brow=[(-.276,.486),(-.217,.480),(-.158,.492),(-.099,.515),(-.040,.549)]
mo=[(-W0,.838),(-.050,.820),(-.018,.808),(0,.812),(.018,.808),(.050,.820),(W0,.838),(.050,.862),(.022,.874),(0,.876),(-.022,.874),(-.050,.862)]
tgt={27:(0,.560),28:(0,.620),29:(0,.680),30:(0,.735),31:(-.045,.762),33:(0,.775),35:(.045,.762),**{36+i:eyeR[i] for i in range(6)},42:(.060,.572),43:(.110,.545),44:(.200,.535),45:(.252,.545),46:(.200,.590),47:(.110,.592),**{48+i:mo[i] for i in range(12)},7:(-.10,.985),8:(0,1.0),9:(.10,.985)}
TIP=.735
if os.environ.get('CHERTY'): # мерки другой головы в долях высоты: глаза, кончик и низ носа, рот, верх и низ губ, полуширины крыльев и рта
    c_=json.load(open(os.environ['CHERTY'],encoding='utf8')); fy=lambda y:float(np.interp(y,[0,.545,.592,.735,.775,.808,.838,.876,1],[0,c_['глаза']-.022,c_['глаза']+.022,c_['кончик'],c_['низ_носа'],c_['губа_верх'],c_['рот'],c_['губа_низ'],1])); TIP=c_['кончик']; tgt={k:((x*c_['рот_пол']/W0 if k>=48 else x*c_['крыло']/.045 if k in (31,35) else x),fy(y)) for k,(x,y) in tgt.items()}
ks=sorted(tgt); I2=N[[LM[k] for k in ks]]; J=np.array([[tgt[k][0]*HH,TOP-tgt[k][1]*HH] for k in ks]); mid=np.array([abs(tgt[k][0])<1e-6 for k in ks])
sy=(J[:,1].max()-J[:,1].min())/(I2[:,1].max()-I2[:,1].min()); y0=J[:,1].mean()-sy*I2[:,1].mean(); top=N[:,1].max()
# голова человека -> размеры героя: макушка, ширина, затылок и черты лица
back=C[2]-((H-m[:, ::-1].argmax(1)).astype(float)/H*2*S-S); zb=back[(ys>1.72)&(ys<1.88)].min(); skull=(np.abs(N[:,0])<7.2)&(N[:,1]*sy+y0>1.72); wx=max(hwid(y) for y in np.arange(1.75,1.86,.005))/np.abs(N[skull,0]).max()
A=[];B=[]
for q,(k,j2,is_m) in enumerate(zip(ks,J,mid)): A.append(I2[q]); B.append([j2[0],j2[1],prof(j2[1]) if is_m else np.nan])
A=np.array(A); B=np.array(B); f=RBFInterpolator(A[mid][:,1:2],B[mid][:,2]-sy*A[mid][:,2],kernel='linear',smoothing=1e-4); nb=np.isnan(B[:,2]); B[nb,2]=sy*A[nb,2]+f(A[nb][:,1:2])
# череп: общий масштаб по ширине, высоте лица и длине от лба до затылка; черты лица ставим по рисунку мягкой тягой
sz=(prof(1.80)-zb)/(N[skull,2].max()-N[skull,2].min()); noear=skull&~((np.abs(N[:,0])>6.0)&(N[:,1]*sy+y0<1.80)); wx=max(hwid(y) for y in np.arange(1.80,1.86,.005))/np.abs(N[noear,0]).max(); z0=zb-sz*N[skull,2].min(); AF=lambda q:np.stack([q[:,0]*wx,q[:,1]*sy+y0,q[:,2]*sz+z0],1)
g=RBFInterpolator(A[mid][:,1:2],B[mid][:,2]-AF(A[mid])[:,2],kernel='linear',smoothing=1e-3); B[nb,2]=AF(A[nb])[:,2]+g(A[nb][:,1:2]); far=np.where((N[:,2]<N[:,2].max()-9)|(N[:,1]>9))[0][::60]
eye=np.array([36<=k<=47 for k in ks]); B[:,0]=np.where(eye,AF(A)[:,0],B[:,0]) # глаза рисованные шире настоящих: берём только их высоту
X=AF(N)+RBFInterpolator(np.vstack([A,N[far]]),np.vstack([B-AF(A),np.zeros((len(far),3))]),kernel='cubic',smoothing=3.,degree=1)(N)
s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(X.astype('f4')),o3d.core.Tensor(Q.astype('u4')))
T,F=np.meshgrid(np.arange(NT)/NT*2*np.pi,np.linspace(F0,F1,NF)); d=np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1); dd=d.reshape(-1,3)
R=.35-s.cast_rays(o3d.core.Tensor(np.concatenate([C0+d*.35,-d],-1).astype('f4')))['t_hit'].numpy(); tt=np.where(T>np.pi,T-2*np.pi,T); ear=(np.abs(tt)>1.12)&(np.abs(tt)<2.55)&(F>-.62)&(F<.42); bad=~np.isfinite(R)|(R<.03)|ear; R[~np.isfinite(R)]=.09
# решётка: соседи, изгиб; уши заливаем гладко
id=np.arange(NT*NF).reshape(NF,NT); n=NT*NF
def lap():
    ht,hf=2*np.pi/NT,(F1-F0)/(NF-1); r,c,v=[],[],[]
    ct=1/np.maximum(np.cos(F),.12)**2/ht**2; cf=1/hf**2
    for nb_,w in ((np.roll(id,1,1),ct),(np.roll(id,-1,1),ct),(np.vstack([id[:1],id[:-1]]),0*ct+cf),(np.vstack([id[1:],np.roll(id[-1:],NT//2,1)]),0*ct+cf)): r+=[id.ravel(),id.ravel()]; c+=[nb_.ravel(),id.ravel()]; v+=[w.ravel(),-w.ravel()]
    return coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),(n,n)).tocsr()
L=lap(); aw=diags(np.maximum(np.cos(F),.05).ravel()); BB=(L.T@aw@L)*1e-6; w=np.where(bad.ravel(),1e-6,30.); R=splu((BB+diags(w)).tocsc()).solve(w*R.ravel()).reshape(NF,NT); mir=(-np.arange(NT))%NT; R=(R+R[:,mir])/2; print('средний человек с чертами героя готов, с',round(time.time()-t0,1))
def tris(): i=id[:-1]; j=np.roll(id,-1,1)[:-1]; return np.concatenate([np.stack([i,j,j+NT],-1).reshape(-1,3),np.stack([i,j+NT,i+NT],-1).reshape(-1,3)])
I=tris()
def nrm(X): f=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]); q=np.zeros_like(X); [np.add.at(q,I[:,k],f) for k in range(3)]; return q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-15)
base=np.log(R).ravel(); de=np.zeros(n)
k0=[k for k in use if K['VI'][k][0]==0][0]; yy_=np.arange(1.628,1.700,.0005); ww_=gaussian_filter1d(np.array([hwid(y) for y in yy_]),3); YK=float(yy_[np.argmax(gaussian_filter1d(np.gradient(np.gradient(ww_)),4))]); NW=float(np.min([hwid(y) for y in np.arange(1.622,YK,.0005)])); print('челюсть встречает шею на высоте',round(YK,3),'полуширина шеи мм',round(NW*1000,1))
CH=os.path.exists(sys.argv[1]+'/chelyust.png') # с листа известна и линия челюсти поверх шеи: голову спереди держит она
if CH: cam[k0]=(cam[k0][0],cam[k0][1],np.asarray(Image.open(sys.argv[1]+'/chelyust.png').convert('L'))>99); CT[k0]=contour(cam[k0][2])
# потолок: дальше этого луч уже вышел за контур на одном из рисунков; на средней линии лица и затылка это и есть сама форма
def potolok(km):
    uh=np.full(n,.24); st=np.linspace(.03,.24,421)
    for k in use:
        v,rt,mk=km[k]; xx=((C0-C)@rt+(dd@rt)[:,None]*st)/S; yy=((C0-C)[1]+dd[:,1:2]*st)/S; j=np.clip(((xx+1)/2*H).astype(int),0,H-1); i=np.clip(((1-yy)/2*H).astype(int),0,H-1); bad_=~mk[i,j]; bad_&=~(CH&(.3<np.abs(v[0])<.9)&((np.abs(np.arctan2(dd[:,0],dd[:,2]))<.30)&(dd[:,2]>0)))[:,None]; uh=np.minimum(uh,np.where(bad_.any(1),st[np.maximum(bad_.argmax(1)-1,0)]+.00025,.24))
    return uh
uh=potolok(cam); UF=potolok({**cam,k0:(cam[k0][0],cam[k0][1],PERED)}).reshape(NF,NT) if CH else uh.reshape(NF,NT) # UF - потолок для шеи
uh=np.log(uh); midl=np.zeros((NF,NT)); midl[:,0]=1; midl[:,NT//2]=1; midl*=((F>-1.12)&(np.cos(T)>0))|((np.cos(T)<0)&(F>-.45)); midl=midl.ravel()
LAM=float(os.environ.get('LAM','30000'))
# глубина черт с листа: [полуширина мм, высота в долях головы, вперёд мм] - точки, видные сразу на двух рисунках (зрачок, углы глаз, концы бровей, углы рта)
GL=[]; GW=float(os.environ.get('GW','60'))
if os.environ.get('GLUBINA'):
    for x_,y_,z_ in json.load(open(os.environ['GLUBINA'],encoding='utf8')):
        for sg_ in (1,-1): q_=np.array([sg_*x_/1000,TOP-y_*HH,z_/1000])-C0; r_=np.linalg.norm(q_); fi_=np.arcsin(q_[1]/r_); th_=np.arctan2(q_[0],q_[2])%(2*np.pi); a_=(fi_-F0)/(F1-F0)*(NF-1); b_=th_/(2*np.pi)*NT; i0,j0=int(a_),int(b_); GL.append((np.log(r_),[(id[i0+u,(j0+v)%NT],(1-abs(a_-i0-u))*(1-abs(b_-j0-v))) for u in (0,1) for v in (0,1)]))
for it in range(12):
    r=np.exp(base+de); X=C0+dd*r[:,None]; Nn=nrm(X); rr,cc,vv,bb,o=[],[],[],[],0; gaps=[]
    for k in use:
        v,rt,_=cam[k]; P,G=CT[k]; hi=(P[:,1]>YK+.004)&~(CH&(np.abs(v[0])>.3)&(np.abs(v[0])<.9)&(P[:,0]*v[0]>-.012))|(CH&(k==k0)&(P[:,1]>1.614))|((P[:,1]>1.655)&(np.abs(v[0])>.9)&(P[:,0]*v[0]>0))|((np.abs(v[0])>.9)&(P[:,0]*v[0]<-.06)&(P[:,1]>1.616))|((np.abs(v[0])<.9)&(np.abs(v[0])>.3)&(P[:,0]*v[0]<-.012)&(P[:,1]>(1.632 if CH else 1.613))); P,G=P[hi],G[hi]; rim=np.where((np.abs(Nn@v)<.20)&(X[:,1]>1.612))[0]; p2=np.stack([(X[rim]-C)@rt,X[rim,1]],1); n2=np.stack([Nn[rim]@rt,Nn[rim,1]],1); t=cKDTree(np.c_[p2,n2*.030]); D,q=t.query(np.c_[P,G*.030],k=3)
        for z in range(3): i=rim[q[:,z]]; gap=((P-p2[q[:,z]])*G).sum(1); a=r[i]*(dd[i]@rt*G[:,0]+dd[i,1]*G[:,1]); wt=np.exp(-(D[:,z]/.02)**2)*(a>.03)*.25; e=np.arange(len(i))+o; rr.append(e); cc.append(i); vv.append(a*wt*1000); bb.append((gap+a*de[i])*wt*1000); o+=len(i)
        gaps.append(np.abs(gap))
    over=np.where((base+de>uh)|(midl>0))[0]; e=np.arange(len(over))+o; wt=20+40*midl[over]; rr.append(e); cc.append(over); vv.append(wt); bb.append((uh-base)[over]*wt); o+=len(over)
    for lr,ws in GL: rr.append(np.full(4,o)); cc.append(np.array([i for i,_ in ws])); vv.append(np.array([w for _,w in ws])*GW); bb.append([(lr-sum(w*base[i] for i,w in ws))*GW]); o+=1
    M=coo_matrix((np.concatenate(vv),(np.concatenate(rr),np.concatenate(cc))),(o,n)).tocsr(); lam=max(LAM,1e6*.35**it); de=splu((M.T@M+BB*lam+diags(np.full(n,1e-4))).tocsc()).solve(M.T@np.concatenate(bb)).reshape(NF,NT); de=((de+de[:,mir])/2).ravel()
    if it in (0,5,11): print('шаг',it+1,'до контура, мм: среднее',round(np.concatenate(gaps).mean()*1000,2),'| с',round(time.time()-t0,1),flush=True)
# мелкое: что осталось до контура (кончик носа, губы, подбородок), доводим узко, остальную форму не трогаем
R=np.exp(base+de).reshape(NF,NT); U=uh.reshape(NF,NT); tt=np.where(T>np.pi,T-2*np.pi,T); ph=F[:,0]; res=np.where((ph>-1.10),U[:,0]-np.log(R[:,0]),0); res=np.clip(res,-.12,.12); lowf=gaussian_filter1d(res,6); res=gaussian_filter1d(res,1.2); hw_=np.clip((ph+1.05)/.08,0,1)*np.clip((.42-ph)/.10,0,1); res=lowf+(res-lowf)*hw_; Yp=C0[1]+R[:,0]*np.sin(ph); nose=np.exp(-((Yp-(TOP-TIP*HH))/.022)**2)
sg=.42*(1-nose)+.11*nose; sh=.20*(1-nose)+.085*nose; R=R*np.exp(lowf[:,None]*np.exp(-(tt/sg[:,None])**2)+(res-lowf)[:,None]*np.exp(-(tt/sh[:,None])**2))
if GL: # глаза и брови рисует краска: под ними нужна гладкая впадина, без век среднего человека
    ye=(TOP-(C0[1]+R*np.sin(F)))/HH; xe=np.abs(R*np.sin(T)*np.cos(F))/HH; ey=c_['глаза'] if os.environ.get('CHERTY') else .5685; k_=np.exp(-((xe-.165)/.095)**4-((ye-ey+.01)/.062)**4)*(np.cos(T)>0); k_=gaussian_filter(k_,2,mode=('nearest','wrap')); R=R*(1-k_)+gaussian_filter(R,(7,5),mode=('nearest','wrap'))*k_
    P_=C0+dd*R.ravel()[:,None]; print('глубина черт, осталось мм:',[round((np.exp(l)-sum(w*R.ravel()[i] for i,w in ws))*1000,1) for l,ws in GL[::2]])
if CH: # место уха: без складок, ухо ставится отдельно
    k_=np.clip((np.abs(tt)-.95)/.25,0,1)*np.clip((2.45-np.abs(tt))/.25,0,1)*np.clip((F+.42)/.14,0,1)*np.clip((.45-F)/.2,0,1); k_=gaussian_filter(k_,3,mode=('nearest','wrap')); R=R*(1-k_)+gaussian_filter(R,(9,9),mode=('nearest','wrap'))*k_
if os.environ.get('BEZ_SHEI'): np.savez(sys.argv[4],R=R); print('готово без шеи, с',round(time.time()-t0,1)); sys.exit()
# шея: стопка овалов по контуру спереди и сбоку, срастается с головой
m9=cam[k90][2]; bk=lambda y:C[2]-((H-m9[:, ::-1].argmax(1)).astype(float)/H*2*S-S); zb_=bk(0); fr=np.median([prof(y) for y in np.arange(1.590,1.606,.001)]); yq=np.arange(1.50,1.76,.001); half=np.array([max(NW,hwid(max(y,1.590))) if y<1.630 else NW for y in yq]); half=np.minimum(gaussian_filter1d(half,6),NW*1.7); zbk=np.array([np.interp(max(y,1.590),ys[::-1],zb_[::-1]) for y in yq]); slope=(prof(1.604)-prof(1.590))/.014; zfr=np.array([fr+np.clip(slope,-.6,.6)*(min(y,1.65)-1.598) for y in yq])
st=np.linspace(.02,.24,441); YY=C0[1]+dd[:,1:2]*st; XX=dd[:,:1]*st; ZZ=C0[2]+dd[:,2:]*st; hw=np.interp(YY,yq,half); a_=np.interp(YY,yq,zfr); b_=np.interp(YY,yq,zbk); hw=NW+(hw-NW)*np.exp(-((ZZ-(b_+.36*(a_-b_)))/.024)**2) # к плечам расходится только трапеция, сзади-сбоку, а не вся шея
tube=((np.abs(XX)/hw)**2.2+(np.abs(ZZ-(a_+b_)/2)/((a_-b_)/2))**2.2<1)&(YY<1.725)
jaw_=YK+(TOP-1.004*HH-YK)*np.clip(ZZ/.112,0,1)
if os.environ.get('CHERTY') and 'челюсть_бок' in c_: q_=np.array(c_['челюсть_бок'],float); g_=np.interp(ZZ,q_[:,0]/1000,TOP-q_[:,1]*HH); w_=np.clip((ZZ-q_[0,0]/1000+.022)/.022,0,1); jaw_=YK*(1-w_)+g_*w_ # от мочки уха до подбородка, как на виде сбоку
ins_=((st[None]<R.ravel()[:,None])&(YY>jaw_-.002))|tube # ниже челюсти голова кончается, дальше только шея
ex=np.where(ins_.all(1),.24,st[np.argmax(~ins_,1)]).reshape(NF,NT); low=np.abs(ex-R)>.0006; Rn=np.where(low,ex,R); Rn=np.where(low,np.minimum(Rn,UF+.0005),Rn); w=gaussian_filter(((np.abs(Rn-R)>.0006)|(YY[:,0].reshape(NF,NT)*0+C0[1]+Rn*np.sin(F)<YK-.004)&(np.cos(T)<.55)).astype(float),(3,3),mode=('nearest','wrap')); Rs=gaussian_filter(Rn,(3.2,3.2),mode=('nearest','wrap')); R=Rn*(1-w)+Rs*w; R=(R+R[:,mir])/2
r2=gaussian_filter1d(np.clip(np.where((ph>-1.25)&(ph<-.50),U[:,0]-np.log(R[:,0]),0),-.15,.15),1.5); R=R*np.exp(r2[:,None]*np.exp(-(tt/.34)**2)) # низ подбородка и перед шеи - точно по профилю
np.savez(sys.argv[4],R=R)
