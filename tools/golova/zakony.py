# Закономерности головы: средняя голова по сканам людей (ICT-FaceKit) и наш герой в долях высоты головы. python -X utf8 zakony.py lyudi.npz svoya.npz out.json
import sys,json,numpy as np
Z=np.load(sys.argv[1]); LM=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
def human(V):
    L=V[LM]; top=V[:,1].max(); H=top-L[8,1]; y=lambda v:(top-v)/H; sk=V[(V[:,1]>L[27,1]+1)]; w=lambda a,b:abs(L[a,0]-L[b,0])/H; mid=V[np.abs(V[:,0])<.35]
    return dict(глаза=y(L[[36,39,42,45],1].mean()),низ_носа=y(L[33,1]),рот=y(L[[62,66],1].mean()),ширина_черепа=(sk[:,0].max()-sk[:,0].min())/H,длина_черепа=(mid[mid[:,1]>L[27,1],2].max()-V[:,2].min())/H,скулы=w(2,14),челюсть=w(4,12),подбородок=w(7,9),ширина_носа=w(31,35),ширина_рта=w(48,54),глаз_ширина=(w(36,39)+w(42,45))/2,между_глаз=w(39,42),нос_вперёд=(L[30,2]-L[33,2])/H,нос_над_щекой=(L[30,2]-L[[31,35],2].mean())/H,глазница_глубина=(L[27,2]-L[[39,42],2].mean())/H,подбородок_против_лба=(L[8,2]-mid[(mid[:,1]>L[27,1]+3)&(mid[:,1]<L[27,1]+5),2].max())/H)
A=human(Z["N"]); K=list(A); mu=np.array([A[k] for k in K])
z=np.load(sys.argv[2]); R=z['R']; nf,nt=R.shape; T,F=np.meshgrid(np.arange(nt)/nt*2*np.pi,np.linspace(-1.43,np.pi/2,nf)); P=np.array([0,1.7,.022])+np.stack([np.sin(T)*np.cos(F),np.sin(F),np.cos(T)*np.cos(F)],-1)*R[...,None]; TOP=P[...,1].max(); HH=.286; f=P[(np.cos(T)>.2)&(F>-.75)]
from scipy.spatial import cKDTree
t=cKDTree(f[:,:2]); at=lambda x,p:f[t.query([x*HH,TOP-p*HH])[1]]; row=lambda p:f[np.abs(f[:,1]-(TOP-p*HH))<.0015]; al=P.reshape(-1,3); hw=lambda p:2*np.abs(al[np.abs(al[:,1]-(TOP-p*HH))<.0015][:,0]).max()/HH; up=al[al[:,1]>TOP-.5*HH]; md=f[np.abs(f[:,0])<.002]
hero=dict(глаза=.565,низ_носа=.775,рот=.838,ширина_черепа=2*np.abs(up[:,0]).max()/HH,длина_черепа=(up[:,2].max()-up[:,2].min())/HH,скулы=hw(.66),челюсть=hw(.84),подбородок=.20,ширина_носа=.09,ширина_рта=.156,глаз_ширина=.192,между_глаз=.12,нос_вперёд=(md[(md[:,1]<TOP-.68*HH)&(md[:,1]>TOP-.77*HH),2].max()-at(0,.785)[2])/HH,нос_над_щекой=(md[(md[:,1]<TOP-.68*HH)&(md[:,1]>TOP-.77*HH),2].max()-(at(.045,.762)[2]+at(-.045,.762)[2])/2)/HH,глазница_глубина=(at(0,.56)[2]-(at(.06,.572)[2]+at(-.06,.572)[2])/2)/HH,подбородок_против_лба=(at(0,.985)[2]-md[(md[:,1]<TOP-.30*HH)&(md[:,1]>TOP-.42*HH),2].max())/HH)
o={}
for i,k in enumerate(K): s=hero[k]-mu[i]; o[k]=[round(float(x),3) for x in (mu[i],hero[k],s)]; print(f"{k:24s} человек {mu[i]:.3f}   герой {hero[k]:.3f}   {s:+.3f}")
json.dump(o,open(sys.argv[3],'w',encoding='utf8'),ensure_ascii=False)
