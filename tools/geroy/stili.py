# Стили героев. python -X utf8 tools/geroy/stili.py - список · stili.py anime - папка героя-образца этого стиля (если по командам ещё не собирается, скажет, чего нет)
import sys,os,json,glob
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'stili'); A={os.path.basename(os.path.dirname(f)):json.load(open(f,encoding='utf8')) for f in sorted(glob.glob(S+'/*/stil.json'))}
if len(sys.argv)>1:
    k=sys.argv[1]
    if k not in A: sys.exit(f'нет стиля «{k}». Есть: '+', '.join(A))
    if not A[k]['gotov']: print(f"стиль «{A[k]['imya']}» командами пока не собирается. {A[k]['chego_net']} Читать: {A[k]['recept']}"); sys.exit(1)
    print(A[k]['obrazec'])
else:
    for k,v in A.items(): print(f"{k} - {v['imya']}{'' if v['gotov'] else ' (по командам пока нельзя)'}\n   {v['vid']}\n   "+' · '.join(f'{a}: {b}' for a,b in v['umeet'].items())+('' if v['gotov'] else f"\n   чего нет: {v['chego_net']}"))
