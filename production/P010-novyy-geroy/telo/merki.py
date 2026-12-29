# Мерки с листов ChatGPT (refs/telo) - у каждого героя свои: пиксели -> метры. Рост с причёской 1.76. Всё остальное считается отсюда.
import numpy as np, os
from PIL import Image
S=1.76/990; SH=S/1.5557; SK=S/1.638                       # общий лист, лист штанов, лист куртки
# лист тела для сверки: имя, середина каждого вида (px), границы видов (px), полосы по высоте (px) для таблицы ошибок
LIST='t1.png'; CX=[247.5,614,930,1272]; LIM=[(19,462),(475,753),(831,1022),(1055,1496)]; POLOSY=((165,200,'плечи'),(200,340,'куртка'),(341,381,'талия'),(382,480,'таз'),(500,640,'бедро'),(640,720,'колено'),(720,860,'голень'),(880,1000,'ботинок'))
y1=lambda p:(1001-np.asarray(p,float))*S; ysh=lambda p:(988-np.asarray(p,float))*SH; yk=lambda p:1.758-(np.asarray(p,float)-60)*SK
def maska(f): a=np.asarray(Image.open(f).convert('RGB')).astype(int); bg=np.median(a[:8].reshape(-1,3),0); return np.abs(a-bg).max(-1)>14
def ryady(m,x0,x1,y): d=np.diff(np.r_[0,m[y,x0:x1].astype(int),0]); return [(s+x0,e+x0) for s,e in zip(np.where(d==1)[0],np.where(d==-1)[0]) if e-s>3]
def nogi(refs): # края штанов по строкам: спереди её правая нога (без ремешка), сбоку левая; карман и наколенник вычтены
    m=maska(os.path.join(refs,'d_shtany.png')); pered=[]; bok=[]
    for y in range(70,764,6):
        r=ryady(m,70,470,y); a=r[0]; o=(267-a[0])*SH; i=(267-a[1])*SH if len(r)>1 and y>196 else 0.; pered.append((ysh(y),o,i))
        b=ryady(m,495,740,y); bok.append((ysh(y),(653-min(q[0] for q in b))*SH,(653-max(q[1] for q in b))*SH))
    p=np.array(pered[::-1]); b=np.array(bok[::-1])
    def most(T,k,lo,hi): g=(T[:,0]<lo)|(T[:,0]>hi); T[:,k]=np.interp(T[:,0],T[g,0],T[g,k])
    most(p,1,ysh(374),ysh(198)); most(b,1,ysh(552),ysh(420))
    def gl(T,s=1.1):
        from scipy.ndimage import gaussian_filter1d as g; T[:,1:]=g(T[:,1:],s,axis=0,mode='nearest'); return T
    p=gl(p); b=gl(b); sd=.013*np.clip((b[:,0]-.25)/.8,0,1); b[:,1]+=sd; b[:,2]+=sd; r=.012*np.clip((.80-p[:,0])/.55,0,1)[:,None]; p[:,1:]+=r; return np.c_[p,b[:,1:]] # общий лист ставит голени шире листа штанов на 12 мм; y, наружу, внутрь, вперёд, назад
KOST=dict(Hips=(0,.985,.014),Spine=(0,1.105,.022),Spine1=(0,1.205,.020),Spine2=(0,1.305,.004),
 LeftShoulder=(.022,1.405,-.014),LeftArm=(.123,1.392,-.018),LeftUpLeg=(.084,.962,.014),LeftLeg=(.105,.583,.020),LeftFoot=(.139,.118,-.004),LeftToeBase=(.163,.040,.090))
SH0=np.array(KOST['LeftArm']); AD=np.array([1,-1,0])/2**.5; AO=np.array([1,1,0])/2**.5; UP=.226; LOW=.232 # рука в покое вниз под 45 градусов: d вдоль, o тыльной стороной
KG=dict(k=.764,y=.271,z=-.005) # голова: сжать в k раз и поставить на шею
