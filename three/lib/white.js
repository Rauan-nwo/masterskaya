// Белый герой: рисованный свет в два тона, контур тушью с нажимом, брови/глаза/рот краской, трещины-чернила на коже.
import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
export const D=Math.PI/180, V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), C=h=>new T.Color(h)
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+vec3(.11,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`
// общие настройки вида: th - граница света и тени, soft - её мягкость, mid - средний тон
export const LOOKS={
 gips:{lit:'#f4f1ec',shade:'#6d7078',mid:.0,th:.34,soft:.34,line:'#0c0c10',lw:0,grain:.03,rim:'#bcd2ff',rimK:.35},
 ink:{lit:'#fbf8f1',shade:'#15151b',mid:.0,th:.30,soft:.022,line:'#0b0b0f',lw:2.6,grain:0,rim:'#fbf8f1',rimK:1.},
 color:{lit:'#fffaf2',shade:'#a9a6cf',mid:.5,th:.32,soft:.018,line:'#17131f',lw:2.4,grain:0,rim:'#ffe6bd',rimK:.9}}
export function makeStyle(name,over={}){const s={...LOOKS[name],...over};return {name,s,
  U:{th:{value:s.th},soft:{value:s.soft},shade:{value:C(s.shade)},mid:{value:s.mid},rimC:{value:C(s.rim)},rimK:{value:s.rimK},rimD:{value:V(.6,.35,-.72).normalize()},line:{value:C(s.line)},lw:{value:s.lw},res:{value:new T.Vector2(1920,1080)},keyD:{value:V(-.5,.7,.6).normalize()},grain:{value:s.grain},expo:{value:1},imp:{value:0},gold:{value:C('#ffab1f')}}}}
// материал рисованного света: kind body|eye|cloth|teeth|world
export function toon(st,color,{kind='world',shade=null,paint='',pars='',uni={},vert='',vmod='',flat=false}={}){
  const m=new T.MeshLambertMaterial({color,flatShading:flat}),sh=shade?{shade:{value:C(shade)}}:{}
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,st.U,sh,uni)
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${/world|prop/.test(kind)?'':'attribute vec3 _rest;'}varying vec3 vR,vWp,vWn;${vert}`).replace('#include <begin_vertex>',`#include <begin_vertex>\nvR=${/world|prop/.test(kind)?'position':'_rest'};${vmod}`).replace('#include <project_vertex>','#include <project_vertex>\nvec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvWp=(modelMatrix*wq).xyz;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vR,vWp,vWn;uniform float th,soft,mid,rimK,grain,expo,imp;uniform vec3 shade,rimC,rimD,line,gold;${NOISE}${pars}`)
     .replace('#include <map_fragment>',`#include <map_fragment>\nfloat inkK=0.,glow=0.,gk=0.;vec3 emi=vec3(0.);${paint}`)
     .replace('#include <opaque_fragment>',`
      vec3 E=reflectedLight.directDiffuse/max(diffuseColor.rgb*RECIPROCAL_PI,vec3(1e-4));float lm=dot(E,vec3(.3,.6,.1));vec3 tint=lm>1e-4?mix(vec3(1.),E/max(max(E.r,E.g),E.b),.85):vec3(1.);
      float a=smoothstep(th-soft,th+soft,lm),a2=smoothstep(th*2.6-soft*2.,th*2.6+soft*2.,lm);vec3 base=diffuseColor.rgb,dk=base*shade;
      vec3 c=mix(dk,base*tint*mix(1.,mix(.80,1.,a2),mid),a);
      vec3 nv=normalize(normal),vv=normalize(vViewPosition);vec3 rd=normalize((viewMatrix*vec4(rimD,0.)).xyz);float fr=1.-max(dot(nv,vv),0.);float rm=smoothstep(.14-soft,.14+soft,dot(nv,rd))*smoothstep(.52-soft,.52+soft+.03,fr);c=mix(c,min(vec3(1.),rimC*(base*1.5+.05)),rm*rimK*(1.-a));
      c+=(vn(vWp*420.)-.5)*grain*max(c.r,.02);float gs=.80+.45*pow(max(0.,dot(nv,normalize(vec3(-.35,.55,.75)))),3.)+.9*pow(max(0.,dot(nv,normalize(vec3(-.35,.55,.75)))),40.);c=mix(c,mix(line,gold*gs,gk),inkK);c+=emi;if(imp>.5){bool w=${kind==='world'?'true':'false'};c=(w!=(imp>1.5))?vec3(.965,.94,.88):line;}outgoingLight=c*expo;
      #include <opaque_fragment>`)}
  m.customProgramCacheKey=()=>'toon'+kind+paint.length+'_'+pars.length+'_'+vmod.length+st.name+flat;return m}
