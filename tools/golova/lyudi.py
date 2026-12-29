# Закономерности: средняя голова по сканам людей и 100 направлений отличия лиц (ICT-FaceKit, MIT). python -X utf8 lyudi.py ICT/FaceXModel out.npz
import sys,glob,os,re,json,numpy as np
from concurrent.futures import ProcessPoolExecutor
def V(f): return np.array([l.split()[1:4] for l in open(f) if l[:2]=='v '],'f4')
if __name__=='__main__':
    fs=sorted(f for f in glob.glob(sys.argv[1]+'/identity*.obj')); 
    with ProcessPoolExecutor(6) as ex: D=np.stack(list(ex.map(V,fs)))
    N=V(sys.argv[1]+'/generic_neutral_mesh.obj'); np.savez(sys.argv[2],D=D[:,:11248],N=N[:11248],names=[os.path.basename(f) for f in fs]); print(D.shape,'разброс, ед.',np.abs(D-N).max(),'| голова по высоте',N[:11248,1].min(),N[:11248,1].max())
