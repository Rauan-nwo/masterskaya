# Головы разных моделей рядом: спереди, 3/4, сбоку, сзади. python -X utf8 golovy.py out.png модель.glb ...
import sys,os,numpy as np,open3d as o3d
from PIL import Image,ImageDraw; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb
W=240
def verts(f):
    f,_,part=f.partition('#'); part=[int(x) for x in part.split(',')] if part else None; j,acc=glb(f); Ps,Is,o,z=[],[],0,-1 # модель.glb#3 - только часть 3
    for m in j['meshes']:
        for p in m['primitives']:
            z+=1
            if part and z not in part: continue
            P=acc(p['attributes']['POSITION']).astype(float); I=acc(p['indices']).reshape(-1,3).astype(int); Ps.append(P); Is.append(I+o); o+=len(P)
    return np.vstack(Ps),np.vstack(Is),j
def one(f):
    try: P,I,j=verts(f)
    except Exception as e: print(f,'не читается',type(e).__name__,e); return None
    lo,hi=P.min(0),P.max(0); H=hi[1]-lo[1]; top=hi[1]; h=H/6.4; c=P[(P[:,1]>top-h*.6)].mean(0); print(os.path.relpath(f),'вершин',len(P),'рост %.2f'%H,'x %.2f z %.2f'%(hi[0]-lo[0],hi[2]-lo[2]),'сеток',len(j['meshes'])); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(P.astype('f4')),o3d.core.Tensor(I.astype('u4'))); C=np.array([c[0],top-h*.55,c[2]]); S=h*.72; out=[]
    for a in (0,40,90,180):
        a=np.radians(a); v=np.array([np.sin(a),0,np.cos(a)]); r=np.array([np.cos(a),0,-np.sin(a)]); g=(np.arange(W)+.5)/W*2-1; x,y=np.meshgrid(g,-g); O=C+(x[...,None]*r+y[...,None]*np.array([0,1,0]))*S+v*H; q=s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(-v,O.shape)],-1).astype('f4'))); n=q['primitive_normals'].numpy(); hit=np.isfinite(q['t_hit'].numpy()); n=np.where((n@v<0)[...,None],-n,n); L=-.45*r+.55*np.array([0,1,0])+.7*v; L/=np.linalg.norm(L); l=.3+.75*np.clip(n@L,0,1); im=np.full((W,W,3),60.); im[hit]=(222*l[hit])[:,None]; out.append(im.clip(0,255).astype('u1'))
    I_=Image.fromarray(np.concatenate(out,1)); ImageDraw.Draw(I_).text((6,6),'/'.join(f.replace('\\','/').split('/')[-2:]),fill=(255,220,90)); return np.asarray(I_)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex: R=[r for r in ex.map(one,sys.argv[2:]) if r is not None]
    if len(R)%2: R.append(np.zeros_like(R[0]))
    Image.fromarray(np.concatenate([np.concatenate(R[i:i+2],1) for i in range(0,len(R),2)],0)).save(sys.argv[1])
