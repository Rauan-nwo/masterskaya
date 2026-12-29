# Причёска по листу: общий объём (ширина спереди, вынос вперёд и назад сбоку) и пряди, снятые с рисунка пикселями. Каждая прядь - закрытая выпуклая полоса на этом объёме.
# python -X utf8 volosy.py pricheska.json голова.npz out.bin
import sys,json,io,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw; from scipy.interpolate import PchipInterpolator as Pch,CubicSpline,RegularGridInterpolator; from scipy.ndimage import gaussian_filter
J=json.load(open(sys.argv[1],encoding='utf8')); V=J['vidy']; TOP=1.900; ZC=-.010; C0=np.array([0,1.700,.022])
vy=lambda n,y:TOP-(np.asarray(y,float)-V[n]['verh'])*V[n]['k']; vz=lambda x:V['bok']['z']-(np.asarray(x,float)-V['bok']['nos'])*V['bok']['k']; vx=lambda n,x:(np.asarray(x,float)-V[n]['os'])*V[n]['k']
def tabl(k,n,f): # у макушки край идёт как корень от высоты: в таком счёте купол выходит круглым
    q=np.array(J[k],float); Y=vy(n,q[:,0]); S=np.sqrt(np.maximum(Y.max()-Y,0)); i=np.argsort(S); g=Pch(S[i],f(q[:,1])[i]); return lambda y:g(np.clip(np.sqrt(np.maximum(Y.max()-np.asarray(y,float),0)),0,S.max()))
Ymax=vy('siluet',J['shirina'][0][0]); shir=tabl('shirina','siluet',lambda x:x*V['siluet']['k']); zf1=tabl('pered_z','bok',vz); zf2=tabl('shcheka_z','bok',vz); zb=tabl('zad_z','bok',vz)
def obem(psi,y,s): # точка объёма: угол по эллипсу (0 - лоб, 90 - её левый бок, 180 - затылок), высота, s: 0 чёлка, 1 бока
    psi,y,s=np.broadcast_arrays(np.asarray(psi,float),y,s); a=shir(y); f=zf1(y)*(1-s)+zf2(y)*s; c=np.cos(psi); b=np.where(c>0,f-ZC,ZC-zb(y)); return np.stack([a*np.sin(psi),y,ZC+b*c],-1)
def norm_ob(psi,y,s): e=1e-3; a=obem(psi+e,y,s)-obem(psi-e,y,s); b=obem(psi,np.minimum(y+e,Ymax-.0002),s)-obem(psi,y-e,s); n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12; r=obem(psi,y,s)-np.array([0,1.74,ZC]); return n*np.sign((n*r).sum(-1,keepdims=True))
R=np.load(sys.argv[2])['R']; gR=RegularGridInterpolator((np.linspace(-1.43,np.pi/2,R.shape[0]),np.arange(R.shape[1]+1)/R.shape[1]*2*np.pi),np.c_[R,R[:,:1]],bounds_error=False,fill_value=None)
def nad_golovoy(P): # на сколько точка выше кожи
    q=P-C0; r=np.linalg.norm(q,axis=-1); return r-gR(np.stack([np.clip(np.arcsin(q[...,1]/r),-1.43,np.pi/2),np.arctan2(q[...,0],q[...,2])%(2*np.pi)],-1)),q/r[...,None]
def ottolk(P,m,sp=False,bok=False): # волосы над кожей: у лба сдвигаем вперёд, сбоку вбок, чтобы вид спереди и сбоку не менялся
    w=np.clip((P[...,2]-(.005 if sp else .030))/(.03 if sp else .045),0,1); w=w*w*(3-2*w)*(0 if bok else 1); e=np.stack([np.sign(P[...,0])*np.sqrt(1-w*w)*np.clip(np.abs(P[...,0])/.02,0,1),0*w,np.where(P[...,2]<-.06,-1.,w)],-1); e/=np.linalg.norm(e,axis=-1,keepdims=True)+1e-9; lo=np.zeros(P.shape[:-1]); hi=lo+.07; ok=nad_golovoy(P)[0]>=m
    for _ in range(13): t=(lo+hi)/2; g=nad_golovoy(P+e*t[...,None])[0]>=m; hi=np.where(g,t,hi); lo=np.where(g,lo,t)
    P=P+e*np.where(ok,0,hi)[...,None]; h,d=nad_golovoy(P); return P+d*np.clip(m-h,0,None)[...,None]
