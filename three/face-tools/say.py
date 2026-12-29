# Губы по словам: python -X utf8 -I face-tools/say.py out.json  < описание JSON [{"id":1,"dur":1.65,"w":[["фу́х",.2,.42],...]}] ; на выходе 60 к/с, готовые каналы ARKit
import sys,json,re,numpy as np
src=open(sys.argv[2],encoding='utf8').read(); P=eval(re.search(r"^P=(\{.*?\n.*?\})$",src,re.M).group(1)); MM=dict(zip('аоуэиыбпмвфлнтдсзцшжщчркгхй','аоуэиымммввлдддсссшшшшрккки')); MM.update({'й':'й','н':'д','л':'л'}); soft={'я':'йа','ё':'йо','ю':'йу','е':'э'}; out={}
for L in json.loads(sys.stdin.buffer.read().decode('utf8')):
    n=int(L['dur']*60)+20; T=np.arange(n)/60-.0; seg=[]
    for wd,t0,t1 in L['w']:
        ph=[];i=0;first=True
        while i<len(wd):
            c=wd[i]; st=i+1<len(wd) and wd[i+1]=='\u0301'; i+=2 if st else 1
            if c in 'ьъ': continue
            q=soft.get(c,c); q=q if (first or len(q)==1 or (ph and ph[-1][0] in 'аоуэиы')) else q[-1]
            for z in q:
                v=z in 'аоуэиы'; z2='а' if z=='о' and not st else z; ph.append((MM.get(z2,z2),1.7 if v and st else 1. if v else .75,1. if st or not v else .68))
            first=False
        tot=sum(p[1] for p in ph);t=t0
        for m,d,am in ph: l=(t1-t0)*d/tot; seg.append((m,t,t+l,am)); t+=l
    tt=T+.045; num=np.zeros((n,9));den=np.full(n,.10);lip=np.zeros(n);bite=np.zeros(n)
    for m,a,b,am in seg:
        c=(a+b)/2;h=(b-a)/2+.030;g=np.exp(-((tt-c)/h)**2*1.1);d=1.5 if m in 'мв' else 1.;num+=np.outer(g*d,np.array(P[m])*am);den+=g*d
        if m=='м': lip=np.maximum(lip,np.exp(-((tt-c)/max(.042,(b-a)/2))**2*1.2))
        if m=='в': bite=np.maximum(bite,.85*np.exp(-((tt-c)/max(.045,(b-a)/2))**2))
    V=num/den[:,None]; lip=np.clip(lip*1.25,0,1); jaw=1.35*V[:,0]*(1-.95*lip)*(1-.6*bite)
    ch=dict(jawOpen=jaw,mouthFunnel=V[:,1],mouthPucker=V[:,2],mouthStretchLeft=V[:,3],mouthStretchRight=V[:,3],mouthUpperUpLeft=1.2*V[:,4],mouthUpperUpRight=1.2*V[:,4],mouthLowerDownLeft=1.2*V[:,5],mouthLowerDownRight=1.2*V[:,5],mouthPressLeft=lip*.55,mouthPressRight=lip*.55,mouthRollLower=np.maximum(.42*bite,.25*lip),mouthRollUpper=.2*lip,tongueOut=0*lip)
    out[L['id']]=dict(dur=L['dur'],ch={k:np.clip(v,0,1).round(3).tolist() for k,v in ch.items()})
json.dump(out,open(sys.argv[1],'w')); print({k:round(max(v['ch']['jawOpen']),2) for k,v in out.items()})
