# Голова с нуля по снимкам. Читает ТОЛЬКО картинки (foto/lampy) и углы камеры; самой модели не открывает.
# 1) силуэты со всех сторон обрубают глыбу; 2) цвет трёх ламп даёт наклон поверхности; 3) наклоны складываются в глубину, силуэты держат размер.
# python -X utf8 po_snimkam.py папка_снимков kamery.json out.npz
import sys,json,glob,time,os
from concurrent.futures import ThreadPoolExecutor
import numpy as np,open3d as o3d
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.ndimage import zoom,gaussian_filter
C0=np.array([0,1.700,.022]); NT,NF=360,440; F0,F1=-1.43,np.pi/2
t0=time.time(); K=json.load(open(sys.argv[2])); S,C=K['S'],np.array(K['C']); fs=sorted(glob.glob(sys.argv[1]+'/*.png')); IM=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs]); SN=os.environ.get('SNIMKI'); ZAG=os.environ.get('ZAGOTOVKA') # мало снимков: номера через запятую; заготовка - голова по контурам и правилу, ею достраиваем невидимое
if SN: # лицо симметрично: каждый снимок сбоку даёт и вторую сторону
    i_=[int(x) for x in SN.split(',')]; vi=[K['VI'][k] for k in i_]; A_=[IM[k] for k in i_]
    for k in i_:
        y_,p_=K['VI'][k]
        if y_%180: q_=IM[k][:,::-1].copy(); m_=(q_.max(2)>12)&(q_.min(2)<=250); q_[...,0]=np.where(m_,255-q_[...,0],q_[...,0]); A_.append(q_); vi.append([(360-y_)%360,p_])
    IM=np.stack(A_); K['VI']=vi; print('снимков',len(i_),'с отражением',len(vi))
nv,H,W=IM.shape[:3]; mask=IM.max(3)>12; kray=gaussian_filter((IM.max(3)>70).astype('f4'),(0,.9,.9)); # край силуэта: половина точки, а не любая засветка
ins=IM.min(3)>250
a,b=np.radians(np.array(K['VI'],float)).T; V=np.stack([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)],1); Rt=np.stack([np.cos(a),0*a,-np.sin(a)],1); Up=np.cross(V,Rt)
def pix(X,k): D=X-C; return (D@Rt[k]/S+1)/2*W-.5,(1-D@Up[k]/S)/2*H-.5
def look(M,x,y): i,j=np.rint(y).astype(int),np.rint(x).astype(int); ok=(i>=0)&(i<H)&(j>=0)&(j<W); return np.where(ok,M[np.clip(i,0,H-1),np.clip(j,0,W-1)],False)
def kr(k,x,y):
    x=np.clip(x,0,W-1.001); y=np.clip(y,0,H-1.001); i,j=y.astype(int),x.astype(int); b_,a_=y-i,x-j; M=kray[k]; return M[i,j]*(1-b_)*(1-a_)+M[i,j+1]*(1-b_)*a_+M[i+1,j]*b_*(1-a_)+M[i+1,j+1]*b_*a_>.5
def grid(nt,nf): th=np.arange(nt)/nt*2*np.pi; fi=np.linspace(F0,F1,nf); T,F=np.meshgrid(th,fi); return T,F,np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1)
def tris(nt,nf): i=np.arange(nf-1)[:,None]*nt+np.arange(nt)[None]; j=np.arange(nf-1)[:,None]*nt+(np.arange(nt)+1)%nt; return np.concatenate([np.stack([i,j,j+nt],-1).reshape(-1,3),np.stack([i,j+nt,i+nt],-1).reshape(-1,3)])
def nrm(X,I): f=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]); n=np.zeros_like(X); [np.add.at(n,I[:,k],f) for k in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-15)
def hull(d,guess=None): # первая точка луча, которая вышла за силуэт хотя бы на одном снимке; guess - уже известная грубая глыба
    d=d.astype('f4'); lo=np.full(len(d),.03,'f4') if guess is None else guess-.004; hi=np.full(len(d),.24,'f4') if guess is None else guess+.004; m=43 if guess is None else 7; st=np.linspace(0,1,m,dtype='f4'); r=lo[:,None]+(hi-lo)[:,None]*st
    def one(k):
        # на снимке без перспективы луч - прямая: x=x0+r*dx
        x0,y0=pix(C0[None],k); dx,dy=(d@Rt[k]/S/2*W).astype('f4'),(-(d@Up[k])/S/2*H).astype('f4'); g=kr(k,x0+r*dx[:,None],y0+r*dy[:,None]); bad=~g; any_=bad.any(1); f=np.where(any_,bad.argmax(1),m-1); i=np.arange(len(d)); l=r[i,np.maximum(f-1,0)]; h=r[i,f]
        for _ in range(6): c=(l+h)/2; q=kr(k,x0+c*dx,y0+c*dy); l=np.where(q,c,l); h=np.where(q,h,c)
        return np.where(any_,(l+h)/2,hi)
    with ThreadPoolExecutor(8) as ex: return np.min(list(ex.map(one,range(nv))),0).astype(float)