export function hullMat(st,{px=1,rest=true,cut='',pars='',vmod='',vpars='',uni={}}={}){return new T.ShaderMaterial({side:T.BackSide,uniforms:{...st.U,...uni,px:{value:px}},defines:{},vertexShader:`#include <common>
   #include <morphtarget_pars_vertex>
   #include <skinning_pars_vertex>
   ${rest?'attribute vec3 _rest;':''}${vpars}uniform float lw,px;uniform vec2 res;uniform vec3 keyD;varying vec3 vR;
   void main(){vR=${rest?'_rest':'position'};
   #include <beginnormal_vertex>
   #include <morphinstance_vertex>
   #include <skinbase_vertex>
   #include <skinnormal_vertex>
   #include <begin_vertex>
   #include <morphtarget_vertex>
   #include <skinning_vertex>
   vec4 w=vec4(transformed,1.);vec3 on=objectNormal;
   #ifdef USE_INSTANCING
   w=instanceMatrix*w;on=mat3(instanceMatrix)*on;
   #endif
   vec3 wn=normalize(mat3(modelMatrix)*on);vec4 cp=projectionMatrix*viewMatrix*modelMatrix*w;vec2 n2=normalize((mat3(viewMatrix)*wn).xy+1e-5);float k=mix(1.55,.55,smoothstep(-.6,.8,dot(wn,keyD)));cp.xy+=n2*lw*px*k*2./res*cp.w*min(1.,2.2/cp.w+.35);cp.z+=.00002*cp.w;gl_Position=cp;}`.replace('#include <begin_vertex>','#include <begin_vertex>\n'+vmod),
  fragmentShader:`uniform vec3 line;varying vec3 vR;${pars}void main(){${cut}gl_FragColor=vec4(line,1.);
   #include <colorspace_fragment>
  }`})}
// где проходят края одежды (в позе покоя): низ рукава, ворот, низ штанины
export const CUT=`float armT(vec3 r){return ((abs(r.x)-.182)*.608+(r.y-1.43)*-.794)/.2845;}
 float teeE(vec3 r){if(r.y>1.575||r.y>1.535&&r.z>-.02)return -1.;float a=abs(r.x),sl=(.60-armT(r))*.2845,nk=length(vec2(r.x*.92,(r.z+.012)*1.02))-.083,cy=1.462-.030*smoothstep(-.02,.07,r.z);return min(a>.17&&r.y<1.5?sl:1.,min(max(nk,cy-r.y),r.y-.925));}
 float panE(vec3 r){return min(min(r.y-.115,1.015-r.y),(.30-abs(r.x)));}`
// краска на коже. x,y,z - точка тела в позе покоя (одна и та же у всех вариантов)
const BODYPARS=`uniform float corK,browK,browW,lipK,crack,crackHead,digits,eyeRing;uniform vec3 inkC,hit,heart;uniform float heartR,goldR,fresh,pulse;uniform float cutTop,cutLeg;uniform sampler2D num;${CUT}
 float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
 vec2 cell(vec3 p){vec3 i=floor(p),f=fract(p);float a=9.,b=9.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 o=vec3(x,y,z),r=o+vec3(h3(i+o),h3(i+o+7.1),h3(i+o+3.7))-f;float d=dot(r,r);if(d<a){b=a;a=d;}else if(d<b)b=d;}return vec2(sqrt(a),sqrt(b));}`
