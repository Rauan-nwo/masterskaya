# Походка по меркам живого человека: python -X utf8 tools/motion/pohodka.py запись.json ...  Числа из raw/research/2026-12-08-human-gait-biomechanics.md
# Бег: колено 40 при касании и до 60 в опоре - physio-pedia, остальное по памяти, приблизительно.
# Печатает таблицу: темп, шаг, опора, колено, таз, наклон, руки, перекат стопы. «!» - вне нормы.
import sys,json,os,warnings,numpy as np; warnings.simplefilter('ignore')
PAR=dict(Spine1='Hips',Spine2='Spine1',Chest='Spine2',Neck1='Chest',Neck2='Neck1',Head='Neck2',LeftShoulder='Chest',RightShoulder='Chest',LeftArm='LeftShoulder',RightArm='RightShoulder',LeftForeArm='LeftArm',RightForeArm='RightArm',LeftHand='LeftForeArm',RightHand='RightForeArm',LeftLeg='Hips',RightLeg='Hips',LeftShin='LeftLeg',RightShin='RightLeg',LeftFoot='LeftShin',RightFoot='RightShin',LeftToeBase='LeftFoot',RightToeBase='RightFoot')
NORM={'шаг':dict(темп=(95,130),шаг=(.65,.95),опора=(.56,.68),полёт=(0,.02),ход_таза=(.02,.07),вбок=(.02,.08),кол_кас=(0,14),кол_опора=(8,26),кол_мах=(52,75),наклон=(-3,8),рука=(20,60),локоть=(5,50),пятка=(8,35),толчок=(30,75),ширина=(.02,.16),право_лево=(0,.06)),
 'бег':dict(темп=(150,200),шаг=(1.0,2.6),опора=(.22,.45),полёт=(.08,.6),ход_таза=(.05,.13),вбок=(0,.05),кол_кас=(10,40),кол_опора=(35,60),кол_мах=(80,135),наклон=(4,18),рука=(40,110),локоть=(60,115),пятка=(-12,25),толчок=(30,85),ширина=(-.02,.12),право_лево=(0,.06))}
def qr(q,v): # x y z w
    u=q[...,:3];w=q[...,3:];t=2*np.cross(u,v);return v+w*t+np.cross(u,t)
def fk(j):
    n=j['names'];I={k:i for i,k in enumerate(n)}
    if 'P' in j:return I,np.array(j['P'],float),None,np.array(j['rest'],float) # уже на герое
    R=np.array(j['rot'],float);rest=np.array(j['rest'],float);P=np.zeros((len(R),len(n),3));P[:,I['Hips']]=np.array(j['pos'],float)[:,0]
    for k in n:
        if k in PAR:p=PAR[k];P[:,I[k]]=P[:,I[p]]+qr(R[:,I[p]],np.broadcast_to(rest[I[k]]-rest[I[p]],(len(R),3)))
    return I,P,R,rest
