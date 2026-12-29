# Закономерность: чем голова по трём контурам систематически ошибается у живых и у аниме, и проверка поправки на голове, которой она не видела.
# python -X utf8 zakon.py папка_учёбы [сохранить.npz]
import sys,glob,os,json,numpy as np
from scipy.ndimage import gaussian_filter
U=sys.argv[1]; C0=np.array([0,1.700,.022]); TOP,HH=1.900,.286; NT,NF=180,220; T,F=np.meshgrid(np.arange(NT)/NT*2*np.pi,np.linspace(-1.43,np.pi/2,NF)); D=np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1); mir=(-np.arange(NT))%NT
TT=np.where(T>np.pi,T-2*np.pi,T); KAN=np.array([0,.5685,.735,.775,.838,1.0,1.25]); VG=np.linspace(0,1.02,260)
def load(n): m=json.load(open(f'{U}/{n}.json',encoding='utf8')); A=np.load(f'{U}/{n}_tochno.npz')['R']; B=np.load(f'{U}/{n}_kontur.npz')['R']; return (A+A[:,mir])/2,(B+B[:,mir])/2,m
def canon(R,m): y=(TOP-(C0[1]+R*np.sin(F)))/HH; return np.interp(y,[0,m['глаза'],m['кончик'],m['низ_носа'],m['рот'],1,1.25],KAN) # высоты разных лиц совмещены по чертам
def mm(A,B): P=C0+D*A[...,None]; a=np.roll(P,-1,1)-np.roll(P,1,1); b=np.gradient(P,axis=0); n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-15; return (B-A)*np.clip(np.abs((n*D).sum(-1)),.1,1)*1000
def ves(A,B): # верим только местам, где луч не скользит вдоль стенки
    q=1.
    for R in (A,B): P=C0+D*R[...,None]; n=np.cross(np.roll(P,-1,1)-np.roll(P,1,1),np.gradient(P,axis=0)); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-15; q=q*np.clip((np.abs((n*D).sum(-1))-.30)/.25,0,1)
    return q
def sgl(e,w,s=(2.,1.5)): g=lambda x:gaussian_filter(x,s,mode=('nearest','wrap')); return g(np.clip(e,-.10,.10)*w)/(g(w)+.02)
def tab(R,m,e): # поле ошибки -> общие координаты (высота по чертам, угол)
    c=canon(R,m); o=np.zeros((len(VG),NT))
    for t in range(NT): k=np.argsort(-c[:,t],kind='stable')[::-1]; o[:,t]=np.interp(VG,c[k,t],e[k,t])
    return o
def use(tb,R,m): # правило -> поправка на сетке новой головы
    c=canon(R,m); return np.stack([np.interp(c[:,t],VG,tb[:,t],right=0) for t in range(NT)],1)*np.clip((.985-c)/.05,0,1)*np.clip((c-.36)/.08,0,1)*np.clip((1.55-np.abs(TT))/.35,0,1)
names=sorted(os.path.basename(f)[:-11] for f in glob.glob(U+'/*_kontur.npz')); Z={n:load(n) for n in names}; E={n:tab(Z[n][1],Z[n][2],sgl(np.log(Z[n][0]/Z[n][1]),ves(*Z[n][:2]))) for n in names}
x_=lambda A:np.abs(A*np.sin(T)*np.cos(F))/HH
def zones(A,m): y=canon(A,m); x=x_(A); fr=np.cos(T)>.15; return dict(голова=(y<.97),лицо=fr&(y>.42)&(y<.97)&(np.cos(T)>.4),лоб=fr&(y>.25)&(y<.46)&(x<.25),брови=fr&(y>.46)&(y<.525)&(x>.05)&(x<.26),глаза=fr&(y>.54)&(y<.61)&(x>.06)&(x<.25),рядом_с_носом=fr&(y>.64)&(y<.77)&(x>.035)&(x<.10),скулы=fr&(y>.60)&(y<.74)&(x>.14)&(x<.28),щёки=fr&(y>.74)&(y<.90)&(x>.10)&(x<.24),губы=fr&(y>.79)&(y<.88)&(x<.07),углы_рта=fr&(y>.81)&(y<.87)&(x>.06)&(x<.11),подбородок=fr&(y>.90)&(y<.97)&(x<.10),затылок=(np.cos(T)<-.3)&(y>.2)&(y<.75))
print('ошибка без правила, мм (+ наша выпирает, - провалена):'); ZN={n:zones(Z[n][0],Z[n][2]) for n in names}; print(f'{"":14s}'+''.join(f'{n:>7s}' for n in names))
for z in (ZN[names[0]] if names else ()): print(f'{z:14s}'+''.join(f'{mm(Z[n][0],Z[n][1])[ZN[n][z]].mean():+7.1f}' for n in names))
def score(n,R): e=np.abs(mm(Z[n][0],R)); return [np.median(e[ZN[n]['голова']]),np.median(e[ZN[n]['лицо']]),np.percentile(e[ZN[n]['лицо']],95)]
liv=[n for n in names if n[0]=='L' or n=='A']; ani=[n for n in names if n in 'EHPK']; mid=[n for n in names if n in 'BC']
def popravka(R,m,tl,ta,s,k=1.): return R*np.exp(k*use(tl*(1-s)+ta*s,R,m))
def glub(R,m): # насколько вперёд выходит место глаза: это число видно на одном снимке сбоку
    y=canon(R,m); x=x_(R); q=(np.cos(T)>.3)&(np.abs(y-.572)<.018)&(np.abs(x-.155)<.03); return float((R*np.cos(F)*np.cos(T))[q].mean())
def polzunok(R,m,tl,ta,g): # 0 - живой, 1 - аниме: такое положение, при котором глаз сидит на глубине g
    S=np.linspace(-.4,1.4,37); G=[glub(popravka(R,m,tl,ta,q),m) for q in S]; return float(np.interp(g,G,S)) if G[-1]>G[0] else .5
if __name__=='__main__':
    med=lambda S:np.median([E[k] for k in S],0); print('\nэкзамен: правило выведено без этой головы. медиана лица / худшие 5% лица, мм'); print(f'{"":4s}{"без правила":>16s}{"живое":>16s}{"аниме":>16s}{"ползунок по глазу сбоку":>34s}'); tot=[]
    for n in names:
        tl,ta=med([k for k in liv if k!=n]),med([k for k in ani if k!=n]); R,m=Z[n][1],Z[n][2]; s_=polzunok(R,m,tl,ta,glub(Z[n][0],m)); v=[score(n,q)[1:] for q in (R,popravka(R,m,tl,ta,0),popravka(R,m,tl,ta,1),popravka(R,m,tl,ta,s_))]; tot.append(v); print(f'{n:4s}'+''.join(f'{a:8.2f} /{b:6.2f}' for a,b in v)+f'      ползунок {s_:+.2f}')
    print('сред'+''.join(f'{a:8.2f} /{b:6.2f}' for a,b in np.mean(tot,0)))
    if len(sys.argv)>2: np.savez(sys.argv[2],zhivoe=med(liv),anime=med(ani),VG=VG,KAN=KAN)
