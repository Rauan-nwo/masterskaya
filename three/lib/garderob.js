// Гардероб: какие вещи есть, из каких частей сшиты, что можно красить, что под ними не видно, и рисунок новых вещей.
// Новая вещь: форма в tools/garderob/garderob.py, строка здесь, рисунок ниже в RISUNOK.
import {KRASKI as K0,DRAW as D0} from '/lib/odezhda.js'
const B=(r,n)=>[r,n]
// chasti - части; cveta - [имя, цвет, какие краски; 'A:имя' - акцент этой краски, 'B:имя' - вторая]; rukav - докуда рукав вдоль руки, м; niz, do - края по высоте
export const VESHI={
 верх:{
  футболка:{chasti:['футболка'],cveta:[['Футболка','#e9e7ea',['futbolka']],['Узор и кант','#6d7fa8',['B:futbolka','A:futbolka']]],rukav:.150,niz:.962,uzor:1,zapr:1},
  майка:{chasti:['майка'],cveta:[['Майка','#33343f',['mayka']],['Узор','#8c8a94',['B:mayka','A:mayka']]],rukav:-1,niz:1.035,uzor:1,zapr:1},
  свитер:{chasti:['свитер'],cveta:[['Свитер','#7c3f45',['sviter','gorlo']],['Узор','#e3d9cf',['B:sviter','A:sviter']]],rukav:.440,niz:1.035,uzor:1,zapr:1},
  водолазка:{chasti:['водолазка'],cveta:[['Водолазка','#2f3140',['sviter','gorlo']],['Узор','#6b6f86',['B:sviter','A:sviter']]],rukav:.440,niz:1.035,vorot:1,uzor:1,zapr:1},
  худи:{chasti:['худи','манжета худи','капюшон','карман худи','шнурок худи'],cveta:[['Худи','#566179',['hudi','hudi_m','kapyushon','hudi_k']],['Узор','#cfd3dc',['B:hudi','A:hudi']],['Шнурки','#e8e6ea',['shnur_h']]],rukav:.440,niz:.948,uzor:1},
  топ:{chasti:['топ'],cveta:[['Топ','#2d2c37',['top']]],tolko:'куртка',rukav:-1,niz:1.06}},
 сверху:{
  нет:{chasti:[],cveta:[]},
  куртка:{chasti:['куртка','ворот','бегунок','манжета'],cveta:[['Куртка','#3f3d4b',['kurtka','vorot','manzheta']],['Плечи','#aca4a5',['B:kurtka']],['Полосы','#f9b22e',['A:kurtka','A:vorot']]],rukav:.440,niz:1.186,vorot:1},
  пальто:{chasti:['пальто','воротник пальто'],cveta:[['Пальто','#8a7561',['palto','lackan']],['Пуговицы','#3a2f2b',['A:palto']]],rukav:.432,niz:.518}},
 низ:{
  карго:{chasti:['штаны','карман','клапан кармана','резинка'],cveta:[['Карго','#3d3f56',['shtany','karman','karman2','shtany2']],['Резинки','#2a2b3c',['rezinka']]],niz:.256,noga:.212},
  джинсы:{chasti:['джинсы'],cveta:[['Джинсы','#4a5f86',['dzhinsy']],['Строчка','#c79a5b',['A:dzhinsy']]],niz:.044,noga:0},
  спортивки:{chasti:['спортивки','резинка спорт'],cveta:[['Спортивки','#3a3d47',['sportivki','sport_r']],['Лампасы','#e6e4e8',['A:sportivki']]],niz:.122,noga:0},
  шорты:{chasti:['шорты'],cveta:[['Шорты','#5a5f4a',['shorty']],['Лампасы','#d8d4c4',['A:shorty']]],niz:.640,noga:.675},
  юбка:{chasti:['юбка','под юбкой'],cveta:[['Юбка','#3b3f5e',['yubka']],['Полоса','#d9d5dc',['A:yubka','B:yubka']],['Под юбкой','#25262f',['podshort']]],niz:.690,noga:.82,uzor:1}},
 обувь:{
  ботинки:{chasti:['ботинок','подошва','язык ботинка','шнурки'],cveta:[['Ботинки','#3a3b4b',['botinok']],['Язык и пятка','#4b4956',['yazyk','shnurok']],['Носок','#aca4a5',['B:botinok']],['Подошва','#f7b02f',['podoshva']]],verh:.21},
  кроссовки:{chasti:['кроссовок','подошва кроссовка','язык кроссовка','носок'],cveta:[['Кроссовки','#e8e6ea',['krossovok','kros_ya']],['Полоса и пятка','#c4473f',['A:krossovok','B:krossovok']],['Подошва','#d6d3da',['kros_p']],['Носки','#f1eff2',['nosok']]],verh:.10}},
 руки:{
  нет:{chasti:['кисть голая'],cveta:[]},
  перчатки:{chasti:['перчатка','кожа рук'],cveta:[['Перчатки','#353441',['perchatka']],['Полоска','#f9b22e',['A:perchatka']]]}},
 вещи:{
  ремень:{chasti:['ремень','шлёвки','пряжка'],cveta:[['Ремень','#34333f',['remen']]],poyas:1},
  наколенник:{chasti:['кант','пластина'],cveta:[['Кант','#f7b02f',['kant']],['Пластина','#4c4a56',['plastina']]],noga:1},
  ремешок:{chasti:['ремешок','пряжка ноги'],cveta:[['Ремешок на ноге','#484753',['remeshok']]],noga:1},
  подсумок:{chasti:['подсумок','клапан','кнопки'],cveta:[['Подсумок','#43424f',['podsumok','podsumok2']]],poyas:1},
  сумка:{chasti:['сумка','пояс сумки','кольца','замок','пряжка языка','янтарная лента'],cveta:[['Сумка','#434151',['sumka','sumka2']],['Дно и лента','#f9b22e',['A:sumka','yazyk_sumki']]],poyas:1},
  'через плечо':{chasti:['ремень через плечо','пряжка плеча'],cveta:[['Ремень через плечо','#464451',['remen2']]],korpus:1},
  часы:{chasti:['часы','обод','циферблат','кнопка'],cveta:[['Часы','#4b4a56',['chasy','obod']],['Циферблат','#fbb52b',['cifer']]],ruka:1},
  наушники:{golova:1,chasti:[],cveta:[['Наушники','#34353f',['naush']]]},
  цепочка:{chasti:['цепь'],cveta:[['Цепочка','#c3c8d0',['cep']]]}}}
