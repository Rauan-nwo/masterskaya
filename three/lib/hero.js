// Герой «белая эмаль» (вариант 2, лист production/P002-hero/refs/list-geroya.png). Форма - hero-e/hero.glb, лицо целиком рисуется здесь.
import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'; import {makeStyle,hullMat,rig,V,C,D} from '/lib/white.js'
export {V,C,D}
const HH=.288,TOP=1.9045,WAIST=1.045,CUFF=.135
export const style=(over={})=>makeStyle('color',{line:'#17171f',lw:2.3,...over})
// лицо: числа в долях высоты головы, t сверху вниз. b - бровь [у носа, у виска, выгиб, толщина], e - глаз [верх, низ, наклон, зажмурен], g - взгляд [x,y,радужка,зрачок], m - рот [полуширина, вверх, вниз, квадратность], m2 - [угол слева, угол справа, зубы сжаты, сдвиг], x - [складка меж бровей, морщины у глаз, губа, челюсть]
export const MOOD={
 спокойно:{b:[.542,.484,.006,1],e:[.010,.030,0,0],g:[0,0,.031,.50],m:[.074,0,0,2],m2:[0,0,0,0],x:[0,0,1,0]},
 злость:{b:[.574,.490,.006,1.15],e:[.004,.030,.012,0],g:[-.004,.008,.028,.50],m:[.088,.020,.022,5],m2:[.004,.004,1,0],x:[1,.4,1,.12]},
 усмешка:{b:[.546,.478,.010,1],e:[.007,.024,0,0],g:[0,0,.030,.50],m:[.092,0,0,2],m2:[-.030,-.006,0,.012],x:[0,0,1,0]},
 страх:{b:[.466,.506,.012,.75],e:[.046,.040,-.006,0],g:[0,-.006,.021,.42],m:[.078,.018,.022,3.4],m2:[.016,.016,1,0],x:[.35,0,1,.18]},
 боль:{b:[.582,.500,-.004,1.1],e:[0,0,.014,1],g:[0,0,.028,.5],m:[.100,.024,.028,4],m2:[.010,.010,1,0],x:[1,1,1,.16]},
 смех:{b:[.480,.494,.022,.8],e:[.020,.016,-.004,0],g:[0,-.002,.028,.5],m:[.110,.012,.090,2.6],m2:[-.014,-.014,0,0],x:[0,.4,.0,.75]},
 скука:{b:[.500,.496,.006,.85],e:[-.004,.022,-.004,0],g:[0,.004,.029,.5],m:[.058,0,0,2],m2:[.004,.004,0,0],x:[0,0,1,0]},
 крик:{b:[.578,.482,.006,1.2],e:[.012,.030,.012,0],g:[0,.004,.022,.45],m:[.100,.030,.110,3.2],m2:[.006,.006,0,0],x:[1,.8,0,1]}}
const LIT=`varying vec3 vR,vWp;varying vec2 vC;uniform float th,soft,imp;uniform vec3 line,keyD;`
function base(st,paint,compose,uni,pars=''){const m=new T.MeshLambertMaterial({color:'#ffffff'});m.onBeforeCompile=s=>{Object.assign(s.uniforms,st.U,uni)
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 _rest;attribute vec2 _cav;varying vec3 vR,vWp;varying vec2 vC;').replace('#include <begin_vertex>','#include <begin_vertex>\nvR=_rest;vC=_cav;').replace('#include <project_vertex>','#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;')
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${LIT}${pars}`).replace('#include <map_fragment>',`#include <map_fragment>\n${paint}`)
   .replace('#include <opaque_fragment>',`vec3 E=reflectedLight.directDiffuse/max(diffuseColor.rgb*RECIPROCAL_PI,vec3(1e-4));float lm=dot(E,vec3(.3,.6,.1));vec3 nv=normalize(normal),vv=normalize(vViewPosition);float fr=1.-max(dot(nv,vv),0.);vec3 rf=reflect(-vv,nv);vec3 kv=normalize((viewMatrix*vec4(keyD,0.)).xyz);vec3 c;${compose}
   if(imp>.5)c=imp>1.5?line:vec3(.965,.96,.95);outgoingLight=c;
   #include <opaque_fragment>`)};m.customProgramCacheKey=()=>'hero'+paint.length+'_'+compose.length+st.name;return m}
