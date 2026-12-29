# Герой из модели Hunyuan: скелет и веса берём с тела Humanoit (hero-e/src.glb), ставим его в позу модели по точкам суставов hero-h/joints.json
# <python с trimesh> -X utf8 lib/hy_rig.py hero-e/src.glb hero-h  ->  hero-h/_w/rig.npz. Дальше hy_pack.py собирает hero.glb
import sys,json,struct,time,numpy as np,scipy.sparse as sp
from scipy.sparse.linalg import splu; from scipy.sparse import csgraph
SRC,OUT=sys.argv[1:3]; ONLY=sys.argv[3:]
b=open(SRC,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); BIN=b[28+n:]
CT={5126:('f4',4),5123:('u2',2),5125:('u4',4),5121:('u1',1),5120:('i1',1),5122:('i2',2)}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def view(vi,off,t,k,c):
    v=g['bufferViews'][vi]; s=CT[t][1]; st=v.get('byteStride') or s*k; o=v.get('byteOffset',0)+off
    return np.ndarray((c,k),CT[t][0],BIN,o,(st,s)).copy()
def acc(i):
    a=g['accessors'][i]; k=NC[a['type']]; r=view(a['bufferView'],a.get('byteOffset',0),a['componentType'],k,a['count']) if 'bufferView' in a else np.zeros((a['count'],k),CT[a['componentType']][0])
    if 'sparse' in a:
        s=a['sparse']; ix=view(s['indices']['bufferView'],s['indices'].get('byteOffset',0),s['indices']['componentType'],1,s['count']).ravel(); r[ix]=view(s['values']['bufferView'],s['values'].get('byteOffset',0),a['componentType'],k,s['count'])
    return r.astype('f8')/{5121:255,5123:65535}[a['componentType']] if a.get('normalized') else r
