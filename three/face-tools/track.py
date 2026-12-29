# Дорожка лица: звуки -> губы, эмоции по смыслу, моргания, взгляд, голова. 30 кадров/с.
import json,wave,numpy as np
FPS=30; w=wave.open('voice.wav'); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; DUR=len(a)/sr; n=int(round(DUR*FPS)); T=np.arange(n)/FPS
S=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
env=np.array([np.sqrt((a[max(0,int((t-.03)*sr)):int((t+.03)*sr)]**2).mean()+1e-12) for t in T]); env=np.clip(env/np.percentile(env[env>.01],85),0,1.25)
# слова: начало привязано к границам речи по тишине
W=[('приве́т',.60,.99),('я',1.21,1.36),('живу́',1.36,1.68),('внутри́',1.68,1.99),('твоего́',1.99,2.34),('ноутбу́ка',2.34,3.04),('ещё́',3.76,4.02),('у́тром',4.02,4.36),('я',4.36,4.48),('бы́л',4.48,4.68),('манеке́ном',4.68,5.37),('а',5.74,5.82),('тепе́рь',5.82,6.04),('уме́ю',6.04,6.34),('удивля́тся',6.34,7.05),('зли́тся',7.77,8.48),('и',9.42,9.53),('да́же',9.53,9.74),('улыба́тся',9.74,10.33),('ну',10.88,10.97),('што́',10.97,11.21),('снима́ем',11.48,11.82),('пе́рвый',11.82,12.08),('ро́лик',12.08,12.43)]
# цель губ: [челюсть, воронка, трубочка, растяжка, верхняя губа вверх, нижняя вниз, губы сомкнуты, нижняя губа к зубам, кончик языка]
P={'а':(.40,0,0,.10,.14,.26,0,0,0),'о':(.27,.52,.22,0,.08,.16,0,0,0),'у':(.12,.34,.72,0,0,.06,0,0,0),'э':(.27,0,0,.24,.12,.24,0,0,0),'и':(.12,0,0,.38,.12,.20,0,0,0),'ы':(.15,0,0,.26,.10,.20,0,0,0),
 'м':(.02,0,.05,0,0,0,1,0,0),'в':(.07,.05,0,0,.16,0,0,.85,0),'л':(.17,0,0,.06,.06,.16,0,0,.8),'д':(.10,0,0,.12,.06,.18,0,0,.6),'с':(.05,0,0,.26,.10,.22,0,0,.2),'ш':(.09,.55,.22,0,.10,.14,0,0,.2),'р':(.15,.06,0,.06,.06,.14,0,0,.7),'к':(.17,0,0,.06,.05,.12,0,0,0),'й':(.10,0,0,.22,.05,.14,0,0,0)}
M=dict(zip('аоуэиыбпмвфлнтдсзцшжщчркгхй','аоуэиымммввлдддсссшшшшрккки')); M['й']='й'; M['н']='д'; M['л']='л'
soft={'я':'йа','ё':'йо','ю':'йу','е':'э'}
seg=[]
for wd,t0,t1 in W:
    ph=[]; i=0; first=True
    while i<len(wd):
        c=wd[i]; st=i+1<len(wd) and wd[i+1]=='\u0301'; i+=2 if st else 1
        if c in 'ьъ': continue
        q=soft.get(c,c); q=q if (first or len(q)==1 or (ph and ph[-1][0] in 'аоуэиы')) else q[-1]
        for k,z in enumerate(q):
            v=z in 'аоуэиы'; one=sum(x in 'аоуэиыяёюе' for x in wd)==1; s=st or (v and one and c in 'аоуэиыяёюе' and wd!='а')
            z2='а' if (z=='о' and not s) else z
            ph.append((M.get(z2,z2),1.65 if (v and s) else 1.0 if v else .75, 1.0 if (s or not v) else .68))
        first=False
    tot=sum(p[1] for p in ph); t=t0
    for m,d,am in ph: L=(t1-t0)*d/tot; seg.append((m,t,t+L,am)); t+=L
