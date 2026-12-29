# Данные для страницы: сетки голов + карты ошибок. python -X utf8 vid.py hero.glb out.bin голова.npz ... ; средние живой и аниме берутся из _s/srednie.npz
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb; from srezy import scene,cast,FS; from scipy.ndimage import map_coordinates
j,acc=glb(sys.argv[1]); m=j['meshes'][0]['primitives'][0]; P=acc(m['attributes']['POSITION']); I=acc(m['indices']).reshape(-1,3).astype(int); I=I[((P[I][:,:,1]>1.57)&(abs(P[I][:,:,0])<.2)).all(1)]; nf,nt=440,360
na=lambda R:map_coordinates(np.c_[R,R[:,:1]],np.meshgrid(np.linspace(0,R.shape[0]-1,nf),np.arange(nt)/nt*R.shape[1],indexing='ij'),order=1)
s=np.load(sys.argv[3])['R']; T,F=np.meshgrid(np.arange(nt)/nt*2*np.pi,np.linspace(FS[0],FS[-1],nf)); h=np.asarray(cast(scene(P,I),T,F)[0]).reshape(nf,nt); h=np.where(np.isfinite(h)&(h>.02),h,s); z=np.load('_s/srednie.npz'); out=[]
for R,e in [(h,None)]+[(np.load(f)['R'],f) for f in sys.argv[3:]]+[(z['zhivoy'],None),(z['anime'],None)]: out+=[na(R).astype('f4').tobytes(),(np.zeros((nf,nt),'u1') if e is None else np.clip(na(np.load(e[:-4]+'_err.npy'))*25,0,255).astype('u1')).tobytes()]
open(sys.argv[2],'wb').write(b''.join(out)); print('голов',len(out)//2)
