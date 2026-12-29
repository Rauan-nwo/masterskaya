# Рисунок готового тела -> плоский лист частей. python -X utf8 snyat_risunok.py <model.npz> <картинка> <mery.npz> <куда.png>
import sys,time,numpy as np,open3d as o3d; from PIL import Image; from chast import zagruzit; from karta import *
t0=time.time(); D=np.load(sys.argv[1]); V,I,uv=D['V'].astype('f4'),D['I'].astype('u4'),D['uv']; X=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype('f4'); H,W=X.shape[:2]; L=zagruzit(sys.argv[3]); M,(w,h)=plan(L); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(V),o3d.core.Tensor(I)); out=np.zeros((h,w,3),'u1'); print('лист',w,h)
def cvet(t,b): # треугольник и место в нём -> цвет, с плавным чтением картинки
    B=np.c_[1-b.sum(-1),b]; q=(uv[I[t]]*B[...,None]).sum(1); x,y=np.clip(q[:,0]*W-.5,0,W-1.01),np.clip(q[:,1]*H-.5,0,H-1.01); a,c=x.astype(int),y.astype(int); p,r=(x-a)[:,None],(y-c)[:,None]; return (X[c,a]*(1-p)+X[c,a+1]*p)*(1-r)+(X[c+1,a]*(1-p)+X[c+1,a+1]*p)*r
for n,c in L.items():
    u,t=list_v_ut(c,M[n]); O,d=c.luchi(u,t); R=c.iz(c.R,np.repeat(u[:,None],len(t),1),np.repeat(t[None]%TAU,len(u),0)); P=(O+d*R[...,None]).reshape(-1,3).astype('f4'); C=np.zeros((len(P),3),'f4')
    q=s.cast_rays(o3d.core.Tensor(np.c_[P-d.reshape(-1,3)*.004,d.reshape(-1,3)].astype('f4'))); hit=q['t_hit'].numpy(); ok=np.abs(hit-.004)<.0025; pid=q['primitive_ids'].numpy(); b=q['primitive_uvs'].numpy(); C[ok]=cvet(pid[ok],b[ok]); k=np.where(~ok)[0]
    if len(k): q=s.compute_closest_points(o3d.core.Tensor(P[k])); C[k]=cvet(q['primitive_ids'].numpy(),q['primitive_uvs'].numpy())
    x,y,w_,h_=M[n]; out[y-ZAP:y+h_+ZAP,x-ZAP:x+w_+ZAP]=np.clip(C.reshape(len(u),len(t),3),0,255)
Image.fromarray(out).save(sys.argv[4]); print(f'{time.time()-t0:.1f} с')
