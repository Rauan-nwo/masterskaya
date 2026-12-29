// Записанные движения на героине. ?m=dv&mv=shag_zh,beg&n=8&ug=60 - по n кадров каждой записи; chk=1 - числа (стопа, пол, колено) в консоль
import * as T from 'three'; import {loadTelo,style} from '/lib/telo.js'; import * as risunok from './risunok.js'; import {loadMove,bindMove} from '/lib/moves.js'
const Q=new URLSearchParams(location.search),W=innerWidth,H=innerHeight,R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);document.body.append(R.domElement);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap
const sc=new T.Scene(),cam=new T.PerspectiveCamera(26,W/H,.05,60);sc.background=new T.Color('#d9dbe0');sc.add(new T.GridHelper(60,120,'#8a90a5','#b5b9c7'))
const fl=new T.Mesh(new T.PlaneGeometry(60,60),new T.ShadowMaterial({opacity:.3}));fl.rotation.x=-Math.PI/2;fl.position.y=.001;fl.receiveShadow=true;sc.add(fl)
const key=new T.DirectionalLight('#fff',3.2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-1.8,right:1.8,top:1.8,bottom:-1.8,near:.1,far:12});key.shadow.normalBias=.006;sc.add(key,key.target)
const st=style({lw:+(Q.get('lw')||1.5)}),h=await loadTelo('',st,risunok);sc.add(h.hero);st.U.res.value.set(W,H)
const D=Math.PI/180,names=(Q.get('mv')||'shag_zh').split(','),n=+(Q.get('n')||8),ug=+(Q.get('ug')||60),z=+(Q.get('z')||1),KUL=/jab|kick|box/,M=[]
for(const k of names){const mv=await loadMove(`moves/${k}.json`),t=performance.now(),m=bindMove(h,mv,{fps:60,from:+(Q.get('from')||0),to:+(Q.get('to')||mv.frames-1)});M.push({k,m});if(Q.get('chk')){const c=JSON.stringify({[k]:0,'расчёт, с':+((performance.now()-t)/1000).toFixed(1),...m.check()});for(let i=0;i<c.length;i+=190)console.error(c.slice(i,i+190))}}
h.setFace(Q.get('emo')||'спокойно');let cur=null,last=-1
const poza=({k,m},i,rs)=>{m.pose(i);for(const S of ['Left','Right'])h.fingers(S,KUL.test(k)?.95:.28);h.hero.updateMatrixWorld(true);h.swing(1/60,rs)}
window.h=h;window.M=M
window.scene3={canvas:R.domElement,frames:M.length*n,frame:i=>{const a=M[i/n|0],f=Math.round(i%n/Math.max(1,n-1)*(a.m.N-1));if(cur!==a||f<last){cur=a;last=Math.max(0,f-90);poza(a,last,true)}while(last<f)poza(a,++last)
 const w=a.m.where(f),u=ug*D,l=7.4/z,kd=new T.Vector3(Math.sin(u)*.6-Math.cos(u)*.5,.75,Math.cos(u)*.6+Math.sin(u)*.5).normalize(),cy=+(Q.get('cy')||.88);cam.position.set(w.x+Math.sin(u)*l,cy+.35/z,w.z+Math.cos(u)*l);cam.lookAt(w.x,cy,w.z);cam.updateMatrixWorld();key.position.set(w.x,.8,w.z).addScaledVector(kd,6);key.target.position.set(w.x,.8,w.z);key.target.updateMatrixWorld();st.U.keyD.value.copy(kd);R.render(sc,cam)}}
window.ready=true
