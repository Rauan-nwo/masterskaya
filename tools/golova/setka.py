# Общее: сетка лучей головы, гладкая заливка ушей и дыр, контуры-картинки
import os,numpy as np,open3d as o3d
from PIL import Image; from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import splu
C0=np.array([0,1.700,.022]); TOP,HH=1.900,.286; NT,NF=180,220; T,F=np.meshgrid(np.arange(NT)/NT*2*np.pi,np.linspace(-1.43,np.pi/2,NF)); d=np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1); tt=np.where(T>np.pi,T-2*np.pi,T); mir=(-np.arange(NT))%NT
VI=[[0,0],[40,0],[90,0],[270,0],[320,0]]; S=.17; C=np.array([0,1.735,.010]); H=640
EAR=(np.abs(tt)>1.12)&(np.abs(tt)<2.55)&(F>-.62)&(F<.42)
_i=np.arange(NT*NF).reshape(NF,NT); I=np.concatenate([np.stack([_i[:-1],np.roll(_i,-1,1)[:-1],np.roll(_i,-1,1)[1:]],-1).reshape(-1,3),np.stack([_i[:-1],np.roll(_i,-1,1)[1:],_i[1:]],-1).reshape(-1,3)])
_r,_c,_v=[],[],[]; _ct=1/np.maximum(np.cos(F),.12)**2/(2*np.pi/NT)**2; _cf=0*F+1/((np.pi/2+1.43)/(NF-1))**2
for _n,_w in ((np.roll(_i,1,1),_ct),(np.roll(_i,-1,1),_ct),(np.vstack([_i[:1],_i[:-1]]),_cf),(np.vstack([_i[1:],np.roll(_i[-1:],NT//2,1)]),_cf)): _r+=[_i.ravel()]*2; _c+=[_n.ravel(),_i.ravel()]; _v+=[_w.ravel(),-_w.ravel()]
_L=coo_matrix((np.concatenate(_v),(np.concatenate(_r),np.concatenate(_c))),(NT*NF,)*2).tocsr(); BB=(_L.T@diags(np.maximum(np.cos(F),.05).ravel())@_L)*1e-6
def zalit(R,bad,w=300.): q=np.where(bad.ravel(),1e-6,w); R=splu((BB+diags(q)).tocsc()).solve(q*np.where(np.isfinite(R),R,.09).ravel()).reshape(NF,NT); return (R+R[:,mir])/2
def scena(P,I): s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(P.astype('f4')),o3d.core.Tensor(I.astype('u4'))); return s
def luchi(P,I): return .35-scena(P,I).cast_rays(o3d.core.Tensor(np.concatenate([C0+d*.35,-d],-1).astype('f4')))['t_hit'].numpy()
def tochki(R): return (C0+d*R[...,None]).reshape(-1,3)
def kontury(P,I,out):
    os.makedirs(out,exist_ok=True); s=scena(P,I)
    for q,(a,_) in enumerate(VI): a=np.radians(a); v=np.array([np.sin(a),0,np.cos(a)]); r=np.array([np.cos(a),0,-np.sin(a)]); u=(np.arange(H)+.5)/H*2-1; x,y=np.meshgrid(u,-u); O=C+(x[...,None]*r+y[...,None]*np.array([0,1,0]))*S+v; h=np.isfinite(s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(-v,O.shape)],-1).astype('f4')))['t_hit'].numpy())&(O[...,1]>1.585); Image.fromarray(np.repeat((h*255).astype('u1')[...,None],3,2)).save(f'{out}/{q:04d}.png')
