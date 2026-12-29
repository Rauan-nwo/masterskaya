# Живой, неширокий глаз и бровь точками с листа -> кривые лица. python -X utf8 tools/geroy/glaz_s_lista.py <папка героя>   Зовёт golova.sh, если у героя есть glaz.json.
# Нужен, когда глаз узкий: общая обводка рассчитана на большой анимешный глаз и делает радужку крупнее, а внешний угол закрывает клином.
# glaz.json: "pered" и "bok": веко (низ верхних ресниц), ресницы (их верх), низ (край белка снизу), складка, бровь_верх, бровь_низ - точки листа по lupa.py; радужка [x,y,полуширина,полувысота], зрачок [полуширина, полувысота]; белок [внутр., внешн. край]
import sys,os,json,numpy as np
G=sys.argv[1].rstrip('/')+'/'
if not os.path.exists(G+'glaz.json'): sys.exit()
rd=lambda f:json.load(open(G+f,encoding='utf8')); Q=rd('glaz.json'); L=rd('lico.json'); V=rd('mery.json')['vidy']; B=rd('pricheska.json')['vidy']['bok']; F=L['лицо']; K=L['кривые']; dy=.539-F['глаз_y']; os_=rd('pricheska.json')['vidy']['pered']['os']
hp,hb=(V[n]['podb']-V[n]['verh'] for n in ('pered','bok')); s0,s1=F['спереди']; kx=.227/(s1-s0); z=lambda x:B['z']-(x-B['nos'])*.286/hb
ex={'pered':lambda x:.078+(abs(x-os_)/hp-s0)*kx,'bok':lambda x:.078+(F['сбоку'][0]-z(x))*F['сбоку'][1]}; yy={'pered':lambda y:(y-V['pered']['verh'])/hp+dy,'bok':lambda y:(y-V['bok']['verh'])/hb+dy}
T=lambda q:[[round(a*1000,1),round(b*1000,1)] for a,b in sorted(q)]; inter=lambda q,x:float(np.interp(x,[p[0] for p in q],[p[1] for p in q])); bx=[]; bel=[]; zr=[]; zy=[]
for n,sf in (('pered',''),('bok','_б')):
    q=Q[n]; P={k:sorted((ex[n](x),yy[n](y)) for x,y in q[k]) for k in ('веко','ресницы','низ','складка')}; e,ni=P['веко'],P['низ']; ot=ni[-1][0]
    for k,v in P.items(): K[k+sf]=T(v)
    K['клин'+sf]=T(e); K['шов'+sf]=T([(a,inter(e,a)+.90*(inter(ni,a)-inter(e,a)) if a<ot-.01 else inter(e,a)) for a in np.linspace(.08,.303,9)])
    xs=[x for k in ('бровь_верх','бровь_низ') for x,_ in q[k]]; f=(lambda x:abs(x-os_)/hp) if n=='pered' else (lambda x:-z(x)); a0,a1=min(map(f,xs)),max(map(f,xs)); bx+=[a0,a1] if n=='pered' else [-a0,-a1]
    for k in ('бровь_верх','бровь_низ'): K[k+sf]=T([(.054+(f(x)-a0)*.24/(a1-a0),yy[n](y)) for x,y in q[k]])
    bel.append([ex[n](x) for x in q['белок']]); r=q['радужка']; zr.append(ex[n](r[0])); zy.append(yy[n](r[1])-.539)
r=Q['pered']['радужка']; p=Q['pered']['зрачок']; o=lambda v,k=4:round(float(v),k)
F.update({'бровь_x':[o(bx[0]),o(bx[1]),o(bx[2],5),o(bx[3],5)],'белок':[o(bel[0][0]),o(bel[1][0]),o(bel[0][1]),o(bel[1][1])],'зрачок':[o(zr[0]),o(zr[1])],'зрачок_y':[o(zy[0]),o(zy[1])],'радужка':[o(r[2]/hp*kx),o(r[3]/hp)],'точка':[o(p[0]/hp*kx),o(p[1]/hp)],'бровь_тушь':Q.get('бровь_тушь',1)})
open(G+'lico.json','w',encoding='utf8',newline='\n').write(json.dumps(L,ensure_ascii=False)+'\n'); print('глаз и бровь с листа точками:',{k:F[k] for k in ('белок','радужка','точка','бровь_x')})
