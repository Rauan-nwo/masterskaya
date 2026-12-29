import cv2;cv2.setNumThreads(2)
import numpy as np,sys,json
v=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3]); c=cv2.VideoCapture(f'vid/{v}.mp4'); fps=c.get(5); c.set(0,t0*1000); F=[];G=[];H=[]
while True:
    ok,f=c.read()
    if not ok or c.get(0)/1000>t1: break
    s=cv2.resize(f,(256,144)); G.append(cv2.cvtColor(s,cv2.COLOR_BGR2GRAY)); H.append(cv2.calcHist([cv2.cvtColor(s,cv2.COLOR_BGR2HSV)],[0,1,2],None,[12,6,6],[0,180,0,256,0,256]).ravel()/36864)
n=len(G); d=np.array([0]+[abs(G[i].astype(int)-G[i-1]).mean() for i in range(1,n)]); h=np.array([0]+[abs(H[i]-H[i-1]).sum()/2 for i in range(1,n)])
cut=[0]
for i in range(1,n):
    a=np.r_[d[max(0,i-6):i],d[i+1:i+7]]
    if h[i]>.30 and d[i]>12 and d[i]>2.2*np.median(a)+3 and i-cut[-1]>=6: cut.append(i)
cut.append(n); L=np.diff(cut)/fps
# движение камеры: аффинная модель между кадрами через 0,25 с
st=max(1,int(fps/4)); Z=[];P=[];R=[];still=0;tot=0;hold=float(np.mean(d[1:]<.35))
for a,b in zip(cut[:-1],cut[1:]):
    z=[];p=[];r=[]
    for i in range(a+2,b-st-1,st):
        q=cv2.goodFeaturesToTrack(G[i],120,.01,6)
        if q is None or len(q)<12: continue
        w,ok,_=cv2.calcOpticalFlowPyrLK(G[i],G[i+st],q,None); ok=ok.ravel()==1
        if ok.sum()<10: continue
        M,_=cv2.estimateAffinePartial2D(q[ok],w[ok],ransacReprojThreshold=1.2)
        if M is None: continue
        s=np.hypot(M[0,0],M[1,0]); cx,cy=128,72; dx=M[0,0]*cx+M[0,1]*cy+M[0,2]-cx; dy=M[1,0]*cx+M[1,1]*cy+M[1,2]-cy
        z.append((s-1)/st*fps*100); p.append(np.hypot(dx,dy)/256*100/st*fps); r.append(abs(np.degrees(np.arctan2(M[1,0],M[0,0])))/st*fps)
    if z: Z.append(np.median(z));P.append(np.median(p));R.append(np.median(r))
Z,P=np.array(Z),np.array(P); S=np.concatenate([cv2.cvtColor(cv2.applyColorMap(G[i],0),cv2.COLOR_BGR2GRAY).ravel()[::97] for i in range(0,n,24)])
print(json.dumps(dict(v=v,отрезок=[t0,t1],fps=round(fps,2),планов=len(L),медиана_плана=round(float(np.median(L)),2),средняя=round(float(L.mean()),2),p10=round(float(np.percentile(L,10)),2),p90=round(float(np.percentile(L,90)),2),короче1с=round(float((L<1).mean()),2),зум_проц_с=round(float(np.median(abs(Z))),1),наездов=round(float((Z>.7).mean()),2),отъездов=round(float((Z<-.7).mean()),2),проезд_проц_ширины_с=round(float(np.median(P)),1),стоит=round(float(((abs(Z)<.7)&(P<.8)).mean()),2),яркость=round(float(S.mean())),тёмное5=int(np.percentile(S,5)),кадров_без_изменений=round(hold,2)),ensure_ascii=False))
