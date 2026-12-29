// Проверка тела. v=list - виды как на листе (рост и место совпадают с refs/telo/t1.png), v=krug - вокруг, v=sgib - сгибы, v=mv - запись движения
import * as T from 'three'; import {loadTelo,style} from '/lib/telo.js'; import * as risunok from './risunok.js'
const Q=new URLSearchParams(location.search),W=innerWidth,H=innerHeight,R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);document.body.append(R.domElement);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NoToneMapping
const S=1.76/990,sc=new T.Scene(),z=+(Q.get('z')||1),hh=1024*S/2/z,cam=new T.OrthographicCamera(-hh*W/H,hh*W/H,hh,-hh,.1,20);sc.background=new T.Color(Q.get('bg')||'#dfdfdf')
const key=new T.DirectionalLight('#fff',3.2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-1.2,right:1.2,top:1.2,bottom:-1.2,near:.1,far:8});key.shadow.normalBias=.004;sc.add(key,key.target)
const st=style({lw:+(Q.get('lw')||1.35)}),h=await loadTelo('',st,risunok);sc.add(h.hero);st.U.res.value.set(W,H);h.telo.tenK.value=+(Q.get('ten')||0);window.h=h
const V=(x,y,z)=>new T.Vector3(x,y,z),q=new T.Quaternion(),D=Math.PI/180
// рука в позе листа: плечо и предплечье по направлениям, снятым с рисунка
export const napr=(o,a,b)=>{const p=o.parent.getWorldQuaternion(new T.Quaternion()).invert(),w=o.getWorldQuaternion(new T.Quaternion());o.quaternion.copy(p.multiply(q.setFromUnitVectors(a.clone().normalize(),b.clone().normalize())).multiply(w));o.updateMatrixWorld(true)}
const kost=(n,m)=>h.wpos(h.B[m].o).sub(h.wpos(h.B[n].o))
const pozaLista=()=>{h.reset();h.hero.updateMatrixWorld(true);for(const [S,s] of [['Left',1],['Right',-1]]){napr(h.B[S+'Arm'].o,kost(S+'Arm',S+'ForeArm'),V(s*.080,-.206,.010));napr(h.B[S+'ForeArm'].o,kost(S+'ForeArm',S+'Hand'),V(s*.104,-.206,.028));const o=h.B[S+'Hand'].o,a=kost(S+'ForeArm',S+'Hand').normalize(),w=o.getWorldQuaternion(new T.Quaternion()).premultiply(q.setFromAxisAngle(a,s*38*D));h.setWQ(o,w)}h.hero.updateMatrixWorld(true)}
const POZY={
 pokoy:()=>{},list:()=>pozaLista(),
 T:()=>{for(const [S,s] of [['Left',1],['Right',-1]])napr(h.B[S+'Arm'].o,kost(S+'Arm',S+'ForeArm'),V(s,0,0))},
 vverh:()=>{for(const [S,s] of [['Left',1],['Right',-1]])napr(h.B[S+'Arm'].o,kost(S+'Arm',S+'ForeArm'),V(s*.35,1,.1))},
 vniz:()=>{for(const [S,s] of [['Left',1],['Right',-1]])napr(h.B[S+'Arm'].o,kost(S+'Arm',S+'ForeArm'),V(s*.12,-1,0))},
 vpered:()=>{for(const [S,s] of [['Left',1],['Right',-1]])napr(h.B[S+'Arm'].o,kost(S+'Arm',S+'ForeArm'),V(s*.1,-.05,1))},
 lokot:()=>{for(const [S,s] of [['Left',1],['Right',-1]]){napr(h.B[S+'Arm'].o,kost(S+'Arm',S+'ForeArm'),V(s*.3,-1,.1));napr(h.B[S+'ForeArm'].o,kost(S+'ForeArm',S+'Hand'),V(-s*.1,.75,1))}},
 sid:()=>{for(const [S,s] of [['Left',1],['Right',-1]]){napr(h.B[S+'UpLeg'].o,kost(S+'UpLeg',S+'Leg'),V(s*.12,0,1));napr(h.B[S+'Leg'].o,kost(S+'Leg',S+'Foot'),V(0,-1,.05))}},
 udar:()=>{napr(h.B.RightUpLeg.o,kost('RightUpLeg','RightLeg'),V(-.1,.35,1));napr(h.B.RightLeg.o,kost('RightLeg','RightFoot'),V(-.05,.2,1));h.turn('Spine',-8,0,0);h.turn('Spine1',-8,0,0)},
 prised:()=>{for(const [S,s] of [['Left',1],['Right',-1]]){napr(h.B[S+'UpLeg'].o,kost(S+'UpLeg',S+'Leg'),V(s*.35,.25,1));napr(h.B[S+'Leg'].o,kost(S+'Leg',S+'Foot'),V(0,-1,-.55))}h.turn('Spine',22,0,0);h.turn('Spine1',16,0,0)},
 naklon:()=>{h.turn('Spine',18,14,0);h.turn('Spine1',18,16,0);h.turn('Spine2',14,16,0);h.turn('Neck',-10,-10,0)},
 kulak:()=>{for(const S of ['Left','Right'])h.fingers(S,1)}, polukulak:()=>{for(const S of ['Left','Right'])h.fingers(S,.45)}}
h.napr=napr;h.kost=kost
const poza=n=>{h.reset();h.hero.updateMatrixWorld(true);for(const k of n.split('+'))POZY[k]();h.hero.updateMatrixWorld(true)}
const v=Q.get('v')||'list',PZ=(Q.get('p')||'list').split(','),UG=(Q.get('ug')||'0,40,90,180').split(',').map(Number),el=+(Q.get('el')||0),cx=+(Q.get('cx')||0),cy=+(Q.get('cy')||(1001-512)*S),cz=+(Q.get('cz')||0),na=Q.get('na')
let was='';h.setFace('спокойно')
window.scene3={canvas:R.domElement,frames:PZ.length*UG.length,frame:i=>{const pz=PZ[i/UG.length|0];if(pz!==was){poza(pz);h.swing(1/60,true);was=pz}
 const a=UG[i%UG.length]*D,e=el*D,c=na?h.wpos(h.B[na].o).add(V(cx,Q.get('cy')?cy:0,cz)):V(cx,cy,cz),r=V(Math.cos(a),0,-Math.sin(a)),f=V(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e));cam.position.copy(c).addScaledVector(f,5);cam.lookAt(c);cam.updateMatrixWorld()
 const kd=V(0,0,0).addScaledVector(r,-.52).add(V(0,.62,0)).addScaledVector(V(Math.sin(a),0,Math.cos(a)),.70).normalize();st.U.keyD.value.copy(kd);key.position.copy(c).addScaledVector(kd,4);key.target.position.copy(c);key.target.updateMatrixWorld()
 R.setRenderTarget(null);R.render(sc,cam)}}
window.ready=true
