# Ухо с листа: край и внутренние линии сняты с вида сбоку, вынос вбок - с вида спереди. Форма - раковина от головы к завитку, тёмные места вдавлены.
# python -X utf8 uho.py uho.json голова.npz out.bin [верх_сбоку мм_на_пиксель нос_px нос_z]
import sys,json,io,numpy as np
from PIL import Image,ImageDraw; from scipy.interpolate import CubicSpline,PchipInterpolator as Pch,RegularGridInterpolator; from scipy.ndimage import gaussian_filter
J=json.load(open(sys.argv[1],encoding='utf8')); TOP,HH=1.900,.286; C0=np.array([0,1.700,.022]); ve,k,nx,nz=(list(map(float,sys.argv[4:8]))+[308,.000905,823.5,.1152][len(sys.argv)-4:]) if len(sys.argv)>4 else J.get('mera',(308,.000905,823.5,.1152)) # mera в uho.json: [верх_сбоку, м_на_пиксель, нос_px, нос_z] с листа героя
R=np.load(sys.argv[2])['R']; gR=RegularGridInterpolator((np.linspace(-1.43,np.pi/2,R.shape[0]),np.arange(R.shape[1]+1)/R.shape[1]*2*np.pi),np.c_[R,R[:,:1]],bounds_error=False,fill_value=None)
def nad(P): q=P-C0; r=np.linalg.norm(q,axis=-1); return r-gR(np.stack([np.clip(np.arcsin(q[...,1]/r),-1.43,np.pi/2),np.arctan2(q[...,0],q[...,2])%(2*np.pi)],-1))
def kozha(z,y): # x кожи на этой глубине и высоте
    lo,hi=np.zeros_like(z)+.02,np.zeros_like(z)+.13
    for _ in range(26): m=(lo+hi)/2; o=nad(np.stack([m,y,z],-1))>0; hi=np.where(o,m,hi); lo=np.where(o,lo,m)
    return hi
def kr(t,n): q=np.array(t,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1)**.5)]; return (CubicSpline(l,q)(np.linspace(0,l[-1],n)))
m=lambda q:(nz-(J['ot'][0]+q[...,0]/J['del']-nx)*k,TOP-(J['ot'][1]+q[...,1]/J['del']-ve)*k)
B0=np.array([180,120.]); BS=np.array([540.,860.]); W,H=384,612; SS=4 # поле рисунка
def mas(t,w=None):
    im=Image.new('L',(W*SS,H*SS),0); D=ImageDraw.Draw(im); q=(kr(t,120) if w else kr(list(t)+[t[0]],240)); p=(q-B0)/BS*[W*SS,H*SS]
    if w:
        for i,(x,y) in enumerate(p): s=i/(len(p)-1); r=w*(.35+.65*np.sin(np.pi*s)**.6)/BS[0]*W*SS/2; D.ellipse((x-r,y-r,x+r,y+r),fill=255)
    else: D.polygon([tuple(a) for a in p],fill=255)
    return np.asarray(im.resize((W,H),Image.BOX)).astype(float)/255
ink=np.max([mas(q['t'],q['w']) for q in J['linii']],0); ten=np.max([mas(q['t']) for q in J['teni']],0); yama=np.max([gaussian_filter(mas(q['t']),10)*q['g'] for q in J['teni']],0)/1000
N,M=97,49; ed=kr(J['kray'],N); at=kr(J['kren'],N); s=np.linspace(0,1,M)[None,:,None]; Q=at[:,None]*(1-s)+ed[:,None]*s; z,y=m(Q); s=s[...,0]; xs=kozha(z,y); yf=(TOP-y)/HH; v=np.array(J['vyhod'],float); vx=Pch(v[:,0],v[:,1]/1000)
xr=vx(np.clip((TOP-m(ed)[1])/HH,v[0,0],v[-1,0]))[:,None]; ends=np.clip(np.minimum(np.arange(N)/16,(N-1-np.arange(N))/10),0,1)[:,None]**.8; xr=np.maximum(xr*ends+(xs[:,-1:]+.001)*(1-ends),xs[:,-1:]+.0008)
g=s**.85; X=(xs[:,:1]-.0015)*(1-g)+xr*g; X=X+.0022*ends*np.exp(-((s-.86)/.10)**2)-.0012*ends*s**14; uv=(Q-B0)/BS; iy=np.clip((uv[...,1]*H).astype(int),0,H-1); ix=np.clip((uv[...,0]*W).astype(int),0,W-1); F=X-yama[iy,ix]*np.clip(s*4,0,1); F=np.maximum(F,xs-.001)
Bk=np.minimum(X-.0034,xs+(xr-xs)*np.clip((s-.30)/.70,0,1)**1.6-.0026*(s<.999)); Bk[:,-1]=F[:,-1]
P=np.concatenate([np.stack([F,y,z],-1).reshape(-1,3),np.stack([Bk,y,z],-1).reshape(-1,3)]); U=np.concatenate([np.c_[uv.reshape(-1,2),np.zeros(N*M)],np.c_[uv.reshape(-1,2),np.ones(N*M)]])
i=np.arange(N-1)[:,None]*M+np.arange(M-1)[None]; I=np.concatenate([np.stack([i,i+1,i+M+1],-1).reshape(-1,3),np.stack([i,i+M+1,i+M],-1).reshape(-1,3)]); c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]).sum(0); I=I if c[0]>0 else I[:,::-1]; I=np.concatenate([I,I[:,::-1]+N*M])
f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); n=np.zeros_like(P); [np.add.at(n,I[:,a],f) for a in range(3)]; e=np.arange(N)*M+M-1; n[e]=n[e+N*M]=n[e]+n[e+N*M]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15
P2,n2=P*[-1,1,1],n*[-1,1,1]; I=np.concatenate([I,I[:,::-1]+len(P)]); P,n,U=np.concatenate([P,P2]),np.concatenate([n,n2]),np.concatenate([U,U])
buf=io.BytesIO(); Image.fromarray((np.stack([ink,ten,ink*0],-1)*255).astype('u1')).save(buf,'PNG'); ch=[('P',P.astype('<f4').tobytes()),('N',n.astype('<f4').tobytes()),('U',U.astype('<f4').tobytes()),('I',I.astype('<u4').tobytes()),('png',buf.getvalue())]; hd={'ch':{}}; off=0
for a,b in ch: hd['ch'][a]=[off,len(b)]; off+=len(b)+(-len(b))%4
h=json.dumps(hd).encode(); h+=b' '*((-len(h))%4)
with open(sys.argv[3],'wb') as fo: fo.write(np.uint32(len(h)).tobytes()+h); [fo.write(b+b'\0'*((-len(b))%4)) for _,b in ch]
print('уши: вершин',len(P),'| дальше всего от середины, мм',round(P[:,0].max()*1000,1),'| кожа под ухом, мм',round(float(xs.max())*1000,1))
