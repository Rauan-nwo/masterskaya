import sys,subprocess,numpy as np,re,json
from rapidocr_onnxruntime import RapidOCR
ocr=RapidOCR(); src=sys.argv[1]; step=int(sys.argv[2]); out=sys.argv[3]
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
i=0; hits=[]
while True:
    b=p.stdout.read(720*1280*3)
    if len(b)<720*1280*3: break
    if i%step==0:
        f=np.frombuffer(b,np.uint8).reshape(1280,720,3)
        r,_=ocr(f)
        for box,txt,sc in (r or []):
            lat=len(re.findall(r'[A-Za-z]',txt))
            if lat>=3 and float(sc)>0.6:
                ys=[pt[1] for pt in box]; hits.append([i,txt,round(float(sc),2),int(min(ys)),int(max(ys))])
    i+=1
json.dump(hits,open(out,'w',encoding='utf-8'),ensure_ascii=False)
