# звук: громкость, паузы, удары, речь
import sys,json,subprocess,re,os,numpy as np
v=sys.argv[1]; p=f'vid/{v}.mp4'
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='ignore').stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]); LRA=float(re.findall(r'LRA:\s+(-?[\d.]+) LU',e)[-1]); PK=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype('f4')/32768
hop=160; win=512; n=(len(x)-win)//hop; T=len(x)/16000
rms=np.array([np.sqrt((x[k*1600:(k+1)*1600]**2).mean()+1e-10) for k in range(len(x)//1600)]); db=20*np.log10(rms)
prev=None; F=[]; w=np.hanning(win)
for s in range(0,n,20000):
    idx=np.arange(s,min(n,s+20000))[:,None]*hop+np.arange(win); S=np.log1p(200*abs(np.fft.rfft(x[idx]*w,axis=1))); 
    if prev is not None: S=np.vstack([prev,S]); d=np.maximum(0,np.diff(S,axis=0)).mean(1)
    else: d=np.r_[0,np.maximum(0,np.diff(S,axis=0)).mean(1)]
    F.append(d); prev=S[-1:]
F=np.concatenate(F); med=np.median(F); thr=np.percentile(F,97); hits=0;last=-99
for k in range(1,len(F)-1):
    if F[k]>thr and F[k]>F[k-1] and F[k]>=F[k+1] and k-last>20: hits+=1; last=k
W=[]
for l in ('en-orig','fr-orig'):
    f=f'sub/{v}.{l}.json3'
    if os.path.exists(f):
        for ev in json.load(open(f,encoding='utf8'))['events']:
            for s in ev.get('segs',[]):
                t=s['utf8'].strip()
                if t and not t.startswith('['): W.append((ev['tStartMs']+s.get('tOffsetMs',0))/1000)
        break
W=np.array(W); g=np.diff(W); gaps=g[g>1.5]
out=dict(v=v,T=round(T),LUFS=I,LRA=LRA,пик=PK,тихо_проц=round(float((db<-45).mean())*100,1),резких_в_мин=round(hits/T*60),слов=len(W),слов_с=round(len(W)/T,2),слов_с_в_речи=round(len(W)/max(1,(T-gaps.sum())),2),пауз_1_5с_в_мин=round(len(gaps)/T*60,2),пауза_мах=round(float(g.max()),1),без_речи_проц=round(gaps.sum()/T*100))
json.dump(out,open(f'm/{v}.aud.json','w',encoding='utf8'),ensure_ascii=False)