const FPARS=`uniform vec4 uB[2],uE[2],uG,uM,uM2,uX;uniform float iceK,cavK,noseS;uniform float lnT;uniform vec3 cLit,cIce,cSh,cDeep,cCrease;const float HH=${HH},TOP=${TOP};
 float aa(float d,float w){return 1.-smoothstep(-w,w,d);}
 float sg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
 uniform float keySide;float sw2(vec2 p,vec2 a,vec2 b,float w0,float w1){vec2 q=p-a,d=b-a;float k=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*k)-mix(w0,w1,k);}
 float tap(vec2 p,vec2 a,vec2 b,float w){vec2 q=p-a,d=b-a;float k=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*k)-w*(1.-k*.9);}`
const FACE=`float cover=0.,ink=0.,shd=0.,wht=0.;vec3 cc=vec3(1.);
 if(vR.y<${(WAIST-.004).toFixed(3)}&&vR.y>${(CUFF+.012).toFixed(3)}&&abs(vR.x)<.32)discard;
 vec2 p=vec2(vR.x,TOP-vR.y)/HH;float zf=(vR.z-.022)/HH;float fw=max(fwidth(p.y),fwidth(p.x))*.75+1e-5;
 if(p.y<1.02&&zf>.10){float ax=abs(p.x);int k=p.x>0.?0:1;vec4 b=uB[k],e=uE[k];
  // глаз
  float s=(ax-.056)/.194,sc=clamp(s,0.,1.),bs=mix(.576+e.z,.534-e.z*.3,sc),hump=pow(4.*sc*(1.-sc),.75),low=pow(max(0.,sin(3.14159*pow(sc,.80))),.80);
  float yu=bs-e.x*hump+.004*sc*(1.-sc),yl=bs+e.y*low,q=e.w;yu=mix(yu,bs+.014*hump,q);yl=mix(yl,bs+.014*hump,q);
  float in_=aa(yu-p.y,fw)*aa(p.y-yl,fw)*step(0.,s)*step(s,1.)*(1.-q);
  if(in_>0.){vec2 ic=vec2((k==0?1.:-1.)*.150+uG.x,.556+uG.y);float r=length((p-ic)*vec2(1.,.94)),R_=uG.z;vec3 w=mix(vec3(1.),vec3(.72,.72,.82),aa(p.y-yu-.0085,fw));vec3 ir=mix(vec3(.10,.10,.13),vec3(.34,.35,.42),aa(r-R_*.80,fw)*smoothstep(-.6,.9,(p.y-ic.y)/R_));ir=mix(ir,vec3(.008),aa(r-R_*uG.w,fw));ir=mix(ir,vec3(1.),aa(length(p-ic-vec2(.30,-.10)*R_)-R_*.24,fw));cc=mix(w,ir,aa(r-R_,fw));cover=in_;}
  float wu=mix(.0034,.0082,smoothstep(0.,.9,s))*(1.+.5*q);ink=max(ink,aa(abs(p.y-yu)-wu,fw)*aa(-s-.02,fw*5.)*aa(s-1.05,fw*5.));
  ink=max(ink,aa(abs(p.y-yl)-.0022,fw)*smoothstep(.12,.45,s)*step(s,1.)*.85*(1.-q));
  shd=max(shd,aa(abs(p.y-yl-.016)-.0045*(1.-abs(2.*sc-.7)),fw)*step(.0,s)*step(s,.62)*.75);
  // бровь
  float u=(ax-.046)/.226,uc=clamp(u,0.,1.),yb=mix(b.x,b.y,uc)-b.z*sin(3.14159*uc),wb=.0112*b.w*mix(1.,.06,pow(uc,1.25))*smoothstep(-.03,.12,u);ink=max(ink,aa(abs(p.y-yb)-wb,fw)*step(-.02,u)*step(u,1.));
  // складки гнева и морщины у глаз
  if(uX.x>.01){float d=min(tap(vec2(ax,p.y),vec2(.022,.560),vec2(.052,.488),.0042),tap(vec2(ax,p.y),vec2(.010,.578),vec2(.034,.600),.0030));shd=max(shd,aa(d,fw)*uX.x);ink=max(ink,aa(d+.0022,fw)*.75*uX.x);}
  if(uX.y>.01){float d=min(tap(vec2(ax,p.y),vec2(.262,.560),vec2(.292,.540),.0030),tap(vec2(ax,p.y),vec2(.258,.582),vec2(.290,.592),.0026));ink=max(ink,aa(d,fw)*.7*uX.y);shd=max(shd,aa(tap(vec2(ax,p.y),vec2(.070,.622),vec2(.128,.640),.0040),fw)*uX.y);}
  // нос: тень под кончиком
  if(abs(noseS)>.02){float nx=p.x*sign(noseS),tk=clamp((p.y-.580)/.185,0.,1.);float ed=mix(.016,.007,tk),ou=mix(.050,.036,tk)-.020*smoothstep(.75,1.,tk);shd=max(shd,aa(max(max(ed-nx,nx-ou),max(.575+.35*max(0.,.03-nx)-p.y,p.y-.768)),fw)*smoothstep(.15,.3,abs(noseS)));}
  float ny=.770-.30*ax*step(ax,.03);ink=max(ink,aa(abs(p.y-ny)-.0034*(1.-ax/.030),fw)*step(ax,.030)*.85);shd=max(shd,aa(max(abs(p.x)-.026+(p.y-.772)*.9,abs(p.y-.781)-.009),fw));
  // рот
  float mx=p.x-uM2.w,mw=uM.x,xx=mx/mw,ax2=abs(xx),cor=mx>0.?uM2.x:uM2.y,ym=.836+cor*ax2*ax2,env=pow(max(0.,1.-pow(min(ax2,1.),uM.w)),1./uM.w),op=uM.y+uM.z;
  float yt=ym-uM.y*env,yo=ym+uM.z*env;
  if(op>.004){float in2=aa(yt-p.y,fw)*aa(p.y-yo,fw)*step(ax2,1.);vec3 mc=mix(vec3(.10,.028,.040),vec3(.50,.12,.13),aa(length((vec2(mx,p.y)-vec2(0.,ym+uM.z*1.02))/vec2(mw*.66,uM.z*.52+.001))-1.,.03));float tb=.024*smoothstep(.0,.05,op);mc=mix(mc,vec3(.97,.97,1.),aa(p.y-yt-tb*env,fw));float mid=ym+(uM.z-uM.y)*.4*env;vec3 cl=mix(vec3(.97,.97,1.),vec3(.45,.44,.52),max(aa(abs(p.y-mid)-.0016,fw),.55*aa(abs(fract(mx/.030+.5)-.5)*.030-.0008,fw)));mc=mix(mc,cl,uM2.z);if(in2>cover){cover=in2;cc=mc;}
   ink=max(ink,max(aa(abs(p.y-yt)-.0036,fw),aa(abs(p.y-yo)-.0036,fw))*step(ax2,1.));}
  else ink=max(ink,aa(abs(p.y-ym)-mix(.0036,.0022,ax2),fw)*step(ax2,1.)*mix(1.,.45,aa(ax2-.10,.05)));
  shd=max(shd,aa(max(abs(mx)-.030,abs(p.y-(yo+.040+.02*mx*mx))-.0052),fw)*uX.z);
  // висок и блик на лбу
  ink=max(ink,aa(tap(vec2(ax,p.y),vec2(.262,.325),vec2(.276,.450),.0016)+.0004,fw)*.0);shd=max(shd,aa(max(abs(ax-.266-.10*(p.y-.39)*(p.y-.39)*8.)-.0075*(1.-abs(p.y-.39)/.065),abs(p.y-.39)-.065),fw)*.8);
 }`
