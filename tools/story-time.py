# Проверка истории до озвучки: python -X utf8 tools/story-time.py <script.txt>
# Длина и проценты глав, доля героя в кадре, и приёмы хитов по меткам {ш} {ф} {л} {+вещь} {=вещь} и | день/ночь. Темп 2,05 слова/с - оценка до настоящего голоса.
import re,sys,statistics as st
R=[];cur=None;T=0;J=[];F=[];L=[];plant={};back={};first=None;wh={}
for l in open(sys.argv[1],encoding='utf8'):
    l=l.strip()
    if l.startswith('## '): cur=[l[3:],0,0,0,0,T]; R.append(cur); continue
    if not cur: continue
    tags=re.findall(r'\{([^}]*)\}',l); body=re.sub(r'\{[^}]*\}','',l).strip(); m=re.match(r'^(М|Д|Г|П|Р|Л|Т\d+): (.*)',body)
    if m: w=len(re.findall(r'[А-Яа-яЁё]+',re.sub(r'\[[^\]]*\]','',m[2]))); cur[1]+=w; cur[2]+=1; cur[3]+=w if m[1] in 'ДГП' else 0; d=w/2.05+.45; first=first or m[2]; wh[m[1][0]]=wh.get(m[1][0],0)+w
    elif body.startswith('('): cur[4]+=1; d=2.5
    else: continue
    T+=d
    for t in tags:
        if t=='ш': J.append(T)
        elif t=='ф': F.append(T)
        elif t=='л': L.append(T)
        elif t[0]=='+': plant.setdefault(t[1:],T)
        elif t[0]=='=': back.setdefault(t[1:],[]).append(T)
ends=[r[5] for r in R[1:]]+[T]; mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
for r,e in zip(R,ends): print(f'{mm(r[5])} ({100*r[5]/T:.0f}%) {r[0]} · слов {r[1]} · герой в кадре {100*r[3]/max(1,r[1]):.0f}% · {e-r[5]:.0f} с')
W=sum(r[1] for r in R); print(f'\nслов {W} · длина около {mm(T)} · герой говорит в кадре {100*sum(r[3] for r in R)/W:.0f}% слов · первая реплика: {first}')
if J:
    g=[b-a for a,b in zip([0]+J,J+[T])]; big=sorted(zip(g,[0]+J),reverse=True)[:4]; print(f'шуток {len(J)}, в среднем раз в {T/len(J):.0f} с, обычный промежуток {st.median(g):.0f} с; самые длинные без шутки: '+', '.join(f'{x:.0f} с с {mm(a)}' for x,a in big))
if F: print('факты на',', '.join(mm(x) for x in F),f'· раз в {T/len(F):.0f} с')
if L: print('сила в чужих лицах:',', '.join(f'{100*x/T:.0f}%' for x in L))
if plant:
    print(f'заложено {len(plant)}, вернулось {len([p for p in plant if p in back])}; не вернулось:',[p for p in plant if p not in back] or 'нет','; вернулось без закладки:',[b for b in back if b not in plant] or 'нет')
D={}
for r,e in zip(R,ends):
    if '|' in r[0]: k=r[0].split('|')[1].strip(); D[k]=D.get(k,0)+e-r[5]
if D: print('время суток:',', '.join(f'{k} {100*v/T:.0f}%' for k,v in D.items()))
