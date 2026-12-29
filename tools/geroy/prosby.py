# Одно описание героя -> все просьбы к листам ChatGPT: голова, голова без волос, 9 листов эмоций, тело, 6 листов деталей.
# python -X utf8 prosby.py <папка героя>   - читает refs/opisanie.json, пишет refs/*.txt; готовую просьбу, которую правили руками, не трогает (удалить файл - напишет заново)
import sys,os,re,json,glob
G=sys.argv[1]; D=json.load(open(G+'/refs/opisanie.json',encoding='utf8')); ST=json.load(open(G+'/geroy.json',encoding='utf8')).get('stil','anime'); S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'stili',ST,'shablony'); net=set(); n=0; stoit=[]
if '--proverka' not in sys.argv and 'the ink-blue' in json.dumps(D) and 'P010' in D.get('_',''): sys.exit('в refs/opisanie.json пока описана героиня-пример: сначала описать своего героя и убрать строку "_"')
for f in glob.glob(S+'/**/*.txt',recursive=True):
    s=open(f,encoding='utf8').read(); s=re.sub(r'\{(\w+)\}',lambda m:D[m[1]] if D.get(m[1]) else (net.add(m[1]) or ''),s); o=os.path.join(G,'refs',os.path.relpath(f,S)); os.makedirs(os.path.dirname(o),exist_ok=True)
    if os.path.exists(o) and open(o,encoding='utf8').read()!=s: stoit.append(os.path.relpath(o,G)); continue
    open(o,'w',encoding='utf8',newline='\n').write(re.sub(r'[ ]+\n','\n',s)); n+=1
print('стиль',ST,'| просьб написано',n,'| не описано:',', '.join(sorted(net)) or 'всё есть','| оставлены как были:',', '.join(stoit) or 'нет')
