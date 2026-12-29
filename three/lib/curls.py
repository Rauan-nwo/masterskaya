# Кудри по коду: python -X utf8 -I lib/curls.py human.glb hair_roots.bin out.bin [сид]
# out.bin: int32 K,M | float32 K*M*3 точки | uint8 K*M*4 видимость света (SH: среднее + направление)  и out_skin.bin: uint8 на вершину тела *5 (видимость*4, темнота скальпа)
import sys,json,struct,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
g,rf,out=sys.argv[1:4]; rng=np.random.default_rng(int(sys.argv[4]) if len(sys.argv)>4 else 11)
b=open(g,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); B=b[20+n+8:]
def acc(i):
    a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
body=acc(d['meshes'][1]['primitives'][0]['attributes']['POSITION']).astype(np.float64); eye=np.concatenate([acc(d['meshes'][i]['primitives'][0]['attributes']['POSITION']) for i in (2,3)]); EY=eye[:,1].mean()
O=np.array([0,1.700,.022]); S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# радиус головы по направлениям (с ушами)
H=body[(body[:,1]>1.52)&(np.abs(body[:,0])<.12)]; HT=cKDTree(nrm(H-O)); HR=np.linalg.norm(H-O,axis=1); AZ,EL=360,180
az=np.linspace(-np.pi,np.pi,AZ,endpoint=False); el=np.linspace(-np.pi/2,np.pi/2,EL); A,E=np.meshgrid(az,el,indexing='ij'); D=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1).reshape(-1,3)
dd,ii=HT.query(D,k=6); RM=np.where(dd<.09,HR[ii],0).max(1); RM[RM==0]=HR.min(); RM=gaussian_filter(RM.reshape(AZ,EL),1.2,mode=('wrap','nearest'))
def rad(p):
    u=nrm(p-O); a=(np.arctan2(u[...,0],u[...,2])/(2*np.pi)+.5)*AZ; e=(np.arcsin(np.clip(u[...,1],-1,1))/np.pi+.5)*(EL-1); return map_coordinates(RM,[a.ravel(),e.ravel()],order=1,mode='grid-wrap').reshape(a.shape)
roots=np.fromfile(rf,np.float32).reshape(-1,24,3)[:,0].astype(np.float64); ex=roots[rng.choice(len(roots),9000)]; ex=ex+rng.normal(0,.0016,ex.shape); R=np.concatenate([roots,ex]); R=O+nrm(R-O)*(rad(R)-.0015)[:,None]; K=len(R)
# пряди: корни разнесены равномерно
L=430; pick=[int(rng.integers(K))]; dm=np.linalg.norm(R-R[pick[0]],axis=1)
for _ in range(L-1): i=int(np.argmax(dm*rng.uniform(.8,1,K))); pick.append(i); dm=np.minimum(dm,np.linalg.norm(R-R[i],axis=1))
C=R[pick]; U=nrm(C-O); M=46; whorl=nrm(np.array([-.12,.90,-.42])); part=.006
away=nrm(U*(U@whorl)[:,None]-whorl); sd=np.where(C[:,0]>part,1.,-1.); front=S(.02,.085,C[:,2]-O[2]); topk=S(.03,.09,C[:,1]-O[1])
gdir=nrm(away+np.stack([sd*(.25+1.15*front*topk),np.zeros(L),.10*front],1)); mid=np.exp(-(C[:,0]/.030)**2)*front
low=S(.0,-.075,C[:,1]-O[1]); side=S(.045,.075,np.abs(C[:,0]))
LEN=(.150+.046*topk-.050*low)*(rng.uniform(.80,1.14,L)); fr=(mid>.30)&(rng.random(L)<.22); LEN=np.where(fr,rng.uniform(.078,.118,L),LEN); opn=S(.030,.075,C[:,2]-O[2])*(~fr)
lay=(.005+.027*rng.random(L)**1.1)*(1-.45*low)*(1-.50*front)*(1+.02*side)*.86; ds=LEN/(M-1)
P=np.zeros((L,M,3)); P[:,0]=C; dr=nrm(U*(.70-.10*topk-.34*front)[:,None]+gdir*1.0+rng.normal(0,.20,(L,3)))
down=np.array([0,-1.,0]); nz=rng.normal(0,1,(L,5,3)); 
for j in range(1,M):
    s=ds*j; x=(j/(M-1))*4; i0=np.minimum(3,int(x)); w=nz[:,i0]*(1-(x-i0))+nz[:,i0+1]*(x-i0)
    dr=nrm(dr+(down*(30+34*front*S(.035,.0,C[:,1]-O[1]-.045))[:,None]+gdir*11*np.exp(-s/.055)[:,None]+w*11)*ds[:,None]); p=P[:,j-1]+dr*ds[:,None]
    lim=rad(p)+.002+lay*(1-np.exp(-s/.020)); r=np.linalg.norm(p-O,axis=1); u=nrm(p-O); hit=r<lim; p=np.where(hit[:,None],O+u*(r+(lim-r)*.55)[:,None],p)
    # лицо открыто: ниже бровей кудри уходят в стороны
    yy=S(EY+.040,EY+.008,p[:,1])*S(.050,.085,p[:,2]-O[2]); wx=.071; need=(np.abs(p[:,0])<wx); p[:,0]+=np.where(need,sd*(wx-np.abs(p[:,0]))*.42*yy,0)
    zf=S(.030,.060,p[:,2]-O[2])*S(.065,.045,np.abs(p[:,0])); r=np.linalg.norm(p-O,axis=1); mx=rad(p)+.013+.010*np.minimum(1,lay/.02); p=np.where((r>mx)[:,None],p+(O+nrm(p-O)*mx[:,None]-p)*(.45*zf)[:,None],p)
    cw=.056*S(EY+.100,EY+.050,p[:,1])*S(.035,.060,p[:,2]-O[2]); ax=np.abs(p[:,0]); p[:,0]+=np.where(ax<cw,sd*(cw-ax)*.62*opn,0)
    # щека и висок открыты: у боковых прядей не заходить вперёд
    fz=S(EY+.045,EY-.005,p[:,1])*S(.050,.066,np.abs(p[:,0])); zl=O[2]+.050; p[:,2]-=np.maximum(0,p[:,2]-zl)*.5*fz
    # потолок над макушкой: ни одна прядь не торчит
    top=O[1]+.111+.040; p[:,1]=np.where(p[:,1]>top,top+(p[:,1]-top)*.25,p[:,1])
    dr=nrm(p-P[:,j-1]); P[:,j]=p