sg=lambda x,s:np.apply_along_axis(lambda a:np.convolve(np.pad(a,int(3*s)+1,mode='edge'),(lambda k:k/k.sum())(np.exp(-np.arange(-int(3*s)-1,int(3*s)+2)**2/(2*s*s))),'valid'),0,x)
def mera(f,a=None,b=None):
    j=json.load(open(f));fps=j['fps'];I,P,R,rest=fk(j);g=lambda k:P[:,I[k]]
    L=np.linalg.norm(rest[I['LeftLeg']]-rest[I['LeftShin']])+np.linalg.norm(rest[I['LeftShin']]-rest[I['LeftFoot']]);H=g('Hips');n=len(H);v=np.gradient(sg(H,fps*.12),axis=0)*fps;sp=np.hypot(v[:,0],v[:,2]);fl=min(P[:,I['LeftToeBase'],1].min(),P[:,I['RightToeBase'],1].min())
    # опора: точка стопы, которая ближе к полу, почти не едет
    con={};strike={}
    for S in('Left','Right'):
        an,to=g(S+'Foot'),g(S+'ToeBase');va=np.linalg.norm(np.gradient(an,axis=0),axis=1)*fps;vt=np.linalg.norm(np.gradient(to,axis=0),axis=1)*fps;ra=rest[I[S+'Foot'],1];rt=rest[I[S+'ToeBase'],1];th=max(.45,.22*np.median(sp))
        c=((vt<th)&(to[:,1]-fl<.055))|((va<th)&(an[:,1]-fl<ra-rt+.075));
        i=0 # дырки и всплески до 2 кадров
        while i<n:
            k=i
            while k<n and c[k]==c[i]:k+=1
            if k-i<=max(1,int(.05*fps)) and i>0 and k<n:c[i:k]=not c[i]
            i=k
        con[S]=c;strike[S]=[i for i in range(1,n) if c[i] and not c[i-1]]
    fast=sp>.75*np.percentile(sp,80);cyc=[]
    for S in con:
        for p,q in zip(strike[S],strike[S][1:]):
            if fast[p:q].all() and .4<(q-p)/fps<1.6:cyc.append((S,p,q))
    if len(cyc)<2:return None
    ang=lambda a,b:np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.linalg.norm(a,axis=-1)/np.linalg.norm(b,axis=-1),-1,1)))
    out={k:[] for k in NORM['шаг']};side={'Left':[],'Right':[]};T=[]
    for S,p,q in cyc:
        O='Right' if S=='Left' else 'Left';s=slice(p,q);d=H[q]-H[p];D=np.hypot(d[0],d[2]);fw=np.array([d[0],0,d[2]])/D;lt=np.array([fw[2],0,-fw[0]])*(1 if S=='Left' else -1);T.append((q-p)/fps)
        kn=ang(g(S+'Shin')-g(S+'Leg'),g(S+'Foot')-g(S+'Shin'));el=ang(g(S+'ForeArm')-g(S+'Arm'),g(S+'Hand')-g(S+'ForeArm'));c=con[S][s];off=p+int(np.argmin(c)) if not c.all() else q
        out['темп'].append(120*fps/(q-p));out['шаг'].append(D/2/L);out['опора'].append(c.mean());out['полёт'].append((~con['Left'][s]&~con['Right'][s]).mean())
        y=H[s,1];out['ход_таза'].append((y.max()-y.min()));w=(H[s]-H[p])@lt;w=w-np.linspace(0,w[-1],len(w));out['вбок'].append(np.ptp(w))
        out['кол_кас'].append(kn[p]);out['кол_опора'].append(kn[p:p+max(2,int(.5*(off-p)))].max());out['кол_мах'].append(kn[off:q].max() if off<q else 0)
        t=g('Neck1')[s]-g('Hips')[s];t0=rest[I['Neck1']]-rest[I['Hips']];out['наклон'].append(np.degrees(np.arctan2(t@fw,t[:,1])-np.arctan2(t0[2],t0[1])).mean())
        u=g(S+'ForeArm')[s]-g(S+'Arm')[s];A=np.degrees(np.arctan2(u@fw,-u[:,1]));out['рука'].append(np.ptp(A));out['локоть'].append(el[s].mean())
        ft=g(S+'ToeBase')-g(S+'Foot');f0=rest[I[S+'ToeBase']]-rest[I[S+'Foot']];pit=np.degrees(np.arctan2(ft[:,1],np.hypot(ft[:,0],ft[:,2]))-np.arctan2(f0[1],np.hypot(f0[0],f0[2])));out['пятка'].append(pit[max(0,p-round(.035*fps)):p+round(.035*fps)+1].max());out['толчок'].append(-pit[max(p,off-round(.1*fps)):off+round(.1*fps)].min())
        m=(p+off)//2;om=[k for k in range(p,q) if con[O][k]] or [m];out['ширина'].append(((g(S+'Foot')[m]-H[m])@lt)+((g(O+'Foot')[om[len(om)//2]]-H[om[len(om)//2]])@-lt));side[S].append((q-p,c.mean(),D))
    r={k:float(np.median(v)) for k,v in out.items()};sl=[abs(np.mean([x[i] for x in side['Left']])-np.mean([x[i] for x in side['Right']]))/np.mean([x[i] for x in side['Left']+side['Right']]) for i in(1,)] if side['Left'] and side['Right'] else [0];r['право_лево']=float(max(sl));r['скорость']=float(np.median(sp[fast]));r['циклов']=len(cyc)
    # лучший цикл для повтора: две одинаковые позы через круг
    best=(9,);X=P-H[:,None]*[1,0,1]
    for S,p,q in cyc:
        for a in range(max(1,p-3),p+4):
            for b in range(q-3,min(n-1,q+4)):
                e=np.linalg.norm(X[a]-X[b],axis=-1).max()+.5*np.linalg.norm((X[a+1]-X[a-1])-(X[b+1]-X[b-1]),axis=-1).max()
                if e<best[0]:best=(float(e),a,b)
    r['круг']=best;return r
if __name__=='__main__':
    ks=list(NORM['шаг']);print(f"{'':26}"+' '.join(f'{k[:9]:>9}' for k in ks)+'  скорость, м/с | круг: разрыв мм, кадры')
    for f in sys.argv[1:]:
        r=mera(f);nm=os.path.basename(f)[:-5]
        if not r:print(f'{nm:26} ровных шагов нет');continue
        t='бег' if r['полёт']>.05 or r['скорость']>2.6 else 'шаг';N=NORM[t];bad=0;row=[]
        for k in ks:
            ok=N[k][0]<=r[k]<=N[k][1];bad+=not ok;row.append(f"{r[k]:.{0 if abs(r[k])>=10 else 2}f}{'' if ok else '!'}".rjust(9))
        print(f'{nm[:18]:18} {t} {bad:>2}!'+' '.join(row)+f"  {r['скорость']:.2f} ({r['циклов']}) | {r['круг'][0]*1000:.0f}, {r['круг'][1:]}")
