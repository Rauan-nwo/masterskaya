# голос против музыки и эффектов: mix.py (ждёт sep/out/htdemucs/<id>/{vocals,no_vocals}.wav)
import glob,os,json,re,subprocess,numpy as np,wave
def rd(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4').reshape(-1,w.getnchannels()).mean(1)/32768; return x,w.getframerate()
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for d in sorted(glob.glob('sep/out/htdemucs/*')):
    v=os.path.basename(d)
    try: a,sr=rd(d+'/vocals.wav'); b,_=rd(d+'/no_vocals.wav')
    except Exception as e: print(v,'нет',e); continue
    h=sr//10; n=min(len(a),len(b))//h; A=np.array([db(a[i*h:(i+1)*h]) for i in range(n)]); B=np.array([db(b[i*h:(i+1)*h]) for i in range(n)])
    sp=A>-35; k=np.ones(5)/5; Bs=np.convolve(B,k,'same')
    up=np.where((B[2:]-np.minimum(B[1:-1],B[:-2]))>9)[0]; ev=[i for j,i in enumerate(up) if j==0 or i-up[j-1]>3]
    print(v,'речь в % времени',round(100*sp.mean()),'| голос дБ',round(float(np.median(A[sp])),1),'| фон при речи',round(float(np.median(B[sp])),1),'разница',round(float(np.median(A[sp]-B[sp])),1),'| фон без речи',round(float(np.median(B[~sp])),1) if (~sp).any() else None,'| фон тише -45 дБ, % времени',round(100*(B<-45).mean()),'| скачков звука >9 дБ в мин',round(len(ev)/(n/600)),'| размах фона p10-p90',round(float(np.percentile(B,10))),round(float(np.percentile(B,90))))
