"""Финальная сборка: стирание подписей (ProPainter/Telea) -> замена надписей в сцене (Planar) и плашек (Overlay)
-> русские подписи -> кодирование со звуком ru_mix.wav.
Запуск из рабочей папки ролика:  python final.py out/ru_full.mp4            (полный рендер)
                                 python final.py qa.png 200,860,1320        (проверочные кадры, лента PNG)
Что заменять — job.json:
  "planar":   [{"corners":"sign/corners.json","refs":[[0,1300,"sign/refA.png"],[1301,99999,"sign/refB.png"]],
                "new":"sign/newA.png","dissolve":[1123,9],"loose":[[1110,1123,50,100]]}]
  "overlays": [{"corners":"ban/cornD.json","ref":"ban/refD.png","new":"ban/newD.png","mask":"ban/maskD.png"}]
"""
import cv2,numpy as np,subprocess,sys,json,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import capfill
from planar import Planar,Overlay
from rucap import RuCaps
from job import J,W,H,FPS
only=set(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 and sys.argv[2] else None
CLEAN=J.get('cleaner','lama')   # lama (быстро, Apache-2.0) | propainter (временная согласованность, некоммерческая лицензия)
if CLEAN=='propainter': import ppfill as cleaner
else: import lamafill as cleaner
R=[]; anchors=set()
for p in J.get('planar',[]):
    refs=[(a,b,cv2.imread(f).astype(np.float32)) for a,b,f in p['refs']]
    al={};fz={}
    if p.get('dissolve'):
        d0,n=p['dissolve']; al={i:max(0.0,1-(i-d0)/n) for i in range(d0+1,d0+n)}; fz={i:d0 for i in al}; anchors.add(d0)
    P=Planar(p['corners'],refs,cv2.imread(p['new']),alpha=al,freeze=fz)
    P.thr_at={i:(t0,t1) for a,b,t0,t1 in p.get('loose',[]) for i in range(a,b+1)}
    R.append(P)
for o in J.get('overlays',[]):
    R.append(Overlay(o['corners'],cv2.imread(o['ref']),cv2.imread(o['new']),cv2.imread(o['mask'],0),alpha=o.get('alpha')))
if J.get('textboxes'):
    from textbox import TextBox
    _det=json.load(open('det_all.json'))
    for t in J['textboxes']: R.append(TextBox(t,_det))
RC=RuCaps() if os.path.exists('chunks.json') else None
out=sys.argv[1]
if only is None:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','ru_mix.wav',
        '-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',out],stdin=subprocess.PIPE)
t0=time.time(); keep={}
for i,f in enumerate(capfill.frames('src/in.mp4',W,H)):
    if only is not None and i>max(only): break
    if only is not None and not (i in only or i-1 in only or i+1 in only or i in anchors): continue
    o=cleaner.fill(i,f)
    for r in R: o=r.apply(i,o)
    if RC: o=RC.apply(i,o)
    if only is None: enc.stdin.write(np.ascontiguousarray(o).tobytes())
    elif i in only: keep[i]=o
    if i%200==0: print(i,round(time.time()-t0),flush=True)
if only is None: enc.stdin.close(); enc.wait()
else: cv2.imwrite(out,cv2.resize(np.hstack([keep[i] for i in sorted(keep)]),None,fx=0.33,fy=0.33))
