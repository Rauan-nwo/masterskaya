# Мерки с готового тела: сечения туловища, рук, ног, стоп и каждого пальца. python -X utf8 snyat.py <model.npz: V,I,uv> <суставы.json> <куда .npz>
import sys,json,time; import numpy as np,open3d as o3d; from chast import Chast,dolist
t0=time.time(); D=np.load(sys.argv[1]); J=json.load(open(sys.argv[2],encoding='utf8')); V,I=D['V'].astype('f4'),D['I'].astype('u4'); sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(V),o3d.core.Tensor(I))
def luch(O,d): q=sc.cast_rays(o3d.core.Tensor(np.concatenate([O,d],-1).astype('f4'))); r=q['t_hit'].numpy().astype(float); n=q['primitive_normals'].numpy(); r[~np.isfinite(r)]=0; r[(n*d).sum(-1)<0]=0; return r # вошли снаружи - значит, середина не внутри
def luch_top(O): q=sc.cast_rays(o3d.core.Tensor(np.c_[O,np.tile([0,-1.,0],(len(O),1))].astype('f4')))['t_hit'].numpy().astype(float); return np.where(np.isfinite(q),q,.09)
j=lambda k:np.array(J['Left'+k],float); mn=np.minimum
def ruka_z(O,d): s=O[...,0]; return mn(mn(np.interp(s,[0,.12,.20,.26,.30],[.10,.10,.105,.10,.09]),dolist(O,d,1,1.60,1)),9)
def tors_z(O,d): # выше 1.60 пускаем до скоса плеч, а подбородок спереди отсекаем
    y=O[...,1]; b=np.interp(y,[1.598,1.606,1.62,1.635],[9,.092,.078,.066]); g=np.interp(y,[1.36,1.42],[.225,.19]); q=mn(dolist(O,d,0,mn(g,b),1),dolist(O,d,0,-mn(g,b),-1)); return mn(q,np.where(y>1.60,dolist(O,d,2,.0525,1),9))
CH=[Chast('tors',[0,0,.0],[0,1,0],[0,0,1],.93,1.64,.0015,512,tors_z)]
CH.append(Chast('ruka',[0,1.47,-.035],[1,0,0],[0,1,0],.02,.765,.0015,224,ruka_z))
w,m1=j('Hand'),j('HandMiddle1'); d=m1-w; l=np.linalg.norm(d); CH.append(Chast('kist',w,d,[0,1,0],.0,l-.004,.001,192,lambda O,d:np.full(d.shape[:-1],.066),(0,1),.02,24))
for f in ('Index','Middle','Ring','Pinky','Thumb'):
    p=[j('Hand'+f+str(i)) for i in (1,2,3,4)]; a=p[1] if f=='Thumb' else p[0]; d=p[3]-a; l=np.linalg.norm(d); CH.append(Chast(f,a,d,[0,1,0],-.030 if f=='Thumb' else -.012,l-.009,.0006,96,lambda O,d,R=(.024 if f=='Thumb' else .0125):np.full(d.shape[:-1],R),(0,1),.009,20))
for S,s in (('L',1),('R',-1)): CH.append(Chast('noga'+S,[s*.13,0,.0],[0,1,0],[0,0,1],.075,1.03,.0015,320,lambda O,d,s=s:mn(dolist(O,d,0,-s*.012,-s),np.interp(O[...,1],[.10,.17,.2],[.056,.075,.2]))))
a=np.array([.2,.034,-.022]); d=np.array([.036,0,.122]); CH.append(Chast('stopa',a,d,[0,1,0],-.012,.150,.0012,224,lambda O,d:dolist(O,d,1,.098,1),(1,1),.045,40))
for c in CH:
    if c.imya[:4]=='noga': g=1 if c.imya[4]=='L' else -1; c.A[:,1]=g*(np.interp(c.S,[.088,.512,.945],[.2,.152,.096])-.13); c.A[:,0]=np.interp(c.S,[.088,.512,.945],[-.01,.006,.014]) # середина ноги для начала - по суставам
    c.izmer(luch)
# пальцы ног: сверху вниз щупаем гряды и впадины между ними, каждому пальцу своя ось
S_=CH[-1]; e=S_.M[1]*np.sign(S_.M[1][0]); u=S_.M[2]; X=np.arange(-.05,.075,.0005); top=[]
for t in np.arange(.150,.172,.002): O=a+u*t+X[:,None]*e; O[:,1]=.09; r=luch_top(O); top.append(.09-r)
top=np.where(np.array(top)<.004,0,top).mean(0); on=np.where(top>.006)[0]; vp=[i for i in range(on[0]+8,on[-1]-8) if top[i]==top[i-8:i+9].min()]; vp=[vp[0]]+[q for p,q in zip(vp,vp[1:]) if q-p>6]; kr=[on[0]]+vp+[on[-1]]; print('пальцы ног, границы мм',(X[kr]*1000).round(1))
for i in range(5):
    x0,x1=X[kr[i]],X[kr[i+1]]; c=(x0+x1)/2; w=(x1-x0)/2; h=top[kr[i]:kr[i+1]].max(); O=a+u*np.arange(.15,.24,.0005)[:,None]+e*c; O[:,1]=.09; r=luch_top(O); tip=.15+.0005*(r<.088).sum(); CH.append(Chast(f'nog{i+1}',a+e*c+[0,h*.5-a[1],0],u,[0,1,0],[.128,.128,.124,.116,.106][i],tip-min(w,.009),.0008,96,lambda O,d,w=w:np.full(d.shape[:-1],w*1.7),(0,1),min(w,.009),20).izmer(luch))
# проверка: каждая точка готового тела должна лечь на поверхность одной из частей
P=V[::5].astype(float); k=P[:,1]<1.6; P=P[k]; Q=P*[-1,1,1]; F=np.full(len(P),9.); best=np.zeros(len(P),int)
for i,c in enumerate(CH):
    for q in ((P,) if c.imya in('tors','nogaL','nogaR') else (P,Q)): f=c.pole(q); g=f<F; F[g]=f[g]; best[g]=i
F*=1000; print('частей',len(CH),'чисел',sum(c.R.size for c in CH),f'{time.time()-t0:.1f} с'); print('готовое тело от частей, мм: середина',np.median(abs(F)).round(3),'95%',np.percentile(abs(F),95).round(2),'99%',np.percentile(abs(F),99).round(2))
for i,c in enumerate(CH): g=best==i; print(f'{c.imya:7} точек {g.sum():6}  не накрыто >1 мм {(F[g]>1).sum():5}  внутри >1 мм {(F[g]<-1).sum():5}  обрезано лучей {c.obrez.mean():.2f}')
b=F>1.5; print('где не накрыто:',{str(k):int(n) for k,n in zip(*np.unique((P[b]*20).round()/20,axis=0,return_counts=True)) if n>12})
np.savez_compressed(sys.argv[3],imena=[c.imya for c in CH],**{f'{c.imya}_{k}':np.asarray(v) for c in CH for k,v in dict(o=c.o,M=c.M,S=c.S.astype('f4'),A=c.A.astype('f4'),R=(c.R*1e5).round().astype('u2'),obr=np.packbits(c.obrez),veer=c.veer,rf=c.rf,nf=c.nf,nt=c.nt).items()})
