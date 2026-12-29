import json,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from job import J,N
d=json.load(open('det_all.json'))
cap={}
# надписи, которые заменяются отдельно (planar/overlays в job.json): рамки, лежащие на них, — не подписи
Q={}
for z in J.get('planar',[])+J.get('overlays',[]):
    if os.path.exists(z['corners']):
        for k,v in json.load(open(z['corners'])).items():
            v=np.array(v); Q.setdefault(int(k),[]).append((v[:,0].min(),v[:,1].min(),v[:,0].max(),v[:,1].max()))
def on_replaced(i,x0,y0,x1,y1):
    for a0,b0,a1,b1 in Q.get(i,[]):
        iw=max(0,min(x1,a1)-max(x0,a0)); ih=max(0,min(y1,b1)-max(y0,b0))
        if iw*ih>0.4*(x1-x0)*(y1-y0): return True
    return False
excl=[tuple(z[:2])+(tuple(z[2]),) for z in J['overlay_zones']]  # плашки поверх кадра: [a,b,[x0,y0,x1,y1]]
for i in range(N):
    bs=[]
    for q in d.get(str(i),[]):
        xs=[p[0] for p in q]; ys=[p[1] for p in q]
        x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); cx=(x0+x1)/2; h=y1-y0; w=x1-x0
        if abs(cx-360)>45 or not (28<h<95) or w<40: continue
        if any(a<=i<=b and y0<r[3] and y1>r[1] for a,b,r in excl): continue
        if on_replaced(i,x0,y0,x1,y1): continue
        if any(a<=i<=b and y0<ymin for a,b,ymin in J['sign_frames']): continue  # надпись в сцене — не подпись
        bs.append([x0,y0,x1,y1])
    cap[i]=bs
# заполнить дыры в 1–3 кадра соседями
fill=dict(cap)
for i in range(N):
    if not cap[i]:
        for dd in (1,-1,2,-2,3,-3):
            j=i+dd
            if 0<=j<N and cap[j]:
                # только если с другой стороны тоже есть подпись (дыра, а не конец)
                k=i-dd
                if 0<=k<N and any(cap[m] for m in range(min(i,k)-2,max(i,k)+3) if 0<=m<N and m!=i and (m-i)*dd<0):
                    fill[i]=cap[j]; break
json.dump(fill,open('capboxes.json','w')); json.dump(fill,open('capboxes_raw.json','w'))
empty=[i for i in range(N) if not fill[i]]
# сводка: отрезки без подписи
seg=[];s=None
for i in range(N):
    if not fill[i]:
        if s is None: s=i
    else:
        if s is not None: seg.append((s,i-1)); s=None
if s is not None: seg.append((s,N-1))
print('no-caption spans:',seg)
multi=[i for i in range(N) if len(fill[i])>1]; print('multi',len(multi),multi[:30])