export const UZORY=['нет','полосы','широкие полосы','клетка','верх другой','грудь']
const N0='#808080',NOVYE=['cep','telo','nogi','kozha','futbolka','mayka','sviter','gorlo','hudi','hudi_m','kapyushon','hudi_k','palto','lackan','dzhinsy','sportivki','sport_r','shorty','yubka','podshort','krossovok','kros_p','kros_ya','nosok','shnur_h']
export const KRASKI={...Object.fromEntries(NOVYE.map(k=>[k,[N0,N0]])),...K0,metall:K0.metall,nogot:K0.nogot}
const POVT=D0.replace(/cSerT\b/g,'cBT[K]').replace(/cSer\b/g,'cB[K]').replace(/cYanT\b/g,'cAT[K]').replace(/cYan\b/g,'cA[K]')
export const PAR=n=>`
uniform float uMu;
#define MUZH uMu
\nuniform vec3 cA[${n}],cAT[${n}],cB[${n}],cBT[${n}];uniform float uUz[${n}];`
const VYREZ=`float shv=at+.0048+.586*ao;`,KRAY=(rx,rz,y0,y1)=>`{float a_=atan(vR.x,vR.z+.012),k_=.5-.5*cos(a_);float vy=(length(vec2(vR.x/${rx},(vR.z+.012)/${rz}))-1.-(vR.y-(${y0}+(${y1}-${y0})*k_))*13.)*.055;if(p.y>1.38){GR(vy-.0165,cA[K],cAT[K])LN(vy-.0175);}}`
const UZOR=`{float uz=uUz[K];if(uz>.5){bool ruk=at>-.0048-.586*ao&&p.x>.10&&abs(ao)<.10;float s=ruk?at:1.386-p.y;if(uz<1.5){float f=abs(fract(s/.040)-.5)*.040;GR(f-.0062,cB[K],cBT[K])}else if(uz<2.5){float f=abs(fract(s/.105+.1)-.5)*.105;GR(f-.0265,cB[K],cBT[K])}
  else if(uz<3.5){float an=ruk?atan(az,ao)*.045:mix(atan(vR.x,vR.z-.02)*.125,vR.x,smoothstep(1.20,1.31,p.y)*(1.-smoothstep(.10,.13,p.x))),q=.052;float f=0.,a1=abs(fract(s/q)-.5)*q-.0070,b1=abs(fract(an/q+.5)-.5)*q-.0070;f=min(a1,b1);GR(f,cB[K],cBT[K])f=max(a1,b1);GR(f,cBT[K],cBT[K]*.8)}
  else if(uz<4.5){float d=ruk?-1.:1.300-p.y;GR(d,cB[K],cBT[K])if(!ruk)LN(d);}else{float d=ruk?1.:abs(p.y-1.262)-.030;GR(d,cB[K],cBT[K])LN(d);}if(uz<3.5&&p.x<.17&&K!=K_MAYKA)LN(min(min(at+.0048+.586*ao,p.x-.10),.10-abs(ao)));}}`
