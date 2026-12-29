# Лист сравнения: строки - головы (модель .glb или своя .npz), столбцы - ракурсы; err - карта ошибки. python -X utf8 list.py out.png голова1 голова2 ... [--err]
import sys,os,numpy as np,open3d as o3d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb; from srezy import scene,dirs,C0,FS; from PIL import Image
from concurrent.futures import ThreadPoolExecutor
arg=[a for a in sys.argv[2:] if a[0]!='-']; err='--err' in sys.argv; VI=[(0,0),(35,0),(65,0),(90,0),(140,0),(180,0),(30,-45),(0,60)]; W=int(os.environ.get('W','230')); S=.165; C=np.array([0,1.745,.012])
def load(f):
    if f.endswith('.glb'): j,acc=glb(f); m=j['meshes'][0]['primitives'][0]; P=acc(m['attributes']['POSITION']); I=acc(m['indices']).reshape(-1,3).astype(int); I=I[(P[I][:,:,1]>1.585).all(1)&(np.abs(P[I][:,:,0])<.2).all(1)]; e=None
    else:
        R=np.load(f)['R']; nf,nt=R.shape; T,F=np.meshgrid(np.arange(nt)/nt*2*np.pi,np.linspace(FS[0],FS[-1],nf)); P=(C0+dirs(T,F)*R[...,None]).reshape(-1,3); i=np.arange(nf-1)[:,None]*nt+np.arange(nt)[None]; k=np.arange(nf-1)[:,None]*nt+(np.arange(nt)+1)%nt; I=np.concatenate([np.stack([i,k,k+nt],-1).reshape(-1,3),np.stack([i,k+nt,i+nt],-1).reshape(-1,3)]); I=I[(P[I][:,:,1]>1.585).all(1)]; e=np.load(f[:-4]+'_err.npy').ravel() if err and os.path.exists(f[:-4]+'_err.npy') else None
    f_=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); n=np.zeros(P.shape); [np.add.at(n,I[:,q],f_) for q in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15; return P,I,n,e
def ramp(e): x=np.clip(e/6,0,1)[:,None]; K=np.array([[235,238,245],[120,190,235],[250,215,90],[215,60,40]],float); q=x*3; i=np.minimum(q.astype(int),2)[:,0]; return K[i]*(1-(q-i[:,None]))+K[i+1]*(q-i[:,None])
def shot(z):
    s,(P,I,n,e),(a,b)=z; a,b=np.radians((a,b)); v=np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)]); r=np.array([np.cos(a),0,-np.sin(a)]); u=np.cross(v,r); g=(np.arange(W)+.5)/W*2-1; x,y=np.meshgrid(g,-g); o=C+(x[...,None]*r+y[...,None]*u)*S+v; q=s.cast_rays(o3d.core.Tensor(np.concatenate([o,np.broadcast_to(-v,o.shape)],-1).astype('f4'))); t=q['t_hit'].numpy(); im=np.full((W,W,3),(58,65,82),float); h=np.isfinite(t); T=I[q['primitive_ids'].numpy()[h]]; w=q['primitive_uvs'].numpy()[h]; w=np.stack([1-w.sum(1),w[:,0],w[:,1]],1); m=(n[T]*w[...,None]).sum(1); m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9; L=np.array([-.45,.55,.7]); L=(L[0]*r+L[1]*u+L[2]*v)/np.linalg.norm(L); l=.30+.75*np.clip(m@L,0,1); c=np.array([222,220,222.]) if e is None else ramp((e[T]*w).sum(1)); im[h]=np.clip(c*l[:,None],0,255); im[h]=np.where((m@v<0)[:,None],(26,28,36),im[h]); return im.astype('u1')
rows=[]
for f in arg:
    M=load(f); s=scene(M[0],M[1])
    with ThreadPoolExecutor(6) as ex: rows.append(np.concatenate(list(ex.map(shot,[(s,M,v) for v in VI])),1))
Image.fromarray(np.concatenate(rows,0)).save(sys.argv[1])
