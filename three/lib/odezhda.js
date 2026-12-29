// Раскраска одежды из запаса: цвета частей и нарисованные швы, полосы, складки (код для видеокарты). Первая хозяйка - героиня P010; у других героев цвета свои.
// p - точка в позе покоя, метры, левая и правая сторона сложены (|x|); vR - она же без сложения; K_ИМЯ - часть из telo.py
// GR(расстояние,свет,тень) - залить область; LN(расстояние) - провести линию; sd - тень 0..1; klin, pl - пятна тени
// MUZH=1 - мужская фигура: на куртке вместо клина под грудью ровная тень сбоку
// краска: [свет, тень] - сняты пипеткой с листов
export const KRASKI={kurtka:['#3f3d4b','#262633'],manzheta:['#3a3947','#242430'],top:['#2d2c37','#1d1d27'],vorot:['#3b3d4b','#262832'],kozha:['#fbd8bc','#d3a285'],shtany:['#3d3f56','#25273a'],shtany2:['#3d3f56','#25273a'],rezinka:['#2a2b3c','#1b1c29'],remen:['#34333f','#22222c'],kant:['#f7b02f','#c97f20'],plastina:['#4c4a56','#33323e'],karman:['#3f4159','#282a3e'],karman2:['#43455e','#2a2c41'],remeshok:['#484753','#302f3a'],botinok:['#3a3b4b','#262734'],podoshva:['#f7b02f','#c97f20'],yazyk:['#4b4956','#32313d'],perchatka:['#353441','#22222d'],chasy:['#4b4a56','#302f3a'],obod:['#3a3944','#25242e'],cifer:['#fbb52b','#d18c1f'],metall:['#b3adb0','#7f7a82'],sumka:['#434151','#2c2b39'],sumka2:['#34333f','#23222d'],podsumok:['#43424f','#2c2b37'],podsumok2:['#4b4a58','#31303d'],remen2:['#464451','#2e2d39'],yazyk_sumki:['#fbb52b','#d08f23'],shnurok:['#5b5966','#3b3a46'],nogot:['#fde3cf','#dcae95']}
export const DRAW=`
 #ifndef MUZH
 #define MUZH 0.
 #endif
 #define LN0(d) ink=max(ink,aa(abs(d)-lw*.8,w));
 int K=int(vK+.5);vec3 p=vec3(abs(vR.x),vR.yz),lit=cL[K],dk=cT[K];float sd=0.,ink=0.,th=.10,w=length(fwidth(vR))*.6+1e-5,lw=max(.00055,w*.75);LN0(vB-.0006)
 vec3 a=p-vec3(.123,1.392,-.018);float at=(a.x-a.y)*.70710678,ao=(a.x+a.y)*.70710678,az=a.z;
 #define LN(d) ink=max(ink,aa(abs(d)-lw,w))
 #define GR(d,l,s) {float g_=aa(d,w);lit=mix(lit,l,g_);dk=mix(dk,s,g_);}
 if(K==K_KURTKA){float shov=at+.0048+.586*ao,ruk=step(0.,shov);
  if(ruk<.5){float front=step(-.016,p.z),yl=front>.5?1.404-smoothstep(.029,.120,p.x)*.042-.10*(p.x-.029)*(.12-p.x):1.3956-2.45*p.x*p.x,xi=.029+max(0.,p.y-1.404)*.22;float d=max(yl-p.y,front>.5&&p.z>.0?xi-p.x:-1.);GR(d,cSer,cSerT)LN(d);
   if(vR.z>0.){float zx=abs(vR.x);GR(max(zx-.0030,1.186-p.y),cMol,cMol*.72)LN(max(zx-.0046,1.186-p.y));LN(p.y-1.193+1e2*step(zx,.0046));}
   if(MUZH>.5)sd=max(sd,aa(-min(1.352-p.y,p.x-mix(.1010,.1150,smoothstep(1.18,1.35,p.y))),w));else{sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.125,1.345),vec2(.099,1.337),vec2(.0715,1.3076),vec2(.0865,1.245),vec2(.0975,1.170))),w));sd=max(sd,aa(-min(1.245-p.y,p.x-mix(.0865,.0975,(1.245-p.y)/.075)),w));}
   sd=max(sd,aa(klin(p.xy,vec2(.047,1.222),vec2(.020,1.268),.0055),w)*front*step(vR.x,0.));}
  else{float u1=(at-.02)/.180,u2=(at-.205)/.165,b=u1<1.?mix(-.042,-.004,u1*u1):mix(-.034,-.006,clamp(u2,0.,1.)*clamp(u2,0.,1.));sd=max(sd,aa(ao-b-.010*(abs(az)/.045)*(abs(az)/.045)*0.,w));
   float zz=abs(az);sd=max(sd,aa(klin(vec2(at,ao),vec2(.212,-.016),vec2(.180,.030),.0070),w)*step(.018,zz));sd=max(sd,aa(klin(vec2(at,ao),vec2(.228,-.040),vec2(.262,.026),.0075),w)*step(.018,zz));sd=max(sd,aa(klin(vec2(at,ao),vec2(.392,-.010),vec2(.335,.022),.0075),w)*step(.016,zz));
   float d=max(abs(az-.002*sin(at*14.))-.0115,-ao);GR(max(d,-shov),cYan,cYanT)LN(max(d,-shov-.001));}
  LN(shov);
  sd=max(sd,aa((vR.z<-.018?1.4195+3.2*p.x*p.x:1.4345+2.*max(0.,p.x-.03)*p.x)-p.y,w));}
 else if(K==K_VOROT){float yv=vR.y-(-vR.z-.014)*.19;GR(abs(yv-1.4722)-.0031,cYan,cYanT)LN(abs(yv-1.4722)-.0036);if(vR.z>0.)LN(vR.x);}
 else if(K==K_TOP){sd=max(sd,aa(1.168+.006*sin(p.x*40.)-p.y,w));}
 else if(K==K_SHTANY){float fr=step(.03,p.z);sd=max(sd,aa(1.050-p.y,w));
  if(p.y>.905)LN(p.x);if(fr>.5&&p.y>.975){vec2 q=vec2(vR.x,p.y);LN(max(abs(length((q-vec2(0.,1.0))/vec2(.0165,.022))-1.)*.0165,q.y-1.0)+step(q.x,0.)*1.);LN(max(abs(q.x-.0165),1.0-q.y));}
  if(p.y>.93&&p.y<1.06&&p.x>.07){float t=(1.063-p.y)/.114,xx=mix(.079,.152,t*t*.35+t*.65);if(p.z>.0)LN(p.x-xx);}
  if(p.x>.09&&p.y<.93){float yy=p.y,zz=.012+(yy<.72&&yy>.45?-.018*smoothstep(.72,.45,yy):yy<=.45?-.018+.012*smoothstep(.45,.30,yy):0.);float side=step(.10+.02*smoothstep(.9,.3,yy),p.x);LN(max(abs(p.z-zz),.5-side));}
  if(p.z>.03){sd=max(sd,aa(klin(p.xy,vec2(.004,.921),vec2(.072,.951),.010),w));sd=max(sd,aa(klin(p.xy,vec2(.100,.527),vec2(.120,.462),.010),w));sd=max(sd,aa(klin(p.xy,vec2(.092,.520),vec2(.078,.500),.008),w));}
  else{sd=max(sd,aa(klin(p.xy,vec2(.004,.915),vec2(.088,.898),.010),w));}
  float vn=.0514*(.905-p.y)/.32+max(0.,.60-p.y)*.0;if(p.y<.930&&p.y>.60)sd=max(sd,aa(p.x-max(vn,0.)-.021*smoothstep(.60,.70,p.y)*smoothstep(.928,.80,p.y),w));
  sd=max(sd,aa(max(abs(p.y-.7105)-.012+.35*abs(p.z-.026)*.3,.105-p.x),w));
  if(p.z>-.02){sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.082,.530),vec2(.122,.530),vec2(.124,.515),vec2(.127,.452),vec2(.108,.505))),w));sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.128,.415),vec2(.148,.360),vec2(.176,.330),vec2(.180,.290),vec2(.152,.318))),w));sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.090,.410),vec2(.110,.350),vec2(.128,.290),vec2(.100,.310),vec2(.070,.360))),w));}
  else{sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.150,.640),vec2(.118,.600),vec2(.085,.588),vec2(.112,.618),vec2(.150,.655))),w));sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.060,.575),vec2(.092,.545),vec2(.128,.535),vec2(.095,.562),vec2(.060,.590))),w));sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.112,.405),vec2(.128,.340),vec2(.105,.290),vec2(.085,.300),vec2(.092,.350))),w));sd=max(sd,aa(pl(p.xy,vec2[5](vec2(.160,.380),vec2(.178,.330),vec2(.176,.290),vec2(.152,.290),vec2(.158,.330))),w));}
  sd=max(sd,aa(p.y-.270-.010*sin(p.x*70.),w));}
 else if(K==K_KARMAN){float zc=p.z-.026;LN(max(abs(abs(zc)-.0215),p.y-.85));sd=max(sd,aa(.8335-p.y,w));}
 else if(K==K_REMEN){float an=vR.x;LN(max(abs(abs(p.y-1.0805)-.0165)-.0,0.)+1.);}
 else if(K==K_BOTINOK||K==K_PODOSHVA||K==K_YAZYK){float x=p.x-.139,z=p.z+.004,u=x*.97815-z*.20791,f=x*.20791+z*.97815,y=p.y;
  if(K==K_BOTINOK){float cap=.0765+(y-.030)*.42+1.5*u*u-f;GR(cap,cSer,cSerT)LN(cap);
   float he=length(vec2((f+.066)/.071,(y-.045)/.076))-1.;vec3 l2=vec3(.294,.286,.337);GR(he*.07,cL[K_YAZYK],cT[K_YAZYK])LN(he*.07);
   float vb=max(abs(u)-.0215-max(0.,.10-y)*.25,.02-f);vb=max(vb,max(y-.186,.074-y));vb=max(vb,-cap);GR(vb,cL[K_YAZYK],cT[K_YAZYK])LN(vb);
   GR(.1862-y,cL[K_YAZYK],cT[K_YAZYK])}
  else if(K==K_PODOSHVA){sd=max(sd,aa(y-.0075,w)*step(.0,1.));}}
 else if(K==K_PERCHATKA){float l=at-.458;if(ao>0.){float d=max(abs(l-.0585-.05*az)-.0036,abs(az+.004)-.030);GR(d,cYan,cYanT)}else{}LN(max(abs(l-.0085),.0));}
 else if(K==K_CIFER){vec2 q=vec2(dot(vR-uKis[0],uKis[1]),dot(vR-uKis[0],uKis[2]));ink=max(ink,aa(min(sg(q,vec2(.0035,0.),vec2(-.0065,-.0088)),sg(q,vec2(.0035,0.),vec2(-.0072,.0098)))-.00085,w));}
 else if(K==K_SUMKA){vec3 q=vR-uSc;vec3 s=vec3(dot(q,uSm[0]),dot(q,uSm[1]),dot(q,uSm[2]));GR(.0225-s.y,cYan,cYanT)if(s.y<.02){LN(max(abs(abs(s.z)-.0),0.)+(abs(s.x)>.05?0.:1.));sd=max(sd,aa(-(s.y-.0115),w)*step(.0,s.y));}}
 else if(K==K_KOZHA){float l=at-.458;if(p.x>.1){sd=max(sd,aa(abs(l+.022)-.0135,w)*.0);}else{sd=1.;}}`
