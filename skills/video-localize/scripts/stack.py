import cv2,numpy as np,json,subprocess,sys
tr=json.load(open(sys.argv[1])); ref=cv2.imread(sys.argv[2]); h,w=ref.shape[:2]
ranges=json.loads(sys.argv[3]); outp=sys.argv[4]
Wd,Ht=720,1280
for name,(a,b) in ranges.items():
    stack=[]
    p=subprocess.Popen(['ffmpeg','-v','error','-i','src/in.mp4','-vf',f'select=between(n\,{a}\,{b-1})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    i=a
    while True:
        buf=p.stdout.read(Wd*Ht*3)
        if len(buf)<Wd*Ht*3: break
        r=tr.get(str(i))
        if r and r['H'] and r['n']>=20:
            f=np.frombuffer(buf,np.uint8).reshape(Ht,Wd,3)
            Hi=np.linalg.inv(np.array(r['H']))
            rr=cv2.warpPerspective(f,Hi,(w,h),flags=cv2.INTER_LINEAR,borderValue=(0,0,0)).astype(np.float32)
            valid=cv2.warpPerspective(np.full((Ht,Wd),255,np.uint8),Hi,(w,h))>0
            rr[~valid]=np.nan
            g=np.nanmedian(ref[20:220].reshape(-1,3),0)/np.nanmedian(rr[20:220].reshape(-1,3),0)
            stack.append(rr*g)
        i+=1
    S=np.stack(stack); med=np.nanmedian(S,0); med=np.nan_to_num(med)
    print(name,len(stack))
    cv2.imwrite(f'{outp}_{name}.png',np.clip(med,0,255).astype(np.uint8))
