# Ровный круг походки из записи: python -X utf8 tools/motion/krug.py вход.json выход.json [--vyshe .02] [--naklon -4] [--golova 6] [--ruki 0] [--krugov 4]
# вход - наша запись (tools/motion/pack.py) или точки суставов живого человека (three/lib/bvh_walk.py). Средний шаг из всех шагов записи, левая и правая нога одинаковы, конец совпадает с началом.
# --vyshe: поднять таз, м (ноги прямее); --naklon: довернуть корпус, градусы, минус - назад; --golova: поднять взгляд, градусы; --ruki: опустить плечи к телу, градусы; --kist: пальцы, 0 раскрыты, 1 кулак
import sys,json,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pohodka import fk,PAR
a=sys.argv; opt=lambda k,d:float(a[a.index('--'+k)+1]) if '--'+k in a else d
KEEP='Hips Spine1 Spine2 Chest Neck1 Neck2 Head LeftShoulder LeftArm LeftForeArm LeftHand RightShoulder RightArm RightForeArm RightHand LeftLeg LeftShin LeftFoot LeftToeBase RightLeg RightShin RightFoot RightToeBase'.split()
un=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def qmul(p,q):
    v,w,u,s=p[...,:3],p[...,3:],q[...,:3],q[...,3:];return np.concatenate([w*u+s*v+np.cross(v,u),w*s-(v*u).sum(-1,keepdims=True)],-1)
def osq(ax,g):h=np.radians(np.asarray(g,float))/2;ax=np.asarray(ax,float);return np.concatenate([np.sin(h)[...,None]*ax,np.cos(h)[...,None]],-1)
def mq(m): # матрицы -> кватернионы
    from numpy import sqrt,maximum as mx
    w=sqrt(mx(1e-12,1+m[...,0,0]+m[...,1,1]+m[...,2,2]))/2;x=sqrt(mx(0,1+m[...,0,0]-m[...,1,1]-m[...,2,2]))/2;y=sqrt(mx(0,1-m[...,0,0]+m[...,1,1]-m[...,2,2]))/2;z=sqrt(mx(0,1-m[...,0,0]-m[...,1,1]+m[...,2,2]))/2
    x=np.copysign(x,m[...,2,1]-m[...,1,2]);y=np.copysign(y,m[...,0,2]-m[...,2,0]);z=np.copysign(z,m[...,1,0]-m[...,0,1]);return un(np.stack([x,y,z,w],-1))