tt=T+.045   # губы опережают звук
num=np.zeros((n,9)); den=np.full(n,.10); lip=np.zeros(n); bite=np.zeros(n)
for m,t0,t1,am in seg:
    c=(t0+t1)/2; h=(t1-t0)/2+.030; g=np.exp(-((tt-c)/h)**2*1.1); d=1.5 if m in 'мв' else 1.0; v=np.array(P[m])*am; v[0]*=1.0
    num+=np.outer(g*d,v); den+=g*d
    if m=='м': lip=np.maximum(lip,np.exp(-((tt-c)/max(.042,(t1-t0)/2))**2*1.2))
    if m=='в': bite=np.maximum(bite,.85*np.exp(-((tt-c)/max(.045,(t1-t0)/2))**2))
V=num/den[:,None]; talk=np.clip(env*1.6,0,1); talk=np.convolve(np.pad(talk,2,'edge'),[.1,.2,.4,.2,.1],'valid')
lip=np.clip(lip*1.25,0,1); jaw=1.45*V[:,0]*(.6+.5*np.clip(env,0,1.1))*(1-.95*lip)*(1-.6*bite); V[:,3:6]*=1.2
R={}
def add(k,v,both=True):
    for q in ([k+'L',k+'R'] if both else [k]): R[q]=R.get(q,0)+v
# эмоции: плавные включения (начало, пик, спад, конец)
def E(a,b,c,d): return S(a,b,T)*(1-S(c,d,T))
hi=E(.15,.55,1.0,1.9); sad=E(3.35,3.95,5.3,5.75); sur=E(5.95,6.42,7.18,7.52); ang=E(7.40,7.74,8.75,9.25); joy=E(9.15,9.85,10.45,11.2); ask=E(10.75,11.05,12.3,12.8); fin=S(12.2,12.75,T)
base=.10
smile=.10+.34*hi+.10*E(1.2,1.6,2.9,3.4)+.80*joy+.34*ask+.74*fin-.10*sad-.10*sur-.10*ang
wink=E(12.72,12.80,12.92,13.06)
add('mouthCornerPull',np.clip(smile,0,1)); add('eyeCheekRaise',np.clip(.06+.10*hi+.52*joy+.14*ask+.50*fin,0,1)+.0); add('mouthDimple',.15*joy+.15*fin)
add('browRaiseIn',.03+.35*E(.35,.6,.9,1.3)+.62*sad+.88*sur+.18*joy+.22*fin); add('browRaiseOuter',.02+.38*E(.35,.6,.9,1.3)+.90*sur+.15*joy); add('browLateral',.30*sad+.55*ang)
R['browRaiseOuterL']+=.70*ask; R['browRaiseInL']+=.42*ask; R['browDownR']=R.get('browDownR',0)+.28*ask
add('browDown',.95*ang+.10*sad); add('eyeWiden',.78*sur+.30*ang*0); add('eyeSquintInner',.55*ang+.18*joy); add('noseWrinkle',.52*ang); add('noseNostrilDilate',.55*ang+.12*sur)
add('mouthCornerDepress',.42*sad+.38*ang); add('eyeFaceScrunch',.18*ang)
hold=E(8.42,8.58,8.85,9.2); add('mouthPressU',.7*hold); add('mouthPressD',.7*hold); add('jawChinRaiseD',.45*hold+.18*sad*(1-talk)); 
add('mouthUpperLipRaise',V[:,4]+.30*ang*talk+.14*joy); add('mouthLowerLipDepress',V[:,5]+.18*ang*talk+.10*joy+.10*fin); add('mouthStretch',V[:,3]+.18*ang*talk)
rd=1-.45*np.clip(smile,0,1)
for q in ('UL','UR','DL','DR'): R['mouthFunnel'+q]=V[:,1]*rd+.22*sur*(1-talk); R['mouthLipsPurse'+q]=V[:,2]*rd; R['mouthLipsTogether'+q]=lip*np.clip(jaw*0+.95,0,1)
add('mouthLowerLipTowardsTeeth',bite); add('mouthLowerLipRollIn',.42*bite)
R['jawOpen']=np.clip(jaw+.30*E(6.9,7.12,7.2,7.5)+.10*joy*(1-lip)+.13*fin+.04*sur,0,.8); R['tongueTipUp']=V[:,8]*.8; R['tongueUp']=V[:,8]*.35
# моргания: быстрее закрыть, медленнее открыть
bl=np.zeros(n)
for t in (.32,2.36,3.62,5.60,7.46,9.30,10.80,11.40): bl=np.maximum(bl,S(t-.07,t,T)*(1-S(t+.035,t+.17,T)))
R['eyeBlinkL']=np.clip(bl+.05,0,1); R['eyeBlinkR']=np.clip(np.maximum(bl,wink)+.05,0,1); R['eyeCheekRaiseR']=R['eyeCheekRaiseR']+.35*wink
# взгляд: в камеру, короткие перескоки по смыслу
def step(k): 
    o=np.zeros(n); p=0
    for t,v in k: o+= (v-p)*S(t,t+.055,T); p=v
    return o
