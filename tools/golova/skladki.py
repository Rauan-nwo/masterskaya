# Складки: где луч от середины головы встречает стенку почти вдоль. python -X utf8 skladki.py голова.npz [...]
import sys,numpy as np
C0=np.array([0,1.700,.022])
for f in sys.argv[1:]:
    R=np.load(f)['R']; nf,nt=R.shape; T,F=np.meshgrid(np.arange(nt)/nt*2*np.pi,np.linspace(-1.43,np.pi/2,nf)); D=np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1); P=C0+D*R[...,None]; a=np.roll(P,-1,1)-np.roll(P,1,1); b=np.gradient(P,axis=0); n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-15; c=np.abs((n*D).sum(-1)); up=(P[...,1]>1.625)&(F<1.4); w=np.argwhere(up&(c<.18)); print(f,'стенок вдоль луча %.2f%%'%(100*(c[up]<.18).mean()),'| высоты',np.round(np.percentile(P[...,1][up&(c<.18)],[5,50,95]),3) if len(w) else '','| углы',np.round(np.percentile(np.degrees(np.where(T>np.pi,2*np.pi-T,T))[up&(c<.18)],[5,50,95])) if len(w) else '')
