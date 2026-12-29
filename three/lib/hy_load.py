# Модель Hunyuan -> числа: точки, грани, развёртка, картинка. Рост H метров, лицом к +Z, стопы на нуле. Швы развёртки сшиты в W (weld)
import numpy as np,trimesh,scipy.sparse as sp,io
def load(path,H=1.90):
    s=trimesh.load(path,force='scene',process=False); gs=list(s.geometry.values()); m=max(gs,key=lambda q:len(q.faces)); T=s.graph.get(s.graph.nodes_geometry[0])[0] if len(gs)==1 else np.eye(4)
    V=np.asarray(m.vertices,float); V=V@T[:3,:3].T+T[:3,3]; F=np.asarray(m.faces,'i8'); uv=np.asarray(m.visual.uv,float) if getattr(m.visual,'uv',None) is not None else None
    mt=m.visual.material; im=getattr(mt,'baseColorTexture',None) or getattr(mt,'image',None)
    lo,hi=V.min(0),V.max(0); k=H/(hi[1]-lo[1]); V=(V-np.array([(lo[0]+hi[0])/2,lo[1],0]))*k; print('точек',len(V),'граней',len(F),'мешей',len(gs),'габарит',(V.max(0)-V.min(0)).round(3),'картинка',getattr(im,'size',None)); return V,F,uv,im
def weld(V,F):
    _,first,w=np.unique(np.round(V,6),axis=0,return_index=True,return_inverse=True); w=w.ravel(); T=w[F]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; return first,w,T
def graph(T,n):
    e=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); d=np.maximum(np.asarray(A.sum(1)).ravel(),1); return A,sp.diags(1/d)@A
def normals(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P)
    for k in range(3): 
        for c in range(3): N[:,c]+=np.bincount(T[:,k],f[:,c],len(P))
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def color(uv,im):
    a=np.asarray(im.convert('RGB')); h,w=a.shape[:2]; return a[np.clip(((1-uv[:,1]%1)*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)]
# простой просмотр: az - поворот, cx,cy - центр, h - высота окна в метрах
def view(P,N,F,C,az,cx,cy,h,W,H,lit=.55,el=0):
    a=np.radians(az); R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]); b=np.radians(el); R=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])@R; Q=P@R.T; M=N@R.T; s=H/h; x=(Q[:,0]-cx)*s+W/2; y=H/2-(Q[:,1]-cy)*s
    e=np.sqrt(np.median(np.maximum((x[F[:,1]]-x[F[:,0]])**2+(y[F[:,1]]-y[F[:,0]])**2,(x[F[:,2]]-x[F[:,0]])**2+(y[F[:,2]]-y[F[:,0]])**2))); n=int(np.clip(np.ceil(e*1.6),1,9)); k=(M[F].mean(1)[:,2]>-.2)&(x[F].max(1)>0)&(x[F].min(1)<W)&(y[F].max(1)>0)&(y[F].min(1)<H); F=F[k]; X=[];Y=[];Z=[];K=[]
    for i in range(n+1):
        for j in range(n+1-i):
            u,v=i/n,j/n; w=1-u-v; f=lambda A:A[F[:,0]]*u+A[F[:,1]]*v+A[F[:,2]]*w; X.append(f(x));Y.append(f(y));Z.append(f(Q[:,2])); q=f(M); q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; K.append(f(C.astype(float))*(1-lit+lit*np.clip(q@np.array([-.45,.55,.70]),0,1))[:,None])
    X,Y,Z,K=np.concatenate(X).round().astype(int),np.concatenate(Y).round().astype(int),np.concatenate(Z),np.concatenate(K); k=(X>=0)&(X<W)&(Y>=0)&(Y<H); X,Y,Z,K=X[k],Y[k],Z[k],K[k]; o=np.argsort(Z); im=np.full((H,W,3),90,'u1'); im[Y[o],X[o]]=np.clip(K[o],0,255).astype('u1'); return im
