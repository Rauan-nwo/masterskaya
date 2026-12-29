# Чужая голова -> те же размеры и место, что у нашей: контуры-картинки для po_konturam.py и точная форма для проверки.
# python -X utf8 merki.py куда svoya.npz ; модели и мерки (см от макушки, по lineyka.py) - в таблице
import sys,os,json,numpy as np,open3d as o3d
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from golovy import verts
C0=np.array([0,1.700,.022]); TOP,HH=1.900,.286; NT,NF=180,220; out=sys.argv[1]; Rm=np.load(sys.argv[2])['R']
M=dict(P=('../anime-pilot-three/out/pilot.glb#3',26.8,16.5,20.0,20.9,22.4,22.9,23.6,1.2,1.8),K=('../anime-pilot-three/out/hero.glb',29.3,17.3,21.4,22.6,24.7,25.2,26.0,1.2,2.2),A=('three/hero-white/A.glb',24.7,12.3,16.3,17.5,19.2,20.1,21.3,2.1,3.0),B=('three/hero-white/B.glb',26.5,13.1,17.9,18.8,20.9,21.8,23.2,2.2,3.5),C=('three/hero-white/C.glb',29.3,14.5,19.9,20.6,23.1,24.2,25.9,2.5,3.8),E=('three/hero-e/hero.glb',26.8,15.5,20.1,21.5,22.9,23.7,24.8,1.3,2.2),H=('three/hero-h/hero.glb',0,0,0,0,0,0,0,0,0))
import setka as K; from setka import C
def mids(P): a=P[(abs(P[:,1]-1.80)<.006)&(abs(P[:,0])<.03),2]; return (a.max()+a.min())/2
g=np.meshgrid(np.arange(Rm.shape[1])/Rm.shape[1]*2*np.pi,np.linspace(-1.43,np.pi/2,Rm.shape[0])); Pm=C0+(np.stack([np.sin(g[0])*np.cos(g[1]),np.sin(g[1]),np.cos(g[0])*np.cos(g[1])],-1)*Rm[...,None]); zm=mids(Pm.reshape(-1,3)); print('середина черепа героя z',round(float(zm),4))
for n,(f,ch,ey,tip,base,lu,mo,ll,wg,mw) in M.items():
    if len(sys.argv)>3 and n not in sys.argv[3]: continue
    P,I,j=verts(f if f[1]==':' else '../../'+f); top=P[:,1].max()
    if ch: P=P*(.27/(top-P[:,1].min()) if '#' in f else 1.9/(top-P[:,1].min())); top=P[:,1].max(); k=HH/(ch/100); P=P*k; P[:,1]+=TOP-top*k; P[:,2]+=zm-mids(P); json.dump(dict(глаза=ey/ch,кончик=tip/ch,низ_носа=base/ch,губа_верх=lu/ch,рот=mo/ch,губа_низ=ll/ch,крыло=wg/ch,рот_пол=mw/ch),open(f'{out}/{n}.json','w',encoding='utf8'),ensure_ascii=False)
    else: json.dump(dict(глаза=.5685,кончик=.735,низ_носа=.775,губа_верх=.808,рот=.838,губа_низ=.876,крыло=.045,рот_пол=.078),open(f'{out}/{n}.json','w',encoding='utf8'),ensure_ascii=False)
    R=K.luchi(P,I); R=K.zalit(R,~np.isfinite(R)|(R<.03)|(K.EAR if n=='P' else False)); np.savez(f'{out}/{n}_tochno.npz',R=R); P,I=(K.tochki(R),K.I) if n=='P' else (P,I); K.kontury(P,I,f'{out}/{n}'); print(n,'готова')
json.dump(dict(S=K.S,C=C.tolist(),VI=K.VI),open(f'{out}/kam.json','w'))
