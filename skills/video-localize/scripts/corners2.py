import json,numpy as np,cv2,sys
# args: out w h  then list of [trackjson, a, b, extra_before, extra_after, minn]
out=sys.argv[1]; w,h=int(sys.argv[2]),int(sys.argv[3]); spans=json.loads(sys.argv[4]); SM=float(sys.argv[5]) if len(sys.argv)>5 else 0.5
src=np.float32([[0,0],[w,0],[w,h],[0,h]]); res={}
for tj,a,b,eb,ea,minn in spans:
    tr=json.load(open(tj)); C={}
    for i in range(a,b+1):
        r=tr.get(str(i))
        if r and r['H'] and r['n']>=minn:
            q=cv2.perspectiveTransform(src[None],np.array(r['H']))[0]
            if cv2.contourArea(q.astype(np.float32))>0.02*w*h and cv2.isContourConvex(q.astype(np.float32)): C[i]=q   # отбраковка вырожденных
    ks=sorted(C); X=np.array(ks); Y=np.array([C[k] for k in ks]).reshape(len(ks),-1)
    for i in range(a-eb,b+ea+1):
        if i<X[0]: v=Y[0]+(Y[2]-Y[0])/(X[2]-X[0])*(i-X[0])
        elif i>X[-1]: v=Y[-1]+(Y[-1]-Y[-3])/(X[-1]-X[-3])*(i-X[-1])
        else: v=np.array([np.interp(i,X,Y[:,c]) for c in range(Y.shape[1])])
        res[i]=v.reshape(4,2)
S={}
for i in res:
    nb=[res[k] for k in (i-1,i,i+1) if k in res]
    S[i]=((1-SM)*res[i]+SM*np.mean(nb,0)).tolist()
json.dump(S,open(out,'w')); print(len(S),min(S),max(S))
