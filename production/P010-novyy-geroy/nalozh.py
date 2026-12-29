# python nalozh.py сверка.png выход.png - линии листа красным поверх моих кадров
import sys,numpy as np; from PIL import Image,ImageFilter
q=Image.open(sys.argv[1]).convert('RGB'); w,h=q.width,q.height//2; a=np.asarray(q.crop((0,0,w,h)).convert('L')).astype(float); b=np.asarray(q.crop((0,h,w,h*2))).astype(float); m=np.clip((70-a)/40,0,1); s=np.asarray(q.crop((0,0,w,h)).convert('L').filter(ImageFilter.GaussianBlur(5))).astype(float); m=np.clip((s-a-14)/20,0,1)[...,None]; Image.fromarray((b*(1-m)+np.array([255,40,40])*m).astype('u1')).save(sys.argv[2])