const BODYPAINT=`
 if(cutTop>.5&&cutTop<1.5&&teeE(vR)>.012)discard; if(cutTop>1.5&&vR.y<1.445&&vR.y>.90&&abs(vR.x)<.452)discard; if(cutLeg>.5&&(panE(vR)>.012||vR.y<cutLeg-1.+.01&&vR.y>-1.&&cutLeg>1.05))discard;
 float ax=abs(vR.x);
 if(vR.z>.07&&vR.y>1.55){
  float u=(ax-.0125)/.046,yb=1.7052+.0058*sin(clamp(u,0.,1.)*2.35)-.0035*u*u,w=browW*mix(1.,.28,smoothstep(.25,1.,u))*smoothstep(-.02,.10,u)*smoothstep(1.04,.90,u);
  float d=abs(vR.y-yb)-w,fw=fwidth(vR.y);inkK=max(inkK,(1.-smoothstep(-fw,fw,d))*step(0.,u)*step(u,1.05)*browK);
 }
 if(eyeRing>.001&&vR.z>.07&&vR.y>1.66&&vR.y<1.73){vec3 ec=vec3(.034,1.6925,.1055);vec3 q=vec3(ax,vR.yz)-ec;float d=length(q)-.0145,up=smoothstep(-.0035,.0030,q.y+.10*(q.x)),out_=smoothstep(-.012,.016,q.x);float w=mix(.0007,mix(.0014,.0026,out_),up)*eyeRing,fw=fwidth(d);inkK=max(inkK,(1.-smoothstep(w-fw,w+fw,d))*mix(.55,1.,up));}
 if(lipK>.001&&vR.z>.10&&ax<.0275){float sy=1.6153-1.9*ax*ax,d=abs(vR.y-sy),w=mix(.00085,.00035,smoothstep(.006,.027,ax))*lipK,fw=fwidth(vR.y);inkK=max(inkK,1.-smoothstep(w-fw*.6,w+fw*.6,d));}
 if(crack>.001){vec3 q=vR*vec3(1.,1.,1.);float dist=length((q-hit)*vec3(1.,.82,1.));float rg=crack*(1.+.35*(vn(q*9.)-.5));vec3 wq=q+.035*(vec3(vn(q*14.),vn(q*14.+5.),vn(q*14.+9.))-.5);vec2 c1=cell(wq*11.),c2=cell(wq*27.+3.);float near=1.-smoothstep(rg*.35,rg,dist);
  float w1=mix(.004,.075,near),w2=mix(-.02,.085,smoothstep(.35,1.,near));float l1=1.-smoothstep(w1*.55,w1,c1.y-c1.x),l2=(1.-smoothstep(w2*.5,max(w2,.001),c2.y-c2.x))*step(.001,w2);if(heartR>0.){float hd=length((q-heart)*vec3(1.,1.,.55))+.010*(vn(q*70.)-.5);l1*=smoothstep(heartR,heartR+.012,hd);l2*=smoothstep(heartR+.004,heartR+.02,hd);}
  float core=corK*smoothstep(rg*.16,rg*.02,dist+.02*(vn(q*60.)-.5));float gl=1.-smoothstep(goldR-.03,goldR+.03,dist);float s2=l2*mix(1.,step(dist,max(fresh,.0)),step(.001,fresh));float fm=smoothstep(1.555,1.585,q.y)*smoothstep(.045,.075,q.z);s2*=1.-.92*fm;float eyO=length(vec2((abs(q.x)-.034)/.026,(q.y-1.694)/.018)),moO=length(vec2(q.x/.036,(q.y-1.612)/.018));l1*=smoothstep(.85,1.15,eyO)*smoothstep(.8,1.1,moO);float k1=smoothstep(.30,.62,l1)*step(dist,rg),k2=smoothstep(.42,.70,s2)*step(dist,rg);k2*=mix(1.,step(goldR,dist)+step(dist,fresh),step(.001,goldR));k2=min(1.,k2);float kk=max(max(k1,k2),core);if(kk>inkK){inkK=kk*crackHead;gk=gl*k1;}
  if(pulse>0.){float hd=length((q-heart)*vec3(1.,1.,.55)),fw=fwidth(hd);float a_=1.-smoothstep(pulse-fw,pulse+fw,hd),b_=(1.-smoothstep(.0008,.0008+fw,abs(hd-pulse*1.55)));emi=vec3(0.);if(max(a_,b_)>.5){diffuseColor.rgb=vec3(.72,.022,.022);inkK=0.;}}}`