def bas(x,h):x=un(x);z=un(np.cross(x,h));return np.stack([x,np.cross(z,x),z],-1) # столбцы: кость, ось сгиба, третья
nepr=lambda q:np.concatenate([q[:1],q[1:]*np.cumprod(np.where((q[1:]*q[:-1]).sum(-1,keepdims=True)<0,-1.,1.),0)]) # без скачков знака
per=lambda x,s:sum(np.roll(x,k,0)*w for k,w in zip(range(-9,10),(lambda g:g/g.sum())(np.exp(-np.arange(-9,10)**2/(2*s*s)))))
j=json.load(open(a[1]));zerk=[k.replace('Left','#').replace('Right','Left').replace('#','Right') for k in KEEP]
if 'step' in j: # ---------- точки живого человека, один круг
    X={k:np.array(v) for k,v in j['j'].items()};n=j['n'];T=j['T'];D=j['step'];hf=n//2;LR=lambda k:k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in 'LR' and len(k)==2 else k
    sg=np.sign((X['hL']-X['hR'])[:,0].mean());M=lambda v:v*[-1,1,1] # слева у нас +x
    if sg<0:X={k:M(v) for k,v in X.items()} # запись зеркальная
    idx=(np.arange(n)*1.0+n/2)%n;sh=lambda v:np.stack([np.interp(idx,np.arange(n+1),np.r_[v[:,c],v[:1,c]]) for c in range(3)],-1)
    X={k:(X[k]+M(sh(X[LR(k)])))/2 for k in X}
    N=round(T*60);sm=lambda v:np.stack([np.interp(np.arange(N)*n/N,np.arange(n+1),np.r_[v[:,c],v[:1,c]]) for c in range(3)],-1);X={k:sm(v) for k,v in X.items()}
    ln=lambda p,q:np.linalg.norm(X[p]-X[q],axis=1).mean();lb,lg=ln('hL','kL'),ln('kL','aL');ar,fr=ln('sL','eL'),ln('eL','wL');W=ln('hL','hR')/2;SW=ln('sL','sR')/2
    foot=un(X['tL']-X['aL']);v=np.linalg.norm(np.gradient(np.concatenate([X['tL']]*3)+np.outer(np.arange(3*N),[0,0,D/N]),axis=0)[N:2*N],axis=1)*N/T;va=np.linalg.norm(np.gradient(np.concatenate([X['aL']]*3)+np.outer(np.arange(3*N),[0,0,D/N]),axis=0)[N:2*N],axis=1)*N/T
    fl=(v<.25)&(va<.25);f0=un(foot[fl].mean(0));f0=un(np.array([0,f0[1],np.hypot(f0[0],f0[2])]));ha=X['aL'][fl,1].mean();lf=ln('aL','tL');print('стопа стоит плашмя',int(fl.sum()),'кадров из',N,'щиколотка',ha.round(3))
    ex,ey,ez=np.eye(3);H=lb+lg+ha;tr=ln('spine','neck');sp=ln('hips','spine');Rr={'Hips':[0,H,0]};R_=lambda k,p:Rr.__setitem__(k,list(map(float,p)))
    y=H+sp;R_('Spine1',[0,y,0]);R_('Spine2',[0,y+tr*.3,0]);R_('Chest',[0,y+tr*.6,0]);R_('Neck1',[0,y+tr,0]);R_('Neck2',[0,y+tr+.05,0]);R_('Head',[0,y+tr+.10,0])
    for S,k in(('Left',1),('Right',-1)):
        R_(S+'Shoulder',[k*.03,y+tr*.92,0]);R_(S+'Arm',[k*SW,y+tr*.92,0]);R_(S+'ForeArm',[k*(SW+ar),y+tr*.92,0]);R_(S+'Hand',[k*(SW+ar+fr),y+tr*.92,0]);R_(S+'Leg',[k*W,H,0]);R_(S+'Shin',[k*W,ha+lg,0]);R_(S+'Foot',[k*W,ha,0]);R_(S+'ToeBase',np.array([k*W,ha,0])+f0*lf)
    Q={};yaw=lambda v:np.degrees(np.arctan2(-v[:,2],v[:,0]));hx=lambda v:un(v) # v - справа налево
    def tors(lat,lean):
        lat=un(lat);up=un(np.array([0,1.,0])-lat*lat[:,1:2]);q=mq(np.stack([lat,up,np.cross(lat,up)],-1));return nepr(qmul(osq(lat,lean),q))
    ax=X['neck']-X['spine'];ln_=np.degrees(np.arctan2(ax[:,2],ax[:,1]));ln_=ln_-ln_.mean();ph=tors(X['hL']-X['hR'],np.zeros(N));pc=tors(X['sL']-X['sR'],ln_+3)
    mix=lambda p,q,u:nepr(un(p*(1-u)+q*u*np.sign((p*q).sum(-1,keepdims=True))));Q['Hips']=ph;Q['Spine1']=mix(ph,pc,.3);Q['Spine2']=mix(ph,pc,.65);Q['Chest']=pc;id_=np.tile([0,0,0,1.],(N,1));Q['Neck1']=mix(pc,id_,.5);Q['Neck2']=mix(pc,id_,.7);Q['Head']=mix(pc,id_,.88)
    for S,s,k in(('Left','L',1),('Right','R',-1)):
        Q[S+'Shoulder']=pc;u,f=un(X['e'+s]-X['s'+s]),un(X['w'+s]-X['e'+s]);h=np.cross(u,f);la=un(X['sL']-X['sR']);h=un(per(h,2)-.12*la);r=np.array([k,0,0.]);r2=np.array([0,-k,0.])
        Q[S+'Arm']=nepr(mq(bas(u,h)@bas(r,r2).T));Q[S+'ForeArm']=nepr(mq(bas(f,h)@bas(r,r2).T));Q[S+'Hand']=Q[S+'ForeArm']
        u,f=un(X['k'+s]-X['h'+s]),un(X['a'+s]-X['k'+s]);h=np.cross(f,u);la=un(X['hL']-X['hR']);h=un(per(h,2)*3+.6*-la if (h*-la).sum()>0 else per(h,2)*3+.6*la);sg_=np.sign((h*la).sum(-1).mean());h=h*sg_;d=np.array([0,-1.,0]);e=np.array([1.,0,0])
        Q[S+'Leg']=nepr(mq(bas(u,h)@bas(d,e).T));Q[S+'Shin']=nepr(mq(bas(f,h)@bas(d,e).T));t=un(X['t'+s]-X['a'+s]);h2=un(h-t*(h*t).sum(-1,keepdims=True));Q[S+'Foot']=nepr(mq(bas(t,h2)@bas(f0,e).T))
        # пальцы: в толчке лежат на полу, пока пятка поднимается, потом распрямляются
        G=X['t'+s];vt=np.linalg.norm(np.stack([per(np.roll(G[:,c],-1)-np.roll(G[:,c],1),1)/2 for c in range(3)],-1)+[0,0,D/N],axis=1)*N/T;na=per(np.clip((.9-vt)/.6,0,1)*np.clip((.07-G[:,1]+G[:,1].min())/.03,0,1),1.2);up=np.degrees(np.arctan2(-t[:,1],np.hypot(t[:,0],t[:,2]))-np.arctan2(-f0[1],f0[2]))
        fx=np.clip(up-4,0,38)*na;Q[S+'ToeBase']=nepr(qmul(osq(h2*np.sign((h2*la).sum(-1).mean()),-fx),Q[S+'Foot']))
    fps=N/T;rest=np.array([Rr[k] for k in KEEP]);Q=np.stack([Q[k] for k in KEEP],1);P0=(X['hL']+X['hR'])/2;hands=None