ZK=J.get('za_kray',0) # 1.5: кончик, который на рисунке торчит за край объёма, заворачивает вокруг головы и остаётся острым; 0 - прижимается к краю
def ugol_x(r): return np.arcsin(np.clip(r,-.98,.98))+np.sign(r)*np.maximum(np.abs(r)-.98,0)*ZK
def ugol_z(r): return np.clip(np.arccos(np.clip(r,-.98,.98))+np.where(r<0,1,-1)*np.maximum(np.abs(r)-.98,0)*ZK,0,np.pi)
def kray(p,vid): # край пряди с листа -> (угол, высота, сдвиг от объёма)
    q=np.array(p,float)
    if vid=='pered': y=vy('pered',q[:,1]); a=shir(y); psi=ugol_x(vx('pered',q[:,0])/np.maximum(a,1e-4)); d=np.zeros((len(q),2))
    elif vid=='zad': y=vy('zad',q[:,1]); a=shir(y); psi=np.pi+ugol_x(vx('zad',q[:,0])/np.maximum(a,1e-4)); d=np.zeros((len(q),2))
    elif vid=='bok': y=vy('bok',q[:,1]); z=vz(q[:,0]); b=np.where(z>ZC,zf2(y)-ZC,ZC-zb(y)); psi=ugol_z((z-ZC)/np.maximum(b,1e-4)); d=np.zeros((len(q),2))
    elif vid=='ugol': y=vy('bok',q[:,1]); psi=np.radians(q[:,0]); d=np.zeros((len(q),2)) # точки сразу углом вокруг головы (0 - лоб, 90 - её левый бок, 180 - затылок) и высотой по листу сбоку: мелкие вихры стрижки
    else: y=vy('bok',q[:,2]); X=vx('pered',q[:,0]); Z=vz(q[:,1]); psi=np.arctan2(X/shir(y),(Z-ZC)/np.where(Z>ZC,zf2(y)-ZC,ZC-zb(y))); o=obem(psi,y,1.); d=np.stack([X-o[:,0],Z-o[:,2]],1)
    return np.c_[psi,y,d]