# короче, если чёлка дошла до глаз
# спираль
T=nrm(np.gradient(P,axis=1)); N1=np.zeros_like(P); a=nrm(np.cross(T[:,0],U+1e-3)); N1[:,0]=a
for j in range(1,M): a=nrm(a-T[:,j]*(a*T[:,j]).sum(1,keepdims=True)); N1[:,j]=a
N2=np.cross(T,N1); t=np.linspace(0,1,M); SL=ds[:,None]*np.arange(M)
hand=rng.choice([-1.,1.],L); pitch=rng.uniform(.040,.072,L); hr=rng.uniform(.0068,.0135,L)*np.where(fr,.86,1)*(1-.25*front); ph0=rng.uniform(0,6.283,L)
grow=(.35*S(.006,.05,SL)+.65*S(.02,.10,SL))*(1+.30*np.sin(SL*52+ph0[:,None])); curlT=(1+.75*S(.55,1,t)[None])*(1+.35*np.sin(SL*61+2*ph0[:,None]))          # к концу закручено сильнее
ang=ph0[:,None]+hand[:,None]*2*np.pi*np.cumsum(np.concatenate([np.zeros((L,1)),np.repeat(ds[:,None],M-1,1)],1)*curlT/pitch[:,None],1)
LT=cKDTree(C); _,nb=LT.query(R,k=3); ch=np.where(rng.random(K)<.80,0,rng.integers(1,3,K)); lk=nb[np.arange(K),ch]; fly=rng.random(K)<.10
off0=R-C[lk]; q=rng.uniform(0,6.283,K); rr=np.sqrt(rng.random(K))*rng.uniform(.0018,.0052,K)*np.where(fly,2.4,1); sub=rng.normal(0,.26,K)+np.where(fly,rng.normal(0,1.1,K),0)
RH=(hr[lk]*np.clip(rng.normal(1,.11,K),.6,1.4)*np.where(fly,1.45,1))[:,None]*grow[lk]*(1-.28*S(.8,1,t))[None]; al=ang[lk]+sub[:,None]+(rng.normal(0,.35,K)[:,None]*t[None])
cl=S(.0,.22,t)[None,:,None]; F=P[lk]+N1[lk]*(RH*np.cos(al))[...,None]+N2[lk]*(RH*np.sin(al))[...,None]+off0[:,None]*(1-cl)+cl*(N1[lk]*(rr*np.cos(q))[:,None,None]+N2[lk]*(rr*np.sin(q))[:,None,None])
# первые точки мягко из корня: спираль выключена grow
r=np.linalg.norm(F-O,axis=2); lim=rad(F)+.0012; low2=r<lim; F=np.where(low2[...,None],O+nrm(F-O)*lim[...,None],F); F[:,0]=R
cut=rng.uniform(.86,1,K); idx=cut[:,None]*np.arange(M)[None]; i0=np.minimum(M-2,idx.astype(int)); f=(idx-i0)[...,None]; k=np.arange(K)[:,None]; F=F[k,i0]*(1-f)+F[k,i0+1]*f
# видимость света: воксели 3.5 мм
vs=.0035; lo=F.reshape(-1,3).min(0)-.03; hi=F.reshape(-1,3).max(0)+.03; dim=np.ceil((hi-lo)/vs).astype(int); vox=np.zeros(dim); ix=((F.reshape(-1,3)-lo)/vs).astype(int); np.add.at(vox,tuple(ix.T),1); seg=(ds.mean()/vs)
vox=gaussian_filter(vox,.8)*seg*.058
gx=np.stack(np.meshgrid(*[lo[i]+vs*(np.arange(dim[i])+.5) for i in range(3)],indexing='ij'),-1); inside=(np.linalg.norm(gx-O,axis=-1)<rad(gx)-.004)&(gx[...,1]>1.56); neck=(np.hypot(gx[...,0],gx[...,2]-.0)<.058)&(gx[...,1]<=1.62); vox=vox+(inside|neck)*1.2
phi=(1+5**.5)/2; W=[]; ND=26
for i in range(ND): y=1-2*(i+.5)/ND; a=2*np.pi*i/phi; W.append([np.sqrt(1-y*y)*np.cos(a),y,np.sqrt(1-y*y)*np.sin(a)])
W=np.array(W); half=vox[::1]; acc0=np.zeros(dim); acc1=np.zeros((3,*dim)); base=np.stack(np.meshgrid(*[np.arange(x) for x in dim],indexing='ij')).astype(np.float32)
steps=np.array([1.2,2.4,3.8,5.6,8,11,15,20]); wd=np.diff(np.concatenate([[.6],steps]))
from concurrent.futures import ThreadPoolExecutor
def one(w):
    tau=np.zeros(dim,np.float32)
    for st,h in zip(steps,wd): tau+=h*map_coordinates(vox.astype(np.float32),base+(w*st).astype(np.float32)[:,None,None,None],order=1,mode='constant')
    return np.exp(-tau)
