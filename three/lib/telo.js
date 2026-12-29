// Герой целиком: одежда, снаряжение, кисти, скелет с теми же именами, что у белого героя. Голова, волосы и лицо - из lico.js.
// Общее для всех; цвета и рисунок одежды - в telo/risunok.js героя: import * as risunok from './risunok.js'
// const h=await loadTelo('/production/P010-novyy-geroy/',style(),risunok); h.hero в сцену; двигать - bindMove(h,запись), h.reach, h.fingers; каждый кадр h.swing(dt)
import * as T from 'three'; import {hullMat,rig,V,C} from '/lib/white.js'; import {loadHero,style} from '/lib/lico.js'
export {style}
const PAINT=k=>`uniform vec3 line,keyD,cL[${k.length}],cT[${k.length}],cSer,cSerT,cYan,cYanT,cMol,uKis[3];uniform float expo;varying vec3 vR;varying float vK,vB;
 ${k.map((n,i)=>`#define K_${n.toUpperCase()} ${i}`).join('\n ')}
 float aa(float d,float w){return 1.-smoothstep(-w,w,d);}
 float sg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
 float pl(vec2 p,vec2 v[5]){float d=dot(p-v[0],p-v[0]),s=1.;for(int i=0,j=4;i<5;j=i,i++){vec2 e=v[j]-v[i],w=p-v[i],b=w-e*clamp(dot(w,e)/dot(e,e),0.,1.);d=min(d,dot(b,b));bvec3 c=bvec3(p.y>=v[i].y,p.y<v[j].y,e.x*w.y>e.y*w.x);if(all(c)||all(not(c)))s=-s;}return s*sqrt(d);} // пятиугольник тени
 float klin(vec2 p,vec2 a,vec2 b,float w){vec2 q=p-a,d=b-a;float t=dot(q,d)/dot(d,d);return max(abs(q.x*d.y-q.y*d.x)/length(d)-w*min(max(t,0.)/.22,(1.-t)/.78),max(-t,t-1.)*length(d));} // клин тени: острый с обоих концов, толще у a`
export async function loadTelo(dir,st,ris){
  const at=n=>typeof dir==='string'?dir+n:dir[n],b=await (await fetch(at('telo.bin'))).arrayBuffer(),n=new Uint32Array(b,0,1)[0],H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),f=(k,A=Float32Array)=>new A(b,4+n+H.ch[k][0],H.ch[k][1]/A.BYTES_PER_ELEMENT)
  return odet(await loadHero(dir,st,{hair:ris.hair!==false}),H,f,st,ris)}
