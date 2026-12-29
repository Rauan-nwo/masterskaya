import json,numpy as np,cv2,sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import capfill
B=capfill.B; FPS=json.load(open('job.json')).get('fps',30); E=json.load(open('en.json',encoding='utf-8'))
def ub(bs): a=np.array(bs); return [int(a[:,0].min()),int(a[:,1].min()),int(a[:,2].max()),int(a[:,3].max())]
ch=[];cur=None;pm=None;iou_log=[]
for i,f in enumerate(capfill.frames('src/in.mp4')):
    bs=B.get(i) or []
    if not bs:
        if cur: ch.append(cur); cur=None
        pm=None; continue
    m=np.zeros((1280,720),bool)
    for x0,y0,x1,y1 in bs:
        x0,y0,x1,y1=int(max(0,x0-4)),int(max(0,y0-4)),int(x1+4),int(y1+4)
        r=f[y0:y1,x0:x1].astype(np.int16)
        m[y0:y1,x0:x1]=(r.min(2)>=200)&((r.max(2)-r.min(2))<50)
    m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
    u=ub(bs)
    if pm is not None:
        iou=(m&pm).sum()/max(1,(m|pm).sum()); iou_log.append((i,round(float(iou),2)))
    else: iou=0
    pw=cur['bx'][-1][2]-cur['bx'][-1][0] if cur else 0
    same_w=cur is not None and abs((u[2]-u[0])-pw)<=max(6,0.08*pw)   # смена слова почти всегда меняет ширину рамки
    if cur and iou>0.5 and same_w: cur['b']=i; cur['bx'].append(u)
    else:
        if cur: ch.append(cur)
        cur={'a':i,'b':i,'bx':[u]}
    pm=m
if cur: ch.append(cur)
out=[]
for c in ch:
    if out and c['b']-c['a']<2 and c['a']-out[-1]['b']<=1: out[-1]['b']=c['b']; out[-1]['bx']+=c['bx']; continue
    out.append(c)
for c in out:
    a=np.array(c['bx']); c['box']=np.median(a,0).tolist(); c['ub']=[int(a[:,0].min()),int(a[:,1].min()),int(a[:,2].max()),int(a[:,3].max())]
    t=(c['a']+c['b'])/2/FPS
    c['sent']=int(np.argmin([0 if s['start']-0.25<=t<=s['end']+0.25 else min(abs(t-s['start']),abs(t-s['end'])) for s in E]))
    del c['bx']
json.dump(out,open('chunks_en.json','w'))
for c in out: print(c['a'],c['b'],c['sent'],[round(x) for x in c['box']])
print(len(out))
