# полный замер ролика: склейки, планы, камера, стоячие кадры, вспышки, цвет
import cv2,sys,json,subprocess,numpy as np
cv2.setNumThreads(1); v=sys.argv[1]; p=f'vid/{v}.mp4'
i=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,width,height','-of','json',p],capture_output=True,text=True).stdout)['streams'][0]
a,b=map(int,i['r_frame_rate'].split('/')); fps=a/b; W,H=(256,144) if i['width']>i['height'] else (144,256); step=1
if fps>40: step=2; fps/=2
P=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',p,'-an','-vf',(f'select=not(mod(n\\,{step})),' if step>1 else '')+f'scale={W}:{H}:flags=area','-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=1<<24)
SS=max(1,int(round(fps/6))); G={};D=[0];HD=[0];BR=[];SAT=[];prev=None;ph=None;n=0;DRK=[];WHT=[]
while True:
    buf=P.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3); g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    h=cv2.calcHist([hsv],[0,1,2],None,[12,6,6],[0,180,0,256,0,256]).ravel()/(W*H)
    if prev is not None: D.append(cv2.absdiff(g,prev).mean()); HD.append(abs(h-ph).sum()/2)
    prev,ph=g,h
    if n%SS==0: G[n]=g
    BR.append(g.mean()); SAT.append(hsv[...,1].mean()); DRK.append((g<16).mean()); WHT.append((g>240).mean()); n+=1
D=np.array(D);HD=np.array(HD);BR=np.array(BR)
cut=[0]
for k in range(1,n):
    a=np.r_[D[max(0,k-6):k],D[k+1:k+7]]
    if HD[k]>.30 and D[k]>12 and D[k]>2.2*np.median(a)+3 and k-cut[-1]>=4: cut.append(k)
cut.append(n); L=np.diff(cut)/fps
st=SS; Z=[];PX=[];PY=[];ST=[];rng=np.random.RandomState(0)
S=list(zip(cut[:-1],cut[1:],L))
pick=S if len(S)<=260 else [S[k] for k in sorted(rng.choice(len(S),260,replace=False))]
for a,b,l in pick:
    z=[];x=[];y=[]; idx=[k for k in range((a+2+st-1)//st*st,b-st-1,st)][:14]
    for k in idx:
        q=cv2.goodFeaturesToTrack(G[k],90,.01,6)
        if q is None or len(q)<12: continue
        w,ok,_=cv2.calcOpticalFlowPyrLK(G[k],G[k+st],q,None); ok=ok.ravel()==1
        if ok.sum()<10: continue
        M,_=cv2.estimateAffinePartial2D(q[ok],w[ok],ransacReprojThreshold=1.2)
        if M is None: continue
        s=np.hypot(M[0,0],M[1,0]); cx,cy=W/2,H/2
        z.append((s-1)/st*fps*100); x.append((M[0,0]*cx+M[0,1]*cy+M[0,2]-cx)/W*100/st*fps); y.append((M[1,0]*cx+M[1,1]*cy+M[1,2]-cy)/H*100/st*fps)
    if z: Z.append(np.median(z));PX.append(np.median(x));PY.append(np.median(y));ST.append(l)
Z,PX,PY=map(np.array,(Z,PX,PY)); pan=np.hypot(PX,PY)
fl=[k for k in range(2,n-3) if abs(BR[k]-BR[k-1])>45 and abs(BR[min(n-1,k+3)]-BR[k-1])<20]
T=n/fps; mv=D[1:]
q=lambda a,p:round(float(np.percentile(a,p)),2)
seg=[round(float(np.median([l for a,b,l in S if T*k/10<=a/fps<T*(k+1)/10] or [0])),2) for k in range(10)]
first=[round(float(l),2) for l in L[:20]]
out=dict(v=v,fps=round(fps,2),T=round(T),планов=len(L),в_мин=round(len(L)/T*60,1),мед=q(L,50),сред=round(float(L.mean()),2),p10=q(L,10),p90=q(L,90),мах=round(float(L.max()),1),кор1с=round(float((L<1).mean()),2),кор05=round(float((L<.5).mean()),2),по_десятым=seg,первые20=first,
 первые30с=int(sum(1 for c in cut[1:-1] if c/fps<30)),зум=q(abs(Z),50),зум90=q(abs(Z),90),наезд=round(float((Z>.7).mean()),2),отъезд=round(float((Z<-.7).mean()),2),проезд=q(pan,50),проезд90=q(pan,90),панор=round(float((pan>4).mean()),2),стоит=round(float(((abs(Z)<.7)&(pan<.8)).mean()),2),
 замер=round(float((mv<.35).mean()),2),ярк=round(float(BR.mean())),насыщ=round(float(np.mean(SAT))),чёрн=round(float(np.mean(DRK)),2),бел=round(float(np.mean(WHT)),2),вспышек=len(fl))
json.dump(out,open(f'm/{v}.json','w',encoding='utf8'),ensure_ascii=False); np.savez_compressed(f'm/{v}.npz',cut=np.array(cut)/fps,D=D.astype('f4'),BR=BR.astype('f4'),fps=fps)
print(json.dumps(out,ensure_ascii=False))
