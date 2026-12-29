import sys,subprocess,numpy as np,json,time,os
from rapidocr_onnxruntime import RapidOCR
src,out=sys.argv[1],sys.argv[2]
STEP=int(sys.argv[3]) if len(sys.argv)>3 else 2   # через кадр: дыры заполняет capboxes.py
ocr=RapidOCR()
Wd,Ht=720,1280
res={}
if os.path.exists(out): res=json.load(open(out))
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
i=0;t0=time.time()
while True:
    b=p.stdout.read(Wd*Ht*3)
    if len(b)<Wd*Ht*3: break
    if i%STEP==0 and str(i) not in res:
        f=np.frombuffer(b,np.uint8).reshape(Ht,Wd,3)
        r,_=ocr(f,use_det=True,use_cls=False,use_rec=False)
        res[str(i)]=[[list(map(float,pt)) for pt in box] for box in (r or [])]
        if i%100==0:
            json.dump(res,open(out,'w')); print(i,round(time.time()-t0,1),len(res[str(i)]),flush=True)
    i+=1
json.dump(res,open(out,'w')); print('done',i,flush=True)
