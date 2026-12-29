# Голова героя: где вершины, какая сетка, срезы по высоте. python mera.py hero.glb
import json,struct,sys,numpy as np
def glb(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); b=d[20+n+8:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0); e=np.dtype(t).itemsize*k
        if s and s!=e: return np.stack([np.frombuffer(b,t,k,o+q*s) for q in range(a['count'])])
        return np.frombuffer(b,t,k*a['count'],o).reshape(-1,k)
    return j,acc
if __name__=='__main__':
    j,acc=glb(sys.argv[1]); m=j['meshes'][0]['primitives'][0]; P=acc(m['attributes']['POSITION']); I=acc(m['indices']).reshape(-1,3); print('вершин',len(P),'треуг',len(I),'атрибуты',list(m['attributes']),'морфы',len(m.get('targets',[]))); print('размах',P.min(0),P.max(0))
    h=P[(P[:,1]>1.60)&(abs(P[:,0])<.16)]; print('голова вершин',len(h),h.min(0).round(3),h.max(0).round(3))
    for y in np.arange(1.58,1.90,.02):
        s=P[abs(P[:,1]-y)<.004]; s=s[abs(s[:,0])<.16]; f=s[abs(s[:,0])<.01]; print(f'y {y:.2f} вниз {(1.9-y)/.286:.3f} ширина {np.ptp(s[:,0])*1000:.0f} мм, перед {s[:,2].max()*1000:.0f}, зад {s[:,2].min()*1000:.0f}, по середине {f[:,2].max()*1000:.0f}')
    sk=j['skins'][0]; names=[j['nodes'][k]['name'] for k in sk['joints']]; print([n for n in names if 'Head' in n or 'Neck' in n]); W=acc(m['attributes']['WEIGHTS_0']); J=acc(m['attributes']['JOINTS_0']); print(j['materials'][0].keys(), [i.get('mimeType') for i in j.get('images',[])])