// мышцы тушью: точки [x,y] тела в покое (метры), зеркально по x. f - спереди, b - сзади, w - толщина, k - чернота, sh - тень рядом
const MUS=[
 ['f',.0024,1,.011,[.010,1.374],[.046,1.354],[.098,1.353],[.142,1.374],[.166,1.402]],['f',.0016,.8,.006,[0,1.478],[0,1.430],[0,1.380]],['f',.0014,.7,0,[.168,1.418],[.158,1.462],[.140,1.500]],
 ['f',.0017,.9,.007,[.018,1.537],[.062,1.542],[.124,1.556]],['f',.0014,.7,.006,[.014,1.552],[.030,1.584],[.050,1.632]],
 ['f',.0017,.85,.005,[0,1.350],[0,1.260],[0,1.165]],['f',.0011,.6,0,[0,1.135],[0,1.110],[0,1.085]],['f',.0032,1,0,[0,1.153],[0,1.149],[0,1.144]],
 ['f',.0015,.8,.007,[.006,1.296],[.034,1.309],[.064,1.293]],['f',.0014,.8,.007,[.006,1.226],[.034,1.232],[.061,1.219]],['f',.0012,.7,.006,[.008,1.160],[.032,1.163],[.055,1.151]],
 ['f',.0014,.75,.006,[.082,1.340],[.078,1.262],[.071,1.180],[.056,1.090]],['f',.0015,.8,.006,[.128,1.140],[.098,1.098],[.080,1.062]],
 ['f',.0014,.75,.008,[.106,1.322],[.120,1.326],[.136,1.344]],['f',.0014,.75,.008,[.104,1.288],[.120,1.292],[.137,1.309]],['f',.0013,.7,.007,[.102,1.255],[.117,1.259],[.133,1.274]],
 ['b',.0020,.9,.009,[0,1.500],[0,1.330],[0,1.110]],['b',.0017,.85,.010,[.046,1.470],[.080,1.410],[.112,1.340],[.150,1.372]],['b',.0014,.7,.008,[.104,1.330],[.060,1.262],[.012,1.190]],['b',.0013,.6,.006,[.030,1.180],[.044,1.130],[.050,1.080]],['b',.0014,.7,.007,[.150,1.470],[.110,1.480],[.070,1.520]]]
