import cv2,sys,numpy as np,subprocess,json
v,mode=sys.argv[1],sys.argv[2]; W,H=640,360
P=subprocess.Popen(['ffmpeg','-v','error','-threads','3','-i',f'vid/{v}.mp4','-an','-vf',f'fps=1/2,scale={W}:{H}:flags=area','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
D=[];CX=[];CY=[];n=0;hit=0;LW=[]
while True:
    b=P.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3); n+=1; h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    if mode=='white': m=((h[...,2]>232)&(h[...,1]<28)).astype('u1')
    else: m=((h[...,2]>150)&(h[...,1]<55)&((h[...,0]>105)|(h[...,1]<22))).astype('u1')
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),'u1')); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); best=None
    for c in cs:
        a=cv2.contourArea(c)
        if a<250: continue
        hull=cv2.convexHull(c); (x,y),r=cv2.minEnclosingCircle(hull); fill=cv2.contourArea(hull)/(np.pi*r*r)
        if fill>.80 and a/cv2.contourArea(hull)>.80 and (best is None or r>best[2]): best=(x,y,r)
    if best:
        hit+=1; D.append(best[2]*2/H); CX.append(best[0]/W); CY.append(best[1]/H)
D=np.array(D); p=lambda q:round(float(np.percentile(D,q)),2)
print(v,'кадров',n,'голова найдена',round(hit/n,2),'диаметр/высота кадра p10/50/90',p(10),p(50),p(90),'доли: общий<0.18',round((D<.18).mean(),2),'средний',round(((D>=.18)&(D<.4)).mean(),2),'крупный 0.4+',round((D>=.4).mean(),2),'центр x',round(float(np.median(CX)),2),'y',round(float(np.median(CY)),2))
