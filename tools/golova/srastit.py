# Срастить: что видно на снимках - с них, чего не видно - с заготовки по правилу; разницу на границе плавно протягиваем. python -X utf8 srastit.py по_снимкам.npz заготовка.npz out.npz
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import setka as K
from scipy.ndimage import map_coordinates,gaussian_filter,binary_erosion
z=np.load(sys.argv[1]); A,W=z['R'],z['W']; B=np.load(sys.argv[2])['R']; nf,nt=A.shape
def na(R,f,t,o=1): g=np.meshgrid(np.linspace(0,R.shape[0]-1,f),np.arange(t)/t*R.shape[1],indexing='ij'); return map_coordinates(np.c_[R,R[:,:1]],g,order=o)
B=na(B,nf,nt); D=np.log(A/B); T,F=np.meshgrid(np.arange(nt)/nt*2*np.pi,np.linspace(-1.43,np.pi/2,nf)); y=K.C0[1]+A*np.sin(F); see=(W>.12)&(np.abs(D)<.16)&(y>1.612); see=binary_erosion(np.c_[see,see,see],iterations=5)[:,nt:2*nt]; see|=see[:,(-np.arange(nt))%nt]
s=na(see.astype(float),K.NF,K.NT)>.99; d=na(gaussian_filter(np.where(see,D,0),1,mode=('nearest','wrap')),K.NF,K.NT); f=K.zalit(d,~s,30.); f=na(f,nf,nt); k=gaussian_filter(see.astype(float),3,mode=('nearest','wrap')); k=np.clip(k*2-1,0,1); u=np.log(B)+f*(1-k)+D*k; R=np.exp(u); R=(R+R[:,(-np.arange(nt))%nt])/2; np.savez(sys.argv[3],R=R); print('видно на снимках %d%% головы'%round(100*see[y>1.63].mean()))
