# Часть тела = ось и сечения: в точке оси s под углом t поверхность стоит на расстоянии R(s,t). На концах - веер: лучи расходятся шаром (кончик пальца, пятка).
# Одинаково годится для туловища, руки, ноги, стопы и пальца. Мерки снимает snyat.py, тело собирает shablon.py
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
TAU=2*np.pi
class Chast:
    def __init__(s,imya,o,e3,verh,s0,s1,ds,nt,zaz=None,veer=(0,0),rf=.02,nf=24): # e3 - вдоль оси, verh - куда смотрит угол 0; zaz(P,d) - не дальше этого расстояния (чтобы не уйти в соседнюю часть)
        e3=np.asarray(e3,float); e3/=np.linalg.norm(e3); e1=np.asarray(verh,float); e1=e1-e3*(e1@e3); e1/=np.linalg.norm(e1); s.imya,s.o,s.M=imya,np.asarray(o,float),np.stack([e1,np.cross(e3,e1),e3]); s.S=np.linspace(s0,s1,int(round((s1-s0)/ds))+1); s.nt=nt; s.zaz=zaz; s.veer=veer; s.rf=rf; s.nf=nf; s.A=np.zeros((len(s.S),2)); s.T=np.arange(nt)/nt*TAU
        fi=np.linspace(0,np.pi/2,nf+1)[1:]; s.U=np.r_[s.S[0]-fi[::-1]*rf if veer[0] else [],s.S,s.S[-1]+fi*rf if veer[1] else []]; s.i0=nf if veer[0] else 0
    def luchi(s,U=None,Tt=None): # начало и направление всех лучей
        U=s.U if U is None else U; Tt=s.T if Tt is None else Tt; n=len(U); O=np.zeros((n,3)); z=np.clip(U,s.S[0],s.S[-1]); O[:,0]=np.interp(z,s.S,s.A[:,0]); O[:,1]=np.interp(z,s.S,s.A[:,1]); O[:,2]=z; f=np.where(U>s.S[-1]+1e-9,(U-s.S[-1])/s.rf,np.where(U<s.S[0]-1e-9,(U-s.S[0])/s.rf,0.)); c,q=np.cos(f)[:,None],np.sin(f)[:,None]
        d=np.stack([np.cos(Tt)[None]*c,np.sin(Tt)[None]*c,np.broadcast_to(q,(n,len(Tt)))],-1); return (O@s.M+s.o)[:,None].repeat(len(Tt),1),d@s.M
    def izmer(s,luch,krug=3): # luch(O,d) -> расстояние; сначала найти середины сечений, потом снять радиусы
        for _ in range(krug):
            O,d=s.luchi(); k=slice(s.i0,s.i0+len(s.S)); r=s.r_(luch,O[k],d[k]); w=r**3/3; a=(r**2/2).sum(1)+1e-12; dc=np.stack([(w*np.cos(s.T)).sum(1)/a,(w*np.sin(s.T)).sum(1)/a],1); s.A=gf(s.A+dc,max(1,.012/(s.S[1]-s.S[0])),axis=0,mode='nearest')
        O,d=s.luchi(); s.R=s.r_(luch,O,d); ob=s.obrez; s.P=O+d*s.R[...,None]; U0,T0=s.U,s.T; du=np.gradient(U0)[:,None]; Q=0 # на косых краях складок иначе зубцы: берём среднее по девяти лучам вокруг
        for a in (-1,0,1):
            for b in (-1,0,1): O,d=s.luchi(np.clip(U0+a*du[:,0]/3,U0[0],U0[-1]),T0+b*TAU/s.nt/3); Q=Q+s.r_(luch,O,d)
        s.R=Q/9; s.obrez=ob; return s
    def r_(s,luch,O,d): r=luch(O,d); s.obrez=np.zeros(r.shape,bool); 
    def koord(s,P): # точка -> (u по оси, угол, расстояние от оси)
        q=(P-s.o)@s.M.T; z=np.clip(q[...,2],s.S[0],s.S[-1]); a=np.interp(z,s.S,s.A[:,0]); b=np.interp(z,s.S,s.A[:,1]); x,y=q[...,0]-a,q[...,1]-b; h=np.hypot(x,y); e=q[...,2]-z; u=z.copy(); r=h.copy(); t=np.arctan2(y,x)%TAU; sn=np.full_like(h,-1.)
        for v,g,k in ((s.veer[1],e>0,q[...,2]-s.S[-1]),(s.veer[0],e<0,s.S[0]-q[...,2])):
            if v: f=np.arctan2(e,h); u=np.where(g,z+f*s.rf,u); r=np.where(g,np.hypot(h,e),r)
            else: sn=np.maximum(sn,k) # торец без веера: плоский срез, он прячется в соседней части
        return u,t,r,sn
    def iz(s,T,u,t): # таблица в точке (u,t): по оси шаг неровный на веере, по углу - по кругу
        i=np.clip(np.interp(u,s.U,np.arange(len(s.U))),0,len(s.U)-1.0001); a=i.astype(int); p=i-a; j=t/TAU*s.nt; b=np.floor(j).astype(int); q=j-b; b%=s.nt; c=(b+1)%s.nt
        if T.ndim>2: p,q=p[...,None],q[...,None]
        return (T[a,b]*(1-q)+T[a,c]*q)*(1-p)+(T[a+1,b]*(1-q)+T[a+1,c]*q)*p
    def pole(s,P): u,t,r,sn=s.koord(P); return np.maximum(r-s.iz(s.R,u,t),sn)
def chast_r(s,luch,O,d):
    r=luch(O,d); s.obrez=np.zeros(r.shape,bool)
    if s.zaz is not None: m=s.zaz(O,d); s.obrez=r>m; r=np.minimum(r,m)
    return r
Chast.r_=chast_r
def dolist(O,d,os,c,znak): # расстояние до плоскости координата os = c; считаются только лучи, что идут в сторону znak
    v=d[...,os]*znak; return np.where(v>1e-6,(c-O[...,os])*znak/np.maximum(v,1e-6),9.)
def zagruzit(f): # все части из файла мерок
    D=np.load(f); L={}
    for n in D['imena']:
        g=lambda k:D[f'{n}_{k}']; c=Chast.__new__(Chast); c.imya=str(n); c.o,c.M,c.S,c.A,c.R=g('o'),g('M'),g('S').astype(float),g('A').astype(float),g('R')/1e5; c.veer,c.rf,c.nf,c.nt=g('veer'),float(g('rf')),int(g('nf')),int(g('nt')); fi=np.linspace(0,np.pi/2,c.nf+1)[1:]; c.U=np.r_[c.S[0]-fi[::-1]*c.rf if c.veer[0] else [],c.S,c.S[-1]+fi*c.rf if c.veer[1] else []]; c.i0=c.nf if c.veer[0] else 0; c.T=np.arange(c.nt)/c.nt*TAU; c.obrez=np.unpackbits(g('obr'))[:c.R.size].reshape(c.R.shape).astype(bool); O,d=c.luchi(); c.P=O+d*c.R[...,None]; L[c.imya]=c
    return L
