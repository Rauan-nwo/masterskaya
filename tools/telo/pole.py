# Тело из "полей": каждая часть - функция расстояния до поверхности (минус внутри, метры). Здесь кирпичики, сетка по полю и ленты.
import numpy as np
F=np.float32
def tab(T,k,s): T=np.asarray(T,float); return np.interp(s,T[:,0],T[:,k])
def plavno(T,n=400): # таблица -> гладкая кривая без выбросов (монотонный кубик)
    from scipy.interpolate import PchipInterpolator as Pch
    T=np.asarray(T,float); x=np.linspace(T[0,0],T[-1,0],n); return np.c_[x,Pch(T[:,0],T[:,1:])(x)]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def splav(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def srez(a,b,k): return -splav(-a,-b,k)
def stolb(u,v,ru,rv,n=2.): # сечение: эллипс (n=2) или скруглённый прямоугольник (n>2); ru, rv могут зависеть от точки
    a=np.abs(u)/ru; b=np.abs(v)/rv; l=(a**n+b**n)**(1/n)+1e-9; g=l**(1-n)*np.sqrt((a**(n-1)/ru)**2+(b**(n-1)/rv)**2)+1e-9
    m=np.minimum(ru,rv); return np.where(l<.35,(l-1)*m*.9,(l-1)/np.maximum(g,1/np.maximum(ru,rv)))
def otrezok(P,a,b): a=np.asarray(a,float); b=np.asarray(b,float); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1),t
def kapsula(P,a,b,ra,rb): d,t=otrezok(P,a,b); return d-(ra+(rb-ra)*t)
def yashchik(Q,h,r): q=np.abs(Q)-(np.asarray(h,float)-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def disk(Q,R,h,r): q=np.stack([np.hypot(Q[...,0],Q[...,1])-(R-r),np.abs(Q[...,2])-(h-r)],-1); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def ramka(Q,w,h,t,g,r): return srez(yashchik(Q,(w/2,h/2,g/2),r),-yashchik(Q,(w/2-t,h/2-t,1.),r*.8),.0012) # металлическая рамка пряжки
def osi(c,x,y): # свои оси: x вдоль, y вверх, z наружу
    x=np.asarray(x,float); x/=np.linalg.norm(x); y=np.asarray(y,float); y=y-x*(y@x); y/=np.linalg.norm(y); M=np.stack([x,y,np.cross(x,y)],1); c=np.asarray(c,float); return c,M
def v_osi(P,o): return (P-o[0])@o[1]
def skladka(P,A,B,glub,shir): # складка: борозда по отрезку, к концам сходит на нет
    d,t=otrezok(P,A,B); return glub*np.exp(-(d/shir)**2)*np.sin(np.pi*np.clip(t,.02,.98))**.6
def grad(f,P,e=.0008): o=np.eye(3)*e; return np.stack([f(P+o[i])-f(P-o[i]) for i in range(3)],-1)/(2*e)
import threading; OCHERED=threading.Lock()
def setka(f,lo,hi,h,cel=None,tochno=3,blok=8): # поверхность f=0: сначала крупно ищем, где она, потом мелко
    lo=np.asarray(lo,float); hi=np.asarray(hi,float); n=np.ceil((hi-lo)/h/blok).astype(int)*blok; H=h*blok; nb=n//blok
    c=np.stack(np.meshgrid(*[lo[i]+(np.arange(nb[i])+.5)*H for i in range(3)],indexing='ij'),-1); near=np.abs(f(c.reshape(-1,3))).reshape(nb)<H*1.35+.012
    D=np.full(n+1,1.,F); m=np.zeros(n+1,bool)
    for i in np.ndindex(2,2,2): pass
    k=np.repeat(np.repeat(np.repeat(near,blok,0),blok,1),blok,2); m[:-1,:-1,:-1]=k; m[1:,:-1,:-1]|=k; m[:-1,1:,:-1]|=k; m[:-1,:-1,1:]|=k; m[1:,1:,:-1]|=k; m[1:,:-1,1:]|=k; m[:-1,1:,1:]|=k; m[1:,1:,1:]|=k
    I=np.argwhere(m); val=np.empty(len(I),F)
    for a in range(0,len(I),400000): val[a:a+400000]=f(lo+I[a:a+400000]*h)
    D[m]=val; ok=np.zeros(n,bool); ok[...]=k; S=D<0
    acc=np.zeros(tuple(n)+(3,)); cnt=np.zeros(n); E=[]
    for ax in range(3):
        a=[slice(None)]*3; b=[slice(None)]*3; a[ax]=slice(0,-1); b[ax]=slice(1,None); da,db=D[tuple(a)],D[tuple(b)]; cr=(S[tuple(a)]!=S[tuple(b)])&m[tuple(a)]&m[tuple(b)]; w=np.argwhere(cr); ta=da[cr]/(da[cr]-db[cr]); E.append((w,S[tuple(a)][cr]))
        pt=w.astype(float); pt[:,ax]+=ta; o=[i for i in range(3) if i!=ax]
        for p in (0,1):
            for q in (0,1):
                cc=w.copy(); cc[:,o[0]]-=p; cc[:,o[1]]-=q; g=((cc>=0)&(cc<n)).all(1); np.add.at(acc,tuple(cc[g].T),pt[g]); np.add.at(cnt,tuple(cc[g].T),1)
    C=np.argwhere(cnt>0); idx=-np.ones(n,int); idx[tuple(C.T)]=np.arange(len(C)); V=lo+acc[tuple(C.T)]/cnt[tuple(C.T)][:,None]*h; T=[]
    for ax,(w,neg) in enumerate(E):
        o=[(ax+1)%3,(ax+2)%3]; g=(w[:,o]>0).all(1)&(w[:,o]<n[o]).all(1); w=w[g]; neg=neg[g]; q=[]
        for p,r in ((0,0),(1,0),(1,1),(0,1)): cc=w.copy(); cc[:,o[0]]-=p; cc[:,o[1]]-=r; q.append(idx[tuple(cc.T)])
        q=np.stack(q,1); q[~neg]=q[~neg][:,::-1]; T+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    T=np.concatenate(T); T=T[(T>=0).all(1)]; V=pritianut(f,V,tochno)
    if cel and len(T)>cel:
        import fast_simplification as fs
        V0,n0=V,len(T)
        with OCHERED: V,T=fs.simplify(V0.astype(F),T.astype(np.int32),target_reduction=1-cel/n0,agg=3) # у неё общая память: в потоках по одному, иначе часть получает чужую сетку
        if len(T)>cel*1.05 or np.abs(np.r_[V.min(0)-V0.min(0),V.max(0)-V0.max(0)]).max()>3*h: raise RuntimeError(f'упрощение испортило часть: {len(T)} тр. вместо {cel}, было {V0.min(0)} {V0.max(0)}, стало {V.min(0)} {V.max(0)}')
        V=pritianut(f,V.astype(float),2)
    V=razglad(f,V,T); N=grad(f,V,min(.002,h*.6)); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); 
    if (fn*N[T[:,0]]).sum()<0: T=T[:,::-1]
    return V,N,T
