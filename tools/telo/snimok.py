# Быстрый снимок формы без браузера: серая глина или своя краска, любой угол. from snimok import Snimok; Snimok(V,I).vid(ugol,centr,razmah,w,h) -> картинка
import numpy as np,open3d as o3d
class Snimok:
    def __init__(s,V,I,N=None,uv=None,tex=None): s.V,s.I,s.uv,s.tex=V.astype('f4'),I.astype('u4'),uv,tex; s.s=o3d.t.geometry.RaycastingScene(); s.s.add_triangles(o3d.core.Tensor(s.V),o3d.core.Tensor(s.I)); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); n=np.zeros_like(V); [np.add.at(n,I[:,k],f) for k in range(3)]; s.N=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-15) if N is None else N
    def vid(s,a,c=(0,.95,0),S=1.0,w=600,h=600,naklon=0,svet=(-.45,.75,.6),kraska=False,normal=False): # a - поворот в градусах: 0 спереди, 90 - смотрим на его левый бок; S - половина высоты кадра в метрах
        a,b=np.radians(a),np.radians(naklon); v=np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)]); r=np.array([np.cos(a),0,-np.sin(a)]); u=np.cross(v,r); X,Y=np.meshgrid(((np.arange(w)+.5)/w*2-1)*S*w/h,(1-(np.arange(h)+.5)/h*2)*S); o=np.array(c)+X[...,None]*r+Y[...,None]*u+v*3
        q=s.s.cast_rays(o3d.core.Tensor(np.concatenate([o,np.broadcast_to(-v,o.shape)],-1).astype('f4'))); hit=np.isfinite(q['t_hit'].numpy()); t=s.I[np.where(hit,q['primitive_ids'].numpy(),0)]; B=q['primitive_uvs'].numpy(); B=np.stack([1-B.sum(-1),B[...,0],B[...,1]],-1)[...,None]; n=(s.N[t]*B).sum(-2); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
        L=v*.6+r*svet[0]+u*svet[1]; L/=np.linalg.norm(L); g=np.clip(n@L,0,1)*.75+.2+.05*np.clip(n@v,0,1); im=np.repeat((g*235)[...,None],3,-1)
        if kraska: uv=(s.uv[t]*B).sum(-2); H,W=s.tex.shape[:2]; im=s.tex[np.clip((uv[...,1]*H).astype(int),0,H-1),np.clip((uv[...,0]*W).astype(int),0,W-1)].astype(float)
        im[~hit]=205; s.hit=hit; return np.clip(im,0,255).astype('u1')
