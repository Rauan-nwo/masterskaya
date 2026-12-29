# Заготовка для листов эмоций: спереди, вполоборота и сбоку с листа головы, в два одинаковых ряда -> refs/emo/base.png, и её числа -> listy_emo.json.
# python -X utf8 obrazec_emo.py <папка героя>   Нужны mery.json и cherty.json. Листы e0..e8 ChatGPT рисует поверх этой картинки, поэтому места голов на них известны заранее.
import sys,json,os,numpy as np; from PIL import Image
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)))); G=sys.argv[1].rstrip('/')+'/'; rd=lambda f:json.load(open(G+f,encoding='utf8')); M=rd('mery.json'); C=rd('cherty.json'); V=M['vidy']; im=Image.open(G+M['list_volosy']).convert('RGB'); a=np.asarray(im).astype(int); bg=np.median(a[:60].reshape(-1,3),0); m=np.abs(a-bg).max(2)>40
c=m.any(0).astype(int); e=np.flatnonzero(np.diff(np.r_[0,c,0])); r=sorted(sorted([(e[i],e[i+1]) for i in range(0,len(e),2)],key=lambda t:t[0]-t[1])[:4]); y0=int(np.flatnonzero(m.any(1))[0])-12; W=Image.new('RGB',(1536,1024),tuple(int(q) for q in bg)); os_=M.get('os_lica',(V['pered']['x'][0]+V['pered']['x'][1])/2); X=[]
niz=min(im.height,y0+502)
for j,(x0,x1) in enumerate(r[:3]):
    x0,x1=max(x0-10,(r[j-1][1]+x0)//2 if j else 0),min(x1+10,(x1+r[j+1][0])//2); assert x1-x0<=512,('вид шире трети листа',j,x1-x0); q=im.crop((x0,y0,x1,niz)); px=256+512*j-q.width//2; X.append(px-x0)
    for ryad in (0,1): W.paste(q,(px,5+ryad*512))
os.makedirs(G+'refs/emo',exist_ok=True); f=G+'refs/emo/base.png'
if os.path.exists(f) and '--zanovo' not in sys.argv: print('refs/emo/base.png уже есть, не трогаю (--zanovo - сделать снова)')
else: W.save(f)
p=V['pered']; J=rd('listy_emo.json'); k=lambda n:.286/(V[n]['podb']-V[n]['verh']); h=p['podb']-p['verh']
J.update({'папка':'refs/emo','мм':round(k('pered')*1000,3),'ось':round(os_+X[0],1),'верх':round(p['verh']-y0+5,1),'высота':round(h,1),'ряд':512,'рот':C['рот'],'виды':[round(os_+X[0],1),round((V['pol']['x'][0]+V['pol']['x'][1])/2+X[1],1),round((V['bok']['x'][0]+V['bok']['x'][1])/2+X[2],1)],'мм_сбоку':round(k('bok')*1000,3)})
L=rd('lico.json').get('лицо')
if L: J['глаз']=[*L['спереди'],round(.539-L['глаз_y'],4)]
else: J.pop('глаз',None)
J={k:(float(v) if isinstance(v,np.floating) else [float(q) if isinstance(q,np.floating) else q for q in v] if isinstance(v,list) else v) for k,v in J.items()}
open(G+'listy_emo.json','w',encoding='utf8',newline='\n').write(json.dumps(J,ensure_ascii=False)+'\n'); print({k:v for k,v in J.items() if k not in ('рты','глаза')})