def photo_n(X,N,I): # наклон в точках поверхности: среднее по снимкам, где точка видна
    s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(X.astype('f4')),o3d.core.Tensor(I.astype('u4')))
    def one(k):
        c=N@V[k]; g=np.where(c>.25)[0]; q=np.zeros(len(X)); n=np.zeros((len(X),3))
        r=s.cast_rays(o3d.core.Tensor(np.concatenate([X[g]+N[g]*.0012+V[k]*.0008,np.repeat(V[k][None],len(g),0)],1).astype('f4')))['t_hit'].numpy(); g=g[~np.isfinite(r)]
        x,y=pix(X[g],k); i0,j0=np.floor(y).astype(int),np.floor(x).astype(int); ok=(i0>=0)&(i0<H-1)&(j0>=0)&(j0<W-1); g,x,y,i0,j0=g[ok],x[ok],y[ok],i0[ok],j0[ok]; fy,fx=y-i0,x-j0; p=0; good=np.ones(len(g),bool)
        for di,dj,w in ((0,0,(1-fy)*(1-fx)),(0,1,(1-fy)*fx),(1,0,fy*(1-fx)),(1,1,fy*fx)): p=p+IM[k][i0+di,j0+dj]*w[:,None]; good&=mask[k][i0+di,j0+dj]&~ins[k][i0+di,j0+dj]
        e=(p/255-.5)/.4; l=np.linalg.norm(e,axis=1); good&=(l>.8)&(l<1.15); g=g[good]; e=e[good]/l[good][:,None]; n[g]=e[:,:1]*Rt[k]+e[:,1:2]*Up[k]+e[:,2:]*V[k]; q[g]=np.clip(e[:,2],0,1)**3; return n.astype('f4'),q.astype('f4')
    with ThreadPoolExecutor(6) as ex: Z=list(ex.map(one,range(nv)))
    A=np.stack([z[0] for z in Z]); Wt=np.stack([z[1] for z in Z]); w=Wt
    for _ in range(3): m=(A*w[...,None]).sum(0); m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9; w=Wt*np.exp(-((1-(A*m[None]).sum(2))/.02)) # снимки, где точку заслонило плечо, отпадают сами
    return m,w.sum(0)