const num=v=>v.toFixed(4),MUSG=`float mi=0.,ms=0.;{float ax=abs(vR.x),mw=max(fwidth(vR.x),fwidth(vR.y))*.7+1e-6;bool tor=ax<.176&&vR.y>1.05&&vR.y<1.64;vec2 m=vec2(ax,vR.y);float sx=vR.x>0.?1.:-1.;vec2 of=vec2(-keySide*sx*.0035,-.0055);float d,e;
 `+['f','b'].map(f=>`if(tor&&${f==='f'?'vR.z>.012':'vR.z<.012'}){`+MUS.filter(q=>q[0]===f).map(([,w,k,sh,...P])=>{const n=P.length-1,W=i=>w*(i===0||i===n?.12:1),seg=(v,ex)=>P.slice(0,-1).map((a,i)=>`sw2(${v},vec2(${num(a[0])},${num(a[1])}),vec2(${num(P[i+1][0])},${num(P[i+1][1])}),${num(W(i)+ex*(i===0?.1:1))},${num(W(i+1)+ex*(i+1===n?.1:1))})`).reduce((a,b)=>`min(${a},${b})`);return `d=${seg('m',0)};mi=max(mi,aa(d,mw)*${num(k)});`+(sh?`e=${seg('m-of',sh)};ms=max(ms,aa(e,mw));`:'')}).join('')+'}').join('\n ')+'}'
