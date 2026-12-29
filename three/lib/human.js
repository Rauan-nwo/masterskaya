// Человек Humanoit в three.js: кожа с подсветкой изнутри, прыщи бугорками, складки ткани от сгиба, кудри с собственной тенью.
import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
export const D=Math.PI/180
const LIGHTS=6 // источники для волос: направление, цвет, сила (в мировых координатах)
const hairPars=`attribute vec3 tg,inf;attribute vec4 vis;uniform vec3 sway,wind;uniform float time,thick;varying vec3 vT,vP;varying vec4 vS;varying vec2 vI;
vec3 bend(vec3 p){float t=inf.y;float k=pow(t,1.35)*(.55+.9*inf.z);vec3 q=p+sway*k;float f=inf.z*43.;q+=(vec3(sin(time*7.3+f+p.y*38.),sin(time*9.1+f*1.7)*.5,cos(time*6.1+f*2.3+p.x*41.))*.35+vec3(1.))*wind*k*(.6+.8*fract(inf.z*7.7));return q;}
vec4 ribbon(vec3 eye,float px){vec4 w=modelMatrix*vec4(position,1.);w.xyz=bend(w.xyz);vec3 t=normalize(mat3(modelMatrix)*tg),v=normalize(eye-w.xyz);vec3 s=cross(t,v);float l=length(s);s=l>1e-4?s/l:vec3(1.,0.,0.);float r=thick*(1.-.70*smoothstep(.70,1.,inf.y))*(.7+.6*inf.z);r=max(r,length(eye-w.xyz)*px*(1.-.45*inf.y));w.xyz+=s*inf.x*r;vT=t;vP=w.xyz;return w;}`
export async function makeHair(url,{near=1}={}){
  const B=await (await fetch(url)).arrayBuffer(),[K,M]=new Int32Array(B,0,2),F=new Float32Array(B,8,K*M*3),V=new Uint8Array(B,8+K*M*12,K*M*4), n=K*M*2
  const P=new Float32Array(n*3),TG=new Int8Array(n*4),A=new Float32Array(n*3),S=new Uint8Array(n*4),I=new Uint32Array(K*(M-1)*6); let v=0,ii=0; const rn=i=>{const x=Math.sin(i*127.1)*43758.5453;return x-Math.floor(x)}
  for(let k=0;k<K;k++){const z=rn(k+1);for(let j=0;j<M;j++){const o=(k*M+j)*3,a=(k*M+Math.max(0,j-1))*3,b=(k*M+Math.min(M-1,j+1))*3,x=F[b]-F[a],y=F[b+1]-F[a+1],w=F[b+2]-F[a+2],l=127/(Math.hypot(x,y,w)||1),q=(k*M+j)*4
    for(let sd=-1;sd<2;sd+=2){P[v*3]=F[o];P[v*3+1]=F[o+1];P[v*3+2]=F[o+2];TG[v*4]=x*l;TG[v*4+1]=y*l;TG[v*4+2]=w*l;A[v*3]=sd;A[v*3+1]=j/(M-1);A[v*3+2]=z;S[v*4]=V[q];S[v*4+1]=V[q+1];S[v*4+2]=V[q+2];S[v*4+3]=V[q+3];v++}
    if(j){const e=v-4;I[ii++]=e;I[ii++]=e+1;I[ii++]=e+2;I[ii++]=e+1;I[ii++]=e+3;I[ii++]=e+2}}}
  const G=new T.BufferGeometry();G.setAttribute('position',new T.BufferAttribute(P,3));G.setAttribute('tg',new T.BufferAttribute(TG,4,true));G.setAttribute('inf',new T.BufferAttribute(A,3));G.setAttribute('vis',new T.BufferAttribute(S,4,true));G.setIndex(new T.BufferAttribute(I,1))
  const U={sway:{value:new T.Vector3()},wind:{value:new T.Vector3()},time:{value:0},thick:{value:.000062},px:{value:.00030},root:{value:new T.Color(.0016,.0011,.0010)},tip:{value:new T.Color(.0075,.0040,.0029)},gloss:{value:1},
    LD:{value:Array.from({length:LIGHTS},()=>new T.Vector3(0,1,0))},LC:{value:Array.from({length:LIGHTS},()=>new T.Color(0,0,0))},amb:{value:new T.Color(.1,.1,.12)},R3:{value:new T.Matrix3()},shadowEye:{value:new T.Vector3()}}
  const mat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:U,vertexShader:`uniform float px;${hairPars}void main(){vS=vis;vI=inf.yz;gl_Position=projectionMatrix*viewMatrix*ribbon(cameraPosition,px);}`,
    fragmentShader:`varying vec3 vT,vP;varying vec4 vS;varying vec2 vI;uniform vec3 LD[${LIGHTS}],LC[${LIGHTS}],amb,root,tip;uniform mat3 R3;uniform float gloss;
    void main(){vec3 t=normalize(vT),v=normalize(cameraPosition-vP),sh=(vS.yzw*2.-1.);vec3 base=mix(root,tip,smoothstep(.05,1.,vI.x))*(.62+.85*vI.y);float a0=vS.x;vec3 c=base*amb*(a0*a0*2.2+a0*.5)*3.2;float tv=dot(t,v),sv=sqrt(max(0.,1.-tv*tv));
     float j=(vI.y-.5)*.16;
     for(int i=0;i<${LIGHTS};i++){if(LC[i].r+LC[i].g+LC[i].b<1e-5)continue;vec3 l=R3*LD[i];float vs=clamp(a0+dot(sh,l),0.,1.);vs=smoothstep(.02,.95,vs);float tl=dot(t,LD[i]),sl=sqrt(max(0.,1.-tl*tl));float r=sl*sv-tl*tv,r1=cos(acos(clamp(r,-1.,1.))+j-.10),r2=cos(acos(clamp(r,-1.,1.))+j+.16);float back=pow(max(dot(-v,LD[i]),0.),5.);
       c+=LC[i]*vs*(base*sl*1.15+gloss*(vec3(.021,.019,.0185)*pow(max(r1,0.),110.)+base*3.6*pow(max(r2,0.),20.))+base*back*7.*vs);}
     gl_FragColor=vec4(c,1.);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
    }`})
  const m=new T.Mesh(G,mat);m.frustumCulled=false;m.castShadow=true;m.renderOrder=2
  // тень от волос на лицо и плечи
  m.customDepthMaterial=new T.ShaderMaterial({side:T.DoubleSide,uniforms:U,vertexShader:`uniform vec3 shadowEye;${hairPars}void main(){gl_Position=projectionMatrix*viewMatrix*ribbon(shadowEye,.00016);}`,fragmentShader:`#include <packing>
   void main(){gl_FragColor=packDepthToRGBA(gl_FragCoord.z);}`})
  m.onBeforeShadow=(r,o,cam,shCam)=>{U.shadowEye.value.setFromMatrixPosition(shCam.matrixWorld)}
  return {mesh:m,U,count:K,points:M}}
