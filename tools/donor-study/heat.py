import json,glob,re,sys,numpy as np
def words(v):
    try: t=open(f'txt/{v}.txt',encoding='utf8').read()
    except: return []
    R=[]
    for m in re.finditer(r'\[(\d+):(\d+)\] ([^\[]*(?:\[[a-z ]+\][^\[]*)*)',t): R.append((int(m[1])*60+int(m[2]),m[3].strip()))
    return R
rows=[]
for f in glob.glob('meta/*.json'):
    d=json.load(open(f,encoding='utf8'))
    h=d.get('heatmap')
    if not h: continue
    ch=f.replace('\\','/').split('/')[1].split('.')[0]; v=d['id']; a=np.array([x['value'] for x in h]); T=d['duration']; n=len(a)
    q=[a[int(n*k):max(int(n*k)+1,int(n*(k+.1)))].mean() for k in np.arange(0,1,.1)]
    rows.append((ch,v,d['view_count'],a[0],a[3:].mean(),q))
    if d['view_count']<float(sys.argv[1]) : continue
    P=[k for k in range(4,n) if a[k]==a[max(0,k-3):k+4].max() and a[k]>a[4:].mean()*1.25]; P.sort(key=lambda k:-a[k]); W=words(v)
    print(f"\n## {ch} {v} {d['view_count']/1e6:.1f}млн {T//60}:{T%60:02d} {d['title'][:70]}\n   десятые:",' '.join(f'{x:.2f}' for x in q))
    for k in P[:5]:
        t=h[k]['start_time']; tx=[s for s in W if s[0]<=t+3]; s=tx[-1] if tx else (0,'')
        print(f"   {int(t//60)}:{int(t%60):02d} ({100*k//n}%) {a[k]:.2f} | {s[1][:260]}")
