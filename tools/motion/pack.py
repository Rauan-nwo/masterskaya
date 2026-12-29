# Запись движения -> лёгкий файл для three.js.  <python с numpy> -I tools/motion/pack.py вход.npz|вход.bvh выход.json   (FBX со скелетом Unreal сначала через fbx.py)
# Выход: оси three.js (Y вверх, герой смотрит в +Z), метры. Скорость, касания пола, поза покоя - внутри. Читает three/lib/moves.js
import sys,json,re,numpy as np
SRC,OUT=sys.argv[1:3]
KEEP='Hips Spine1 Spine2 Chest Neck1 Neck2 Head LeftShoulder LeftArm LeftForeArm LeftHand RightShoulder RightArm RightForeArm RightHand LeftLeg LeftShin LeftFoot LeftToeBase RightLeg RightShin RightFoot RightToeBase'.split()
def qm(q): # w x y z -> матрица
    w,x,y,z=np.moveaxis(q,-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
def mq(m): # матрица -> x y z w
    t=np.einsum('...ii',m); w=np.sqrt(np.maximum(0,1+t))/2; o=np.empty(m.shape[:-2]+(4,)); 
    x=np.sqrt(np.maximum(0,1+m[...,0,0]-m[...,1,1]-m[...,2,2]))/2; y=np.sqrt(np.maximum(0,1-m[...,0,0]+m[...,1,1]-m[...,2,2]))/2; z=np.sqrt(np.maximum(0,1-m[...,0,0]-m[...,1,1]+m[...,2,2]))/2
    # знак берём от самой большой части, чтобы не терять точность у 180 градусов
    k=np.argmax(np.stack([w,x,y,z],-1),-1); q=np.zeros(m.shape[:-2]+(4,))
    a=[m[...,2,1]-m[...,1,2],m[...,0,2]-m[...,2,0],m[...,1,0]-m[...,0,1]]; s=[m[...,1,0]+m[...,0,1],m[...,0,2]+m[...,2,0],m[...,2,1]+m[...,1,2]]
    W=[w,x,y,z]
    for i in range(4):
        d=4*np.maximum(W[i],1e-9); c=[[None,a[0],a[1],a[2]],[a[0],None,s[0],s[1]],[a[1],s[0],None,s[2]],[a[2],s[1],s[2],None]][i]
        v=np.stack([W[j] if c[j] is None else c[j]/d for j in range(4)],-1); q=np.where((k==i)[...,None],v,q)
    q/=np.linalg.norm(q,axis=-1,keepdims=True); return q[...,[1,2,3,0]]
A=np.array([[1,0,0],[0,0,1],[0,-1,0]],float) # Z вверх -> Y вверх
if SRC.endswith('.npz'):
    z=np.load(SRC,allow_pickle=True); n=[str(s) for s in z['names']]; w=z['world'].astype(float); r=z['rest_world'].astype(float); fps=float(z['fps']); con=z['contacts'].astype(float) if len(z['contacts']) else None; par=z['parents']
    best=None # порядок частей поворота в файлах разный: берём тот, при котором скелет собирается
    for o in ([3,4,5,6],[6,3,4,5]):
        P,Q,RP,RQ=w[...,:3],qm(w[...,o]),r[:,:3],qm(r[:,o]); e=0
        for j,p in enumerate(par):
            if p>=0: off=RQ[p].T@(RP[j]-RP[p]); e=max(e,np.abs(P[:,p]+Q[:,p]@off-P[:,j]).max())
        if best is None or e<best[0]: best=(e,P,Q,RP,RQ)
    e,P,Q,RP,RQ=best; print('сборка скелета, худшая ошибка, мм',round(e*1000,2)); assert e<.005,'скелет не собирается'
    P,RP=P@A.T,RP@A.T; Q,RQ=A@Q,A@RQ
else:
    t=open(SRC).read(); head,mot=t.split('MOTION'); n=[];off=[];par=[];ch=[];st=[]; end=False
    for l in head.splitlines():
        l=l.strip()
        if l.startswith(('ROOT','JOINT')): n.append(l.split()[1].split(':')[-1]); par.append(st[-1] if st else -1); end=False; cur=len(n)-1
        elif l.startswith('End Site'): end=True; cur=-2
        elif l=='{': st.append(cur)
        elif l=='}': st.pop()
        elif l.startswith('OFFSET') and st[-1]!=-2: off.append([float(v) for v in l.split()[1:4]])
        elif l.startswith('CHANNELS'): ch.append(l.split()[2:])
    m=re.search(r'Frame Time:\s*([\d.]+)',mot); fps=round(1/float(m[1]),3); D=np.array([[float(v) for v in l.split()] for l in mot[m.end():].strip().splitlines()]); off=np.array(off)
    F=len(D); P=np.zeros((F,len(n),3)); Q=np.zeros((F,len(n),3,3)); RP=np.zeros((len(n),3)); RQ=np.tile(np.eye(3),(len(n),1,1)); c=0
    def ax(a,v): v=np.radians(v); C,S,o,z=np.cos(v),np.sin(v),np.ones_like(v),np.zeros_like(v); return np.stack({'X':[o,z,z,z,C,-S,z,S,C],'Y':[C,z,S,z,o,z,-S,z,C],'Z':[C,-S,z,S,C,z,z,z,o]}[a],-1).reshape(-1,3,3)
    for j,p in enumerate(par):
        R=np.tile(np.eye(3),(F,1,1)); tr=np.tile(off[j],(F,1))
        for k in ch[j]:
            if k.endswith('position'): tr=tr.copy(); tr[:,'XYZ'.index(k[0])]=D[:,c]
            else: R=R@ax(k[0],D[:,c])
            c+=1
        P[:,j]=tr if p<0 else P[:,p]+np.einsum('fij,fj->fi',Q[:,p],tr); Q[:,j]=R if p<0 else Q[:,p]@R; RP[j]=off[j]+(RP[p] if p>=0 else 0)
    if np.ptp(RP[:,1])<np.ptp(RP[:,2]): P,RP=P@A.T,RP@A.T; Q=A@Q@A.T
    s=.01 if np.ptp(RP[:,1])>10 else 1; P*=s; RP*=s; con=None
ix=[n.index(k) for k in KEEP]; P,Q,RP,RQ=P[:,ix],Q[:,ix],RP[ix],RQ[ix]
D=np.einsum('fjab,jcb->fjac',Q,RQ) # поворот от покоя, в мире
if con is None: # касание: стопа низко и почти не едет
    con=np.zeros((len(P),4))
    for k,b in enumerate(['LeftFoot','LeftToeBase','RightFoot','RightToeBase']):
        p=P[:,KEEP.index(b)]; v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*fps; con[:,k]=np.clip((.9-v)/.5,0,1)*np.clip((p[:,1]-np.percentile(p[:,1],2)-.09)/-.04,0,1)
HANDS=z['hands'].round(4).tolist() if SRC.endswith('.npz') and 'hands' in z.files else None
json.dump(dict(**({'hands':HANDS} if HANDS else {}),fps=fps,names=KEEP,frames=len(P),rest=RP.round(4).tolist(),pos=P[:,[0]+[KEEP.index(b) for b in ('LeftFoot','LeftToeBase','RightFoot','RightToeBase')]].round(4).tolist(),rot=mq(D).round(5).tolist(),contacts=con.round(2).tolist()),open(OUT,'w'),separators=(',',':'))
print(OUT,len(P),'кадров',fps,'к/с')
