# трекинг плоского объекта (табличка/плашка) по SIFT: ref_rect -> каждый кадр диапазона
import cv2,numpy as np,json,sys,subprocess
ref=cv2.imread(sys.argv[1]); ranges=json.loads(sys.argv[2]); out=sys.argv[3]
minin=int(sys.argv[4]) if len(sys.argv)>4 else 12
sift=cv2.SIFT_create(nfeatures=4000)
g=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY)
msk=cv2.imread(sys.argv[5],0) if len(sys.argv)>5 else None
kr,dr=sift.detectAndCompute(g,msk)
bf=cv2.BFMatcher()
Wd,Ht=720,1280;res={}
for a,b in ranges:
    fa=int(a*30);fb=int(b*30)
    p=subprocess.Popen(['ffmpeg','-v','error','-i','src/in.mp4','-vf',f'select=between(n\,{fa}\,{fb-1})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    i=fa
    while True:
        buf=p.stdout.read(Wd*Ht*3)
        if len(buf)<Wd*Ht*3: break
        f=np.frombuffer(buf,np.uint8).reshape(Ht,Wd,3)
        kf,df=sift.detectAndCompute(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),None)
        H=None;n=0
        if df is not None and len(kf)>10:
            ms=bf.knnMatch(dr,df,k=2)
            good=[m for m,nn in (x for x in ms if len(x)==2) if m.distance<0.75*nn.distance]
            if len(good)>=minin:
                s=np.float32([kr[m.queryIdx].pt for m in good]); d=np.float32([kf[m.trainIdx].pt for m in good])
                H,mask=cv2.findHomography(s,d,cv2.RANSAC,4.0)
                n=int(mask.sum()) if mask is not None else 0
                if n<minin: H=None
        res[i]={'n':n,'H':H.tolist() if H is not None else None}
        i+=1
json.dump(res,open(out,'w'))
h,w=ref.shape[:2]
for k in sorted(res,key=int)[::6]:
    r=res[k]
    if r['H']:
        c=cv2.perspectiveTransform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),np.array(r['H']))[0]
        print(k,r['n'],np.round(c).astype(int).tolist())
    else: print(k,r['n'],None)
