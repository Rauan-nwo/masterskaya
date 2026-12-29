// Герой «белая эмаль» из модели Hunyuan (hero-h/hero.glb). Тело - форма и рисунок модели, лицо рисуется поверх и двигается.
// Лицо - числа: MOOD (эмоции) + lip (губы речи). Координаты лица: x от середины, y от макушки, в долях высоты головы.
import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'; import {makeStyle,hullMat,rig,V,C,D} from '/lib/white.js'; import {loadHead} from '/lib/golova.js'; import {loadTeloEmal} from '/lib/emal.js'
export {V,C,D}
const HH=.286,TOP=1.900
export const style=(over={})=>makeStyle('color',{line:'#1c1c25',lw:2.1,...over})
// b бровь: внутр. край, внешний край, дуга, толщина · e глаз: вверх, вниз, наклон, закрыт · g взгляд x,y, радужка, зрачок · m рот: полуширина, вверх, вниз, форма
// m2: угол П, угол Л, сжатые зубы, сдвиг · x: складки гнева, лучики/щёки боли, тень под губой, челюсть · y: складки тревоги, пот, носогубные, нижние зубы
export const MOOD={
 спокойно:{b:[.549,.486,.006,1],e:[.012,.030,0,0],g:[0,0,.033,.46],m:[.076,0,0,2],m2:[0,0,0,0],x:[0,0,1,0],y:[0,0,0,0]},
 злость:{b:[.574,.490,.004,1.12],e:[.006,.030,.010,0],g:[-.002,.006,.030,.48],m:[.092,.018,.028,4.5],m2:[.006,.006,1,0],x:[1,0,1,.14],y:[0,0,0,0]},
 усмешка:{b:[.552,.482,.008,1],e:[.009,.027,0,0],g:[0,0,.032,.46],m:[.116,0,0,2],m2:[-.022,-.008,0,.004],x:[0,0,1,0],y:[0,0,0,0]},
 страх:{b:[.420,.468,.002,.95],e:[.064,.030,-.012,0],g:[0,-.018,.029,.34],m:[.096,.020,.026,3.2],m2:[.016,.016,1,0],x:[0,0,1,.18],y:[1,1,0,0]},
 боль:{b:[.548,.468,.002,.95],e:[0,0,-.020,1],g:[0,0,.028,.5],m:[.122,.026,.036,3.4],m2:[.002,.002,1,0],x:[1,1,1,.18],y:[0,0,1,0]},
 смех:{b:[.430,.466,.006,.95],e:[.026,.020,-.016,0],g:[0,-.010,.030,.42],m:[.150,.024,.092,1.95],m2:[-.020,-.020,0,0],x:[0,0,1,.62],y:[.8,0,1,1]},
 хохот:{b:[.486,.470,.026,.85],e:[.026,.020,-.004,1],g:[0,-.010,.030,.42],m:[.150,.012,.092,1.95],m2:[-.026,-.026,0,0],x:[0,0,1,.3],y:[.8,0,1,1]},
 радость:{b:[.500,.478,.020,.85],e:[.018,.020,-.004,0],g:[0,-.004,.033,.42],m:[.120,.004,.034,1.7],m2:[-.026,-.026,0,0],x:[0,0,1,.12],y:[0,0,.5,0]},
 удивление:{b:[.462,.448,.022,.8],e:[.050,.034,-.004,0],g:[0,-.010,.032,.40],m:[.052,.016,.040,2.1],m2:[.002,.002,0,0],x:[0,0,1,.30],y:[0,0,0,0]},
 грусть:{b:[.492,.524,.0,.85],e:[.006,.026,-.012,0],g:[0,.012,.032,.46],m:[.070,0,0,2],m2:[.012,.012,0,0],x:[0,0,1,0],y:[.7,0,0,0]},
 скука:{b:[.506,.500,.006,.85],e:[-.004,.024,-.004,0],g:[0,.004,.031,.46],m:[.060,0,0,2],m2:[.004,.004,0,0],x:[0,0,1,0],y:[0,0,0,0]},
 крик:{b:[.578,.482,.006,1.2],e:[.014,.030,.012,0],g:[0,.004,.024,.45],m:[.112,.030,.115,2.8],m2:[.004,.004,0,0],x:[1,.6,0,1],y:[0,0,.7,1]}}