const EYEPARS=`uniform float iris,gloss;uniform vec3 irisC,sclera,eC;`
const EYEPAINT=`{vec3 e=vec3(abs(vR.x),vR.yz)-eC;vec3 n=normalize(e);float r=length(n.xy)/max(n.z,.05);if(n.z<.05)r=9.;float fw=fwidth(r)+.004;vec3 c=sclera;float ir=1.-smoothstep(iris-fw,iris+fw,r),pu=1.-smoothstep(iris*.46-fw,iris*.46+fw,r),ed=smoothstep(iris*.74-fw,iris*.80+fw,r)*ir;c=mix(c,irisC,ir);c=mix(c,vec3(.006),max(pu,ed));diffuseColor.rgb=c;vec2 g=n.xy/max(n.z,.05)-vec2(-.17*sign(vR.x)*sign(vR.x),.20);glow=(1.-smoothstep(.085-fw,.085+fw,length(g)))*gloss*step(.05,n.z);emi=vec3(1.)*glow;}`
// руки, пальцы и повороты суставов: общее для всех героев на этом скелете
export function rig(hero,B,{straight=false,roll=0}={}){ // roll: доля доворота плеча, чтобы локоть гнулся своей стороной (сгиб локтя в Т-позе смотрит вперёд)
  // straight: модель стоит с прямыми пальцами (Т-поза), сторону ладони берём по большому пальцу
  const e=new T.Euler(),q=new T.Quaternion(),turn=(n,x=0,y=0,z=0,order='XYZ')=>{const b=B[n];if(b)b.o.quaternion.copy(b.q).multiply(q.setFromEuler(e.set(x*D,y*D,z*D,order)))}
  const qa=new T.Quaternion(),qb=new T.Quaternion(),wpos=o=>o.getWorldPosition(V())
  const spin=(o,from,to)=>{qa.setFromUnitVectors(from.normalize(),to.normalize());o.parent.getWorldQuaternion(qb);const w=o.getWorldQuaternion(new T.Quaternion()).premultiply(qa);o.quaternion.copy(qb.invert().multiply(w));o.updateMatrixWorld(true)}
  const reach=(a,b,c,goal,pole)=>{const A=B[a].o,E=B[b].o,H=B[c].o;hero.updateMatrixWorld(true);const pa=wpos(A),pe=wpos(E),ph=wpos(H),l1=pa.distanceTo(pe),l2=pe.distanceTo(ph),d=goal.clone().sub(pa),L=Math.min(d.length(),(l1+l2)*.9985);d.normalize();const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),p=pole.clone().sub(pa);p.addScaledVector(d,-p.dot(d)).normalize();const el=pa.clone().addScaledVector(d,x).addScaledVector(p,h);
    spin(A,pe.clone().sub(pa),el.clone().sub(pa));if(roll&&PIT[a]){const ax=el.clone().sub(pa).normalize(),aq=A.getWorldQuaternion(new T.Quaternion()),pit=PIT[a].clone().applyQuaternion(aq),want=pa.clone().addScaledVector(d,L).sub(el);pit.addScaledVector(ax,-pit.dot(ax)).normalize();want.addScaledVector(ax,-want.dot(ax));const w=want.length()/l2;want.normalize();let an=Math.atan2(pit.clone().cross(want).dot(ax),pit.dot(want));const sm=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};an*=roll*sm((w-.10)/.45)*(1-sm((Math.abs(an)-2.2)/.8));setWQ(A,new T.Quaternion().setFromAxisAngle(ax,an).multiply(aq))}const e2=wpos(E);spin(E,wpos(H).sub(e2),pa.clone().addScaledVector(d,L).sub(e2));return wpos(H).distanceTo(goal)}
  // пальцы: k=0 как в покое, 1 кулак, -1 раскрытая прямая ладонь. Гнутся только к ладони. sp={Index:0} - отдельные пальцы
  hero.updateMatrixWorld(true);const FG=[],palmN=S=>{const w=wpos(B[S+'Hand'].o),n=wpos(B[S+'HandMiddle1'].o).sub(w).cross(wpos(B[S+'HandIndex1'].o).sub(wpos(B[S+'HandPinky1'].o))).normalize();if(n.dot(wpos(B[S+'HandThumb3'].o).sub(w))<0)n.negate();return n};for(const S of ['Left','Right'])for(const f of ['Index','Middle','Ring','Pinky','Thumb']){const n=i=>B[S+'Hand'+f+i].o,p=[1,2,3].map(i=>wpos(n(i))),d1=p[1].clone().sub(p[0]).normalize(),d2=p[2].clone().sub(p[1]).normalize();let nn;if(f==='Thumb'){nn=wpos(B[S+'HandPinky1'].o).sub(p[1]).normalize()}else nn=straight?palmN(S):d2.clone().sub(d1);nn.addScaledVector(d1,-nn.dot(d1)).normalize();const ax=d1.clone().cross(nn).normalize();for(let i=1;i<4;i++){const w=n(i).getWorldQuaternion(new T.Quaternion()).invert();FG.push({S,f,i,b:B[S+'Hand'+f+i],a:ax.clone().applyQuaternion(w),r:f==='Thumb'||straight?0:d1.angleTo(d2)})}}
  const fingers=(S,k0,sp=null)=>{for(const g of FG)if(g.S===S){const k=sp&&g.f in sp?sp[g.f]:k0,t=g.f==='Thumb',a=k>=0?k*(t?[.35,.55,.75][g.i-1]:[1.15,1.45,1.0][g.i-1]):k*(t?.10:[.10,g.r,g.r*.8][g.i-1]);g.b.o.quaternion.copy(g.b.q).multiply(q.setFromAxisAngle(g.a,a))}}
  const HL={};for(const S of ['Left','Right']){const w=wpos(B[S+'Hand'].o),m=wpos(B[S+'HandMiddle1'].o).sub(w).normalize(),ac=wpos(B[S+'HandIndex1'].o).sub(wpos(B[S+'HandPinky1'].o)).normalize(),n=m.clone().cross(ac).normalize(),be=wpos(B[S+'HandMiddle3'].o).sub(wpos(B[S+'HandMiddle2'].o)).normalize().sub(wpos(B[S+'HandMiddle2'].o).sub(wpos(B[S+'HandMiddle1'].o)).normalize());if(straight)n.copy(palmN(S));else if(n.dot(be)<0)n.negate();const iq=B[S+'Hand'].o.getWorldQuaternion(new T.Quaternion()).invert();HL[S]={m:m.applyQuaternion(iq),n:n.applyQuaternion(iq)}}
  const PIT={};for(const n of ['LeftArm','RightArm'])if(B[n])PIT[n]=V(0,0,1).applyQuaternion(B[n].o.getWorldQuaternion(new T.Quaternion()).invert())
  const basis=(a,b)=>{const x=a.clone().normalize(),z=x.clone().cross(b).normalize(),y=z.clone().cross(x);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))},setWQ=(o,w)=>{o.parent.getWorldQuaternion(qb);o.quaternion.copy(qb.invert().multiply(w));o.updateMatrixWorld(true)}
  const aimHand=(S,fing,palm,k=1)=>{const o=B[S+'Hand'].o,c=o.getWorldQuaternion(new T.Quaternion()),d=basis(fing,palm).multiply(basis(HL[S].m.clone().applyQuaternion(c),HL[S].n.clone().applyQuaternion(c)).invert());setWQ(o,new T.Quaternion().slerp(d,k).multiply(c))}
  const reset=()=>{for(const n in B){B[n].o.quaternion.copy(B[n].q);B[n].o.position.copy(B[n].p)}}
  return {turn,wpos,spin,reach,fingers,aimHand,setWQ,reset}}
