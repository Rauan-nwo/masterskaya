# Настоящая походка из BVH -> один ровный цикл точек суставов (м, вперёд = +z). python -X utf8 -I lib/bvh_walk.py in.bvh out.json [рост_бедра]
import sys,json,re,numpy as np
from scipy.ndimage import gaussian_filter1d
L=open(sys.argv[1]).read().split('\n'); J=[];st=[];i=0
while 'MOTION' not in L[i]:
    t=L[i].split()
    if t and t[0] in('ROOT','JOINT','End'): J.append(dict(n=t[1] if t[0]!='End' else J[st[-1]]['n']+'_End',p=st[-1] if st else -1,ch=[])); cur=len(J)-1
    elif t and t[0]=='{': st.append(cur)
    elif t and t[0]=='}': st.pop()
    elif t and t[0]=='OFFSET': J[cur]['o']=np.array(list(map(float,t[1:4])))
    elif t and t[0]=='CHANNELS': J[cur]['ch']=t[2:]
    i+=1
dt=float(L[i+2].split()[-1]); D=np.array([list(map(float,x.split())) for x in L[i+3:] if x.strip()]); F=len(D)
def rot(ax,a):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);R=np.zeros((F,3,3)); k='XYZ'.index(ax); u,v=[(1,2),(2,0),(0,1)][k]; R[:,k,k]=1;R[:,u,u]=c;R[:,v,v]=c;R[:,u,v]=-s;R[:,v,u]=s;return R
P={};R={};c=0
for k,j in enumerate(J):
    off=np.repeat(j['o'][None],F,0).astype(float);r=np.repeat(np.eye(3)[None],F,0)
    for ch in j['ch']:
        v=D[:,c];c+=1
        if 'position' in ch:
            if j['p']<0: off[:,'XYZ'.index(ch[0])]=v
        else: r=r@rot(ch[0],v)
    if j['p']<0: P[k]=off;R[k]=r
    else: P[k]=P[j['p']]+np.einsum('fij,fj->fi',R[j['p']],off); R[k]=R[j['p']]@r
nm={j['n']:k for k,j in enumerate(J)}; g=lambda n:P[nm[n]].copy()
N=dict(hips='Hips',spine='Spine1',neck='Neck1',head='Head',sL='LeftArm',eL='LeftForeArm',wL='LeftHand',sR='RightArm',eR='RightForeArm',wR='RightHand',hL='LeftUpLeg',kL='LeftLeg',aL='LeftFoot',tL='LeftToeBase',hR='RightUpLeg',kR='RightLeg',aR='RightFoot',tR='RightToeBase')
Q={k:g(v) for k,v in N.items()}; Q['hips']=(Q['hL']+Q['hR'])/2
leg=np.mean(np.linalg.norm(Q['hL']-Q['kL'],axis=1)+np.linalg.norm(Q['kL']-Q['aL'],axis=1)); H=float(sys.argv[3]) if len(sys.argv)>3 else .834; s=H/leg
d=Q['hips'][-1]-Q['hips'][0]; a=np.arctan2(d[0],d[2]); Rz=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
for k in Q: Q[k]=(Q[k]@Rz.T)*s
# цикл: такой сдвиг, при котором позы (без хода) совпадают лучше всего
A=np.concatenate([Q[k]-Q['hips'] for k in Q],1); lo,hi=int(.85/dt),int(1.4/dt); best=min(((np.abs(A[b]-A[b+n]).mean(),b,n) for b in range(4,F-lo-4,2) for n in range(lo,min(hi,F-b-4))),key=lambda x:x[0]); e,b,n=best
step=(Q['hips'][b+n]-Q['hips'][b])[2]; t=np.arange(n)/n; out={}
for k in Q:
    X=Q[k][b:b+n+1].copy(); X[:,2]-=Q['hips'][b,2]; X[:,0]-=Q['hips'][b:b+n+1,0].mean(); X[:,2]-=step*np.arange(n+1)/n; X-= (np.arange(n+1)/n)[:,None]*(X[n]-X[0]); X=gaussian_filter1d(X[:n],1.6,axis=0,mode='wrap'); out[k]=X
fl=min(out['aL'][:,1].min(),out['aR'][:,1].min())
for k in out: out[k][:,1]-=fl
json.dump(dict(T=n*dt,step=float(step),n=n,j={k:np.round(v,4).tolist() for k,v in out.items()}),open(sys.argv[2],'w'))
print('цикл',round(n*dt,2),'с, шаг',round(float(step),2),'м, скорость',round(float(step/(n*dt)),2),'м/с, разрыв поз мм',round(e*1000,1),'таз y',out['hips'][:,1].mean().round(3))
# скольжение: стопа на земле должна уезжать назад ровно со скоростью хода
for f in ('aL','aR'):
    v=np.gradient(np.concatenate([out[f]]*3)[:,2],dt)[n:2*n]; low=out[f][:,1]<out[f][:,1].min()+.012; print(f,'скольжение см/с',round(float(np.abs(v[low]+step/(n*dt)).mean()*100),1),'доля опоры',low.mean().round(2))