else: # ---------- наша запись: средний из всех ровных шагов
    I,P,R,rest=fk(j);fps0=j['fps'];n0=len(P);H=P[:,0];v=np.gradient(np.apply_along_axis(lambda c:np.convolve(np.pad(c,4,mode='edge'),np.ones(9)/9,'valid'),0,H),axis=0)*fps0;sp=np.hypot(v[:,0],v[:,2]);ok=np.where(sp>.85*np.median(sp[sp>.6*sp.max()]))[0];g0,g1=ok[0]+3,ok[-1]-3
    d=H[g1]-H[g0];w=np.degrees(-np.arctan2(d[0],d[2]));qy=osq([0,1,0],w);from pohodka import qr;P=qr(np.broadcast_to(qy,P.shape[:-1]+(4,)),P);R=qmul(np.broadcast_to(qy,R.shape),R) # лицом в +z
    X=P-P[:,:1]*[1,0,1];at=lambda A,t:(lambda i,u:A[i]*(1-u)+A[i+1]*u)(np.minimum(t.astype(int),n0-2),(t-np.minimum(t.astype(int),n0-2)).reshape((-1,)+(1,)*(A.ndim-1)));best=(9,)
    for T_ in np.arange(.42*fps0,1.5*fps0,.02*fps0/2):
        t=np.arange(g0,g1-T_);e=np.linalg.norm(at(X,t+T_)-X[t.astype(int)],axis=-1).mean() if len(t)>8 else 9;best=min(best,(e+T_*2e-5,T_))
    e2=lambda T_:np.linalg.norm(at(X,np.arange(g0,g1-T_)+T_)-X[np.arange(g0,g1-T_).astype(int)],axis=-1).mean()
    if best[1]/2>.42*fps0: # не взять ли два шага за один круг
        q=min((e2(x),x) for x in np.linspace(best[1]/2-.5,best[1]/2+.5,21))
        if q[0]<best[0]*1.5+.012:best=q
    T_=best[1];K=int((g1-g0)//T_);N=round(T_/fps0*60);fps=N/(T_/fps0);print('круг',round(T_/fps0,3),'с, кругов в записи',K,'разница поз',round(best[0]*1000,1),'мм')
    for f in range(1,n0):R[f]*=np.where((R[f]*R[f-1]).sum(-1,keepdims=True)<0,-1,1)
    t=np.arange(N+1)*T_/N;Q=0;P0=0;D=0
    for k in range(K):
        q=at(R,g0+k*T_+t);q=q*np.where((q[:1]*at(R,np.array([float(g0)]))).sum(-1,keepdims=True)<0,-1,1);Q=Q+q;h=at(P[:,0],g0+k*T_+t);D+=h[-1,2]-h[0,2];h=h-h[0]*[1,0,1]-np.arange(N+1)[:,None]/N*((h[-1]-h[0])*[0,0,1]);P0=P0+h
    D/=K;Q=un(Q/K);P0=P0/K;s=np.arange(N+1)/N;P0=(P0-s[:,None]*(P0[-1]-P0[0]))[:N];P0[:,0]-=P0[:,0].mean();P0[:,2]-=P0[:,2].mean();Q=un(Q-s[:,None,None]*(Q[-1:]-Q[:1]))[:N]
    zi=[KEEP.index(k) for k in zerk];i=(np.arange(N)+N/2)%N;pr=lambda A:(lambda a0,u:A[a0]*(1-u)+A[(a0+1)%N]*u)(i.astype(int),(i%1).reshape((-1,)+(1,)*(A.ndim-1)));Qc=np.concatenate([Q,Q[:1]*np.where((Q[:1]*Q[-1:]).sum(-1,keepdims=True)<0,-1,1)])
    Z=pr(Q)[:,zi]*[1,-1,-1,1];Z=Z*np.where((Z*Q).sum(-1,keepdims=True)<0,-1,1);Q=un(Q+Z);P0=(P0+pr(P0)*[-1,1,1])/2;hands=j.get('hands')
# ---------- поправки, одни на весь круг
P0=P0.copy();P0[:,1]+=opt('vyshe',0);X1=np.array([1.,0,0]);nk=opt('naklon',0);gl=opt('golova',0);ru=opt('ruki',0)
for i,k in enumerate(KEEP):
    g={'Spine1':.35,'Spine2':.7,'Chest':1,'Neck1':1,'Neck2':1,'Head':1}.get(k,1 if any(s in k for s in('Shoulder','Arm','Hand')) else 0)*nk-{'Neck1':.4,'Neck2':.6,'Head':1}.get(k,0)*gl
    if g:Q[:,i]=qmul(np.broadcast_to(osq(X1,g),Q[:,i].shape),Q[:,i])
    if ru and ('Arm' in k or 'Hand' in k):Q[:,i]=qmul(np.broadcast_to(osq([0,0,1.],-ru if 'Left' in k else ru),Q[:,i].shape),Q[:,i])
C=int(opt('krugov',4));N=len(Q);rot=np.concatenate([Q]*C+[Q[:1]]);pos=np.concatenate([P0+np.array([0,0,D])*c for c in range(C)]+[P0[:1]+[0,0,D*C]]);pos[:,2]+=np.r_[np.tile(np.arange(N)/N*D,C),0]
o=dict(fps=fps,names=KEEP,frames=len(rot),krug=N,rest=np.round(rest,4).tolist(),pos=pos[:,None].round(5).tolist(),rot=rot.round(5).tolist());I,P,_,_=fk(o)
# опора: стопа у пола и стоит
con=np.zeros((len(P),4));fr=min(P[:,I['LeftToeBase'],1].min(),P[:,I['RightToeBase'],1].min());v0=D/N*fps
for c,b in enumerate(['LeftFoot','LeftToeBase','RightFoot','RightToeBase']):
    p=P[:,I[b]];v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*fps;con[:,c]=(v<min(.8,max(.4,.22*v0)))&(p[:,1]<np.percentile(p[:,1],3)+.05)
con[-1]=con[N*(C-1)];con[0]=con[N];o['contacts']=con.tolist()
if hands:o['hands']=hands
if opt('kist',0):o['kist']=opt('kist',0)
json.dump(o,open(a[2],'w'),separators=(',',':'));x=P[:,:]-P[:,:1]*[0,0,1];print(a[2],'круг',N,'кадров, стык',round(float(np.linalg.norm(x[0]-x[N],axis=-1).max()*1000),2),'мм, шаг за круг',round(float(D),2),'м, опора',con[:N,:2].max(1).mean().round(2))