export async function loadWhite(url,st,{outfit='tee',ring=1,lip=1,cloth='#1b1c22',pants='#24252c',boots='#0f0f13',brow=.0030,browK=1,iris=.40,irisC='#1a1a20',sclera='#ffffff',gloss=1,lash='#0b0b0f',lashPx=1}={}){
  const g=await new GLTFLoader().loadAsync(url),hero=g.scene,B={},parts={},faces=[]
  hero.traverse(o=>{if(o.isBone)B[o.name]={o,q:o.quaternion.clone(),p:o.position.clone()};if(o.isMesh){parts[o.name]=o;o.frustumCulled=false;o.castShadow=o.receiveShadow=true;if(o.morphTargetInfluences)faces.push(o)}})
  const has={hoodie:outfit==='hoodie',jeans:outfit==='hoodie',boots:/hoodie|boots/.test(outfit),tee:/tee/.test(outfit),pants:/tee|pants/.test(outfit)}; for(const k of ['jeans','hoodie','boots','lash'])if(parts[k]&&!has[k]){parts[k].removeFromParent();delete parts[k]}
  const PU={browK:{value:browK},browW:{value:brow},lipK:{value:lip},crack:{value:0},crackHead:{value:1},digits:{value:0},eyeRing:{value:ring},inkC:{value:C(st.s.line)},corK:{value:0},heart:{value:V(.045,1.300,.115)},heartR:{value:0},goldR:{value:0},fresh:{value:0},pulse:{value:0},hit:{value:V(.03,1.30,.13)},cutTop:{value:has.hoodie?2:has.tee?1:0},cutLeg:{value:has.jeans||has.pants?(has.boots?1.16:1):0},num:{value:null}}
  parts.body.material=toon(st,st.s.lit,{kind:'body',pars:BODYPARS,paint:BODYPAINT,uni:PU})
  const ec=parts.eyeL.geometry;const a=ec.attributes._rest,bb=new T.Box3().setFromBufferAttribute(a),eC=V((bb.min.x+bb.max.x)/2,(bb.min.y+bb.max.y)/2,bb.max.z-.0135)
  const EU={iris:{value:iris},gloss:{value:gloss},irisC:{value:C(irisC)},sclera:{value:C(sclera)},eC:{value:eC}}
  for(const k of ['eyeL','eyeR']){parts[k].material=toon(st,'#ffffff',{kind:'eye',pars:EYEPARS,paint:EYEPAINT,uni:EU});parts[k].castShadow=false}
    parts.teeth.material=toon(st,'#efeae0',{kind:'teeth',paint:'float dp=smoothstep(.085,.122,vR.z)*smoothstep(.036,.016,abs(vR.x));diffuseColor.rgb=mix(vec3(.03,.008,.012),diffuseColor.rgb,dp);if(vR.y<1.6035&&vR.z<.118)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.10,.12),.0);'})
  const cl={jeans:pants,hoodie:cloth,boots,tee:cloth,pants};for(const k in cl){if(parts[k]){parts[k].visible=!!has[k];const ed=k==='tee'?'teeE':k==='pants'?'panE':'';parts[k].material=toon(st,cl[k],{kind:'cloth'+k,pars:ed?CUT:'',paint:ed?`{float e_=${ed}(vR);if(e_<0.)discard;float f_=fwidth(e_)+1e-5;inkK=max(inkK,(1.-smoothstep(.0012,.0012+f_,abs(e_-.017)))*hem);}`.replace('*hem','*.55'):''});parts[k].material.side=T.DoubleSide}}
  // контур
  const lines=[];if(st.s.lw>0)for(const [k,px] of [['body',1],['hoodie',1],['jeans',1],['boots',1],['tee',1],['pants',1]]){const o=parts[k];if(!o||!o.visible)continue;const m=hullMat(st,{px,pars:CUT,cut:k==='tee'?'if(teeE(vR)<0.)discard;':k==='pants'?'if(panE(vR)<0.)discard;':k==='body'?`${has.hoodie?'if(vR.y<1.445&&vR.y>.90&&abs(vR.x)<.452)discard;':has.tee?'if(teeE(vR)>.004)discard;':''}${has.jeans||has.pants?'if(panE(vR)>.004)discard;':''}if(vR.y>1.56&&vR.y<1.71&&vR.z<.118&&vR.z>.06&&abs(vR.x)<.052)discard;`:''});const h=new T.SkinnedMesh(o.geometry,m);h.bind(o.skeleton,o.bindMatrix);if(o.morphTargetInfluences){h.morphTargetInfluences=o.morphTargetInfluences;h.morphTargetDictionary=o.morphTargetDictionary}h.frustumCulled=false;h.castShadow=false;o.parent.add(h);lines.push(h)}
  const {turn,wpos,spin,reach,fingers,aimHand,setWQ,reset}=rig(hero,B)
  const setFace=w=>{for(const m of faces){const d=m.morphTargetDictionary,v=m.morphTargetInfluences;v.fill(0);for(const k in w)if(k in d)v[d[k]]=Math.max(0,Math.min(1,w[k]))*(GAIN[k.replace(/Left|Right/,'')]||1);for(const S of ['Left','Right']){const b=Math.min(1,v[d['eyeBlink'+S]]);v[d['cheekSquint'+S]]*=1-.85*b;v[d['eyeSquint'+S]]*=1-b;v[d['eyeWide'+S]]*=1-b;v[d['eyeBlink'+S]]=Math.min(.97,b)}}}
  hero.position.y=-(g.parser.json.scenes[0].extras?.foot||0);const height=g.parser.json.scenes[0].extras?.height||1.8
  return {fingers,reset,aimHand,setWQ,hero,B,parts,faces,turn,reach,setFace,spin,wpos,skin:PU,eye:EU,lines,height,has}}