rng=np.random.default_rng(5); gx=step([(1.30,.10),(1.72,-.16),(2.40,0),(3.60,.34),(4.70,.26),(5.62,0),(7.46,-.05),(9.30,.18),(9.72,0),(10.82,-.22),(11.42,0)]); gy=step([(1.72,-.14),(2.40,0),(3.60,-.24),(5.62,0),(6.4,.05),(7.46,-.04),(10.82,.16),(11.42,0)])
mic=np.interp(T,np.arange(0,DUR+.5,.42),rng.normal(0,.012,len(np.arange(0,DUR+.5,.42)))); gx=gx+mic; gy=gy+mic[::-1]*.7
for s in 'LR': R['eyeLookLeft'+s]=np.clip(gx,0,1); R['eyeLookRight'+s]=np.clip(-gx,0,1); R['eyeLookUp'+s]=np.clip(gy,0,1); R['eyeLookDown'+s]=np.clip(-gy,0,1)
# голова: yaw, tilt, nod (градусы). Кивки на ударных словах, сглажено
def bump(t,wd,amp): return amp*np.exp(-((T-t)/wd)**2)
nod=bump(.78,.13,3.2)+bump(1.55,.14,1.6)+bump(2.62,.16,2.4)+bump(5.0,.20,1.8)+bump(6.72,.14,-2.0)+bump(8.02,.12,4.6)+bump(10.0,.18,-2.2)+bump(11.7,.15,1.8)+bump(12.2,.15,2.0) + 3.2*sad-4.6*sur+4.0*ang-1.5*joy-1.2*fin
yaw=5.0*np.convolve(np.pad(gx,6,'edge'),np.ones(13)/13,'valid')*2.6+1.4*np.sin(T*1.3)+3.0*ask-2*ang; tilt=3.2*hi*0+4.2*ask+3.0*sad-3.4*fin+1.2*np.sin(T*.9+1)+2.2*joy
k=np.exp(-np.linspace(-1.8,1.8,7)**2); k/=k.sum(); sm=lambda x:np.convolve(np.pad(x,3,'edge'),k,'valid')
head=np.stack([sm(yaw),sm(tilt),sm(nod)],1)
out={q:np.clip(v,0,1).round(4).tolist() for q,v in R.items()}
json.dump({'fps':FPS,'n':n,'raw':out,'head':head.round(3).tolist(),'shrug':np.round(ask+.6*sur,3).tolist()},open('track.json','w'))
print('кадров',n,'каналов',len(out),'челюсть макс',round(max(out['jawOpen']),2)); lab=dict(П=.78,М=4.72)
print('смыкания губ (м/б/п):',[round(float(x),2) for x in T[(lip>.9)&(np.r_[0,lip[:-1]]<=.9)]])
