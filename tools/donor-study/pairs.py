import cv2,sys,numpy as np
v=sys.argv[1]; z=np.load(f'm/{v}.npz'); c=z['cut'][1:-1]; fps=float(z['fps']); rng=np.random.RandomState(int(sys.argv[2])); k=sorted(rng.choice(len(c),24,replace=False)); cap=cv2.VideoCapture(f'vid/{v}.mp4'); R=[]
for i in k:
    row=[]
    for t in (c[i]-1.6/fps,c[i]+.6/fps):
        cap.set(0,max(0,t)*1000); ok,f=cap.read(); f=cv2.resize(f,(236,132)) if f.shape[1]>f.shape[0] else cv2.resize(f,(132,236)); row.append(f)
    p=np.hstack(row); cv2.putText(p,f'{int(c[i]//60)}:{c[i]%60:05.2f}',(3,12),0,.42,(0,255,255),1); R.append(cv2.copyMakeBorder(p,1,3,1,6,cv2.BORDER_CONSTANT))
S=np.vstack([np.hstack(R[j:j+4]) for j in range(0,24,4)]); cv2.imwrite(f'sh/pairs_{v}.jpg',S)
