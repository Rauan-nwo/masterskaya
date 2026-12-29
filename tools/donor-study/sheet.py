# лист кадров со словами: sheet.py id имя от до шаг колонок ширина
import sys,json,glob,subprocess,os
from PIL import Image,ImageDraw,ImageFont
import textwrap
v,name,t0,t1,st,cols,cw=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7])
W=[]
for l in ('en-orig','fr-orig'):
    f=f'sub/{v}.{l}.json3'
    if os.path.exists(f):
        for e in json.load(open(f,encoding='utf8'))['events']:
            for s in e.get('segs',[]):
                if s['utf8'].strip(): W.append(((e['tStartMs']+s.get('tOffsetMs',0))/1000,s['utf8'].strip()))
        break
p=f'vid/{v}.mp4'; w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',p],capture_output=True,text=True).stdout.strip().split('x')[:2])
ch=int(cw*h/w)//2*2; cw=cw//2*2; fnt=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12)
P=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',p,'-t',str(t1-t0),'-an','-vf',f'fps=1/{st}:round=down,scale={cw}:{ch}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
n=len(P)//(cw*ch*3); lh=44 if W else 16; rows=(n+cols-1)//cols
S=Image.new('RGB',(cols*(cw+3),rows*(ch+lh)),(20,20,20)); d=ImageDraw.Draw(S)
for k in range(n):
    im=Image.frombytes('RGB',(cw,ch),P[k*cw*ch*3:(k+1)*cw*ch*3]); x=(k%cols)*(cw+3); y=(k//cols)*(ch+lh); S.paste(im,(x,y)); t=t0+k*st
    s=' '.join(a for b,a in W if t<=b<t+st); L=textwrap.wrap(f'{int(t//60)}:{t%60:04.1f} '+s,int(cw/5.9))[:3]
    for j,q in enumerate(L): d.text((x+2,y+ch+1+j*14),q,font=fnt,fill=(255,235,120) if j==0 else (235,235,235))
S.save(f'sh/{name}.jpg',quality=86); print(name,n,S.size)