// надеть тело на готовую голову L: H - скелет и список красок, f(имя,тип) - точки. rest - точки до ползунков (по ним лежит рисунок), PAR и UNI - добавки к краске, golovaMesh - части головы, если она надевается не первый раз
export function odet(L,H,f,st,{KRASKI,DRAW,colors={},rest=null,PAR='',UNI={},golovaMesh=null,rost=1.76,mat=null}){
  const col={...KRASKI,...colors},hero=new T.Group(),B={},bones=[],P0={}
  for(const [nm,p] of H.kosti)P0[nm]=V(...p)
  // голова сидит на своих костях Neck и Head, ужатая до роста тела
  const kg=H.golova.k,hold=new T.Group();hold.scale.setScalar(kg)
  for(const [nm,p,r] of H.kosti){let o;if(nm==='Neck'){o=L.neck;hold.position.copy(P0.Neck).sub(P0[r]);o.position.set(0,0,0);hold.add(o);B[r].o.add(hold)}else if(nm==='Head')o=L.head;else{o=new T.Bone();o.name=nm;o.position.copy(P0[nm]);if(r)o.position.sub(P0[r]);(r?B[r].o:hero).add(o)}bones.push(o);B[nm]={o}}
  const GM=golovaMesh||L.hero.children.filter(c=>c.isMesh);for(const c of GM)hero.add(c) // кожа, волосы, тушь головы: двигаются костями, сами стоят на месте
  hero.updateMatrixWorld(true);for(const k in B){B[k].q=B[k].o.quaternion.clone();B[k].p=B[k].o.position.clone()}
  const all={...B};for(const k of Object.keys(B))if(/Pol$|Kisty$/.test(k)||(H.kach||[]).some(q=>q[0]===k))delete B[k]
  // половинки суставов: поворачиваются на половину, сгиб не сплющивается; кисть крутит предплечье
  const I=new T.Quaternion(),tw=new T.Quaternion(),ax={};for(const S of ['Left','Right'])ax[S]=P0[S+'Hand'].clone().sub(P0[S+'ForeArm']).normalize()
  for(const k in H.pol){const src=H.pol[k],o=all[k].o,m=src[0]==='~'?all[src.slice(1)].o:all[src].o,a=src[0]==='~'?ax[src.startsWith('~Left')?'Left':'Right']:null,set=()=>{if(a){const q=m.quaternion,d=q.x*a.x+q.y*a.y+q.z*a.z;tw.set(a.x*d,a.y*d,a.z*d,q.w).normalize();if(tw.w<0)tw.set(-tw.x,-tw.y,-tw.z,-tw.w);o.quaternion.slerpQuaternions(I,tw,.5)}else{tw.copy(m.quaternion);if(tw.w<0)tw.set(-tw.x,-tw.y,-tw.z,-tw.w);o.quaternion.slerpQuaternions(I,tw,.5);o.position.copy(m.position)}o.matrixWorldNeedsUpdate=true}
    const u=o.updateMatrixWorld;o.updateMatrixWorld=function(x){set();u.call(this,true)}}
  const sk=new T.Skeleton(bones),g=new T.BufferGeometry(),K=f('K');g.setAttribute('position',new T.BufferAttribute(f('P'),3));g.setAttribute('normal',new T.BufferAttribute(f('N'),3));if(rest)g.setAttribute('rest',new T.BufferAttribute(rest,3));g.setAttribute('aK',new T.BufferAttribute(K,2));g.setAttribute('aB',new T.BufferAttribute(f('B'),1));g.setAttribute('skinIndex',new T.BufferAttribute(f('SI',Uint16Array),4));g.setAttribute('skinWeight',new T.BufferAttribute(f('SW'),4));g.setIndex(new T.BufferAttribute(f('I',Uint32Array),1))
  const kr=H.kraski;let U={cL:{value:kr.map(k=>C(col[k][0]))},cT:{value:kr.map(k=>C(col[k][1]))},cSer:{value:C(col.серый||'#aca4a5')},cSerT:{value:C(col.тень_серого||'#837b84')},cYan:{value:C(col.янтарь||'#f9b22e')},cYanT:{value:C(col.тень_янтаря||'#cd8621')},cMol:{value:C('#aba7ad')},uKis:{value:H.chas?[V(...H.chas.c),V(...H.chas.x),V(...H.chas.y)]:[V(),V(),V()]},uSc:{value:H.sumka?V(...H.sumka.c):V()},uSm:{value:[0,1,2].map(i=>H.sumka?V(...H.sumka.m.map(r=>r[i])):V())}}
  const m=mat||new T.MeshLambertMaterial({side:T.DoubleSide});if(mat){const u=mat.userData.U;for(const k in U)u[k].value=U[k].value;U=u}else m.onBeforeCompile=s=>{Object.assign(s.uniforms,st.U,U,UNI);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 aK;attribute float aB;varying vec3 vR;varying float vK,vB;'+(rest?'attribute vec3 rest;':'')).replace('#include <begin_vertex>',`#include <begin_vertex>\nvR=${rest?'rest':'position'};vK=aK.x;vB=aB;`)
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uSc,uSm[3];uniform float th0;'+PAINT(kr)+PAR).replace('#include <opaque_fragment>',`vec3 nv=normalize(normal),kv=normalize((viewMatrix*vec4(keyD,0.)).xyz);${DRAW}
      vec3 E0=reflectedLight.directDiffuse/max(diffuseColor.rgb*RECIPROCAL_PI,vec3(1e-4));float n1=dot(nv,kv),w1=max(.012,fwidth(n1)),ten=dot(E0,vec3(.3,.6,.1))/max(.001,n1);float A=smoothstep(th-w1,th+w1,n1)*(1.-sd);A*=mix(1.,smoothstep(.25,.6,ten),step(.12,n1)*tenK);
      vec3 c=mix(dk,lit,A);c=mix(c,line,ink*.92);outgoingLight=c;
      #include <opaque_fragment>`).replace('uniform float th0;','uniform float tenK;')};if(!mat){U.tenK={value:0};m.userData.U=U;m.customProgramCacheKey=()=>'telo'+(rest?'rest':'')+PAR.length}
  const id=new T.Matrix4(),o=new T.SkinnedMesh(g,m);o.bind(sk,id);o.frustumCulled=false;o.castShadow=o.receiveShadow=true;hero.add(o)
  const hm=hullMat(st,{px:1,rest:false,vpars:'attribute vec2 aK;'});hm.vertexShader=hm.vertexShader.replace('n2*lw*px','n2*lw*px*aK.y').replace('.00002*cp.w','.00002*cp.w+step(aK.y,.01)*.01*cp.w');const hl=new T.SkinnedMesh(g,hm);hl.bind(sk,id);hl.frustumCulled=false;hero.add(hl)
  // прежний ворот заменён новым: убираем его треугольники
  if(L.parts.hair){const G=L.parts.hair.geometry,ka=G.attributes.aK,ix=G.index.array,r=[];for(let i=0;i<ix.length;i+=3)if(ka.getX(ix[i])<2.5)r.push(ix[i],ix[i+1],ix[i+2]);G.setIndex(new T.BufferAttribute(new Uint32Array(r),1))}
  const r=rig(hero,B,{straight:true,roll:.75})
  // пальцы: 1 - кулак, 0 - прямая ладонь, -1 - растопырены; большой ложится поверх пальцев со стороны ладони
  const FG=[];for(const [S,s] of [['Left',1],['Right',-1]]){const w=P0[S+'Hand'],pn=V(-s,-1,0).normalize(),mid=P0[S+'HandMiddle1'];for(const f of ['Index','Middle','Ring','Pinky','Thumb']){const p=[1,2,3].map(i=>P0[S+'Hand'+f+i]);for(let i=1;i<4;i++){const d=(i<3?p[i].clone().sub(p[i-1]):p[2].clone().sub(p[1])).normalize(),to=f==='Thumb'?mid.clone().addScaledVector(pn,i===1?.110:i===2?.040:.030).addScaledVector(mid.clone().sub(w).normalize(),.012).sub(p[i-1]):pn.clone();to.addScaledVector(d,-to.dot(d)).normalize();FG.push({S,f,i,o:B[S+'Hand'+f+i].o,a:d.clone().cross(to).normalize(),sv:f==='Thumb'||i>1?0:d.clone().cross(mid.clone().sub(w).normalize()).dot(pn),pn})}}}
  const fq=new T.Quaternion(),fq2=new T.Quaternion(),fingers=(S,k0,sp=null)=>{for(const g of FG)if(g.S===S){const k=sp&&g.f in sp?sp[g.f]:k0,c=Math.max(0,k),an=g.f==='Thumb'?c*[.70,.75,.85][g.i-1]:k>=0?c*[1.42,1.72,1.05][g.i-1]:k*[.18,.06,.03][g.i-1];g.o.quaternion.copy(fq.setFromAxisAngle(g.a,an));if(g.sv)g.o.quaternion.multiply(fq2.setFromAxisAngle(g.pn,g.sv*Math.min(1,Math.abs(k)*3)*(k>0?.85:-.3)))}}
  const reset=()=>{for(const k in all){all[k].o.quaternion.copy(all[k].q);all[k].o.position.copy(all[k].p)}}
  // вещи, которые качаются сами (H.kach из telo.py): отстают от тела, докачиваются, тянутся вниз; в тело не входят
  const so=V(...(H.kachn||[0,0,-1])).normalize(),cep=(H.kach||[]).map(([n,l,k,c,mix,mx,lo,tv])=>{const nx=H.kosti.find(q=>q[2]===n)?.[0],d=!l&&nx?P0[nx].clone().sub(P0[n]):V(0,-(l||.05),0);return{o:all[n].o,l:d.length(),d:d.normalize(),k,c,mix,mx,lo,bag:!!tv,p:V(),v:V(),a:V(),t:V()}})
  const vp=V(),w1=V(),w2=V(),tq=V(),nq=V(),pq=new T.Quaternion(),rq=new T.Quaternion(),dv=V(),rv=V(),DN=V(0,-1,0);let cOn=false
  const kachat=(dt,rs=false,pol=0)=>{rs=rs||!cOn;cOn=true;hero.updateMatrixWorld(true);for(const s of cep){const o=s.o;o.parent.getWorldQuaternion(pq);o.getWorldPosition(w1);rv.copy(s.d).applyQuaternion(pq);tq.copy(rv).lerp(DN,s.mix).normalize();nq.copy(so).applyQuaternion(pq)
      if(rs){s.a.copy(w1);s.t.copy(tq);s.p.copy(w1).addScaledVector(tq,s.l);s.v.set(0,0,0)}
      vp.copy(w1).sub(s.a).divideScalar(dt);const n=Math.max(1,Math.ceil(dt*240)),e=dt/n;for(let i=1;i<=n;i++){const u=i/n;w2.copy(s.a).lerp(w1,u);dv.copy(s.t).lerp(tq,u).normalize().multiplyScalar(s.l).add(w2);s.v.addScaledVector(dv.sub(s.p),s.k*e).sub(vp).multiplyScalar(Math.exp(-s.c*e)).add(vp).multiplyScalar(Math.exp(-(s.bag?.15:.9)*e));s.p.addScaledVector(s.v,e);dv.copy(s.p).sub(w2).normalize();const x=dv.dot(nq),x0=s.lo+(s.bag?rv.dot(nq):0);if(x<x0){dv.addScaledVector(nq,x0-x).normalize();const vn=s.v.dot(nq);if(vn<0)s.v.addScaledVector(nq,-vn)}const an=dv.angleTo(rv);if(an>s.mx){dv.lerp(rv,1-s.mx/an).normalize();s.v.sub(vp).multiplyScalar(.9).add(vp)}if(pol!==null&&!s.bag){const y=w2.y+dv.y*s.l;if(y<pol+.006){const q=Math.max(-1,Math.min(1,(pol+.006-w2.y)/s.l)),g=Math.hypot(dv.x,dv.z)||1e-6,c=Math.sqrt(1-q*q)/g;dv.set(dv.x*c,q,dv.z*c)}}s.p.copy(w2).addScaledVector(dv,s.l)}
      s.a.copy(w1);s.t.copy(tq);o.quaternion.copy(pq).invert().multiply(rq.setFromUnitVectors(rv,dv)).multiply(pq);o.updateMatrixWorld(true)}}
  const swing=(dt,rs=false,pol=0)=>{L.swing?.(dt,rs);kachat(dt,rs,pol)} // pol - высота пола под лентой, null - пола нет
  return{...L,...r,fingers,reset,hero,B,all,parts:{...L.parts,body:o},telo:U,lines:[...L.lines,hl],hulls:[...L.hulls,hl],swing,height:rost,P0,H}}
