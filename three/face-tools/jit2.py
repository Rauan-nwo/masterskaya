import sys,json,struct,numpy as np
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); B=b[20+n+8:]
def acc(i):
    a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,np.float32,a['count']*k,o).reshape(-1,k)
an=d['animations'][0]; S=[]
for c in an['channels']:
    nm=d['nodes'][c['target']['node']]['name'].replace('mixamorig:',''); s=an['samplers'][c['sampler']]; v=acc(s['output'])[:481]; p=c['target']['path']
    if len(v)<400 or p=='scale': continue
    sp=2*np.degrees(np.arccos(np.clip(np.abs((v[1:]*v[:-1]).sum(1)),0,1))) if p=='rotation' else np.linalg.norm(np.diff(v,axis=0),axis=1)*1000
    if sp.mean()<.02: continue
    S.append(sp/sp.mean())
    if nm in ('Hips','Spine2','Head','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg'): print(f"{nm:13s}{p:12s} средн {sp.mean():6.2f} | медл.кадров {(sp<.25*np.median(sp)).mean()*100:3.0f}% | рывок {np.abs(np.diff(sp)).mean()/sp.mean():.2f} | "+' '.join(f'{x:.1f}' for x in sp[200:224]))
m=np.mean(S,0); print('всё тело, скорость по кадрам 200-230:',' '.join(f'{x:.2f}' for x in m[200:230])); f=np.abs(np.fft.rfft(m-m.mean())); k=np.argsort(f)[::-1][:6]; print('повтор каждые N кадров:',[(round(480/q,1),round(float(f[q]),1)) for q in k if q]); 
for P in (2,3,4,5,6): print(P,[round(float(m[i::P].mean()),2) for i in range(P)])
