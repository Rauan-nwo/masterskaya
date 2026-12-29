# Живые люди для учёбы: случайные лица по сканам ICT-FaceKit -> те же размеры и место, уши сняты; контуры и точная форма. python -X utf8 merki_lyudi.py куда lyudi.npz ICT/FaceXModel сколько
import sys,json,os,numpy as np,open3d as o3d
from PIL import Image; from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import splu
out,ly,ict,cnt=sys.argv[1:5]; Z=np.load(ly); N,D=Z['N'],Z['D']; print('сдвиг одного направления, мм/10:',round(float(np.linalg.norm(D[0]-N,axis=1).max()),2),round(float(np.linalg.norm(D[0],axis=1).max()),2))
if np.abs(D[0]).max()>5: D=D-N
C0=np.array([0,1.700,.022]); TOP,HH=1.900,.286; NT,NF=180,220; LM=dict(ch=966,tip=4857,base=2075,wl=1140,wr=3360-0,mu=0)
L=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
Q=[]
for l in open(f'{ict}/generic_neutral_mesh.obj'):
    if l[:2]=='f ': q=[int(x.split('/')[0])-1 for x in l.split()[1:]]; Q+=[[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
Q=np.array(Q); Q=Q[(Q<11248).all(1)]; T,F=np.meshgrid(np.arange(NT)/NT*2*np.pi,np.linspace(-1.43,np.pi/2,NF)); d=np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1); tt=np.where(T>np.pi,T-2*np.pi,T)
id=np.arange(NT*NF).reshape(NF,NT); n=NT*NF; r,c,v=[],[],[]; ct=1/np.maximum(np.cos(F),.12)**2/(2*np.pi/NT)**2; cf=0*F+1/((np.pi/2+1.43)/(NF-1))**2
for nb,w in ((np.roll(id,1,1),ct),(np.roll(id,-1,1),ct),(np.vstack([id[:1],id[:-1]]),cf),(np.vstack([id[1:],np.roll(id[-1:],NT//2,1)]),cf)): r+=[id.ravel(),id.ravel()]; c+=[nb.ravel(),id.ravel()]; v+=[w.ravel(),-w.ravel()]
LL=coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),(n,n)).tocsr(); BB=(LL.T@diags(np.maximum(np.cos(F),.05).ravel())@LL)*1e-6; mir=(-np.arange(NT))%NT
id_=np.concatenate([np.stack([id[:-1],np.roll(id,-1,1)[:-1],np.roll(id,-1,1)[1:]],-1).reshape(-1,3),np.stack([id[:-1],np.roll(id,-1,1)[1:],id[1:]],-1).reshape(-1,3)])
VI=[[0,0],[40,0],[90,0],[270,0],[320,0]]; S=.17; C=np.array([0,1.735,.010]); H=640; rng=np.random.default_rng(7)
for q_ in range(int(cnt)):
    X=N+np.tensordot(rng.normal(size=len(D))*.9,D,1); lm=X[L]; top=X[:,1].max(); k=HH/(top-lm[8,1]); X=X*k; X[:,0]-=lm[8,0]*0; X[:,1]+=TOP-top*k; a=X[(abs(X[:,1]-1.80)<.006)&(abs(X[:,0])<.03),2]; X[:,2]+=.0105-(a.max()+a.min())/2; lm=X[L]; y=lambda i:float((TOP-np.mean(lm[i],0)[1])/HH)
    s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(X.astype('f4')),o3d.core.Tensor(Q.astype('u4'))); R=.35-s.cast_rays(o3d.core.Tensor(np.concatenate([C0+d*.35,-d],-1).astype('f4')))['t_hit'].numpy(); ear=(np.abs(tt)>1.12)&(np.abs(tt)<2.55)&(F>-.62)&(F<.42); bad=~np.isfinite(R)|(R<.03)|ear; R[~np.isfinite(R)]=.09; R=splu((BB+diags(np.where(bad.ravel(),1e-6,300.))).tocsc()).solve(np.where(bad.ravel(),1e-6,300.)*R.ravel()).reshape(NF,NT); R=(R+R[:,mir])/2; P=C0+d*R[...,None]; name=f'L{q_+1}'
    json.dump(dict(глаза=y([36,39,42,45]),кончик=y([30]),низ_носа=y([33]),губа_верх=y([50,52]),рот=y([62,66]),губа_низ=y([57]),крыло=float(abs(lm[31,0]-lm[35,0])/2/HH),рот_пол=float(abs(lm[48,0]-lm[54,0])/2/HH)),open(f'{out}/{name}.json','w',encoding='utf8'),ensure_ascii=False); np.savez(f'{out}/{name}_tochno.npz',R=R); os.makedirs(f'{out}/{name}',exist_ok=True)
    s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(P.reshape(-1,3).astype('f4')),o3d.core.Tensor(id_.astype('u4')))
    for q,(a,_) in enumerate(VI):
        a=np.radians(a); v_=np.array([np.sin(a),0,np.cos(a)]); r_=np.array([np.cos(a),0,-np.sin(a)]); u=(np.arange(H)+.5)/H*2-1; x,yy=np.meshgrid(u,-u); O=C+(x[...,None]*r_+yy[...,None]*np.array([0,1,0]))*S+v_; h=np.isfinite(s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(-v_,O.shape)],-1).astype('f4')))['t_hit'].numpy())&(O[...,1]>1.585); Image.fromarray(np.repeat((h*255).astype('u1')[...,None],3,2)).save(f'{out}/{name}/{q:04d}.png')
    print(name,json.load(open(f'{out}/{name}.json',encoding='utf8')))