const GAIN={browDown:2.1,browInnerUp:1.5,browOuterUp:1.5,eyeWide:1.7,mouthFrown:1.5,noseSneer:1.3,mouthSmile:1.12} // лицо сглажено, поэтому движения усилены
export const FACE={
 спокойно:{},
 злость:{browDownLeft:1,browDownRight:1,eyeSquintLeft:.45,eyeSquintRight:.45,noseSneerLeft:.35,noseSneerRight:.35,mouthPressLeft:.7,mouthPressRight:.7,mouthFrownLeft:.35,mouthFrownRight:.35},
 страх:{browInnerUp:1,browOuterUpLeft:.35,browOuterUpRight:.35,eyeWideLeft:1,eyeWideRight:1,jawOpen:.28,mouthStretchLeft:.5,mouthStretchRight:.5},
 боль:{browDownLeft:.8,browDownRight:.8,browInnerUp:.5,eyeBlinkLeft:.72,eyeBlinkRight:.72,cheekSquintLeft:.8,cheekSquintRight:.8,jawOpen:.22,mouthStretchLeft:.8,mouthStretchRight:.8,mouthUpperUpLeft:.5,mouthUpperUpRight:.5,mouthLowerDownLeft:.6,mouthLowerDownRight:.6,noseSneerLeft:.6,noseSneerRight:.6},
 усмешка:{mouthSmileLeft:.75,mouthSmileRight:.18,cheekSquintLeft:.4,eyeSquintLeft:.4,eyeSquintRight:.25,browOuterUpLeft:.55,browDownRight:.25},
 радость:{mouthSmileLeft:.9,mouthSmileRight:.9,cheekSquintLeft:.7,cheekSquintRight:.7,jawOpen:.25,browOuterUpLeft:.3,browOuterUpRight:.3,mouthUpperUpLeft:.3,mouthUpperUpRight:.3},
 горе:{browInnerUp:1,mouthFrownLeft:.95,mouthFrownRight:.95,eyeSquintLeft:.35,eyeSquintRight:.35,eyeBlinkLeft:.30,eyeBlinkRight:.30,mouthShrugLower:.6,mouthPressLeft:.3,mouthPressRight:.3},
 крик:{jawOpen:.9,browDownLeft:.9,browDownRight:.9,eyeSquintLeft:.5,eyeSquintRight:.5,mouthUpperUpLeft:.7,mouthUpperUpRight:.7,mouthLowerDownLeft:.8,mouthLowerDownRight:.8,noseSneerLeft:.8,noseSneerRight:.8}}