with ThreadPoolExecutor(8) as X: V=list(X.map(one,W))
for w,v in zip(W,V):
    acc0+=v/ND
    for c in range(3): acc1[c]+=3*v*w[c]/ND
def sam(p):
    q=((p.reshape(-1,3)-lo)/vs-.5).T; return np.stack([map_coordinates(x,q,order=1,mode='nearest') for x in (acc0,*acc1)],-1)
v=sam(F); enc=lambda v:np.concatenate([np.clip(v[:,:1],0,1)*255,np.clip(v[:,1:]*.5+.5,0,1)*255],1).round().astype(np.uint8)
with open(out,'wb') as fo: fo.write(struct.pack('<ii',K,M)); fo.write(F.astype('<f4').tobytes()); fo.write(enc(v).tobytes())
hd=(body[:,1]>1.5)&(np.abs(body[:,0])<.14); bn=np.zeros_like(body); sk=np.zeros((len(body),5),np.uint8); sk[:,0]=255; sk[:,1:4]=128
p=O+nrm(body[hd]-O)*(np.linalg.norm(body[hd]-O,axis=1)+.008)[:,None]; sk[np.where(hd)[0],:4]=enc(sam(p)); cnt=cKDTree(R).query_ball_point(body[hd],.0065,return_length=True); sk[np.where(hd)[0],4]=(np.clip(cnt/np.percentile(cnt[cnt>0],55),0,1)*255).astype(np.uint8); sk.tofile(out.replace('.bin','_skin.bin'))
print('прядей',L,'волос',K,'точек',M,'границы',F.reshape(-1,3).min(0).round(3),F.reshape(-1,3).max(0).round(3),'глаза y',round(float(EY),3),'видимость',v[:,0].mean().round(2))
