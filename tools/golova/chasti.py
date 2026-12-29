# Из каких частей состоит модель; [номера частей] - снимок только их. python -X utf8 chasti.py модель.glb
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from glb import glb
j,acc=glb(sys.argv[1]); i=0; mt=[m.get('name') for m in j.get('materials',[])]
for m in j['meshes']:
    for p in m['primitives']: P=acc(p['attributes']['POSITION']); print(i,m.get('name'),mt[p['material']] if 'material' in p and mt else '-',len(P),'мин',np.round(P.min(0),3),'макс',np.round(P.max(0),3)); i+=1
print('узлы',[(n.get('name'),n.get('translation'),n.get('scale')) for n in j['nodes'] if 'mesh' in n][:12])