par={c:p for p,nd in enumerate(g['nodes']) for c in nd.get('children',[])}
def rot(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def fk(T):
    M={}
    def w(i):
        if i in M: return M[i]
        nd=g['nodes'][i]; m=np.eye(4); m[:3,:3]=rot(nd.get('rotation',[0,0,0,1]))*np.array(nd.get('scale',[1,1,1])); m[:3,3]=T.get(i,nd.get('translation',[0,0,0])); M[i]=w(par[i])@m if i in par else m; return M[i]
    for j in JS: w(j)
    return M
JS=g['skins'][0]['joints']; nm={i:g['nodes'][i]['name'].replace('mixamorig','').replace(':','') for i in JS}; idx={nm[i]:i for i in JS}; T0={i:np.array(g['nodes'][i].get('translation',[0,0,0]),float) for i in JS}; W0=fk(T0)
J0=np.array([W0[j][:3,3] for j in JS]); pos={nm[j]:J0[k] for k,j in enumerate(JS)}
KEEP={'Fitted body':'body','Right eye':'eyeR','Left eye':'eyeL','Teeth':'teeth'}
M={}
for nd in g['nodes']:
    k=KEEP.get(nd.get('name'))
    if not k or 'mesh' not in nd: continue
    ps=g['meshes'][nd['mesh']]['primitives']; a=ps[0]['attributes']; sk=g['skins'][nd['skin']]['joints']; mp=np.array([JS.index(j) for j in sk]); jw=acc(a['WEIGHTS_0']).astype(float); jw/=jw.sum(1,keepdims=True)
    I=[acc(p['indices']).ravel().astype('i8') for p in ps]; m=dict(P=acc(a['POSITION']).astype(float),N=acc(a['NORMAL']).astype(float),J=mp[acc(a['JOINTS_0']).astype(int)],W=jw,I=I)
    if ps[0].get('targets'): m['D']=np.array([acc(t['POSITION']) for t in ps[0]['targets']],float); m['names']=g['meshes'][nd['mesh']].get('extras',{}).get('targetNames')
    M[k]=m
B=M['body']; P=B['P']; F=np.concatenate(B['I']).reshape(-1,3); print('тело',len(P),len(F),'имён движений',len(B['names'] or []))
# сшить швы развёртки, чтобы поверхность была единой
sys.path.insert(0,'lib'); from hy_load import weld as hweld,graph,normals; from scipy.spatial import cKDTree
t0=time.time(); say=lambda *a:print(f'{time.time()-t0:5.1f}с',*a)
m=np.load(OUT+'/_w/m.npz'); V,Fm,fm,wm,Tm=m['V'],m['F'],m['first'],m['w'],m['T']; Pm=V[fm]; Nm=normals(Pm,Tm); nM=len(Pm)
B=M['body']; Xt=B['P']; ft,wt,Tt=hweld(Xt,np.concatenate(B['I']).reshape(-1,3)); X=Xt[ft]; Jb,Wb=B['J'][ft],B['W'][ft]; Nt=normals(X,Tt)
LM=json.load(open(OUT+'/joints.json',encoding='utf8')); tgt={}
for k,v in LM.items():
    if k.startswith('Left'): tgt[k]=np.array(v,float); q=np.array(v,float); q[0]*=-1; tgt.setdefault('Right'+k[4:],q)
    else: tgt[k]=np.array(v,float)
for k,v in LM.items():
    if k.startswith('Right'): tgt[k]=np.array(v,float)
nameJ=[nm[j] for j in JS]; ix={k:i for i,k in enumerate(nameJ)}
CH={'Hips':'Spine','Spine':'Spine1','Spine1':'Spine2','Spine2':'Neck','Neck':'Head'}
for s in('Left','Right'):
    CH.update({s+'Shoulder':s+'Arm',s+'Arm':s+'ForeArm',s+'ForeArm':s+'Hand',s+'Hand':s+'HandMiddle1',s+'UpLeg':s+'Leg',s+'Leg':s+'Foot',s+'Foot':s+'ToeBase'})
    for f in('Thumb','Index','Middle','Ring','Pinky'):
        for i in(1,2,3): CH[f'{s}Hand{f}{i}']=f'{s}Hand{f}{i+1}'
def mrot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def frame(a,b): x=a/np.linalg.norm(a); z=np.cross(x,b); z/=np.linalg.norm(z); return np.stack([x,np.cross(z,x),z],1)
n=len(JS); parent=[JS.index(par[j]) if par.get(j) in JS else -1 for j in JS]; order=[]; 
def visit(i): order.append(i); [visit(k) for k in range(n) if parent[k]==i]
[visit(i) for i in range(n) if parent[i]<0]
J1=np.zeros((n,3)); RT=np.zeros((n,3,3)); SC=np.zeros((n,3,3)); RAD=json.load(open(OUT+'/radius.json')) if __import__('os').path.exists(OUT+'/radius.json') else {}
for i in order:
    k=nameJ[i]; p=parent[i]; J1[i]=tgt[k] if k in tgt else (J1[p]+RT[p]@SC[p]@(J0[i]-J0[p]) if p>=0 else J0[i])
    base=RT[p] if p>=0 else np.eye(3); c=CH.get(k); l=1.; ax=None
    if c and c in ix and c in tgt:
        d0=J0[ix[c]]-J0[i]; d1=tgt[c]-J1[i]; l=np.linalg.norm(d1)/np.linalg.norm(d0); ax=d0/np.linalg.norm(d0)
        if k.endswith('Hand'): s=k[:-4]; RT[i]=frame(d1,tgt[s+'HandIndex1']-tgt[s+'HandPinky1'])@frame(d0,J0[ix[s+'HandIndex1']]-J0[ix[s+'HandPinky1']]).T
        elif k in('Hips','Spine','Spine1','Spine2'): RT[i]=np.eye(3)
        else: RT[i]=mrot(base@d0,d1)@base
    else: RT[i]=base; l=None
    r=next((v for q,v in RAD.items() if q in k),None); lp=np.trace(SC[p])/3 if p>=0 else 1.; r=r or (l if l else lp); l=l or lp
    SC[i]=r*np.eye(3)+(0 if ax is None else (l-r)*np.outer(ax,ax))
posed=sum(Wb[:,[k]]*(J1[Jb[:,k]]+np.einsum('nij,nj->ni',RT[Jb[:,k]]@SC[Jb[:,k]],X-J0[Jb[:,k]])) for k in range(4)); Np=normals(posed,Tt)
tr=cKDTree(np.c_[posed,Np*.035]); dst,ii=tr.query(np.c_[Pm,Nm*.035],k=6,workers=-1); say('расстояние до образца, мм: 50/90/99%',np.percentile(dst[:,0],[50,90,99])*1000//1)
D=np.zeros((nM,n),'f4'); q=1/(dst+.002)**2; q/=q.sum(1,keepdims=True); full=np.zeros((len(X),n),'f4')
for k in range(4): np.add.at(full,(np.arange(len(X)),Jb[:,k]),Wb[:,k])
for k in range(6): D+=q[:,[k]].astype('f4')*full[ii[:,k]]
A_,Wk=graph(Tm,nM); Wk=Wk.astype('f4')
for _ in range(LM.get('smooth',14) if isinstance(LM.get('smooth',14),int) else 14): D=.4*D+.6*(Wk@D)
top=np.argsort(-D,1)[:,:4]; ww=np.take_along_axis(D,top,1); ww/=ww.sum(1,keepdims=True)
np.savez(OUT+'/_w/rig.npz',posed=posed,Tt=Tt,Np=Np,J1=J1,RT=RT,top=top,ww=ww,Nm=Nm,dst=dst[:,0],names=nameJ); say('готово')