const FPARS=`uniform float dark;uniform vec3 pants;uniform vec4 uB[2],uE[2],uG,uM,uM2,uX,uY,uZ;uniform float iceK,noseS,keyI,boil;uniform vec4 wipe;uniform vec3 cLit,cIce,cSh,cDeep;const float HH=${HH},TOP=${TOP.toFixed(3)};
 float aa(float d,float w){return 1.-smoothstep(-w,w,d);}
 float tap(vec2 p,vec2 a,vec2 b,float w){vec2 q=p-a,d=b-a;float k=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*k)-w*(1.-k*.9);}
 float tap2(vec2 p,vec2 a,vec2 b,float w){vec2 q=p-a,d=b-a;float k=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*k)-w*(1.05-abs(2.*k-1.));}
 float pl(float t,float a0,float a1,float a2,float a3,float a4){t=clamp(t,0.,1.)*4.;return t<1.?mix(a0,a1,smoothstep(0.,1.,t)):t<2.?mix(a1,a2,smoothstep(0.,1.,t-1.)):t<3.?mix(a2,a3,smoothstep(0.,1.,t-2.)):mix(a3,a4,smoothstep(0.,1.,t-3.));}`
// сцена вокруг героя: stone - камень (0..1), snowH - снег на плечах и ладони, nL/nD - цвет света и тени ночью, tK - сколько брать от цвета ламп, rimH - холодный край со стороны rimV. По умолчанию всё выключено
const WPARS=`float wh(vec3 p){p=fract(p*.3183099+vec3(.11,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float wn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(wh(i),wh(i+vec3(1,0,0)),f.x),mix(wh(i+vec3(0,1,0)),wh(i+vec3(1,1,0)),f.x),f.y),mix(mix(wh(i+vec3(0,0,1)),wh(i+vec3(1,0,1)),f.x),mix(wh(i+vec3(0,1,1)),wh(i+vec3(1,1,1)),f.x),f.y),f.z);}`
const FACE=`float cover=0.,ink=0.,shd=0.;vec3 cc=vec3(1.);
 vec2 p=vec2(vR.x,TOP-vR.y)/HH;float zf=(vR.z-.022)/HH;float fw=max(fwidth(p.y),fwidth(p.x))*.75+1e-5;
 if(p.y<1.02&&zf>.10&&abs(vR.x)<.13){float ax=abs(p.x);vec2 h=vec2(ax,p.y);int k=p.x>0.?0:1;vec4 b=uB[k],e=uE[k];
  // глаз: белок, радужка, зрачок, блик; верхнее веко толстое, нижнее тонкое
  float s=(ax-.060)/.192,sc=clamp(s,0.,1.),bs=mix(.572+e.z,.534-e.z*.3,sc),hump=pow(4.*sc*(1.-sc),.75),low=pow(max(0.,sin(3.14159*pow(sc,.80))),.80);
  float yu=bs-e.x*hump+.004*sc*(1.-sc),yl=bs+e.y*low,q=e.w;yu=mix(yu,bs+.014*hump,q);yl=mix(yl,bs+.014*hump,q);
  float in_=aa(yu-p.y,fw)*aa(p.y-yl,fw)*step(0.,s)*step(s,1.)*(1.-q);
  if(in_>0.){vec2 ic=vec2((k==0?1.:-1.)*.150+uG.x,.556+uG.y);float r=length((p-ic)*vec2(1.,.94)),R_=uG.z;vec3 w=mix(vec3(1.),vec3(.72,.72,.82),aa(p.y-yu-.0085,fw));vec3 ir=mix(vec3(.13,.13,.16),vec3(.30,.31,.36),aa(r-R_*.80,fw)*smoothstep(-.7,.9,(p.y-ic.y)/R_));ir=mix(ir,vec3(.012),aa(r-R_*uG.w,fw));ir=mix(ir,vec3(1.),aa(length(p-ic-vec2(.32,-.12)*R_)-R_*.23,fw));cc=mix(w,ir,aa(r-R_,fw));cover=in_;}
  float wu=mix(.0036,.0086,smoothstep(0.,.75,s))*(1.-.75*smoothstep(.96,1.06,s))*mix(1.,.62,q);ink=max(ink,aa(abs(p.y-yu)-wu,fw)*aa(-s-.02,fw*5.)*aa(s-1.05,fw*5.));
  ink=max(ink,aa(abs(p.y-yl)-.0022,fw)*smoothstep(.12,.45,s)*step(s,1.)*.85*(1.-q));
  shd=max(shd,aa(abs(p.y-yl-.016)-.0045*(1.-abs(2.*sc-.7)),fw)*step(.0,s)*step(s,.62)*.75);
  shd=max(shd,aa(max(abs(p.y-(yu-.020-.006*hump))-.0035*(1.-abs(2.*sc-1.)),-e.x+.016),fw)*step(0.,s)*step(s,1.)*.8); // складка века, когда глаз широко открыт
  // бровь
  float u=(ax-.040)/.236,uc=clamp(u,0.,1.),yb=mix(b.x,b.y,uc)-b.z*sin(3.14159*uc),wb=.0142*b.w*mix(1.,.05,pow(uc,1.25))*smoothstep(-.03,.22,u);ink=max(ink,aa(abs(p.y-yb)-wb,fw)*step(-.02,u)*step(u,1.));
  // складки гнева: две чёрточки над переносицей, морщинки на ней
  if(uX.x>.01){float d=min(tap(h,vec2(.034,.520),vec2(.074,.452),.0046),tap(h,vec2(.018,.505),vec2(.030,.470),.0030)),d2=min(tap(h,vec2(.026,.556),vec2(.004,.548),.0034),tap(h,vec2(.030,.584),vec2(.006,.590),.0030));shd=max(shd,aa(d-.002,fw)*uX.x);ink=max(ink,max(aa(d+.0022,fw)*.75,aa(d2,fw)*.55)*uX.x);
   shd=max(shd,aa(tap(h,vec2(.052,.612),vec2(.116,.628),.0058),fw)*uX.x);}
  // боль: лучики у глаз и чёрточки на щеках
  if(uX.y>.01){float d=min(min(tap(h,vec2(.232,.556),vec2(.268,.540),.0032),tap(h,vec2(.230,.572),vec2(.264,.584),.0030)),tap(h,vec2(.066,.590),vec2(.112,.612),.0034));d=min(d,min(tap2(h,vec2(.205,.716),vec2(.245,.690),.0030),min(tap2(h,vec2(.212,.738),vec2(.236,.722),.0026),tap2(h,vec2(.222,.700),vec2(.238,.674),.0026))));ink=max(ink,aa(d,fw)*.7*uX.y);}
  // тревога: складки от внутренних концов бровей вверх, тень под бровью
  if(uY.x>.01){float d=min(tap(h,vec2(.036,b.x-.010),vec2(.066,b.x-.066),.0042),tap(h,vec2(.020,b.x+.022),vec2(.032,b.x-.014),.0036));ink=max(ink,aa(d+.0016,fw)*.7*uY.x);shd=max(shd,aa(tap(h,vec2(.050,b.x+.050),vec2(.150,b.x+.034),.0130),fw)*uY.x);}
  // капли пота
  if(uY.y>.01){vec2 z=h-vec2(.224,.728);float d=max(abs(length(vec2(z.x,max(z.y,0.)))-.0125*smoothstep(-.050,.0,z.y))-.0020,max(-z.y-.050,z.y-.016));ink=max(ink,aa(d,fw)*.6*uY.y);shd=max(shd,aa(length((z-vec2(.004,.002))*vec2(1.,.7))-.0065,fw)*.6*uY.y);}
  // носогубные складки
  if(uY.z>.01){float cy=LIPY-.004;vec2 z=h-vec2(LIPW-.012,cy);float r=length(z*vec2(1.,.62));ink=max(ink,aa(max(abs(r-.036)-.0022*(1.-abs(z.y)/.040),abs(z.y)-.040),fw)*step(0.,z.x)*.6*uY.z);}
  // нос: тень с теневой стороны, расширяется к ноздре; под кончиком - тёмный уголок
  if(abs(noseS)>.02){float nx=p.x*sign(noseS),t=(p.y-.548)/.218;float ed=pl(t,.050,.030,.022,.018,.000),ou=pl(t,.078,.050,.050,.070,.030);shd=max(shd,aa(max(max(ed-nx,nx-ou),max(.548-p.y,p.y-.766)),fw)*smoothstep(.12,.25,abs(noseS)));}
  vec3 ng=normalize(cross(dFdx(vR),dFdy(vR)));float ff=smoothstep(.12,.28,abs(ng.z));float ny=.754-.42*ax*step(ax,.03);ink=max(ink,aa(abs(p.y-ny)-.0046*(1.-ax/.028),fw)*step(ax,.028)*.9*ff);shd=max(shd,aa(max(abs(p.x)-.026+(p.y-.754)*.9,abs(p.y-.762)-.008),fw));
  // рот
#ifdef HEAD3
  // настоящий разрез: линия губ - у самого края, тень под губой и носогубная складка едут вместе с кожей
  {float a3=ax/.078;ink=max(ink,aa(abs(p.y-.838)-mix(.0042,.0026,min(a3,1.)),fw)*step(a3,1.02)*mix(.62,1.,uZ.z));shd=max(shd,aa(max(ax-.034,abs(p.y-.878)-.0065*(1.-ax/.036)),fw)*uX.z);}
#else
  float mx=p.x-uM2.w,mw=uM.x,xx=mx/mw,ax2=abs(xx),cor=mx>0.?uM2.x:uM2.y,ym=.838+cor*ax2*ax2,env=pow(max(0.,1.-pow(min(ax2,1.),uM.w)),1./uM.w),op=uM.y+uM.z;
  float yt=ym-uM.y*env,yo=ym+uM.z*env;
  if(op>.004){float in2=aa(yt-p.y,fw)*aa(p.y-yo,fw)*step(ax2,1.);float cx=.838+uM.z;vec3 mc=mix(vec3(.12,.035,.050),vec3(.62,.27,.27),aa(length((vec2(mx,p.y)-vec2(0.,cx+.012))/vec2(mw*.62+.001,uM.z*.56+.001))-1.,.03)*uZ.z);
   float tb=.026*smoothstep(.0,.05,op)*uZ.x;mc=mix(mc,vec3(.97,.97,1.),aa(p.y-yt-tb*mix(.5,1.,env),fw)*step(.001,tb));mc=mix(mc,vec3(.95,.95,.99),aa(yo-.017*env-p.y,fw)*uY.w);
   float mid=ym+(uM.z-uM.y)*.4*env;vec3 cl=mix(vec3(.98,.98,1.),vec3(.45,.44,.52),max(aa(abs(p.y-mid)-.0016,fw)*aa(ax2-.86,.04),.30*aa(abs(fract(mx/.032+.5)-.5)*.032-.0007,fw)));mc=mix(mc,cl,uM2.z);if(in2>cover){cover=in2;cc=mc;}
   ink=max(ink,max(aa(abs(p.y-yt)-.0038,fw),aa(abs(p.y-yo)-.0032,fw))*step(ax2,1.));}
  else ink=max(ink,aa(abs(p.y-ym)-mix(.0032,.0022,ax2)*(1.-.8*pow(min(ax2,1.),6.))*(1.+uZ.w),fw)*step(ax2,1.)*mix(.85,.60,aa(ax2-.12,.08)));
  float lw=.034*(1.-abs(mx)/.040);shd=max(shd,aa(max(abs(mx)-.034,abs(p.y-(yo+.040))-.0065*(1.-abs(mx)/.036)),fw)*uX.z);
#endif
  // висок
  shd=max(shd,aa(max(abs(ax-.272-(p.y-.39)*(p.y-.39)*.9)-.0075*(1.-abs(p.y-.39)/.068),abs(p.y-.39)-.068),fw)*.8);
 }`
