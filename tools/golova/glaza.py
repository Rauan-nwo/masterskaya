# Веки с листов эмоций -> дописывает "глаза" в rot.json: верх и низ верхних ресниц, нижнее веко - сдвиг от спокойного. python -X utf8 glaza.py листы.json rot.json [проверка.png]
# листы.json, глаз: [угол, кончик ресниц, сдвиг по высоте] - где глаз на листе этого героя (пишет tools/geroy/obrazec_emo.py)
import sys,json,numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import label,binary_opening,binary_dilation,gaussian_filter1d,median_filter
C=json.load(open(sys.argv[1],encoding='utf8')); X0,TOPY,HH=C['ось'],C['верх'],C['высота']; K=6; AX=np.linspace(.078,.306,39); g0,g1,gy=C.get('глаз',[.078,.305,0]); MX=lambda q:g0+(q-.078)*(g1-g0)/.227 if 'глаз' in C else q; R={}; pic=[]
for nm in C['глаза']:
    f,row=C['рты'][nm]; I=Image.open(C['папка']+'/'+f).convert('RGB'); y0=round(TOPY+row*C['ряд']+(.415-gy)*HH); x0=round(X0+(MX(.078)-.023)*HH); w0,h0=88,68; B=I.crop((x0,y0,x0+w0,y0+h0)); a=np.asarray(B.resize((w0*K,h0*K),Image.LANCZOS)).astype(float); L=a@[.3,.59,.11]
    ux=lambda q:(MX(q)*HH+X0-x0)*K; uy=lambda j:((j+.5)/K+y0-TOPY-row*C['ряд'])/HH; blk=L<50; yy,xx=np.mgrid[-5:6,-5:6];
    for rr,tm in ((30,50),(12,62),(4,75)): # тонкие ресницы (у мужчин, у широко открытых глаз) крупной кистью не берутся
        blk=L<tm; blk=blk&(a[...,2]-a[...,0]<14) if 'глаз' in C else blk; core=binary_opening(blk,yy**2+xx**2<=rr); m=core
        for _ in range(7): m=binary_dilation(m,np.ones((3,3)))&blk
        lb,n=label(m); kx,ky=(ux(.078)+ux(.305))/2,h0*K*.55; k=np.argmax([0]+[(q_:=lb==i).sum()*(np.exp(-((np.where(q_)[1].mean()-kx)/(.3*w0*K))**2-((np.where(q_)[0].mean()-ky)/(.3*h0*K))**2) if 'глаз' in C else 1) for i in range(1,n+1)]); # ближе к месту глаза, а не самое большое пятно
        m=lb==k; skin=np.array([251,216,188.]); ds=np.abs(a-skin).max(2); tep=(a[...,0]-a[...,2]>45) if 'глаз' in C else ds>=0; # белок глаза холоднее кожи
        t,b,l=[],[],[]
        for q in AX:
            i=int(np.clip(round(ux(q)),1,w0*K-2)); y=np.where(m[:,i])[0]
            if len(y)<4: t.append(np.nan);b.append(np.nan);l.append(np.nan);continue
            run=y[:np.argmax(np.r_[np.diff(y)>2,True])+1]; e=min(run[-1],run[0]+.036*HH*K); t.append(uy(run[0]));b.append(uy(e)); j=int(e)+3
            while j<h0*K-1 and not ((ds[j:j+15,i]<34)&(tep[j:j+15,i])).all(): j+=1
            l.append(uy(j-1))
        if np.isfinite(t).sum()>=20: break
    if 'глаз' in C: # зрачок сливается с ресницей: где она вдруг толще соседей, низ берём по соседям
        T_,B_=np.array(t),np.array(b); h_=B_-T_; ok=np.isfinite(h_); w=h_>1.35*np.nanmedian(h_); good=ok&~w; b=list(np.where(ok&w,T_+np.interp(AX,AX[good],h_[good]),B_))
    R[nm]=[np.array(v) for v in (t,b,l)]
    for v in R[nm]: ok=np.isfinite(v); v[ok]=median_filter(v[ok],7,mode='nearest')
    J=B.resize((w0*K,h0*K),Image.LANCZOS); d=ImageDraw.Draw(J)
    for v,c in zip(R[nm],('#00d0ff','#ff00ff','#00ff60')): d.line([(ux(q),(p*HH+TOPY+row*C['ряд']-y0)*K) for q,p in zip(AX,v) if p==p],fill=c,width=3)
    pic.append(J)
z=R['спокойно']; O={}
for nm,v in R.items():
    o=[]
    for i in range(3): d=v[i]-z[i]; ok=np.isfinite(d)&((AX<.236)&(AX>.10) if i==2 else True); d=np.interp(AX,AX[ok],d[ok]); o.append(np.round(gaussian_filter1d(d,1.3,mode='nearest'),4).tolist())
    if 'глаз' in C: k_=np.clip((AX-.078)/.024,0,1); o[2]=np.round(np.array(o[2])*k_+np.array(o[1])*(1-k_),4).tolist() # у внутреннего угла веки сходятся
    O[nm]=o; c=11; print(f"{nm:9s} ресницы сверху {o[0][c]:+.3f} снизу {o[1][c]:+.3f} нижнее веко {o[2][c]:+.3f}")
J=json.load(open(sys.argv[2],encoding='utf8')); J['глаза']=dict(x=[.078,.306],**O); json.dump(J,open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False)
if len(sys.argv)>3: w,h=pic[0].size; W=Image.new('RGB',(w*4,h*3)); [W.paste(p,(i%4*w,i//4*h)) for i,p in enumerate(pic)]; W.save(sys.argv[3])
