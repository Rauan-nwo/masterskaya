# Ползунки по рисунку: герой стоит руками в стороны, спереди (и сбоку) на ровном цветном фоне -> telo.json. ~10 с
# python -X utf8 po_listu.py <shablon.npz> <telo.json, что известно словами: рост, мышцы, цвета> <куда telo.json> <спереди.png> [сбоку.png] [golova.bin]; рядом с telo.json ляжет сверка telo_sverka.jpg
# Как: на шаблоне заранее видно, какие точки лежат на краю силуэта. Ползунки двигают их, пока все не лягут на край рисунка
import sys,json,time; import numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import distance_transform_edt as edt,label,binary_fill_holes,map_coordinates; from scipy.optimize import least_squares; from emal import tochki,POLZ
PXM=.002; ISK=['голова','шея','шея_длина','плечи','грудь','талия','таз','глубина','туловище','руки_длина','руки_толщина','кисти','ноги_длина','ноги_толщина','ступни']
def maska(f): # фигуры на ровном фоне (одна или две): всё, что не похоже на цвет краёв картинки
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); kr=np.concatenate([a[:6].reshape(-1,3),a[:,:6].reshape(-1,3),a[:,-6:].reshape(-1,3)]); fon=np.median(kr,0); raz=np.abs(kr-fon).max(1); m=np.abs(a-fon).max(-1)>max(14,np.percentile(raz,99)*1.6); l,_=label(m); n=np.bincount(l.ravel()); n[0]=0; b=[binary_fill_holes(l==i) for i in np.argsort(-n)[:2] if n[i]>n.max()*.2]; return sorted(b,key=lambda q:-np.ptp(np.where(q.any(0))[0])) # широкая фигура - спереди, узкая - сбоку
def pole(m,rost,os0=None): # расстояние до края в метрах, плюс - снаружи; подошва на нуле, середина - по голове и ступням
    ys,xs=np.where(m); y0,y1=ys.max()+1,ys.min(); k=rost/(y0-y1); v=ys<y1+(y0-y1)*.10; cx=(xs[v].min()+xs[v].max()+1)/2 if os0 is None else os0; return (edt(~m)-edt(m)+np.where(m,.5,-.5))*k,k,cx,y0
def na(F,x,y): d,k,cx,y0=F; return map_coordinates(d,[y0-y/k-.5,cx+x/k-.5],order=1,mode='nearest')
def krai(P,N,vid): # точки шаблона на краю силуэта: по строкам для тела и головы, по столбцам для рук
    x=P[:,0] if vid==0 else P[:,2]; y=P[:,1]; out=[]
    def ryad(sel,po,zn,sh): # в каждом ряду po самая дальняя точка по zn
        i=np.where(sel)[0]
        if not len(i): return
        r=(po[i]/sh).astype(int); o=np.lexsort((zn[i],r)); i=i[o]; r=r[o]; out.append(i[np.r_[r[1:]!=r[:-1],True]])
    if vid==0:
        for s in (1,-1):
            telo=(s*x>=0)&((y<1.34)|(y>1.56)); ryad(telo,y,s*x,.010); ryad((s*x>=0)&(y<.80),y,-s*x,.010); r=s*x>.27; ryad(r,s*x+0,y,.010); ryad(r,s*x+0,-y,.010); ryad(s*x>.70,y,s*x,.010)
    else:
        t=(np.abs(P[:,0])<.17)|(y<1.0); ryad(t,y,x,.010); ryad(t,y,-x,.010)
    return np.unique(np.concatenate(out))
