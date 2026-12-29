# Насколько собранное тело отличается от готового, мм, в обе стороны, и карта промахов. python -X utf8 tochnost.py <model.npz> <telo.npz> [картинка]
import sys,numpy as np,open3d as o3d; from snimok import Snimok; from PIL import Image
D,E=np.load(sys.argv[1]),np.load(sys.argv[2]); V,I,W,T=D['V'].astype('f4'),D['I'].astype('u4'),E['V'].astype('f4'),E['T'].astype('u4')
def sc(v,t): s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(v),o3d.core.Tensor(t)); return s
A,B=sc(V,I),sc(W,T); a=A.compute_distance(o3d.core.Tensor(W)).numpy()*1000; b=B.compute_distance(o3d.core.Tensor(V)).numpy()*1000; ka,kb=W[:,1]<1.6,V[:,1]<1.6
def zony(P): x,y=abs(P[:,0]),P[:,1]; return {'туловище':(y>1.115)&(x<.2),'руки':(x>=.2)&(x<.74)&(y>1.3),'кисти':x>=.74,'пояс и штаны':(y<=1.115)&(y>.115),'ступни':y<=.115}
for n,P,d,k in (('наше -> готовое',W,a,ka),('готовое -> наше',V,b,kb)): print(n,'| всё: среднее',d[k].mean().round(3),'95%',np.percentile(d[k],95).round(2),'99%',np.percentile(d[k],99).round(2),'худшее',d[k].max().round(1),'|',', '.join(f'{z} {d[k&m].mean():.2f}/{np.percentile(d[k&m],95):.2f}' for z,m in zony(P).items()))
if len(sys.argv)>3:
    S=Snimok(W,T,E['N'].astype(float)); tex=np.zeros((1,256,3),'u1'); c=np.linspace(0,1,256)[:,None]; tex[0]=np.where(c<.5,np.array([120,200,120])*(1-2*c)+np.array([250,220,60])*2*c,np.array([250,220,60])*(2-2*c)+np.array([240,0,0])*(2*c-1)); R=Snimok(W,T,E['N'].astype(float),np.c_[np.clip(a/3,0,.999),a*0],tex)
    def v(a_,c_,r,w,h,n=0): x=S.vid(a_,c_,r,w,h,naklon=n).astype(float); return np.clip(x*R.vid(a_,c_,r,w,h,naklon=n,kraska=True)/170,0,255).astype('u1')
    f=lambda S_: np.concatenate([S_.vid(q,(0,.85,0),.85,860 if q!=90 else 380,900) for q in (0,90,180)],1)
    Image.fromarray(np.concatenate([f(S),np.concatenate([v(q,(0,.85,0),.85,860 if q!=90 else 380,900) for q in (0,90,180)],1)])).save(sys.argv[3])
    q=[(20,(.22,.06,.05),.12,525,500,40),(20,(.22,.06,.05),.12,525,500,-60),(0,(.84,1.45,0),.12,525,500,70),(0,(.84,1.45,0),.12,525,500,-70)]; G=Snimok(V,I); Image.fromarray(np.concatenate([np.concatenate([X.vid(a_,c_,r,w,h,naklon=n) for a_,c_,r,w,h,n in q],1) for X in (G,S)])).save(sys.argv[3].replace('.png','_melko.png'))
