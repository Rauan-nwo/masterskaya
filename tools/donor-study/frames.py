import cv2,sys,numpy as np
v,t,n,name=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; st=int(sys.argv[5]) if len(sys.argv)>5 else 1
c=cv2.VideoCapture(f'vid/{v}.mp4'); fps=c.get(5); c.set(0,t*1000); R=[];p=None
for k in range(n*st):
    ok,f=c.read()
    if k%st: continue
    f=cv2.resize(f,(316,178) if f.shape[1]>f.shape[0] else (178,316),interpolation=cv2.INTER_AREA); d=0 if p is None else cv2.absdiff(f,p).mean(); p=f.copy()
    cv2.putText(f,f'{t+k/fps:.2f} d{d:.1f}',(4,14),0,.45,(0,255,255),1); R.append(cv2.copyMakeBorder(f,1,2,1,2,cv2.BORDER_CONSTANT))
while len(R)%6: R.append(np.zeros_like(R[0]))
cv2.imwrite(f'sh/{name}.jpg',np.vstack([np.hstack(R[i:i+6]) for i in range(0,len(R),6)]))