// эмаль: почти белый, ледяной второй тон, сиреневая тень с жёстким краем, белые блики по мышцам, редкая тёмная кромка
const SKIN=MUSG+`bool head=vR.y>1.60;float cw=head?0.:vC.x*cavK,cn=head?0.:vC.y*cavK;float L_=lm*(1.-.0*fr)-.085*max(cw,0.)+.02*max(-cw,0.);float sw=max(soft,fwidth(L_)*.7);float a=smoothstep(th-sw,th+sw,L_);
  vec3 b1=cLit;float bd=dot(rf,normalize(vec3(.86,.10,.12))),bw=max(.004,fwidth(bd));float ice=smoothstep(.70-bw,.70+bw,bd)*(1.-smoothstep(.86-bw,.86+bw,bd));b1=mix(b1,cIce,ice*iceK);
  float hs=dot(rf,normalize(kv+vec3(.12,.10,.0))),hw=max(.004,fwidth(hs)*.8),h0=head?.968:.945;float hl=smoothstep(h0-hw,h0+hw,hs)*step(cw,.3);b1=mix(b1,vec3(1.),hl);
  float dpk=smoothstep(.80-.02,.80+.02,fr)*step(L_,th*.35);vec3 dk=mix(cSh,cDeep,dpk*.8);
  c=mix(dk,b1,a);c=mix(c,cSh,shd*(1.-ink));c=mix(c,cSh,ms*step(.5,a));c=mix(c,line*1.6+vec3(.02,.02,.035),mi*(1.-smoothstep(.80,.95,fr)));
  c=mix(c,cc*mix(.80,1.,a),cover);c=mix(c,line,ink);`
const CLOTH=`float a=smoothstep(th-soft,th+soft,lm);if(vR.y>${(WAIST+.022).toFixed(3)}||vR.y<${(CUFF-.020).toFixed(3)})discard;if(!gl_FrontFacing){c=vec3(.004);}else{
  float cv=vC.x;vec3 k0=pants*1.0,k1=pants*.42;float f1=smoothstep(1.7,1.85,cv);c=mix(k1,k0,a*(1.-f1));float hi=smoothstep(0.,.02,dot(rf,kv)-.80)*step(cv,-.25);c=mix(c,pants*1.75+.004,hi*a*.75);
  float yb=${(WAIST-.056).toFixed(3)},yc=${(CUFF+.043).toFixed(3)},fy=fwidth(vR.y)+1e-5;float l=1.-smoothstep(.0011,.0011+fy,abs(vR.y-yb));l=max(l,1.-smoothstep(.0011,.0011+fy,abs(vR.y-yc)));
  if(vR.y>yb){float w=.004*sin(vR.x*17.+vR.z*9.);l=max(l,.75*(1.-smoothstep(.0006,.0006+fy,abs(vR.y-yb-.026-w))));l=max(l,.6*(1.-smoothstep(.0006,.0006+fy,abs(vR.y-yb-.047+w*.8))));}
  if(vR.y<yb&&vR.y>yb-.075){float g_=atan(vR.x,vR.z-.02)*11.,id=floor(g_),rn=fract(sin(id*12.98)*43758.5),len=.018+.050*rn;float d_=abs(fract(g_)-.5-.18*(rn-.5))*.0125-.00085*(1.-(yb-vR.y)/len);l=max(l,(1.-smoothstep(0.,fy*1.2,d_))*step(yb-vR.y,len)*.9);}l=max(l,smoothstep(1.2,1.45,vC.y)*.9);c=mix(c,vec3(.0035),l);}`
