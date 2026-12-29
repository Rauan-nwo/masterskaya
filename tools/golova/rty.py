# Рты с листов эмоций -> rot.json: край рта сверху и снизу, полосы зубов, верх языка. python -X utf8 rty.py листы.json rot.json [проверка.png]
# Всё в долях высоты головы от линии спокойного рта: x вправо от зрителя, y вниз. 25 точек от левого угла к правому, у углов гуще (x = середина + полуширина*sin).
import sys,json,numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import label,binary_fill_holes,gaussian_filter1d
C=json.load(open(sys.argv[1],encoding='utf8')); M,X0,TOPY,HH,YR=C['мм'],C['ось'],C['верх'],C['высота'],C['рот']; K=6; NS=25; S=np.sin(np.linspace(-1,1,NS)*np.pi/2); out={}; pic=[]; BAZA=Image.open(C['папка']+'/'+C['рты']['спокойно'][0]).convert('RGB')
for nm,(f,row) in C['рты'].items():
    I=Image.open(C['папка']+'/'+f).convert('RGB')
    for NY in (46,60,74): # большой крик выходит за низ окна: берём окно выше
        cy=TOPY+row*C['ряд']+YR*HH; x0,y0=X0-62,cy-46; B=I.crop((round(x0),round(y0),round(x0)+124,round(y0)+46+NY)); x0,y0=round(x0),round(y0); a=np.asarray(B.resize((124*K,(46+NY)*K),Image.LANCZOS)).astype(float); L=a@[.3,.59,.11]; r,g,b=a[...,0],a[...,1],a[...,2]
        dark=L<152; ux=lambda i:((i+.5)/K+x0-X0)/HH; uy=lambda j:((j+.5)/K+y0-cy)/HH
        lb,n=label(~dark); kn=lb[2,62*K]; kn=kn if kn and (lb==kn).mean()>.2 else np.bincount(np.r_[lb[:,0],lb[:,-1]])[1:].argmax()+1; sky=lb==kn; ins=~sky; lb,n=label(ins) # всё, что не достать снаружи, не пересекая тушь
        c=[(abs(np.where(lb==k)[0].mean()-46*K)+abs(np.where(lb==k)[1].mean()-62*K)-.004*(lb==k).sum()-(.5*np.ptp(np.where(lb==k)[1]) if 'глаз' in C else 0),k) for k in range(1,n+1) if (lb==k).sum()>60*K]; k=min(c)[1]; m=lb==k; y_=np.where(m)[0].mean(); w_=[j for _,j in c if j!=k and (np.where(lb==j)[0].max()-np.where(lb==j)[0].min())<9*K and abs(np.where(lb==j)[0].mean()-y_)<4.5*K and abs(np.where(lb==j)[1].mean()-62*K)<30*K]
        for j in w_: m|=lb==j # линию закрытого рта художник рвёт посередине
        if m[-2:].sum()==0 or NY==74: break
    m=binary_fill_holes(m); ys,xs=np.where(m); vy=np.median(m.sum(0)[m.sum(0)>0]); xl,xr=xs.min(),xs.max(); zak=vy<5*K
    pen=0 if zak else .5*K*1.6 # середина линии туши
    cols=[(xl+xr)/2+(xr-xl)/2*s*(1 if zak else 1-.0) for s in S]; T=[];D=[];tu=[];tl=[];tg=[]
    for q in cols:
        i=int(np.clip(round(q),xl+1,xr-1)); y=np.where(m[:,i])[0]; y=y if len(y) else np.array([-1]); t,d=y.min(),y.max()
        if zak: t=d=(t+d)/2; T.append(t);D.append(d);tu.append(0);tl.append(0);tg.append(1);continue
        w=(np.minimum(np.minimum(r,g),b)[:,i]>195)&(b[:,i]>205); pk=(r-g>58)[:,i]&(r[:,i]>150)&(b[:,i]<150); h=max(1,d-t); z=np.arange(len(w)); wu=z[w&m[:,i]&(z<t+h*.62)]; wl=z[w&m[:,i]&(z>t+h*.62)]; p=z[pk&m[:,i]]; T.append(t+min(pen,h/2));D.append(d-min(pen,h/2)); tu.append(max(0,wu.max()-t-pen)/K/HH if len(wu)>K*.7 else 0); tl.append(max(0,d-pen-wl.min())/K/HH if len(wl)>K*.7 else 0); tg.append((p.min()-t)/h if len(p)>K else 1)
    T=np.array([uy(v) for v in T]);D=np.array([uy(v) for v in D]); sm=lambda v,q=.8:np.r_[v[0],gaussian_filter1d(np.asarray(v,float),q,mode='nearest')[1:-1],v[-1]]; T,D=sm(T),sm(D)
    if zak: tt=np.array([t_ for t_ in T]); md=np.median(tt[tt>uy(2)]); e=np.where((np.abs(S)<.97)&(tt>uy(2))&(np.abs(tt-md)<(.012 if nm!='усмешка' else .05)))[0]; T=np.interp(S,S[e],T[e]); T=D=sm(T,1.5)
    else: e0,e1=(T[0]+D[0])/2,(T[-1]+D[-1])/2; T[0]=D[0]=e0; T[-1]=D[-1]=e1
    clen=float(np.mean((np.array(tu)+np.array(tl))[6:-6]/np.maximum(1e-4,(D-T)[6:-6]))) if not zak else 0
    if clen>.8: tu=list(D-T); tl=[0]*NS; tg=[1]*NS
    if nm not in C.get('кривые',['боль','усмешка','злость']): # лицо ровное: левая и правая половина одинаковы
        f2=lambda v:(np.asarray(v,float)+np.asarray(v,float)[::-1])/2; T,D,tu,tl,tg=map(f2,(T,D,tu,tl,tg)); xl,xr=X0-x0-(xr-xl)/2/K,X0-x0+(xr-xl)/2/K; xl,xr=xl*K-.5,xr*K-.5
    xc,hw=ux((xl+xr)/2),(xr-xl)/2/K/HH-(0 if zak else pen/K/HH); q=dict(x=round(float(xc),4),w=round(float(hw),4),T=np.round(T,4).tolist(),D=np.round(D,4).tolist(),zu=np.round(sm(tu),4).tolist(),zl=np.round(sm(tl),4).tolist(),ya=np.round(sm(tg,1.2),3).tolist(),clen=int(clen>.8)); out[nm]=q
    ch=lambda A:max([int(y.max()) if len(y:=np.where(A[round(TOPY+row*C['ряд']+.92*HH):round(TOPY+row*C['ряд']+1.06*HH),x].sum(1)<150)[0]) else -1 for x in range(round(X0)-18,round(X0)+28,3)]); q['j']=round(max(0,ch(np.asarray(I).astype(int))-ch(np.asarray(BAZA).astype(int)))/HH,4); q['puck']={'О':.55,'У':1,'удивление':.35}.get(nm,0)
    J=B.resize((124*4,(46+NY)*4),Image.LANCZOS); d=ImageDraw.Draw(J); px=lambda x,y:((x*HH+X0-x0)*4,(y*HH+cy-y0)*4); xx=q['x']+q['w']*S
    for v,cc in ((T,'#00d0ff'),(D,'#00ff60'),(T+np.array(q['zu']),'#ff00ff'),(D-np.array(q['zl']),'#ffcc00'),(T+(D-T)*np.array(q['ya']),'#ffffff')): d.line([px(*p) for p in zip(xx,v)],fill=cc,width=2)
    pic.append(J); print(f"{nm:9s} полуширина {hw:.3f} верх {T.min():+.3f} низ {D.max():+.3f} углы {T[0]:+.3f} {T[-1]:+.3f} зубы {max(q['zu']):.3f}/{max(q['zl']):.3f} язык с {min(q['ya']):.2f}",'закрыт' if zak else 'сжаты' if clen>.8 else '','подбородок',q['j'])
json.dump(dict(_='рты с листов эмоций, tools/golova/rty.py',рты=out),open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False)
if len(sys.argv)>3:
    w,h=max(p.width for p in pic),max(p.height for p in pic); W=Image.new('RGB',(w*5,h*((len(pic)+4)//5))); [W.paste(p,(i%5*w,i//5*h)) for i,p in enumerate(pic)]; W.save(sys.argv[3])