def podbor(D,z0,maski,golova=None):
    K=json.loads(str(D['kosti'])); P,H,G,N=(D[k].astype(float) for k in('P','H','G','N')); rost=float(z0.get('рост') or 1.9); M=[pole(m,rost) for m in maski]; I=[krai(P,N,v) for v in range(len(M))]; gm=[None]*len(M)
    if golova is not None: # голова отдельная: её точки держатся на кости головы
        hi=[k['imya'] for k in K].index('Head'); g=golova[golova[:,1]>1.66]; gi=[krai(g,g*0,v) for v in range(len(M))]; gm=[(g[i],np.eye(len(K))[np.full(len(i),hi)]) for i in gi]
    BOK=[1]; T={}; TG=np.array([5. if k[:3]=='шея' else .6 for k in ISK]) # край шеи виден плохо: держим её ближе к образцу и в пределах 0,85-1,25
    def ost(q,vse=False):
        z={**z0,'рост':rost,**dict(zip(ISK,q))}; r=[]
        for v,F in enumerate(M):
            p,h,w=P[I[v]],H[I[v]],G[I[v]]; k=p[:,1]<1.62; p,h,w=p[k],h[k],w[k]
            if gm[v] is not None: p=np.r_[p,gm[v][0]]; h=np.r_[h,gm[v][0]]; w=np.r_[w,gm[v][1]]
            Q,_,J1=tochki(p,h,w,z,K)[:3]; Q=povernut(Q,w,J1,q[n],q[n+1]) if v==0 else Q; x=Q[:,0] if v==0 else Q[:,2]*BOK[0];
            if v==1: x=x+q[n+2]
            r.append(na(F,x,Q[:,1])); T[v]=(F[2]+x/F[1],F[3]-Q[:,1]/F[1])
        r=np.concatenate(r); return r if vse else np.r_[r*1000/6,(np.array(q[:n])-1)*TG] # в долях 6 мм; лёгкая тяга к единице, чтобы невидимое не гуляло
    n=len(ISK); ix={k['imya']:i for i,k in enumerate(K)}; LR=[(s,[i for k,i in ix.items() if k.startswith(S) and any(u in k for u in('Arm','Hand'))],ix[S+'Arm'],[i for k,i in ix.items() if k.startswith(S) and any(u in k for u in('Leg','Foot','Toe'))],ix[S+'UpLeg']) for S,s in(('Left',1),('Right',-1))]
    def povernut(Q,w,J1,ru,no): # на рисунке руки и ноги бывают под чуть другим углом - это поза, а не толщина
        Q=Q.copy()
        for s,ar,a,lg,b in LR:
            for gr,j,u in ((ar,a,s*ru),(lg,b,s*no)): v=w[:,gr].sum(1); d=Q[:,:2]-J1[j][:2]; c,q=np.cos(u),np.sin(u); Q[:,0]+=v*(d[:,0]*c-d[:,1]*q-d[:,0]); Q[:,1]+=v*(d[:,0]*q+d[:,1]*c-d[:,1])
        return Q
    if len(M)>1: # сбоку герой смотрит туда, куда торчат носки
        m=maski[1]; ys,xs=np.where(m); y0,h_=ys.max(),np.ptp(ys); sr=lambda a,b:xs[(ys>y0-h_*b)&(ys<y0-h_*a)].mean(); BOK[0]=1 if sr(0,.02)>sr(.06,.10) else -1
    lo,hi=np.r_[[.85 if k[:3]=='шея' else .55 for k in ISK],-.2,-.12,-.2],np.r_[[1.25 if k[:3]=='шея' else 1.7 for k in ISK],.2,.12,.2]; s=least_squares(ost,np.r_[np.ones(n),0,0,0],bounds=(lo,hi),loss='soft_l1',diff_step=.004,x_scale=np.r_[np.ones(n),.3,.3,.3],max_nfev=22); q=s.x; e=np.abs(ost(q,True))*1000; z={**z0,'рост':rost,**{k:round(float(v),3) for k,v in zip(ISK,q)}}; podbor.T=T; return z,e
def golova_bin(f): b=open(f,'rb').read(); n=np.frombuffer(b[:4],'u4')[0]; H=json.loads(b[4:4+n]); o,l=H['ch']['P'][:2]; return np.frombuffer(b,'f4',l//4,4+n+o).reshape(-1,3).astype(float)
if __name__=='__main__':
    t0=time.time(); D=np.load(sys.argv[1]); z0=json.load(open(sys.argv[2],encoding='utf8')); kart=[a for a in sys.argv[4:]]; g=[a for a in kart if a.endswith('.bin')]; kart=[a for a in kart if not a.endswith('.bin')]; z,e=podbor(D,{k:v for k,v in z0.items() if k not in ISK},[m for f in kart[:2] for m in maska(f)][:2],golova_bin(g[0]) if g else None)
    im=Image.open(kart[0]).convert('RGB').resize([2*v for v in Image.open(kart[0]).size]); r=ImageDraw.Draw(im); k=0 # сверка: точки тела на рисунке, красные - мимо больше 10 мм
    for v,(x,y) in podbor.T.items():
        if v and len(kart)>1: break
        for a,b in zip(x,y): c=(255,40,40) if e[k] >10 else (20,230,90); r.ellipse([2*a-3,2*b-3,2*a+3,2*b+3],fill=c); k+=1
    im.save(sys.argv[3].replace('.json','_sverka.jpg'),quality=88)
    json.dump(z,open(sys.argv[3],'w',encoding='utf8'),ensure_ascii=False,indent=1); print('ползунки:',', '.join(f'{k} {z[k]:.2f}' for k in ISK)); print(f'край силуэта от рисунка, мм: среднее {e.mean():.1f}, 95% {np.percentile(e,95):.1f}, {time.time()-t0:.1f} с')
