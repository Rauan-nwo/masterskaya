import json,glob,os
ch={}; meta={}
for f in glob.glob('meta/*.json'):
    d=json.load(open(f,encoding='utf8')); c=os.path.basename(f).split('.')[0]; ch[d['id']]=c; meta[d['id']]=d
R=[]
for f in glob.glob('m/*.json'):
    if f.endswith('aud.json'): continue
    d=json.load(open(f,encoding='utf8')); a=f[:-5]+'.aud.json'; d.update({k:x for k,x in (json.load(open(a,encoding='utf8')) if os.path.exists(a) else {}).items() if k not in('v','T')}); d['ch']=ch[d['v']]; d['view']=meta[d['v']]['view_count']; R.append(d)
O=['miko','uca89','toi','koki','zaz','smart']; R.sort(key=lambda d:(O.index(d['ch']),-d['view']))
K=['в_мин','мед','сред','p10','p90','кор1с','первые30с','зум','зум90','наезд','отъезд','проезд','проезд90','стоит','замер','ярк','насыщ','чёрн','бел','вспышек','слов_с','пауз_1_5с_в_мин','без_речи_проц']
print('ch,id,просм,мин,'+','.join(K))
for d in R: print(d['ch'],d['v'],f"{d['view']/1e6:.2f}",f"{d['T']/60:.1f}",*[d.get(k) for k in K],sep=',')
print()
for d in R: print(d['ch'],d['v'],'десятые',d['по_десятым'],'первые планы',d['первые20'][:12])