LIM={k:(vy('pered',np.array(v,float)[:,0]),np.array(v,float)[:,1]*V['pered']['k']) for k,v in J.get('uzko',{}).items()}
def speredi(P,uz,v=None,pod=None,vn=0.): # vn - слой: шапка чуть глубже, пряди над ней, иначе всё сжимается в одну плоскость и сквозь волосы видна тушь
    # ниже - # на рисунке спереди кончики видны раздельно: пряди уже объёма и часть короче; на вид сбоку и сзади они возвращаются (сдвиг S)
    if not uz: return P
    y,x=LIM[uz]; Q=P.copy(); l=np.interp(P[...,1],y[::-1],x[::-1],right=9.)+vn; r=.006; a=np.abs(P[...,0]); Q[...,0]=np.sign(P[...,0])*np.where(a>l-r,l-r+r*np.tanh((a-l+r)/r),a)
    if pod: t=np.clip((v-.5)/.5,0,1); t=t*t*(3-2*t); k=V['pered']['k']; Q[...,0]+=np.sign(P[...,0])*(pod[0]*k-np.abs(Q[-1:,Q.shape[1]//2,0]).mean())*t; Q[...,1]+=(vy('pered',pod[1])-Q[-1:,Q.shape[1]//2,1].mean())*t
    return Q
# на виде сбоку лоб у листа плоский: цветная прядь снята с обоих видов (y, спереди лев./прав. край, сбоку лев./прав. край), всё рядом с ней едет вместе
if 'sboku' in J: BK=np.array(J['sboku'],float); _y=vy('pered',BK[:,0])[::-1]; _t=lambda c,f:Pch(_y,f(BK[:,c])[::-1]); _xl,_xr=[_t(c,lambda x:x*V['pered']['k']) for c in (1,2)]; _zl,_zr=[_t(c,vz) for c in (3,4)]; _b=np.array(next(q for q in J['pryadi'] if q['imya']=='б0')['L'],float)[:7]; _zk=Pch(vy('bok',_b[:,2])[::-1],vz(_b[:,1])[::-1],extrapolate=False); _zk=(lambda g,lo,hi:lambda y:g(np.clip(y,lo,hi)))(_zk,vy('bok',_b[-1,2]),vy('bok',_b[0,2]))
def sboku(P,zn):
    if 'sboku' not in J: return np.zeros_like(P)
    s=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); x=zn*P[...,0]; y=np.clip(P[...,1],_y[0],_y[-1]); a,b,p,q=_xl(y),np.maximum(_xr(y),_xl(y)+.002),_zl(y),_zr(y); zv=lambda X:ZC+(zf1(y)-ZC)*np.sqrt(np.maximum(1-(X/shir(y))**2,0))
    da,db=p-zv(a),q-zv(b); d=np.where(x<a,da*s(-.024,a,x),np.where(x<b,da+(db-da)*(x-a)/(b-a),db*(1-s(b,b+.035,x)))); d=d if zn>0 else np.where(x<a,d,da+(_zk(y)-.003-zv(.092)-da)*np.clip((x-a)/(.092-a),0,1))*(1-s(.094,.125,x)); # с другой стороны чёлка доходит до боковой пряди
    return np.stack([0*x,0*x,np.minimum(d,0)*(1-s(_y[-1],_y[-1]+.016,P[...,1]))*(P[...,2]>.02)],-1)
def gladko(E,n): # ровный ход вдоль края
    o=obem(E[:,0],E[:,1],1.); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1)+1e-6)]; l/=l[-1]; return Pch(l,E,axis=0)(np.linspace(0,1,n))