def razglad(f,V,T,n=5): # точки разъезжаются равномерно вдоль поверхности: края ровные, без зубцов
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.r_[E,E[:,::-1]]; c=np.bincount(E[:,0],minlength=len(V))[:,None]+1e-9
    for _ in range(n): m=np.stack([np.bincount(E[:,0],V[E[:,1],i],len(V)) for i in range(3)],1)/c; g=grad(f,V); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; d=m-V; V=pritianut(f,V+.6*(d-g*(d*g).sum(1,keepdims=True)*.75),1)
    return pritianut(f,V,2)
def pritianut(f,V,k): # вершины точно на поверхность; шаг ограничен, чтобы на острых краях не выстрелить
    for _ in range(k): g=grad(f,V); d=f(V); s=g*(d/np.maximum((g*g).sum(1),.15))[:,None]; l=np.linalg.norm(s,axis=1,keepdims=True); V=V-s*np.minimum(1,.004/np.maximum(l,1e-9))
    return V
def lenta(P,N,w,th,shag=5): # плоский ремень вдоль точек P с наружной нормалью N: скруглённое сечение, закрытые концы
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=N-T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); B=np.cross(T,N); a=w/2; b=th/2; r=b*.9
    c=[]
    for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for d in (0,45,90): t=np.deg2rad(a0+d); c.append((sx*(a-r)+r*np.cos(t),sy*(b-r)+r*np.sin(t),np.cos(t),np.sin(t)))
    c=np.array(c); m=len(c); n=len(P); V=(P[:,None]+B[:,None]*c[None,:,0,None]+N[:,None]*c[None,:,1,None]).reshape(-1,3); Nn=(B[:,None]*c[None,:,2,None]+N[:,None]*c[None,:,3,None]).reshape(-1,3); t=[]
    for i in range(n-1):
        for j in range(m): k=(j+1)%m; t+=[(i*m+j,i*m+k,(i+1)*m+j),(i*m+k,(i+1)*m+k,(i+1)*m+j)]
    for e,s in ((0,1),(n-1,-1)):
        q=len(V); V=np.r_[V,P[e:e+1]]; Nn=np.r_[Nn,-T[e:e+1]*s]
        for j in range(m): k=(j+1)%m; t.append((q,e*m+k,e*m+j) if s>0 else (q,e*m+j,e*m+k))
    t=np.array(t); fn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]); 
    if (fn*Nn[t[:,0]]).sum()<0: t=t[:,::-1]
    return V,Nn,t