export async function loadHero(url,st,{pants='#33373c',grid=0}={}){
  const g=await new GLTFLoader().loadAsync(url),hero=g.scene,B={},parts={};hero.traverse(o=>{if(o.isBone)B[o.name]={o,q:o.quaternion.clone(),p:o.position.clone()};if(o.isMesh){parts[o.name]=o;o.frustumCulled=false;o.castShadow=o.receiveShadow=true}})
  const v4=()=>new T.Vector4(),U={uB:{value:[v4(),v4()]},uE:{value:[v4(),v4()]},uG:{value:v4()},uM:{value:v4()},uM2:{value:v4()},uX:{value:v4()},iceK:{value:1},cavK:{value:1},lnT:{value:1.15},noseS:{value:0},keySide:{value:0},cLit:{value:C('#eff2fb')},cIce:{value:C('#dfe7f6')},cSh:{value:C('#b7b6cb')},cDeep:{value:C('#6f7086')},cCrease:{value:C('#77758c')}}
  parts.body.material=base(st,FACE,SKIN+(grid?`{vec3 g5=abs(fract(vR/.05+.5)-.5)*.05/max(fwidth(vR),vec3(1e-6));vec3 g1=abs(fract(vR/.2+.5)-.5)*.2/max(fwidth(vR),vec3(1e-6));if(g5.x<.6||g5.y<.6)c=mix(c,vec3(1.,.2,.1),.55);if(g1.y<1.4)c=vec3(0.,.1,1.);if(g1.x<1.4)c=vec3(0.,.5,.1);}`:''),U,FPARS);parts.pants.material=base(st,'',CLOTH,{pants:{value:C(pants)}},'uniform vec3 pants;');parts.pants.material.side=T.DoubleSide
  const lines=[];for(const [k,cut] of [['body',`if(vR.y<${(WAIST+.0).toFixed(3)}&&vR.y>${(CUFF+.005).toFixed(3)}&&abs(vR.x)<.32)discard;`],['pants',`if(vR.y>${(WAIST+.022).toFixed(3)}||vR.y<${(CUFF-.020).toFixed(3)})discard;`]]){const o=parts[k],h=new T.SkinnedMesh(o.geometry,hullMat(st,{px:1,cut}));h.bind(o.skeleton,o.bindMatrix);if(o.morphTargetInfluences){h.morphTargetInfluences=o.morphTargetInfluences;h.morphTargetDictionary=o.morphTargetDictionary}h.frustumCulled=false;o.parent.add(h);lines.push(h)}
  const r=rig(hero,B),cur={}
  // лицо: setFace({злость:.7,спокойно:.3}) или setFace('смех'); right - другое лицо для правой половины; gaze - сдвиг взгляда; blink 0..1; jaw - открыть рот для речи 0..1
  const setFace=(w='спокойно',{gaze=[0,0],blink=0,jaw=0}={})=>{if(typeof w==='string')w={[w]:1};let sum=0;const z={b:[0,0,0,0],e:[0,0,0,0],g:[0,0,0,0],m:[0,0,0,0],m2:[0,0,0,0],x:[0,0,0,0]};for(const n in w){sum+=w[n];for(const q in z)MOOD[n][q].forEach((v,i)=>z[q][i]+=v*w[n])}for(const q in z)z[q]=z[q].map(v=>v/sum)
    const sq=z.e[3],bl=Math.max(blink,sq);const op=1-blink;z.e[0]=z.e[0]*op-.014*blink;z.e[1]=z.e[1]*(1-blink*.35);for(const i of [0,1]){U.uB.value[i].set(...z.b);U.uE.value[i].set(z.e[0],z.e[1],z.e[2],bl>.86?1:sq)}
    U.uG.value.set(z.g[0]+gaze[0],z.g[1]+gaze[1],z.g[2],z.g[3]);U.uM.value.set(z.m[0]*(1-.18*jaw),z.m[1]+.010*jaw,z.m[2]+.060*jaw,z.m[3]);U.uM2.value.set(...z.m2);U.uX.value.set(...z.x);parts.body.morphTargetInfluences[0]=Math.min(1,z.x[3]+jaw*.55)}
  const hq=new T.Quaternion(),kd=V();parts.body.onBeforeRender=()=>{B.Head.o.getWorldQuaternion(hq);kd.copy(st.U.keyD.value).applyQuaternion(hq0.clone().multiply(hq.invert()));U.noseS.value=-kd.x;U.keySide.value=Math.sign(kd.x)}
  hero.updateMatrixWorld(true);const hq0=B.Head.o.getWorldQuaternion(new T.Quaternion());
  const x=g.parser.json.scenes[0].extras;hero.position.y=-(x?.foot||0);setFace();return {...r,hero,B,parts,skin:U,lines,setFace,height:x?.height||1.9}}