def solve(u0,uh,n,w,d,T,F,nt,nf,I,lam,zg=None):
    N=nt*nf; id=np.arange(N).reshape(nf,nt); dt=np.stack([np.cos(T)*np.cos(F),0*T,-np.sin(T)*np.cos(F)],-1).reshape(-1,3); df=np.stack([-np.sin(T)*np.sin(F),np.cos(F),-np.cos(T)*np.sin(F)],-1).reshape(-1,3); dd=d.reshape(-1,3); ne=w<.02 if zg is not None else np.zeros(N,bool)
    if zg is not None: n=np.where(ne[:,None],nrm(C0+dd*np.exp(zg)[:,None],I),n)
    nd=(n*dd).sum(1); c=np.maximum(nd,.12)
    gt=-(n*dt).sum(1)/c; gf=-(n*df).sum(1)/c; q=np.where(ne,.05,np.clip(w,0,3))*np.clip(nd,0,1)**1.5; ht,hf=2*np.pi/nt,(F1-F0)/(nf-1); Y=C0[1]+np.exp(u0)*dd[:,1]
    nh=nrm(C0+dd*np.exp(uh)[:,None],I); an=np.exp(-((1-np.clip((nh*n).sum(1),-1,1))/.004))*(w>.2)*(1. if zg is None else np.abs(uh-zg)<.03); E=[(id.ravel(),np.roll(id,-1,1).ravel(),gt,ht,1/np.maximum(np.cos(F).ravel(),.03)),(id[:-1].ravel(),id[1:].ravel(),gf,hf,np.ones(N))]; rob=[1,1]; u=u0
    for it in range(4):
        R,Cc,Vv,B=[],[],[],[]; o=0
        for z,(i,j,g,h,s) in enumerate(E): e=(g[i]+g[j])/2*h; ww=np.sqrt(np.minimum(q[i],q[j])+.004)*s[i]*(np.sqrt(nf/440)/h*.01); res=np.abs(u[j]-u[i]-e)/h; ww=ww*(1/(1+(res/.35)**2) if it else 1); r=np.arange(len(i))+o; R+=[r,r]; Cc+=[i,j]; Vv+=[-ww,ww]; B.append(e*ww); o+=len(i)
        l=lam*an+1e-4; r=np.arange(N)+o; R.append(r); Cc.append(id.ravel()); Vv.append(l); B.append(uh*l); o+=N
        if zg is not None: l=np.where(ne,.02,.003); r=np.arange(N)+o; R.append(r); Cc.append(id.ravel()); Vv.append(l); B.append(zg*l); o+=N
        tp=id[-1]; r=np.arange(nt)+o; R+=[r,r]; Cc+=[tp,np.roll(tp,-1)]; Vv+=[np.ones(nt),-np.ones(nt)]; B.append(np.zeros(nt)); o+=nt
        M=coo_matrix((np.concatenate(Vv),(np.concatenate(R),np.concatenate(Cc))),(o,N)).tocsc(); u=splu((M.T@M).tocsc()).solve(M.T@np.concatenate(B))
    return np.minimum(u,uh+.004),an
def zag(nt,nf):
    if not ZAG: return None
    from scipy.ndimage import map_coordinates; Z=np.load(ZAG)['R']; g=np.meshgrid(np.linspace(0,Z.shape[0]-1,nf),np.arange(nt)/nt*Z.shape[1],indexing='ij'); return np.log(map_coordinates(np.c_[Z,Z[:,:1]],g,order=1)).ravel()
log=[]; u=None
for nt,nf,its in ((120,147,3),(NT,NF,2)):
    T,F,d=grid(nt,nf); I=tris(nt,nf); dd=d.reshape(-1,3)
    if u is None: uh=np.log(hull(dd)); u=uh.copy() if not ZAG else np.minimum(zag(nt,nf),uh+.004); ZAG or np.savez('_s/glyba.npz',R=np.exp(uh).reshape(nf,nt)); print('глыба по силуэтам готова, с',round(time.time()-t0,1),flush=True)
    else:
        def up(q): old=q.reshape(o_); y=np.linspace(0,old.shape[0]-1,nf); xx=np.arange(nt)/nt*old.shape[1]; i=np.minimum(y.astype(int),old.shape[0]-2); fy=(y-i)[:,None]; j=xx.astype(int); fx=xx-j; g=lambda q:old[q][:,j]*(1-fx)+old[q][:,(j+1)%old.shape[1]]*fx; return (g(i)*(1-fy)+g(i+1)*fy).ravel()
        u=up(u); uh=np.log(hull(dd,np.exp(up(uh)).astype('f4'))); print('глыба уточнена, с',round(time.time()-t0,1),flush=True)
    for it in range(its):
        X=C0+dd*np.exp(u)[:,None]; n,w=NM=photo_n(X,nrm(X,I),I); un,an=solve(u,uh,n,w,d,T,F,nt,nf,I,.02,zag(nt,nf)); mv=np.abs(np.exp(un)-np.exp(u)).reshape(nf,nt)[nf//4:]*1000; u=un; print(nt,'x',nf,'шаг',it+1,'сдвиг мм: среднее %.2f, 95%% %.2f'%(mv.mean(),np.percentile(mv,95)),'| держат силуэт %d%%'%round(100*(an>.5).mean()),'| с',round(time.time()-t0,1),flush=True)
    o_=(nf,nt)
R=np.exp(u).reshape(NF,NT); np.savez(sys.argv[3],R=R,N=NM[0].reshape(NF,NT,3).astype('f4'),W=NM[1].reshape(NF,NT).astype('f4'),T=T[0],F=F[:,0]); print('готово, с',round(time.time()-t0,1))