export const DRAW=POVT+`
 else if(K==K_FUTBOLKA||K==K_MAYKA||K==K_SVITER||K==K_HUDI){${VYREZ}${UZOR}
  if(K!=K_MAYKA&&(uUz[K]<.5||uUz[K]>3.5))LN(max(abs(shv),1.305-p.y));
  if(K==K_FUTBOLKA){${KRAY('.066','.057','1.418','1.440')}LN(max(abs(at-.1385),abs(ao)-.09));LN(p.y-.977);}
  else if(K==K_MAYKA){LN(p.y-1.047);}
  else if(K==K_SVITER){LN(p.y-1.058);if(p.y>1.40&&p.y>1.4)LN(max(abs(p.y-(1.4435-(vR.z+.014)*.35)),abs(vR.x)-.075));LN(max(abs(at-.418),abs(ao)-.07));}
  else{LN(p.y-.982);if(p.y<1.30&&vR.z>0.&&p.y>1.14){}}}
 else if(K==K_KAPYUSHON){if(vR.z<-.05&&vR.y<1.43)LN(vR.x);}
 else if(K==K_PALTO){float shv=at+.0048+.586*ao;LN(max(abs(shv),1.305-p.y));if(vR.z>.02){LN(max(abs(vR.x-.006),1.035-p.y));if(p.y>1.04&&p.y<1.40)LN(max(abs(vR.x+.058),0.));
   float d=9.;for(int i=0;i<4;i++){vec2 c=vec2(.030,1.335-.078*float(i));d=min(d,min(length(vR.xy-c),length(vR.xy-c*vec2(-1.1,1.)))-.0075);}GR(d,cA[K],cAT[K])LN(d);
   vec2 q=p.xy-vec2(.112,.965);q=mat2(.94,-.34,.34,.94)*q;LN(max(abs(q.x)-.0075,abs(q.y)-.045));}
   LN(max(abs(at-.385),abs(ao)-.08));if(vR.z<-.02&&p.y<1.0)LN(vR.x);}
 else if(K==K_LACKAN){}
 else if(K==K_DZHINSY||K==K_SHORTY||K==K_SPORTIVKI){float fr=step(.03,p.z);if(p.y>.905)LN(p.x);
  if(K==K_DZHINSY||K==K_SHORTY){if(fr>.5&&p.y>.975){vec2 q=vec2(vR.x,p.y);LN(max(abs(length((q-vec2(0.,1.0))/vec2(.0165,.022))-1.)*.0165,q.y-1.0)+step(q.x,0.)*1.);LN(max(abs(q.x-.0165),1.0-q.y));}
   LN(p.y-1.046);if(fr>.5){vec2 q=p.xy-vec2(.135,1.050);LN(max(abs(length(q*vec2(1.,.85))-.052),p.y-1.046));}
   if(p.z<-.02){vec2 q=abs(p.xy-vec2(.067,.955))-vec2(.036,.040);float d=max(max(q.x,q.y),(q.x+q.y)*.8-.0);if(p.y<.955)d=max(d,(abs(p.x-.067)*.55+(.955-p.y))-.052);LN(d);}}
  float zz=.012-.020*smoothstep(.75,.45,p.y);if(K==K_SPORTIVKI||K==K_SHORTY){if(p.x>.085+.03*step(.8,p.y)&&p.y<1.045){float d=abs(p.z-zz)-.0125;GR(d,cA[K],cAT[K])LN(d);}if(K==K_SPORTIVKI)LN(p.y-1.046);}
  else if(p.x>.100&&p.y<1.0)LN(p.z-zz);
  if(K==K_DZHINSY){LN(p.y-.058);GR(abs(p.y-.0615)-.0009,cA[K],cAT[K])}if(K==K_SHORTY)LN(p.y-.657);}
 else if(K==K_YUBKA){float f=fract(atan(vR.x,vR.z-.030)*24./6.2831853);${UZOR.replace('bool ruk=at>-.0048-.586*ao&&p.x>.10&&abs(ao)<.10;','bool ruk=false;')}LN(p.y-1.046);float d=abs(p.y-.722)-.0050;GR(d,cA[K],cAT[K])if(p.y<1.046){LN(max(abs(f-.35)*.034-.0002,p.y-1.046));sd=max(sd,smoothstep(.36,.38,f)*(1.-smoothstep(.70,.74,f))*step(p.y,1.044)*.9);}}
 else if(K==K_KROSSOVOK||K==K_KROS_P||K==K_KROS_YA){float x=p.x-.139,z=p.z+.004,u=x*.97815-z*.20791,f=x*.20791+z*.97815,y=p.y;
  if(K==K_KROSSOVOK){float cap=.092+(y-.030)*.30+1.4*u*u-f;LN(cap);float he=length(vec2((f+.072)/.040,(y-.050)/.060))-1.;GR(he*.04,cB[K],cBT[K])LN(he*.04);
   float vb=max(abs(u)-.0205-max(0.,.09-y)*.20,.012-f);vb=max(vb,.050-y);vb=max(vb,-cap);LN(vb);if(vb<0.){float q=abs(fract((f+y*.4)/.0145)-.5)*.0145;GR(q-.0030,cB[K]*.0+vec3(.86,.85,.88),vec3(.55,.54,.62))LN(q-.0034);}
   float s1=max(abs((f-.020)*.80+(y-.050)*.60)-.0062,abs(y-.052)-.024);float s2=max(abs((f+.000)*.80+(y-.050)*.60)-.0062,abs(y-.052)-.024);float st=max(min(s1,s2),.022-abs(u));GR(st,cA[K],cAT[K])LN(st);LN(y-.0935);}
  else if(K==K_KROS_P)LN(y-.0145);}
 else if(K==K_NOSOK){LN(p.y-.1435);}`
export const imenaChastey=(z)=>{const r=[];return r}
