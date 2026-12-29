# Собранной форме - место на листе рисунка, скелет и веса; рядом гладкая форма без мышц для ползунка. python -X utf8 razvesit.py <telo.npz> <mery.npz> <hero.glb> <куда shablon.npz>
import sys,time,json; import numpy as np,open3d as o3d; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',2)[0]+'/golova'); from glb import glb; from chast import zagruzit; from karta import *; from pole import sosedi
t0=time.time(); E=np.load(sys.argv[1]); V,N,T=E['V'].astype(float),E['N'].astype(float),E['T'].astype(np.int64); L=zagruzit(sys.argv[2]); M,_=plan(L); PARA=[n for n in L if n not in('tors','nogaL','nogaR')]; im=list(L); n=len(V)
# какая часть смотрит на точку прямее всех - та и хранит её рисунок
ball=np.full((n,len(im)),-9.,'f4'); UT=np.zeros((n,len(im),2)); m=V*[-1,1,1]; m[V[:,0]>=0]=V[V[:,0]>=0]; mN=N*[-1,1,1]; mN[V[:,0]>=0]=N[V[:,0]>=0]
for i,k in enumerate(im):
    c=L[k]; P,Nn=(m,mN) if k in PARA else (V,N); u,t,r,sn=c.koord(P); f=np.maximum(r-c.iz(c.R,u,t),sn); ob=c.iz(c.obrez.astype(float),u,t); q=(P-c.o)@c.M.T; z=np.clip(q[:,2],c.S[0],c.S[-1]); d=q-np.c_[np.interp(z,c.S,c.A[:,0]),np.interp(z,c.S,c.A[:,1]),z]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; b=(d@c.M*Nn).sum(1); ball[:,i]=np.where((abs(f)<.0012)&(ob<.02),b+.25,np.where(ob<.02,b-60*np.abs(f)-.5,-5-abs(f))); UT[:,i]=np.c_[u,t]
W=sosedi(T,n); b=ball.copy()
for _ in range(12): b=.4*b+.6*(W@b) # границы частей ровные, без островков
kt=b[T].sum(1).argmax(1); w=np.zeros((len(T),3,2)); 
for i,k in enumerate(im):
    j=np.where(kt==i)[0]
    if len(j): tt=UT[T[j],i]; t=tt[...,1]; t0_=np.arctan2(np.sin(t).sum(1),np.cos(t).sum(1))%TAU; t=t0_[:,None]+(t-t0_[:,None]+np.pi)%TAU-np.pi; x,y=na_list(L[k],M[k],tt[...,0],t); w[j]=np.stack([x,y],-1)
key=np.round(np.c_[T.reshape(-1,1),np.repeat(kt,3),w.reshape(-1,2)],2); _,a,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); v0=T.reshape(-1)[a]; uv=w.reshape(-1,2)[a]; F=inv.reshape(-1,3); print('частей на листе',len(np.unique(kt)),'точек',n,'->',len(v0))
# скелет и веса готового героя: ближайшая точка
j,acc=glb(sys.argv[3]); p=j['meshes'][0]['primitives'][0]; a_=p['attributes']; VR=acc(a_['POSITION']).astype('f4'); IR=acc(p['indices']).reshape(-1,3).astype('u4'); JR=acc(a_['JOINTS_0']).astype(int); WR=acc(a_['WEIGHTS_0']).astype(float); WR/=WR.sum(1,keepdims=True); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(VR),o3d.core.Tensor(IR)); q=s.compute_closest_points(o3d.core.Tensor(V.astype('f4'))); tr=IR[q['primitive_ids'].numpy()]; bb=q['primitive_uvs'].numpy(); bb=np.c_[1-bb.sum(1),bb]; nj=len(j['skins'][0]['joints']); D=np.zeros((n,nj))
for a in range(3):
    for c in range(4): np.add.at(D,(np.arange(n),JR[tr[:,a],c]),bb[:,a]*WR[tr[:,a],c])
for _ in range(4): D=.5*D+.5*(W@D)
G=D.copy()
for _ in range(14): G=.45*G+.55*(W@G) # для ползунков: растяжка между костями без складок
kosti=[dict(imya=j['nodes'][i]['name'],T=j['nodes'][i]['translation'],R=j['nodes'][i]['rotation']) for i in j['skins'][0]['joints']]; ro={ch:i for i in j['skins'][0]['joints'] for ch in j['nodes'][i].get('children',[])}; sp=j['skins'][0]['joints']
for i,k in zip(sp,kosti): k['ot']=sp.index(ro[i]) if i in ro else -1
# гладкая форма: мышцы убраны, кисти, стопы, штаны и шея как были
kozha=((V[:,1]>1.125)&(V[:,1]<1.56)|(np.abs(V[:,0])>.17)&(V[:,1]>1.2)).astype(float)*(np.abs(V[:,0])<.70)
for _ in range(25): kozha=.5*kozha+.5*(W@kozha)
kozha=np.clip(kozha*1.6-.5,0,1)[:,None]; H=V.copy()
for _ in range(260): H=H+kozha*.8*(W@H-H); 
np.savez_compressed(sys.argv[4],P=V.astype('f4'),N=N.astype('f4'),H=H.astype('f4'),v0=v0.astype('u4'),uv=(uv/np.array(plan(L)[1])).astype('f4'),F=F.astype('u4'),D=D.astype('f4'),G=G.astype('f4'),kosti=json.dumps(kosti),kt=kt.astype('u1')); print('сглажено мышц, мм: среднее',(np.linalg.norm(H-V,axis=1)*1000)[kozha[:,0]>.9].mean().round(1),f'{time.time()-t0:.1f} с')