PP,NN,KK,II=[],[],[],[]; S2_=[]; cnt=0; otch=[]
SS_=[]
def dob(P,I,k,y=None,s=None,s2=None,Xn=None): # Xn - форма, по которой считать нормали (исходная, а не ужатая для вида спереди)
    global cnt
    n=np.zeros_like(P); Xn=P if Xn is None else Xn; f=np.cross(Xn[I[:,1]]-Xn[I[:,0]],Xn[I[:,2]]-Xn[I[:,0]]); [np.add.at(n,I[:,a],f) for a in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15; PP.append(P); NN.append(n); KK.append(np.c_[np.full(len(P),k),np.ones(len(P)) if y is None else y]); II.append(I+cnt); cnt+=len(P); SS_.append(np.zeros_like(P) if s is None else s); S2_.append(SS_[-1] if s2 is None else s2)
def setka(a,b,o=0): i=np.arange(a-1)[:,None]*b+np.arange(b-1)[None]+o; return np.concatenate([np.stack([i,i+1,i+b+1],-1).reshape(-1,3),np.stack([i,i+b+1,i+b],-1).reshape(-1,3)])
def pryad(q,zerk):
    def forma(kL,kR):
        n,m=q.get('setka',(64,17)); L,Rr=gladko(kray(kL,q['vid']),n),gladko(kray(kR,q['vid']),n); s=0. if q['vid']=='pered' else 1.; u=np.linspace(0,1,m); u=.5-.5*np.cos(np.pi*u) if m>9 else u; U=u[None]; v=np.linspace(0,1,n)[:,None]; E=L[:,None]*(1-U[...,None])+Rr[:,None]*U[...,None]
        P=obem(E[...,0],E[...,1],s); kd=np.clip(v/.40,0,1); kd=kd*kd*(3-2*kd); P[...,0]+=E[...,2]*kd; P[...,2]+=E[...,3]*kd; sp=q['vid'] in ('pered','p3'); Nn=norm_ob(E[...,0],E[...,1],s); a,b=q['vyhod']; c,d_=q.get('rost',[b,b+.35]); sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); k1=sm((v-a-q.get('ostr',0)*np.abs(2*U-1)**2)/(b-a)); k=sm((v-c)/(d_-c)); s0=q.get('obsh',.5); m_=q.get('mera',1.); w=np.linalg.norm(P[:,-1]-P[:,0],axis=1)[:,None]; t=np.minimum(q['tolsh']/1000,w*.16)*k; lin=1-np.abs(2*U-1)**2.4 # у острого конца прядь тоньше
        t=t*m_; h=(-3.5+(s0+3.5)*k1+(q['sloy']*m_-s0)*k+q.get('otgib',0)*v**q.get('otgib_step',7))/1000+t*lin; F2=ottolk(P+Nn*h[...,None],.0062,False,True) if q['vid']=='p3' else None; F=ottolk(P+Nn*h[...,None],.0045 if q['vid']!='p3' else .0062,sp); F=F if q['vid']!='p3' else ottolk(P+Nn*h[...,None]+gaussian_filter(F-P-Nn*h[...,None],(5,0,0),mode='nearest'),.0050,sp); G=ottolk(P+Nn*(h-t*lin*1.5-.0004)[...,None],.0030,sp)
        return F,G,F2,v,h,U,n,m
    F,G,F2,v,h,U,n,m=forma(q['L'],q['R']); F0=forma(q['L0'],q['R0'])[0] if 'L0' in q else F # L0, R0 - как прядь лежит на видах сбоку и сзади
    S=np.zeros_like(F) if F2 is None else F2-F # S - куда прядь переезжает на виде сбоку: на рисунках спереди и сбоку край волос стоит по-разному
    vn=q['sloy']*q.get('mera',1.)/1000; F_,G_=speredi(F,q.get('uz'),v,q.get('kon'),vn),speredi(G,q.get('uz'),v,q.get('kon'),vn); gp=np.clip(np.abs(F[...,0])-np.abs(G[...,0]),0,.0025)*np.clip((1-v)/.15,0,1); G_[...,0]=np.sign(G_[...,0])*np.minimum(np.abs(G_[...,0]),np.maximum(np.abs(F_[...,0])-gp,0)) if q.get('uz') else G_[...,0]; S=S+F0-F_; Fi,Gi_=F,G; F,G=F_,G_; S2=S
    if q['vid']=='p3': yk=V['pered']['verh']+(TOP-F[...,1])/V['pered']['k']; w_=np.clip((345-yk)/27,0,1)[...,None]; S=S+sboku(F,1)*w_*w_*(3-2*w_); S2=S # корни боковых прядей едут вместе с шапкой
    if q['vid']=='pered': # сбоку чёлка ложится на лоб: ближняя к зрителю сторона - почти вплотную, дальняя держит вынос вперёд
        mz=.0036+np.maximum(h,0)
        ut_=np.clip((TOP-(316-V['pered']['verh'])*V['pered']['k']-F[...,1])/-.012,0,1)*(.012 if q.get('koren') else 0) # корень цветной пряди сбоку уходит под волосы, как на листе
        def leg(zn): R_=ottolk(F+sboku(F,zn),np.broadcast_to(mz,F.shape[:-1]),True)-F; R_[...,2]-=ut_; return R_
        S,S2=leg(1),leg(-1)
    if zerk: F,G,S,S2=F*[-1,1,1],G*[-1,1,1],S*[-1,1,1],S2*[-1,1,1]; Fi,Gi_=Fi*[-1,1,1],Gi_*[-1,1,1]
    X=np.concatenate([F.reshape(-1,3),G.reshape(-1,3)]); i1=setka(n,m); i2=setka(n,m,n*m)[:,::-1]; e=lambda r,o:np.asarray(r)+o; bok=[]
    for r in (np.arange(n)*m,np.arange(n)[::-1]*m+m-1,np.arange(m)[::-1],(n-1)*m+np.arange(m)): bok+=[np.stack([r[:-1],r[1:],r[1:]+n*m],1),np.stack([r[:-1],r[1:]+n*m,r[:-1]+n*m],1)]
    I=np.concatenate([i1,i2]+bok); c=np.cross(X[i1[:,1]]-X[i1[:,0]],X[i1[:,2]]-X[i1[:,0]]).sum(0); I=I[:,::-1] if (c*(F[n//2,m//2]-np.array([0,1.72,ZC]))).sum()<0 else I
    # совпавшие точки у острого конца и по краям сшиваем, чтобы тушь не рвалась
    key=np.round(X*2e4).astype(np.int64); _,f_,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); I=f_[inv.ravel()][I]; I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; dob(X,I,q.get('vid_kraski',0),y=np.concatenate([np.repeat(np.clip(np.linspace(0,1,n)/(2*q['tush_ot']),0,1),m)]*2) if 'tush_ot' in q else np.full(len(X),float(q.get('rospis',1))),s=np.concatenate([S.reshape(-1,3)]*2),s2=np.concatenate([S2.reshape(-1,3)]*2),Xn=np.concatenate([Fi.reshape(-1,3),Gi_.reshape(-1,3)])); otch.append((q['imya'],float(nad_golovoy(F)[0].min()*1000)))
# ---------- шапка: сплошная масса под прядями, открыта над лицом
th=np.linspace(-np.pi,np.pi,241); niz=lambda n:Pch(np.radians(np.array(J[n],float)[:,0]),vy('bok',np.array(J[n],float)[:,1])); hy=np.where(th>0,niz('shapka')(np.abs(th)),niz('shapka_p' if 'shapka_p' in J else 'shapka')(np.abs(th))); v=np.linspace(0,1,80)[:,None]; Yg=Ymax-.0004-(Ymax-.0004-hy[None])*(1-np.cos(v*np.pi/2)**1.0); A=obem(th[None],Yg,1.); Na=norm_ob(np.broadcast_to(th[None],Yg.shape),Yg,1.); nn,mm=Yg.shape
ut=np.clip(1-(Yg-hy[None])/.020,0,1)*np.clip((np.radians(95)-np.abs(th[None]))/.35,0,1); ut=ut*ut*(3-2*ut)*.010; F=ottolk(A-Na*ut[...,None],.0035); G=ottolk(A-Na*(ut+.004)[...,None],.0018); tp=np.array([[0,Ymax+.0002,F[0,:,2].mean()]]); I=setka(nn,mm); I=I[:,::-1] if (np.cross(F.reshape(-1,3)[I[:,1]]-F.reshape(-1,3)[I[:,0]],F.reshape(-1,3)[I[:,2]]-F.reshape(-1,3)[I[:,0]])*(F.reshape(-1,3)[I[:,0]]-[0,1.74,ZC])).sum()<0 else I
F[:,-1]=F[:,0]; uz='A2' if 'A2' in LIM else None; Fo,Go,F,G=F,G,speredi(F,uz,vn=-.0022),speredi(G,uz,vn=-.0046); X=np.concatenate([F.reshape(-1,3),tp]); mpv=np.arange(len(X)); mpv[np.arange(nn)*mm+mm-1]=np.arange(nn)*mm; r=np.arange(mm-1); ftop=np.stack([r,r+1,np.full(mm-1,len(X)-1)],1); ftop=ftop if np.cross(X[ftop[40,1]]-X[ftop[40,0]],X[ftop[40,2]]-X[ftop[40,0]])[1]>0 else ftop[:,::-1]; sh=lambda O,B,m,zn:(ottolk(O+sboku(O,zn),m,True)-B if zn else O-B).reshape(-1,3); F_s=[np.concatenate([sh(Fo,F,.0030,z),tp*0]) for z in (1,-1)]; G_s=[sh(Go,G,.0018,z) for z in (1,-1)]; dob(X,mpv[np.concatenate([I,ftop])],0,s=F_s[0],s2=F_s[1],Xn=np.concatenate([Fo.reshape(-1,3),tp])); dob(G.reshape(-1,3),I[:,::-1],2,s=G_s[0],s2=G_s[1],Xn=Go.reshape(-1,3))
if 'na_kozhe' in J: # короткие волосы и выбритый висок: слой прямо по черепу, край снят с трёх видов (спереди x>оси, сбоку, сзади x>оси)
    q=J['na_kozhe']; pt=[]; tt=np.linspace(0,np.pi,721)
    def koz(psi,y): # точка кожи в эту сторону на этой высоте
        psi,y=np.broadcast_arrays(np.asarray(psi,float),np.asarray(y,float)); lo,hi=np.zeros(psi.shape)+.01,np.zeros(psi.shape)+.16; d=np.stack([np.sin(psi),0*psi,np.cos(psi)],-1); o=np.stack([0*psi,y,0*psi+ZC],-1)
        for _ in range(22): m=(lo+hi)/2; g=nad_golovoy(o+d*m[...,None])[0]>0; hi=np.where(g,m,hi); lo=np.where(g,lo,m)
        return o+d*hi[...,None]
    for vid_,k_,a_,b_ in (('pered',0,0,np.pi/2),('bok',2,0,np.pi),('zad',0,np.pi/2,np.pi)):
        for x,y in q.get(vid_,[]):
            Y=float(vy(vid_,y)); t_=tt[(tt>=a_)&(tt<=b_)]; K_=koz(t_,Y)[:,k_]; c=abs(float(vx(vid_,x))) if k_==0 else float(vz(x)); pt.append((t_[np.argmin(np.abs(K_-c))],Y))
    pt=np.array(sorted(pt)); pt=pt[np.r_[True,np.diff(pt[:,0])>1e-3]]; print('край по черепу [угол, пиксель сбоку]:',[(round(float(np.degrees(a))),round(float((TOP-b)/V['bok']['k']+V['bok']['verh']))) for a,b in pt])
    th_=np.unique(np.r_[np.linspace(0,np.pi,181),pt[:,0]]); hk=np.interp(th_,pt[:,0],pt[:,1]); v_=np.linspace(0,1,70)[:,None]; Yk=TOP-.004-(TOP-.004-hk[None])*np.sin(v_*np.pi/2)**1.0; Pk=koz(th_[None],Yk); r_=Pk-np.array([0,1.76,ZC]); r_/=np.linalg.norm(r_,axis=-1,keepdims=True); tl=q.get('tolsh',3.)/1000*np.clip((1-v_)/.12,0,1)**.5+.0012; Pk=Pk+r_*tl[...,None]; nn_,mm_=Yk.shape
    for zn in (1,-1): X_=(Pk*[zn,1,1]).reshape(-1,3); I_=setka(nn_,mm_); c=(np.cross(X_[I_[:,1]]-X_[I_[:,0]],X_[I_[:,2]]-X_[I_[:,0]])*(X_[I_[:,0]]-[0,1.74,ZC])).sum(); dob(X_,I_ if c>0 else I_[:,::-1],q.get('vid_kraski',0))
for q in J['pryadi']:
    pryad(q,False)
    if q.get('zerkalo'): pryad(q,True)
# ---------- ворот
if 'vorot' in J:
    q=J['vorot']; Yv,av,zv=np.array(q['y']),np.array(q['a']),np.array(q['z']); t=np.linspace(0,1,len(av)); s=np.linspace(0,1,40); t2=np.linspace(0,2*np.pi,121); f=lambda A:Pch(t,A)(s)[:,None]; c=(1+np.cos(t2))/2; yy=f(Yv[:,0])*c+f(Yv[:,1])*(1-c); zz=(f(zv[:,0])+f(zv[:,1]))/2+(f(zv[:,0])-f(zv[:,1]))/2*np.cos(t2); xx=f(av)*np.sin(t2); O=np.stack([xx,yy,zz],-1); In=O.copy(); ce=np.stack([0*zz,yy,np.broadcast_to((f(zv[:,0])+f(zv[:,1]))/2,zz.shape)],-1); d=ce-O; d/=np.linalg.norm(d,axis=-1,keepdims=True); In=O+d*.0045
    B=np.concatenate([In[::-1],((O[0]+In[0])/2+[0,.0022,0])[None],O]); sv=np.r_[np.full(40,-1.),-.5,s]; I=setka(*B.shape[:2]); X=B.reshape(-1,3); mpv=np.arange(len(X)); a=np.arange(B.shape[0])*121; mpv[a+120]=a; I=mpv[I]; k=X[I[:,0]]; o=I[(I[:,0]//121>60)]; I=I[:,::-1] if (np.cross(X[o[:,1]]-X[o[:,0]],X[o[:,2]]-X[o[:,0]])*(X[o[:,0]]*[1,0,1])).sum()<0 else I; dob(X,I,3,np.repeat(sv,121)); r_=O[-1][:-1]; dob(np.concatenate([r_,r_.mean(0)[None]]),np.stack([np.arange(120),np.roll(np.arange(120),-1),np.full(120,120)],1),3,np.ones(121)) # снизу закрыт
# ---------- роспись: тёмные клинья и блик на развёртке (угол вокруг оси, высота 1.55..1.97)
W,H=2048,1024; SS=2; ris=lambda:Image.new('L',(W*SS,H*SS),0)
def krivaya(q): # замкнутая линия: в острых углах угол, между ними плавно
    n=len(q); a=q-np.roll(q,1,0); b=np.roll(q,-1,0)-q; co=(a*b).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-9); ug=[i for i in range(n) if co[i]<.62] or [0]; o=[]
    for i,u in enumerate(ug):
        w=ug[(i+1)%len(ug)]; r=[(u+k)%n for k in range((w-u)%n+1 or n+1)]; p=q[r]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.5)]; s=np.linspace(0,l[-1],12*len(r)); o.append((CubicSpline(l,p,bc_type='natural')(s) if len(p)>2 else np.linspace(p[0],p[-1],len(s)))[:-1])
    return np.concatenate(o)
def razv(t,vid,zerk):
    d=krivaya(np.array(t,float)); E=kray(d,vid); P=obem(E[:,0],E[:,1],0. if vid=='pered' else 1.); u=np.unwrap(np.arctan2(P[:,0]*(-1 if zerk else 1),P[:,2]))/(2*np.pi)+.5; return u,(P[:,1]-1.55)/.42
def zal(im,t,vid,zerk=False):
    u,w=razv(t,vid,zerk); D=ImageDraw.Draw(im)
    for k in (-1,0,1): D.polygon([((a+k)*W*SS,(1-b)*H*SS) for a,b in zip(u,w)],fill=255)
T=ris(); [zal(T,q['t'],q['vid'],z) for q in J['teni'] for z in ((False,True) if q.get('zerkalo') else (False,))]; B=ris(); [zal(B,q['t'],q['vid'],z) for q in ([J['blik']] if isinstance(J.get('blik'),dict) else J.get('blik',[])) for z in ((False,True) if q.get('zerkalo') else (False,))]
bl=lambda im:gaussian_filter(np.asarray(im.resize((W,H),Image.BOX)).astype(float),(1.6,1.6),mode=('nearest','wrap')).astype('u1'); buf=io.BytesIO(); Image.fromarray(np.stack([bl(T),bl(B),bl(T)*0],-1)).save(buf,'PNG')
P,N,K,I,S,S2=[np.concatenate(x) for x in (PP,NN,KK,II,SS_,S2_)]; ch=[('S2',S2.astype('<f4').tobytes()),('S',S.astype('<f4').tobytes()),('P',P.astype('<f4').tobytes()),('N',N.astype('<f4').tobytes()),('K',K.astype('<f4').tobytes()),('I',I.astype('<u4').tobytes()),('png',buf.getvalue())]; hd={'ch':{}}; off=0
for k,b in ch: hd['ch'][k]=[off,len(b)]; off+=len(b)+(-len(b))%4
h=json.dumps(hd).encode(); h+=b' '*((-len(h))%4)
with open(sys.argv[3],'wb') as fo: fo.write(np.uint32(len(h)).tobytes()+h); [fo.write(b+b'\0'*((-len(b))%4)) for _,b in ch]
print('прядей',len(otch),'вершин',len(P),'треуг',len(I),'| ближе всего к коже, мм:',sorted(((round(b,1),a) for a,b in otch))[:5])
