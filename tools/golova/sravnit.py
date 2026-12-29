# Экзамен: своя голова против готовой модели, мм. Только здесь модель и открывается. python -X utf8 sravnit.py hero.glb своя.npz [ещё.npz]
import sys,os,numpy as np,open3d as o3d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb; from srezy import scene,dirs,C0,FS,TH
j,acc=glb(sys.argv[1]); m=j['meshes'][0]['primitives'][0]; P=acc(m['attributes']['POSITION']); I=acc(m['indices']).reshape(-1,3).astype(int); I=I[((P[I][:,:,1]>1.57)&(abs(P[I][:,:,0])<.17)).all(1)]; s=scene(P,I)
for f in sys.argv[2:]:
    z=np.load(f); R=z['R']; T,F=np.meshgrid(np.arange(R.shape[1])/R.shape[1]*2*np.pi,np.linspace(FS[0],FS[-1],R.shape[0])); X=C0+dirs(T,F)*R[...,None]; r=s.compute_closest_points(o3d.core.Tensor(X.reshape(-1,3).astype('f4'))); D=np.linalg.norm(r['points'].numpy()-X.reshape(-1,3),axis=1).reshape(T.shape)*1000; w=np.cos(F); ok=(X[...,1]>1.612+.026*np.clip(.5-np.cos(T),0,1.5)/1.5); face=ok&(np.cos(T)>.5)&(X[...,1]>1.625)&(X[...,1]<1.84)
    neck=(X[...,1]<1.655)&(np.cos(T)<.62)|((X[...,1]<1.625)&(X[...,2]<.075)); q=lambda k:'медиана %.2f, 95%% %.2f, макс %.2f'%tuple(np.percentile(D[k],[50,95,100])); i=np.unravel_index(np.argmax(np.where(ok&~neck,D,0)),D.shape); print(os.path.basename(f),'| голова без шеи:',q(ok&~neck),'| шея:',q(ok&neck),'| лицо:',q(face),'| хуже всего: угол %d, высота %.3f'%(np.degrees(T[i]),X[i][1])); np.save(f[:-4]+'_err.npy',D)