def setka_tochki(f,G,h,blok=8): # большая поверхность мелкой сеткой: считаем только кубики возле известных точек поверхности G, память не нужна на всю коробку
    lo=G.min(0)-blok*h*2; H=h*blok; q=(G-lo)/H; nb=np.ceil(q.max(0)).astype(np.int64)+2; K=lambda i:(i[...,0]*nb[1]+i[...,1])*nb[2]+i[...,2]
    b=np.unique(np.concatenate([np.unique(K(np.floor(q+(np.array(d)-1)*.22).astype(np.int64))) for d in np.ndindex(3,3,3)])); B=np.stack([b//(nb[1]*nb[2]),b//nb[2]%nb[1],b%nb[2]],1); n=blok+1
    L=np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij'),-1).reshape(-1,3); D=f(lo+((B[:,None]*blok+L[None]).reshape(-1,3))*h).reshape(-1,n,n,n).astype(F); S=D<0; nc=nb*blok; C=lambda i:(i[...,0]*nc[1]+i[...,1])*nc[2]+i[...,2]; key,pts,kv=[],[],[]
    for ax in range(3):
        a=[slice(0,blok)]*4; a[0]=slice(None); c=list(a); c[ax+1]=slice(1,None); a,c=tuple(a),tuple(c); w=np.argwhere(S[a]!=S[c]); da,db=D[a][tuple(w.T)],D[c][tuple(w.T)]; neg=S[a][tuple(w.T)]; g=B[w[:,0]]*blok+w[:,1:]; p=g.astype(float); p[:,ax]+=da/(da-db); o=[(ax+1)%3,(ax+2)%3]; r=[]
        for u,v in ((0,0),(1,0),(1,1),(0,1)): k=g.copy(); k[:,o[0]]-=u; k[:,o[1]]-=v; r.append(C(k)); key.append(r[-1]); pts.append(p)
        r=np.stack(r,1); r[~neg]=r[~neg][:,::-1]; kv.append(r)
    u,j=np.unique(np.concatenate(key),return_inverse=True); p=np.concatenate(pts); n_=np.bincount(j); V=lo+np.stack([np.bincount(j,p[:,i]) for i in range(3)],1)/n_[:,None]*h; kv=np.searchsorted(u,np.concatenate(kv)); return V,np.concatenate([kv[:,[0,1,2]],kv[:,[0,2,3]]])
def uprostit(V,T,cel): import fast_simplification as fs; V,T=fs.simplify(V.astype('f4'),T.astype(np.int32),target_reduction=1-cel/len(T),agg=3); return V.astype(float),T
def sosedi(T,n): # средняя точка соседей
    import scipy.sparse as sp; E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float); return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def normali(V,T): fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.stack([np.bincount(T.ravel(),np.repeat(fn[:,i],3),len(V)) for i in range(3)],1); return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-15)
