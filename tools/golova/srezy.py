# Голова по срезам: снять с модели героя 14 контуров, собрать по ним чистую поверхность и сказать ошибку в мм.
# Срезы идут веером из середины головы (от шеи до макушки): так видны и низ подбородка, и макушка. Плоские срезы по высоте там врут на 10-30 мм.
# python -X utf8 srezy.py hero.glb out.npz [число срезов]
import sys,os,numpy as np,open3d as o3d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb
from scipy.interpolate import PchipInterpolator
C0=np.array([0,1.700,.022]); YB,HH,TOP=1.600,.286,1.900; NT,NF=360,440; F0,F1=-1.43,np.pi/2; TH=np.arange(NT)/NT*2*np.pi; FS=np.linspace(F0,F1,NF)
def scene(P,I): s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(P.astype('f4')),o3d.core.Tensor(I.astype('u4'))); return s
def dirs(th,fi): return np.stack([np.sin(th)*np.cos(fi),np.sin(fi),np.cos(th)*np.cos(fi)],-1)
def cast(s,th,fi,c=C0,R=.35): # луч снаружи к середине: первая поверхность
    d=dirs(th,fi); r=s.cast_rays(o3d.core.Tensor(np.concatenate([c+d*R,-d],-1).astype('f4'))); return R-r['t_hit'].numpy(),r
def fit(Q,k):
    C=np.fft.irfft(np.fft.rfft(Q,axis=1)[:,:41],NT,axis=1); i=sorted(k); return PchipInterpolator(FS[i],C[i],axis=0)(FS)
if __name__=='__main__':
    j,acc=glb(sys.argv[1]); m=j['meshes'][0]['primitives'][0]; P=acc(m['attributes']['POSITION']); I=acc(m['indices']).reshape(-1,3).astype(int); keep=((P[I][:,:,1]>1.52)&(abs(P[I][:,:,0])<.17)).all(1); s=scene(P,I[keep]); n=int(sys.argv[3]) if len(sys.argv)>3 else 14
    T,F=np.meshgrid(TH,FS); Q,_=cast(s,T,F); d=dirs(T,F); ins=s.cast_rays(o3d.core.Tensor(np.concatenate([C0+d*.02,d],-1).astype('f4')))['t_hit'].numpy()+.02; low=(F<-.35)&np.isfinite(ins); Q=np.where(low,np.minimum(ins,Q),Q); print('промахов',int((~np.isfinite(Q)).sum()))
    for a in range(NF-1,-1,-1):
        g=np.isfinite(Q[a])&(Q[a]>.02); Q[a]=np.interp(TH,TH[g],Q[a][g],period=2*np.pi) if g.sum()>20 else Q[a+1]
    Q[-1]=Q[-1].mean(); mir=(-np.arange(NT))%NT; Qs=(Q+Q[:,mir])/2; Y=C0[1]+Q*np.sin(F); ok=(Y>YB)
    print('несимметрия модели, мм: медиана %.2f, 95%% %.2f'%tuple(np.percentile(abs(Q-Q[:,mir])[ok]*500,[50,95])))
    w=ok*np.cos(F); err=lambda k:float(((fit(Qs,k)-Qs)**2*w).sum()/w.sum())**.5; lo=int(np.argmax(ok.any(1))); use=[lo,NF-1]; cand=list(range(lo+2,NF-3,5))
    while len(use)<n: use.append(min((c for c in cand if c not in use),key=lambda c:err(use+[c])))
    for _ in range(2):
        for i in range(2,len(use)): rest=use[:i]+use[i+1:]; use[i]=min((c for c in (use[i]+d for d in (-8,-4,-2,0,2,4,8)) if lo<c<NF-1 and c not in rest),key=lambda c:err(rest+[c]))
    A=fit(Qs,use); E=abs(A-Q)*1000; face=ok&(np.cos(T)>.5)&(Y>1.625)&(Y<1.84); print('срезов',n,'углы веера:',[round(float(np.degrees(FS[i]))) for i in sorted(use)]); print('только срезы к модели, мм: медиана %.2f, 95%% %.2f, макс %.2f'%tuple(np.percentile(E[ok],[50,95,100])),'| лицо: медиана %.2f, 95%% %.2f, макс %.2f'%tuple(np.percentile(E[face],[50,95,100])))
    np.savez(sys.argv[2],Q=Q,Qs=Qs,A=A,use=np.array(sorted(use)))
