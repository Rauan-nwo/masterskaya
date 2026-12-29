# Челюсть спереди: где на готовой голове подбородок обрывается над шеей и где эта линия на листе. python -X utf8 chelyust_spredi.py mery.json голова.npz ...   Норма: в среднем до 1,5 мм, хуже всего до 4
import sys,os,json,numpy as np,open3d as o3d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from setka import tochki,I
q=np.array(json.load(open(sys.argv[1],encoding='utf8'))['vidy']['pered']['chelyust'],float)/1000; q=q[np.argsort(q[:,0])]; X=np.linspace(0,q[-1,0]*.92,14)*.286; Yl=1.900-np.interp(X/.286,q[:,0],q[:,1])*.286
for f in sys.argv[2:]:
    s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(tochki(np.load(f)['R']).astype('f4')),o3d.core.Tensor(I.astype('u4'))); Y=np.arange(1.700,1.585,-.0004); g=np.stack(np.meshgrid(X,Y,indexing='ij'),-1).reshape(-1,2); z=.3-s.cast_rays(o3d.core.Tensor(np.c_[g,np.full(len(g),.3),np.tile([0,0,-1.],(len(g),1))].astype('f4')))['t_hit'].numpy().reshape(len(X),len(Y))
    d=z[:,:-5]-z[:,5:]; Yk=np.array([Y[np.argmax(r)+2] for r in d]); e=(Yk-Yl)*1000; print(f,'челюсть спереди, мм: в среднем %.1f, хуже всего %.1f |'%(np.abs(e).mean(),np.abs(e).max()),' '.join('%d:%+.0f'%(x*1000,v) for x,v in zip(X,e)))