// тело: на свету - рисунок модели как есть, в тени - сиреневый с жёстким краем; лицо очищено под рисованные черты
// dark=1 - тёмный двойник: кожа из cLit/cDeep, штаны pants, линии лица - своим цветом line в h.skin
const SKIN=`vec3 tx=texture2D(map,TXUV).rgb;float tl=dot(tx,vec3(.3,.6,.1));
  bool cloth=vR.y<1.09&&vR.y>.115&&abs(vR.x)<.34;float nk=step(abs(vR.x),.15);
  float hd=smoothstep(TOP-HH*1.04,TOP-HH*1.01,vR.y)*nk;float fz=(vR.z-.022)/HH;vec2 hp=vec2(abs(vR.x),TOP-vR.y)/HH;
  float jl=fz>.16?1.06:.945+(fz-.16)*.53;float sd=step(fz,.0)*nk;float clean=max((1.-smoothstep(jl+.012,jl+.030,hp.y))*step(-.06,fz),max(1.-smoothstep(.46,.60,hp.y),step(fz,.02)*nk*(1.-smoothstep(.93,1.02,hp.y))));
  // тень под затылком и челюстью: одна форма, шея под ней светлым куполом
  if(sd>.0){float bk=smoothstep(.02,-.38,fz),side=smoothstep(.06,.20,hp.x),u1=fz>-.10?mix(.66,jl,smoothstep(-.10,-.01,fz)):mix(.632,.66,smoothstep(-.38,-.20,fz)),u2=.742+(9.*(fz+.18)*(fz+.18)*step(-.18,fz)+3.4*(fz+.18)*(fz+.18)*step(fz,-.18))*side+1.2*hp.x*hp.x*(1.-side);float w1=fwidth(hp.y)+1e-4;shd=max(shd,smoothstep(u1-w1,u1+w1,hp.y)*(1.-smoothstep(u2-w1,u2+w1,hp.y))*(1.-smoothstep(1.03,1.05,hp.y)));}
  if(nk>.5&&fz>-.05&&fz<.34){float w1=fwidth(hp.y)+1e-4;ink=max(ink,aa(abs(hp.y-jl)-.0062*smoothstep(-.05,.10,fz)*smoothstep(.170,.120,fz),w1)*step(.10,hp.x+fz)*step(fz,.168));
   shd=max(shd,smoothstep(jl-w1,jl+w1,hp.y)*(1.-smoothstep(1.03,1.05,hp.y))*step(0.,fz)*step(fz,.12));}
  if(dark>.5)tx=cloth?pants*(.55+tl*2.4):mix(cDeep,cLit,smoothstep(.30,.95,tl));
  if(cloth)tx*=vec3(1.03,1.08,1.09);else{float un=smoothstep(.10,-.30,vN.y)*smoothstep(.19,.25,abs(vR.x));float fi=smoothstep(.775,.80,abs(vR.x))*smoothstep(.62,.40,vN.y);float lf=max(un*smoothstep(.17,.30,tl),fi);tx=mix(tx,cLit,lf);tl=mix(tl,1.,lf);} // низ рук в Т-позе закрашен тенью: снимаем, свет ставит сцена
  vec3 al=mix(tx,cLit,cloth?0.:clean*hd);
  float nl=max(dot(nv,kv),0.)*keyI;lm=mix(nl,lm,smoothstep(th+.15,th+.75,nl)); // у границы света тень карты рвётся лесенкой - там берём чистый угол
  float sw=max(soft,fwidth(lm)*.7),a=smoothstep(th-sw,th+sw,lm);
  vec3 b1=al;if(!cloth){float whiteK=smoothstep(.62,.80,tl)*(1.-clean*hd)+clean*hd;b1=mix(al,cLit,whiteK*.75);
   float bd=dot(rf,normalize(vec3(.86,.10,.12))),bw=max(.004,fwidth(bd));float ice=smoothstep(.70-bw,.70+bw,bd)*(1.-smoothstep(.86-bw,.86+bw,bd));b1=mix(b1,cIce,ice*iceK*whiteK*(1.-hd));
   float hs=dot(rf,normalize(kv+vec3(.12,.10,.0))),hw=max(.003,fwidth(hs)*.8);float hl=smoothstep(.974-hw,.974+hw,hs)*(1.-hd);
   if(hd>.0){float sx=clamp(kv.x*4.,-1.,1.);vec3 hc=normalize(vec3(.50*sx,.60,.62)),t1=normalize(cross(vec3(0.,1.,0.),hc)),t2=cross(hc,t1);vec2 q=vec2(dot(nv,t1)*sx,dot(nv,t2));q=mat2(.87,-.50,.50,.87)*q;float fq=fwidth(q.x)+fwidth(q.y)+1e-4;
    float o=min(length(q/vec2(.110,.190))-1.,min(length((q-vec2(-.105,.135))/vec2(.016,.050))-1.,length((q+vec2(.175,.090))/vec2(.030,.044))-1.))*.05;hl=max(hl,aa(o,fq*.6)*hd*step(0.,nv.z)*(1.-smoothstep(.40,.44,hp.y)));}
   b1=mix(b1,vec3(1.),hl*whiteK);}
  float dpk=smoothstep(.78,.82,fr)*step(lm,th*.35);
  vec3 dk=cloth?tx*.60:min(b1,mix(cSh,cDeep,dpk*.8));
  if(stone>.001){vec3 q=vR;float g1=wn3(q*9.),g2=wn3(q*38.),vn=abs(wn3(q*5.5+3.)+.5*wn3(q*13.)-.75);float vein=(1.-smoothstep(.006,.020,vn))*smoothstep(.42,.62,g1);float sp=step(.80,wn3(q*150.));
   vec3 st=(cloth?vec3(.40,.41,.53)*(.80+min(.55,tl*2.6)):mix(vec3(.80,.81,.88),vec3(.90,.905,.95),smoothstep(.46,.52,g1*.6+g2*.4)));st*=1.-.16*vein-.05*sp;vec3 sd2=st*vec3(.56,.57,.74);b1=mix(b1,st,stone);dk=mix(dk,sd2,stone);}
  c=mix(dk,b1,a);c=mix(c,mix(cSh,dk*.90,stone),shd*(1.-ink));c=mix(c,cc*mix(.80,1.,a),cover);c=mix(c,line,ink);
#ifdef HEAD3
  if(vPart>.5){vec3 q=vPart<.88?mix(cSh,cLit,a*.35):vPart<1.5?mix(vec3(.12,.035,.050),vec3(.30,.09,.11),smoothstep(.0,.6,lm)*.5):vPart<2.5?mix(vec3(.86,.86,.94),vec3(.98,.98,1.),a)*(1.-.42*smoothstep(2.05,2.35,vPart)):vPart<3.5?mix(vec3(.45,.16,.18),vec3(.66,.29,.29),a):vec3(.50,.17,.20);c=q;cc=q;cover=1.;ink=0.;}
#endif
`
function mat(st,U,map,head,rest=false){const m=new T.MeshLambertMaterial({color:'#ffffff',map,side:head?T.DoubleSide:T.FrontSide});if(head)m.defines={HEAD3:1};m.onBeforeCompile=s=>{Object.assign(s.uniforms,st.U,U)
  s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nvarying vec3 vR,vWp,vN;${head?'attribute vec3 rest;attribute float part;varying float vPart;':rest?'attribute vec3 rest;':''}`).replace('#include <begin_vertex>',`#include <begin_vertex>\n${head?'vR=rest;vPart=part;':rest?'vR=rest;':'vR=position;'}vN=normal;`).replace('#include <project_vertex>','#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;')
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${head?`varying float vPart;\n#define TXUV vec2(atan(vR.x,vR.z-.022)/6.2831853+.5,(atan(vR.y-1.7,length(vR.xz-vec2(0.,.022)))-(${head[0].toFixed(5)}))/${(head[1]-head[0]).toFixed(5)})\n#define LIPW .078\n#define LIPY .836`:'#define TXUV vMapUv\n#define LIPW uM.x\n#define LIPY (.836+uM2.x)'}\nvarying vec3 vR,vWp,vN;uniform float th,soft,imp,stone,snowH,tK;uniform vec3 line,keyD,nL,nD,rimH,rimV;${FPARS}${WPARS}`).replace('#include <map_fragment>',FACE)
   .replace('#include <opaque_fragment>',`vec3 E=reflectedLight.directDiffuse/max(diffuseColor.rgb*RECIPROCAL_PI,vec3(1e-4));float lm=dot(E,vec3(.3,.6,.1));vec3 nv=normalize(normal),vv=normalize(vViewPosition);float fr=1.-max(dot(nv,vv),0.);vec3 rf=reflect(-vv,nv);vec3 kv=normalize((viewMatrix*vec4(keyD,0.)).xyz);vec3 c;${SKIN}
   {vec3 tc=E/max(max(max(E.r,E.g),E.b),1e-4);vec3 wN=normalize((vec4(nv,0.)*viewMatrix).xyz);c*=mix(nD,nL*mix(vec3(1.),tc,tK),a);
    if(rimH.x+rimH.y+rimH.z>.001){float rd=dot(wN,normalize(rimV)),wr=max(.02,fwidth(rd));float rk=smoothstep(.18-wr,.18+wr,rd)*smoothstep(.46,.52,fr)*(1.-a)*(1.-cover);c=mix(c,rimH,rk*(1.-ink));}
    if(snowH>.001){float sn=wN.y+(wn3(vR*17.)-.5)*.42,e=1.-.40*snowH,w1=fwidth(sn)+.004;float sk=smoothstep(e-w1,e+w1,sn);if(vR.y>1.60&&vR.z>.02)sk*=step(vR.y,1.70)<.5?1.:0.;float ed=smoothstep(e-w1-.055,e-.055,sn)-sk;c=mix(c,c*.62,ed);c=mix(c,vec3(.93,.955,1.)*mix(nD*1.12,nL*mix(vec3(1.),tc,tK*.85),a),sk);}}
   if(imp>.5)c=imp>1.5?line:vec3(.965,.96,.95);
   {float w=length(gl_FragCoord.xy-wipe.xy)-wipe.z;if(w>0.){vec2 g=gl_FragCoord.xy*wipe.w;float hs=floor(boil*8.)*1.7;float ha=1.-smoothstep(.9,1.7,abs(mod(g.x+g.y*.8+hs+2.*sin(g.y*.05+hs),9.)-4.5));vec3 pc=vec3(.972,.965,.945);float dark=max(1.-a,shd);if(cloth)dark=max(.65+.35*step(tl,.13),dark);pc=mix(pc,vec3(.30,.30,.38),ha*dark*(cloth?.85:.55));if(cloth){float h2=1.-smoothstep(.9,1.7,abs(mod(g.x-g.y*.8-hs,9.)-4.5));pc=mix(pc,vec3(.30,.30,.38),h2*.7);}pc=mix(pc,vec3(dot(cc,vec3(.3,.6,.1))),cover);pc=mix(pc,line,ink);c=pc;}}
   outgoingLight=c;
   #include <opaque_fragment>`)};m.customProgramCacheKey=()=>'hero3'+st.name+(head?'h':'')+(rest?'r':'');return m}
// head:'golova.bin' - чистая голова с настоящим ртом и мимикой ICT (tools/golova, golova.js); без неё - прежняя голова с нарисованным ртом
// telo.bin вместо hero.glb - своё тело (tools/telo/emal.py), ему нужна и голова head; для ссылки без имени файла - telo:true
export async function loadHero(url,st,{head=null,telo=/\.bin$/.test(url)}={}){
  const g=telo?await loadTeloEmal(url):await new GLTFLoader().loadAsync(url),hero=g.scene,B={};let body;hero.traverse(o=>{if(o.isBone)B[o.name]={o,q:o.quaternion.clone(),p:o.position.clone()};if(o.isMesh){body=o;o.frustumCulled=false;o.castShadow=o.receiveShadow=true}})
  const v4=()=>new T.Vector4(),U={dark:{value:0},pants:{value:C('#a02c38')},uB:{value:[v4(),v4()]},uE:{value:[v4(),v4()]},uG:{value:v4()},uM:{value:v4()},uM2:{value:v4()},uX:{value:v4()},uY:{value:v4()},uZ:{value:v4()},iceK:{value:.35},noseS:{value:0},keyI:{value:3.2},boil:{value:0},wipe:{value:new T.Vector4(0,0,1e6,1)},cLit:{value:C('#f1f3fa')},cIce:{value:C('#dfe7f6')},cSh:{value:C('#bbb9ce')},cDeep:{value:C('#6f7086')},stone:{value:0},snowH:{value:0},tK:{value:0},nL:{value:V(1,1,1)},nD:{value:V(1,1,1)},rimH:{value:V()},rimV:{value:V(.5,.5,-1)}}
  const map=body.material.map;map.anisotropy=8;body.material=mat(st,U,map,null,telo);if(telo){const c=g.H.cveta;if(c.кожа){U.cLit.value.copy(C(c.кожа));U.cIce.value.copy(C(c.кожа)).lerp(C('#dfe7f6'),.35)}if(c.тень)U.cSh.value.copy(C(c.тень));if(c.глубокая)U.cDeep.value.copy(C(c.глубокая)).multiplyScalar(.6)}
  const hull=new T.SkinnedMesh(body.geometry,hullMat(st,{px:1,rest:false,...(telo?{vpars:'attribute vec3 rest;'}:{}),cut:head?'if(vR.y>1.5975&&abs(vR.x)<.11&&vR.z>-.04&&vR.z<.072)discard;':''}));if(telo)hull.material.vertexShader=hull.material.vertexShader.replace('vR=position;','vR=rest;');hull.bind(body.skeleton,body.bindMatrix);hull.morphTargetInfluences=body.morphTargetInfluences;hull.morphTargetDictionary=body.morphTargetDictionary;hull.frustumCulled=false;body.parent.add(hull)
  const r=rig(hero,B,{straight:true,roll:.75})
  // лицо: setFace({злость:.7,спокойно:.3}) или setFace('смех'). gaze - сдвиг взгляда; blink 0..1; brow [правая,левая] - поднять бровь
  // lip - губы речи: {s вес речи, o открыт, w шире, r трубочкой, u верхняя вверх, l нижняя вниз, p сжаты}
  const face3=head?await loadHead(head,{body,U,st,mat,hullMat}):null;
  const lerp=(a,b,t)=>a+(b-a)*t,sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},KEYS=['b','e','g','m','m2','x','y'];
  const setFace=(w='спокойно',{gaze=[0,0],blink=0,brow=[0,0],lip=null}={})=>{if(typeof w==='string')w={[w]:1};let sum=0;const z=Object.fromEntries(KEYS.map(q=>[q,[0,0,0,0]]));for(const n in w){sum+=w[n];for(const q of KEYS)MOOD[n][q].forEach((v,i)=>z[q][i]+=v*w[n])}for(const q of KEYS)z[q]=z[q].map(v=>v/sum)
    const sq=z.e[3],bl=Math.max(blink,sq),op=1-blink;z.e[0]=z.e[0]*op-.014*blink;z.e[1]=z.e[1]*(1-blink*.35);for(const i of [0,1]){U.uB.value[i].set(z.b[0]-brow[i]*.5,z.b[1]-brow[i],z.b[2]+brow[i]*.2,z.b[3]);U.uE.value[i].set(z.e[0],z.e[1],z.e[2],bl>.86?1:sq>.5?sq:0)}
    let [mw,up,dn,pw]=z.m,jaw=z.x[3],teeth=1,tong=sm(.05,.09,up+dn),pr=0,cl=z.m2[2];
    if(lip){const {s=1,o=0,w:wd=0,r=0,u=0,l=0,p=0}=lip,k=1-p,hold=1-.65*s; // от эмоции в речи остаётся ширина, углы и треть раскрытия
      mw=lerp(mw,mw*(1+.30*wd-.50*r)*(1-.10*o),s);up=lerp(up,(z.m[1]*.30+.014*u+.012*o)*k,s);dn=lerp(dn,(z.m[2]*.30+.012*l+.088*o)*k,s);pw=lerp(pw,2.1+.5*wd*(1-r),s);cl*=1-s*sm(.0,.25,o+.6*r);teeth=1-.9*s*r;tong=lerp(tong,sm(.045,.085,up+dn),s);pr=p*s*.5;jaw=lerp(jaw,jaw*.3+o*.80,s)}
    U.uG.value.set(z.g[0]+gaze[0],z.g[1]+gaze[1],z.g[2],z.g[3]);U.uM.value.set(mw,up,dn,pw);z.m2[2]=cl;U.uM2.value.set(...z.m2);U.uX.value.set(...z.x);U.uY.value.set(...z.y);U.uZ.value.set(teeth,0,tong,pr);body.morphTargetInfluences[0]=face3?0:Math.min(1,jaw);face3?.update(U,lip)}
  B.Head.o.scale.setScalar(1.05);hero.updateMatrixWorld(true);const hq=new T.Quaternion(),kd=V(),hq0=B.Head.o.getWorldQuaternion(new T.Quaternion());body.onBeforeRender=()=>{B.Head.o.getWorldQuaternion(hq);kd.copy(st.U.keyD.value).applyQuaternion(hq0.clone().multiply(hq.invert()));U.noseS.value=-kd.x}
  const lean=(n,pitch=0,yaw=0,roll=0)=>r.turn(n,yaw,roll,-pitch); // корпус, шея, голова в градусах: наклон вперёд, поворот к его левой руке, к его левому плечу (оси костей: x вверх, y назад, z вправо)
  setFace();return {...r,lean,hero,B,face3,parts:{body,...(face3?{head:face3.mesh}:{})},skin:U,lines:[hull],setFace,height:telo?g.H.rost+.014:1.914}}
