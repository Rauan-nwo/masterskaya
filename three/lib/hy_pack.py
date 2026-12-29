# Сборка hero.glb из модели Hunyuan: гладкое лицо под рисованные глаза, челюсть, скелет, картинка. <python> -X utf8 lib/hy_pack.py hero-h
import sys,json,struct,time; sys.path.insert(0,'lib'); OUT=sys.argv[1]; sys.argv=['x','hero-e/src.glb',OUT]
src=open('lib/hy_rig.py',encoding='utf8').read(); exec(src[:src.index("sys.path.insert(0,'lib'); from hy_load")]) # скелет Humanoit: JS,nm,par,J0,W0,g
from hy_load import *; from scipy.sparse.linalg import splu
t0=time.time(); say=lambda *a:print(f'{time.time()-t0:5.1f}с',*a)
m=np.load(OUT+'/_w/m.npz'); r=np.load(OUT+'/_w/rig.npz'); V,Fm,uv,first,w,T=m['V'],m['F'],m['uv'],m['first'],m['w'],m['T']; P=V[first].copy(); A,Wk=graph(T,len(P)); S=lambda v:np.asarray(v)[:,None]; sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
TOP,HH,ZR=1.900,.286,.022; x,t,z=P[:,0]/HH,(TOP-P[:,1])/HH,(P[:,2]-ZR)/HH; ax=abs(x)
# 1. глаза, брови, складки у висков, рот: убрать вылепленное, натянуть гладкую поверхность
reg=((ax>.028)&(ax<.315)&(t>.425)&(t<.640)&(z>.02))|((ax>.215)&(ax<.33)&(t>.25)&(t<.50)&(z>-.05))|((ax<.135)&(t>.800)&(t<.905)&(z>.10)); reg&=~((ax<.055)&(t>.56)&(t<.80)); reg|=(z<-.10)&(t>.52)&(t<1.03)&(ax<.40) # ступенька под затылком
n=len(P); import scipy.sparse as sp; L=(sp.identity(n)-Wk).tocsr(); i=np.where(reg)[0]; near=np.where((A@(A@reg.astype(float))>0)|reg)[0]; o=np.setdiff1d(near,i); Ls=L[near]; Q=(Ls.T@Ls).tocsr(); P0=P.copy(); P[i]=splu((Q[i][:,i]+1e-9*sp.identity(len(i))).tocsc()).solve(-(Q[i][:,o]@P[o])); say('гладкое лицо: точек',len(i),'сдвиг мм до',(np.linalg.norm(P[i]-P0[i],axis=1).max()*1000).round(1))
# под глазами - ровная поверхность: высота z как гладкая функция x,y по точкам вокруг глазницы
from scipy.interpolate import RBFInterpolator
xx,tt=P[:,0]/HH,(TOP-P[:,1])/HH; er=(ax>.028)&(ax<.315)&(t>.425)&(t<.640)&(z>.02); rg=(np.asarray(A@er.astype(float))>0)&~er; rg=(np.asarray(A@rg.astype(float))>0)&~er&(z>-.05)
for sd in(-1,1):
    a=np.where(rg&(np.sign(x)==sd))[0]; a=a[::max(1,len(a)//420)]; b_=np.where(er&(np.sign(x)==sd))[0]; f_=RBFInterpolator(np.c_[xx[a],tt[a]],P[a,2],kernel='thin_plate_spline',smoothing=2e-4); zn=f_(np.c_[xx[b_],tt[b_]]); say('глазница',sd,'точек вокруг',len(a),'правка z мм до',(abs(zn-P[b_,2]).max()*1000).round(1)); P[b_,2]=zn
fm=reg.astype(float)
for _ in range(10): fm=.5*fm+.5*(Wk@fm)
fm=np.clip(fm*2,0,1)
for _ in range(6): P=P+S(fm*.6)*(Wk@P-P)
# макушка по листу: круглая, без плоского верха
wT=np.array([[0,0],[.02,.105],[.042,.145],[.085,.203],[.127,.245],[.17,.277],[.21,.301],[.25,.317],[.30,.329],[.345,.334],[.43,.334],[.47,.330],[.515,.323],[.557,.315],[.60,.305],[.64,.294],[.685,.279],[.73,.261],[.77,.241],[.817,.213],[.865,.176],[.913,.133],[.95,.096],[.98,.060],[1,.0]])
fT=np.array([[0,.0],[.01,.09],[.055,.215],[.12,.300],[.187,.352],[.253,.380],[.32,.396],[.385,.404],[.45,.402],[.516,.394],[.58,.384],[.65,.378],[.72,.374],[.78,.366],[.812,.376],[.836,.366],[.858,.373],[.885,.355],[.915,.353],[.95,.338],[.98,.315],[1,.25]])
bT=np.array([[0,-.0],[.01,-.10],[.055,-.253],[.12,-.330],[.187,-.372],[.253,-.399],[.32,-.413],[.385,-.418],[.45,-.413],[.516,-.397],[.58,-.370],[.65,-.325],[.72,-.25],[.79,-.13],[.85,.0],[.91,.11],[.96,.19],[1,.25]])
fine=np.linspace(0,1,201); ker=np.exp(-.5*(np.arange(-12,13)/2.4)**2); ker/=ker.sum()
def tab(q): v=np.interp(fine,q[:,0]**.5,q[:,1]); u=np.r_[-v[12:0:-1],v,np.full(12,v[-1])]; r=np.convolve(u,ker,'valid'); return r # по корню из t: макушка круглая
wS,fS,bS=map(tab,(wT,fT,bT)); atT=lambda q,t:np.interp(np.sqrt(np.clip(t,0,1)),fine,q)
def inside(p): # p в долях HH: x, t, z
    t=p[:,1]; w=np.maximum(atT(wS,t),1e-4); f=atT(fS,t); b=atT(bS,t); zc=np.clip(.02,b+.35*(f-b),b+.65*(f-b)); fr_=p[:,2]>zc; d=np.where(fr_,f-zc,zc-b); k=np.where(fr_,2.25-.55*sm(.62,.95,t),2.1); return (t>0)&(t<1)&((abs(p[:,0])/w)**k+(abs(p[:,2]-zc)/np.maximum(d,1e-4))**k<1)
cen=np.array([0,.47,0]); k0=.285/HH; q0=np.c_[P[:,0]/HH,(TOP-P[:,1])/HH,(P[:,2]-.015)/HH]; dd=q0-cen; r0=np.linalg.norm(dd,axis=1); si=np.where((q0[:,1]<.47)&(P[:,1]>1.7))[0]; u=dd[si]/r0[si,None]; lo_,hi_=np.zeros(len(si)),np.full(len(si),1.2)
for _ in range(24): m_=.5*(lo_+hi_); q=inside(cen+u*m_[:,None]); lo_=np.where(q,m_,lo_); hi_=np.where(q,hi_,m_)
q=cen+u*lo_[:,None]; k_=sm(.46,.16,q0[si,1])[:,None]; new=np.c_[q[:,0]*HH,TOP-q[:,1]*HH,.015+q[:,2]*HH]; say('макушка: сдвиг мм до',(np.linalg.norm(new-P[si],axis=1)*k_[:,0]).max()*1000//1); P[si]=P[si]*(1-k_)+new*k_
cap=sm(.52,.40,(TOP-P[:,1])/HH)*(P[:,1]>1.7)
for _ in range(12): P=P+S(cap*.6)*(Wk@P-P)
# ширина головы по листу (замер силуэта: hero-h/tools/sil.py)
tt=(TOP-P[:,1])/HH; rat=np.interp(tt,[0,.05,.10,.15,.20,.25,.30,.40,.50,.60,.70,.80,.90,1.0],[1.12,1.12,1.10,1.055,1.036,1.028,1.034,1.045,1.066,1.056,1.050,1.036,1.015,1.0]); rat=1+(rat-1)*((P[:,1]>1.58)&(abs(P[:,0])<.14))*(1-sm(.62,.80,tt)*sm(-.02,-.14,(P[:,2]-ZR)/HH))
for _ in range(6): rat=.5*rat+.5*(Wk@rat)
P[:,0]*=rat
# профиль по листу (замер: hero-h/tools/prof.py): нос выше и короче, надбровье вперёд, подбородок назад
def upd():
    global x,t,z,ax; x,t,z=P[:,0]/HH,(TOP-P[:,1])/HH,(P[:,2]-ZR)/HH; ax=abs(x)
upd(); P[:,1]+=.022*HH*np.exp(-(ax/.050)**2)*sm(.60,.72,t)*sm(.80,.765,t)*(z>.2); upd()
KT=np.array([.30,.36,.40,.44,.48,.52,.56,.60,.64,.68,.72,.745,.76,.78,.80,.84,.88,.92,.96,1.0]); KR=np.array([.000,.010,.018,.022,.023,.018,.010,.011,.022,.044,.064,.056,.036,.012,.000,-.020,-.042,-.060,-.066,-.070])
def cen(): 
    k=(ax<.014)&(z>.2); o_=np.argsort(t[k]); a_,b_=t[k][o_],z[k][o_]; g_=np.arange(.28,1.0,.01); return g_,np.array([b_[abs(a_-u)<.010].max() if (abs(a_-u)<.010).any() else np.nan for u in g_])
for it in range(3):
    g_,c_=cen(); ok=~np.isnan(c_); g_,c_=g_[ok],c_[ok]; z30=np.interp(.30,g_,c_); d_=np.interp(g_,KT,KR)-(c_-z30); d_=np.convolve(np.pad(d_,1,'edge'),[.25,.5,.25],'valid'); d_*=sm(.29,.36,g_)*sm(1.0,.95,g_)
    wd_=np.interp(t,[.3,.45,.56,.66,.74,.78,.84,.95],[.20,.16,.085,.055,.050,.075,.10,.11]); P[:,2]+=np.interp(t,g_,d_,0,0)*HH*np.exp(-(ax/wd_)**2)*(z>.12); upd()
# глазница: ровный изгиб от переносицы к виску, без ямы у носа - иначе глаз в профиль рвётся
g_,c_=cen(); zi=np.interp(t,g_,c_)-.030
vz=(ax>.27)&(ax<.31)&(z>.05)&(t>.40)&(t<.66); tv,zv=t[vz],z[vz]; o_=np.argsort(tv); zo=np.interp(t,tv[o_],np.convolve(np.pad(zv[o_],10,'edge'),np.ones(21)/21,'valid')); k_=np.clip((ax-.05)/.24,0,1); zt=zi+(zo-zi)*k_**1.7
we=sm(.035,.060,ax)*sm(.29,.265,ax)*sm(.425,.465,t)*sm(.645,.605,t)*(z>.02); P[:,2]+=(zt-z)*HH*we; upd(); say('глазница: правка мм до',(abs((zt-z)*we).max()*HH*1000).round(1))
ear=((ax>.17)&(abs(z+.01)<.17)&(t>.55)&(t<.90)).astype(float) # след от убранного уха и складка челюсти
for _ in range(5): ear=.5*ear+.5*(Wk@ear)
for _ in range(45): P=P+S(ear*.55)*(Wk@P-P)
upd()
fr_=((z>.10)&(t>.33)&(t<1.0)).astype(float)
for _ in range(4): fr_=.5*fr_+.5*(Wk@fr_)
for _ in range(5): P=P+S(fr_*.45*(1-.7*np.exp(-(ax/.05)**2)))*(Wk@P-P)
upd()
# локоть: острая складка на косточке при сгибе торчит углом - сгладить форму вокруг неё
JN=np.load(OUT+'/_w/rig.npz'); nm_=[str(v_) for v_ in JN['names']]
for sd_ in('Left','Right'):
    c_=JN['J1'][nm_.index(sd_+'ForeArm')]; k_=sm(.085,.040,np.linalg.norm((P-c_)*[1,1,1],axis=1)); 
    for _ in range(60): P=P+S(k_*.55)*(Wk@P-P)
upd()
# 2. нормали для рисованного света: мышцы чёткие, лицо ровнее
N=normals(P,T); head=sm(1.60,1.64,P[:,1])*1.; K=N.copy()
for _ in range(4): K=.4*K+.6*(Wk@K)
E_=K.copy()
for _ in range(60): E_=.3*E_+.7*(Wk@E_)
keep=np.clip(1.2-np.sqrt((x/.075)**2+((t-.70)/.10)**2),0,1)*(z>.25)*.35 # нос почти гладкий: его тень рисуется
N=K*(1-S(head*(1-keep)))+E_*S(head*(1-keep)); N/=np.linalg.norm(N,axis=1,keepdims=True)
# 3. челюсть
th=np.radians(13); c=np.array([0,TOP-.70*HH,ZR-.04*HH]); jw=sm(.790,.90,t)*sm(-.16,.10,z)*sm(1.12,1.0,t)
for _ in range(8): jw=.5*jw+.5*(Wk@jw)
d=P-c; DJ=(np.c_[d[:,0],d[:,1]*np.cos(th)-d[:,2]*np.sin(th),d[:,2]*np.cos(th)+d[:,1]*np.sin(th)]-d)*S(jw)
# 4. скелет: мировые повороты образца, повёрнутые вместе с костями
J1,RT=r['J1'],r['RT']; nJ=len(JS); G1=[]; T1=[]; Rl=[]
R0=[np.linalg.qr(W0[j][:3,:3]) for j in JS]; R0=[q*np.sign(np.diag(s_)) for q,s_ in R0]; R1=[RT[k]@R0[k] for k in range(nJ)]
def quat(R): 
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(R).as_quat().tolist()
nodes=[]; ni={j:k for k,j in enumerate(JS)}
for k,j in enumerate(JS):
    p=par.get(j); Rp,Jp=(R1[ni[p]],J1[ni[p]]) if p in ni else (np.eye(3),np.zeros(3)); ch=[ni[q] for q in g['nodes'][j].get('children',[]) if q in ni]; nodes.append({'name':nm[j],'translation':(Rp.T@(J1[k]-Jp)).tolist(),'rotation':quat(Rp.T@R1[k]),**({'children':ch} if ch else {})})
root=[k for k,j in enumerate(JS) if par.get(j) not in ni]
bf=bytearray(); bv=[]; ac=[]
def add(a,target=None):
    a=np.ascontiguousarray(a)
    while len(bf)%4: bf.append(0)
    bv.append({'buffer':0,'byteOffset':len(bf),'byteLength':a.nbytes,**({'target':target} if target else {})}); bf.extend(a.tobytes()); return len(bv)-1
def A_(a,ty,dt,ct,target=None,mm=False,nz=False):
    a=np.asarray(a,dt); q={'bufferView':add(a,target),'componentType':ct,'count':len(a),'type':ty,**({'normalized':True} if nz else {})}
    if mm: q['min']=a.min(0).tolist(); q['max']=a.max(0).tolist()
    ac.append(q); return len(ac)-1
ibm=[]
for k in range(nJ): M_=np.eye(4); M_[:3,:3]=R1[k]; M_[:3,3]=J1[k]; ibm.append(np.linalg.inv(M_).T.ravel())
at={'POSITION':A_(P[w],'VEC3','f4',5126,34962,True),'NORMAL':A_(N[w],'VEC3','f4',5126,34962),'TEXCOORD_0':A_(np.c_[uv[:,0],1-uv[:,1]],'VEC2','f4',5126,34962),'JOINTS_0':A_(r['top'][w],'VEC4','u1',5121,34962),'WEIGHTS_0':A_(np.round(r['ww'][w]*65535),'VEC4','u2',5123,34962,nz=True)}
dj=DJ[w].astype('f4'); ix_=np.where(abs(dj).max(1)>2e-6)[0]; sv=add(ix_.astype('u4')); vv=add(dj[ix_]); ac.append({'componentType':5126,'count':len(dj),'type':'VEC3','min':np.minimum(dj.min(0),0).tolist(),'max':np.maximum(dj.max(0),0).tolist(),'sparse':{'count':len(ix_),'indices':{'bufferView':sv,'componentType':5125},'values':{'bufferView':vv}}}); jm=len(ac)-1
pr={'attributes':at,'indices':A_(Fm.reshape(-1,1),'SCALAR','u4',5125,34963),'material':0,'targets':[{'POSITION':jm}]}; sk={'joints':list(range(nJ)),'inverseBindMatrices':A_(np.array(ibm),'MAT4','f4',5126)}
img=open(OUT+'/_w/tex.jpg','rb').read(); 
while len(bf)%4: bf.append(0)
bv.append({'buffer':0,'byteOffset':len(bf),'byteLength':len(img)}); bf.extend(img); iv=len(bv)-1
while len(bf)%4: bf.append(0)
nodes.append({'name':'body','mesh':0,'skin':0}); G={'asset':{'version':'2.0','generator':'hy_pack.py (Hunyuan3D 3.6 + скелет)'},'scene':0,'scenes':[{'nodes':root+[len(nodes)-1],'extras':{'foot':0,'height':1.9}}],'nodes':nodes,'meshes':[{'name':'body','primitives':[pr],'weights':[0],'extras':{'targetNames':['jawOpen']}}],'skins':[sk],'accessors':ac,'bufferViews':bv,'buffers':[{'byteLength':len(bf)}],'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}}],'textures':[{'source':0}],'images':[{'bufferView':iv,'mimeType':'image/jpeg'}]}
j=json.dumps(G,separators=(',',':'),ensure_ascii=True).encode(); j+=b' '*(-len(j)%4); open(OUT+'/hero.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bf),0x004E4942)+bytes(bf)); say('готово, МБ',round((len(j)+len(bf))/1e6,1),'костей',nJ)