const wrapSkin=`float ndl=dot(geometryNormal,directLight.direction);vec3 wr=vec3(.26,.11,.07)*sss;vec3 dotNL3=clamp((vec3(ndl)+wr)/(1.+wr),0.,1.);dotNL3*=dotNL3*.25+.75;float dotNL=clamp(ndl,0.,1.);vec3 irradiance=dotNL3*directLight.color;`
export async function loadHuman({glb,hair,skin,spots=0,colors={}}){
  const g=await new GLTFLoader().loadAsync(glb),hero=g.scene,B={},faces=[],parts={}; const K=skin?new Uint8Array(await (await fetch(skin)).arrayBuffer()):null
  hero.traverse(o=>{if(o.isBone)B[o.name.replace('mixamorig','')]={o,q:o.quaternion.clone(),p:o.position.clone()}; if(o.isMesh){o.frustumCulled=false;o.castShadow=!/lash|brow/i.test(o.name)&&!/lash|brow/i.test(o.parent.name);o.receiveShadow=true;const nm=(o.name+' '+o.parent.name).toLowerCase();for(const k of ['card','body','right_eye','left_eye','brow','lash','teeth','jean','hoodie','boot'])if(nm.includes(k)&&!(k==='body'&&nm.includes('hoodie')))(parts[k]??=[]).push(o);if(o.morphTargetDictionary)faces.push(o)}})
  for(const o of parts.card||[])o.visible=false
  const face=faces.find(o=>/fitted_body/i.test(o.name+o.parent.name))||faces.reduce((a,b)=>a.geometry.attributes.position.count>b.geometry.attributes.position.count?a:b)
  // кожа
  const SU={sss:{value:1},spotN:{value:0},spotA:{value:Array.from({length:44},()=>new T.Vector4())},spotB:{value:Array.from({length:44},()=>new T.Vector4())},spotK:{value:spots?1:0},wet:{value:0},scalp:{value:new T.Color(.012,.008,.006)}}
  if(K){const n=face.geometry.attributes.position.count,a=new Uint8Array(n*4),b=new Uint8Array(n);for(let i=0;i<n;i++){a.set(K.subarray(i*5,i*5+4),i*4);b[i]=K[i*5+4]}face.geometry.setAttribute('vis',new T.BufferAttribute(a,4,true));face.geometry.setAttribute('scalpK',new T.BufferAttribute(b,1,true))}
  {const p=face.geometry.attributes.position,nn=face.geometry.attributes.normal,c=[];let s=77;const r=()=>(s=(s*16807)%2147483647)/2147483647;const zones=[[0,1.748,.05,.018,9],[-.043,1.655,.022,.026,11],[.043,1.655,.022,.026,11],[0,1.603,.022,.010,6],[-.028,1.625,.02,.012,3],[.028,1.625,.02,.012,4]];
   for(const [x,y,w,h,k] of zones)for(let q=0,t=0;q<k&&t<4000;t++){const i=(r()*p.count)|0;if(p.getZ(i)<.075||nn.getZ(i)<.25)continue;const X=p.getX(i),Y=p.getY(i);if(((X-x)/w)**2+((Y-y)/h)**2>1||c.some(o=>Math.hypot(o[0]-X,o[1]-Y)<.007))continue;c.push([X,Y,p.getZ(i),.0010+.0013*r()**1.6,r()]);q++}
   c.slice(0,44).forEach((o,i)=>{SU.spotA.value[i].set(o[0],o[1],o[2],o[3]);SU.spotB.value[i].set(.24+.36*o[4],o[4]>.62?1:0,.6+.4*o[4],0)});SU.spotN.value=Math.min(44,c.length)}
  const sm=face.material=face.material.clone();sm.normalScale.set(1.15,1.15);sm.envMapIntensity=.8;sm.onBeforeCompile=s=>{Object.assign(s.uniforms,SU)
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 vis;attribute float scalpK;varying vec4 vVis;varying float vSc;varying vec3 vRest;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRest=position;vVis=vis;vSc=scalpK;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
     uniform float sss,spotK,wet;uniform int spotN;uniform vec4 spotA[44],spotB[44];uniform vec3 scalp;varying vec4 vVis;varying float vSc;varying vec3 vRest;
     float hs3(vec3 p){p=fract(p*.3183099+vec3(.11,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
     float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs3(i),hs3(i+vec3(1,0,0)),f.x),mix(hs3(i+vec3(0,1,0)),hs3(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs3(i+vec3(0,0,1)),hs3(i+vec3(1,0,1)),f.x),mix(hs3(i+vec3(0,1,1)),hs3(i+vec3(1,1,1)),f.x),f.y),f.z);}
     vec4 spotEval(vec3 p){float h=0.,red=0.,wh=0.;for(int i=0;i<44;i++){if(i>=spotN)break;vec3 q=p-spotA[i].xyz;float d=length(q)/spotA[i].w;if(d>4.)continue;h+=spotA[i].w*spotB[i].x*exp(-d*d*1.1);red=max(red,spotB[i].z*exp(-d*d*.26));wh=max(wh,spotB[i].y*(1.-smoothstep(.22,.52,d)));}return vec4(h,red,wh,0.)*spotK;}
     vec3 bumpN(vec3 vp,vec3 N,float h,float fd){vec3 sx=dFdx(vp),sy=dFdy(vp),r1=cross(sy,N),r2=cross(N,sx);float det=dot(sx,r1)*fd;vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(det)*N-g);}`)
     .replace('#include <map_fragment>',`#include <map_fragment>
     if(vRest.y<1.445&&abs(vRest.x)<.470||abs(vRest.x)>.115&&abs(vRest.x)<.470&&vRest.y<1.50)discard;
     diffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.3,.6,.1))),diffuseColor.rgb,.80)*vec3(.96,1.,1.05);
     float pfw=length(fwidth(vRest)),pfa=1.-smoothstep(.0006,.0022,pfw),pore=vn(vRest*620.)*.62+vn(vRest*1350.)*.38,mot=vn(vRest*48.)*.5+vn(vRest*130.)*.32+vn(vRest*300.)*.18;diffuseColor.rgb*=mix(vec3(1.),vec3(1.10,.86,.80),clamp((mot-.38)*1.5,-.35,.8))*(1.-.20*pfa*(1.-smoothstep(.22,.46,pore)));
     vec4 sp=spotEval(vRest);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.05,.46,.42),sp.y*.72);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.72,.50),sp.z*.62);diffuseColor.rgb=mix(diffuseColor.rgb,scalp,smoothstep(.12,.8,vSc)*.93);`)
     .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.33,max(sp.y*.35,sp.z*.8));roughnessFactor=mix(roughnessFactor,.24,wet*.75*smoothstep(.30,.62,mot));roughnessFactor=clamp(roughnessFactor+(.55-pore)*.30*pfa,.14,1.);')
     .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=bumpN(-vViewPosition,normal,sp.x+pore*.00026*pfa+mot*.00030,faceDirection);')
     .replace('#include <lights_physical_pars_fragment>',T.ShaderChunk.lights_physical_pars_fragment.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );','').replace('vec3 irradiance = dotNL * directLight.color;',wrapSkin).replaceAll('reflectedLight.directSpecular += irradiance *','reflectedLight.directSpecular += dotNL * directLight.color *'))
     .replace('#include <aomap_fragment>',`#include <aomap_fragment>
     float ao=mix(1.,smoothstep(-.05,.62,vVis.x),.80);reflectedLight.indirectDiffuse*=mix(vec3(ao),vec3(1.,.93,.9),.12)*ao;reflectedLight.indirectSpecular*=ao*ao;reflectedLight.directDiffuse*=mix(.62,1.,ao);`)
    if(!s.fragmentShader.includes('dotNL3'))console.error('кожа: шейдер не подменился')};sm.customProgramCacheKey=()=>'skin4'
  // ткань: складки растут вместе со сгибом локтя, плеча и поворотом корпуса
  const CU={bendL:{value:0},bendR:{value:0},twist:{value:0},lean:{value:0},wetC:{value:0},foldK:{value:1},elL:{value:new T.Vector3()},elR:{value:new T.Vector3()},shL:{value:new T.Vector3()},shR:{value:new T.Vector3()},haL:{value:new T.Vector3()},haR:{value:new T.Vector3()},tc:{value:0}}
  hero.updateMatrixWorld(true);const wp=n=>B[n].o.getWorldPosition(new T.Vector3());CU.elL.value.copy(wp('LeftForeArm'));CU.elR.value.copy(wp('RightForeArm'));CU.shL.value.copy(wp('LeftArm'));CU.shR.value.copy(wp('RightArm'));CU.haL.value.copy(wp('LeftHand'));CU.haR.value.copy(wp('RightHand'))
  const foldG=`uniform float bendL,bendR,twist,lean,foldK,tc,wetC;uniform vec3 elL,elR,shL,shR,haL,haR;
   float h31(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
   float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
   float ridge(float x){float s=.5+.5*sin(x);return pow(s,1.7);}
   float limb(vec3 p,vec3 a,vec3 e,vec3 h,float b){vec3 d1=normalize(e-a),d2=normalize(h-e);float s=dot(p-e,normalize(d1+d2));vec3 ax=e+normalize(d1+d2)*s,r=p-ax;if(length(r)>.13)return 0.;float in_=.5+.5*dot(normalize(r+1e-5),vec3(0.,.25,.97));
     float w=ns(p*26.)*3.4+ns(p*9.)*4.2;float f=ridge(s*230.+w+in_*2.2)*exp(-s*s/.0060)*(.35+.65*in_)*b;f+=.42*ridge(s*120.+ns(p*13.)*6.+atan(r.y,r.z)*1.5)*(.22+.5*b)*smoothstep(.24,.08,abs(s));return f;}
   float folds(vec3 p){float f=0.;if(p.x>.16)f=limb(p,shL,elL,haL,bendL);else if(p.x<-.16)f=limb(p,shR,elR,haR,bendR);float bd=1.-smoothstep(.15,.21,abs(p.x));
     float n=ns(p*vec3(7.,5.,7.));f+=bd*(.55*ridge(p.y*62.+p.x*(26.+60.*twist)*sign(p.x+.0001)+n*8.)*smoothstep(1.22,1.02,p.y)*(.55+abs(twist)*1.6+lean)+.34*ridge(p.x*46.*sign(p.x+.0001)+p.y*70.+n*6.)*smoothstep(.05,.16,abs(p.x))*smoothstep(1.18,1.30,p.y)*smoothstep(1.50,1.38,p.y)*(.6+bendL*.3+bendR*.3+abs(twist)));
     f+=.10*(ns(p*31.)-.5);return f*foldK;}`
  for(const o of parts.hoodie||[]){const m=o.material=o.material.clone();if(colors.hoodie)m.color.set(colors.hoodie);m.onBeforeCompile=s=>{Object.assign(s.uniforms,CU)
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vRest;'+foldG).replace('#include <begin_vertex>','#include <begin_vertex>\nvRest=position;transformed+=normal*(folds(position)*.0066+.0004);')
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vRest;'+foldG+`vec3 bumpN(vec3 vp,vec3 N,float h,float fd){vec3 sx=dFdx(vp),sy=dFdy(vp),r1=cross(sy,N),r2=cross(N,sx);float det=dot(sx,r1)*fd;vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(det)*N-g);}`)
     .replace('#include <map_fragment>','#include <map_fragment>\nfloat fo=folds(vRest);diffuseColor.rgb*=mix(1.,.60+.52*smoothstep(0.,.8,fo),min(1.,foldK*.85));diffuseColor.rgb*=mix(1.,.42,wetC*smoothstep(.25,.75,ns(vRest*9.)+wetC*.45));')
     .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.38,wetC*.7);')
     .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=bumpN(-vViewPosition,normal,fo*.0052,faceDirection);')};m.customProgramCacheKey=()=>'cloth3'}
  for(const o of [...(parts.right_eye||[]),...(parts.left_eye||[])]){o.material=o.material.clone();o.material.roughness=.06;if(colors.eye)o.material.color.set(colors.eye);o.material.envMapIntensity=1.6}
  if(colors.brow)for(const o of [...(parts.brow||[]),...(parts.lash||[])]){o.material=o.material.clone();o.material.color.set(colors.brow)}
  for(const o of parts.teeth||[]){o.material=o.material.clone();o.material.metalness=0;o.material.metalnessMap=null;o.material.color.multiply(new T.Color(.72,.78,.96));o.material.normalScale?.set(.35,.35);o.material.roughness=.5;o.material.roughnessMap=null;const m=o.material;m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vRt;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRt=position;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vRt;').replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nfloat oc=mix(.10,1.,smoothstep(.088,.126,vRt.z))*mix(.55,1.,smoothstep(.034,.012,abs(vRt.x)));reflectedLight.indirectSpecular*=.10*oc;reflectedLight.indirectDiffuse*=.55*oc;reflectedLight.directSpecular*=.22*oc;reflectedLight.directDiffuse*=oc;reflectedLight.directDiffuse.b=min(reflectedLight.directDiffuse.b,reflectedLight.directDiffuse.r*.9);reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(.25));')};m.customProgramCacheKey=()=>'teeth3'}
  let H=null; if(hair){H=await makeHair(hair);hero.add(H.mesh);H.mesh.updateMatrixWorld(true);B.Head.o.attach(H.mesh)}
  // поза: углы в градусах относительно позы покоя
  const e=new T.Euler(),q=new T.Quaternion(),turn=(n,x=0,y=0,z=0,order='XYZ')=>{const b=B[n];if(b)b.o.quaternion.copy(b.q).multiply(q.setFromEuler(e.set(x*D,y*D,z*D,order)))}
  const v3=()=>new T.Vector3(),qa=new T.Quaternion(),qb=new T.Quaternion(),wpos=o=>o.getWorldPosition(v3())
  const spin=(o,from,to)=>{qa.setFromUnitVectors(from.normalize(),to.normalize());o.parent.getWorldQuaternion(qb);const w=o.getWorldQuaternion(new T.Quaternion()).premultiply(qa);o.quaternion.copy(qb.invert().multiply(w));o.updateMatrixWorld(true)}
  // reach('LeftArm','LeftForeArm','LeftHand',цель,полюс): локоть/колено смотрит в сторону полюса
  const reach=(a,b,c,goal,pole)=>{const A=B[a].o,E=B[b].o,H=B[c].o;hero.updateMatrixWorld(true);const pa=wpos(A),pe=wpos(E),ph=wpos(H),l1=pa.distanceTo(pe),l2=pe.distanceTo(ph),d=goal.clone().sub(pa),L=Math.min(d.length(),(l1+l2)*.9985);d.normalize();const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),p=pole.clone().sub(pa);p.addScaledVector(d,-p.dot(d)).normalize();const el=pa.clone().addScaledVector(d,x).addScaledVector(p,h);
    spin(A,pe.clone().sub(pa),el.clone().sub(pa));const e2=wpos(E);spin(E,wpos(H).sub(e2),pa.clone().addScaledVector(d,L).sub(e2));return wpos(H).distanceTo(goal)}
  const ang=(a,b,c)=>{const p=wpos(B[b].o);return Math.PI-p.clone().sub(wpos(B[a].o)).negate().angleTo(wpos(B[c].o).sub(p))}
  const s0={};const poseCloth=(tw=0)=>{hero.updateMatrixWorld(true);for(const S of ['Left','Right']){const v=ang(S+'Arm',S+'ForeArm',S+'Hand');CU['bend'+S[0]].value=Math.min(1.25,Math.max(0,(v-.45)/1.35))}CU.twist.value=tw}
  const setFace=w=>{for(const m of faces){const d=m.morphTargetDictionary,v=m.morphTargetInfluences;v.fill(0);for(const k in w)if(k in d)v[d[k]]=Math.max(0,Math.min(1,w[k]));for(const S of ['Left','Right']){const b=v[d['eyeBlink'+S]];v[d['cheekSquint'+S]]*=1-.85*b;v[d['eyeSquint'+S]]*=1-b;v[d['eyeWide'+S]]*=1-b;v[d['eyeBlink'+S]]=Math.min(.95,b)}}}
  // волосы тянутся за головой: пружина
  const sp={x:new T.Vector3(),v:new T.Vector3(),last:null,lv:new T.Vector3()},hp=new T.Vector3()
  const hairStep=(dt,reset)=>{if(!H)return;B.Head.o.updateWorldMatrix(true,false);hp.set(0,.16,.02).applyMatrix4(B.Head.o.matrixWorld);if(reset||!sp.last){sp.last=hp.clone();sp.x.set(0,0,0);sp.v.set(0,0,0);sp.lv.set(0,0,0);return}
    const vel=hp.clone().sub(sp.last).divideScalar(dt);sp.last.copy(hp);const acc=vel.clone().sub(sp.lv).divideScalar(dt);sp.lv.copy(vel);const N=4,h=dt/N;for(let i=0;i<N;i++){sp.v.addScaledVector(sp.x,-210*h).addScaledVector(sp.v,-13*h).addScaledVector(acc,-.75*h);sp.x.addScaledVector(sp.v,h)}sp.x.clampLength(0,.055);H.U.sway.value.copy(sp.x)}
  const r3=new T.Matrix3(),m4=new T.Matrix4();const hairLights=(list,amb)=>{if(!H)return;H.U.LD.value.forEach((v,i)=>{const l=list[i];if(l){v.copy(l.dir).normalize();H.U.LC.value[i].copy(l.color).multiplyScalar(l.k)}else H.U.LC.value[i].setRGB(0,0,0)});if(amb)H.U.amb.value.copy(amb);m4.copy(H.mesh.matrixWorld).invert();H.U.R3.value.setFromMatrix4(m4)}
  return {reach,poseCloth,spin,wpos,hero,B,faces,face,parts,turn,setFace,hair:H,hairStep,hairLights,skin:SU,cloth:CU}}
