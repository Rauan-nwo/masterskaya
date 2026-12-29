# Сверить голову с листом рисунков: край силуэта в мм по видам. Вид «pol» в сборку не входил, поэтому это честная проверка; его угол и сдвиг подбираем.
# python -X utf8 sverka_list.py голова.npz папка_масок [картинка.png]
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from PIL import Image; from setka import tochki,I
from scipy.ndimage import distance_transform_edt as edt
import open3d as o3d
S,H=.17,640; C=np.array([0,1.735,.010])
P=tochki(np.load(sys.argv[1])['R']); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(P.astype('f4')),o3d.core.Tensor(I.astype('u4')))
def sil(a,dx=0): # силуэт под углом a (лицо смотрит влево при a=90)
    a=np.radians(a); v=np.array([np.sin(a),0,np.cos(a)]); r=np.array([np.cos(a),0,-np.sin(a)]); q=(np.arange(H)+.5)/H*2*S-S; X,Y=np.meshgrid(q-dx,-q); o=C+X[...,None]*r+Y[...,None]*np.array([0,1.,0])+v; return np.isfinite(s.cast_rays(o3d.core.Tensor(np.concatenate([o,np.broadcast_to(-v,o.shape)],-1).astype('f4')))['t_hit'].numpy())
def gap(m,g,y0=1.62): # расстояние от края рисунка до края модели
    e=lambda q:q&~(np.roll(q,1,0)&np.roll(q,-1,0)&np.roll(q,1,1)&np.roll(q,-1,1)); row=C[1]+S-(np.arange(H)+.5)/H*2*S; D=edt(~e(g))*2*S/H*1000; k=e(m)&(row>y0)[:,None]; return D[k]
rd=lambda n:np.asarray(Image.open(f'{sys.argv[2]}/{n}.png').convert('L'))>99; out=[]
for n,f,a in (('спереди','0001',0),('сбоку','0002',90)): m,g=rd(f),sil(a); d=gap(m,g); print(n,'край, мм: в среднем %.2f, 95%% %.2f, хуже всего %.1f'%(d.mean(),np.percentile(d,95),d.max())); out.append((m,g))
if __name__=='__main__' and os.path.exists(f'{sys.argv[2]}/kraya.npz'):
    from list_v_maski import maska
    Y,a,b=np.load(f'{sys.argv[2]}/kraya.npz')['pol']; best=(9e9,)
    row=C[1]+S-(np.arange(H)+.5)/H*2*S; lic=np.zeros((H,H),bool); g0=sil(40); mid=np.where(g0[(np.abs(row-1.80)<.03)])[1].mean(); lic[:,:int(mid)]=(row>1.625)[:,None]; lic[:,int(mid):]=(row>1.75)[:,None] # шею не сверяем: на листе она стоит чуть иначе
    for ang in range(30,51,2):
        g=sil(ang); e=g&~(np.roll(g,1,0)&np.roll(g,-1,0)&np.roll(g,1,1)&np.roll(g,-1,1)); D=edt(~e)*2*S/H*1000; k=np.abs(Y-1.80)<.03; r=np.abs(row-1.80)<.03; q=np.where(g[r])[1].mean(); d0=(q+.5)/H*2*S-S-np.nanmean((a+b)[k])/2
        for dx in d0+np.arange(-.008,.0081,.002): m=maska(Y,a+dx,b+dx); em=m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)); d=D[em&lic]; best=min(best,(d.mean(),ang,dx,np.percentile(d,95),d.max(),m,g),key=lambda z:z[0])
    print('вполоборота (в сборку не входил), лицо и череп: угол',best[1],'край, мм: в среднем %.2f, 95%% %.2f, хуже всего %.1f'%(best[0],best[3],best[4])); out.append(best[5:7])
if len(sys.argv)>3: Image.fromarray(np.concatenate([np.stack([m*255,g*255,(m&g)*255],-1).astype('u1') for m,g in out],1)).save(sys.argv[3])
