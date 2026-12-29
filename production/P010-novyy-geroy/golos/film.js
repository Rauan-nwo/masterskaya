// Ролик-проба: ?m=golos&v=Вера[&cam=обход,дальность - камера стоит][&gr=1 - крупно рот]
import * as T from 'three'; import {makeScena} from './scena.js'; import {igra} from './igra.js'
const Q=new URLSearchParams(location.search),R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(innerWidth,innerHeight);document.body.append(R.domElement)
const S=await (await fetch(`golos/say_${Q.get('v')}.json`)).json(),play=igra(S),sc=await makeScena(R,'');sc.size(innerWidth,innerHeight);const fc=Q.get('cam')?.split(',').map(Number);let last=-9
const step=i=>{const p=play(i/60);return[p,fc?[fc[0],0,fc[1],0,fc[2]||1.745,0]:p.cam]}
// отдельный кадр: волосы сначала доигрывают полсекунды до него
window.scene3={canvas:R.domElement,frames:Math.floor(S.dur*60),frame:i=>{if(i!==last+1){const a=Math.max(0,i-45);sc.h.head.rotation.set(...play(a/60).head);sc.h.hero.updateMatrixWorld(true);sc.h.swing(0,true);for(let j=a+1;j<i;j++){sc.h.head.rotation.set(...play(j/60).head);sc.h.hero.updateMatrixWorld(true);sc.h.swing(1/60)}}const [p,c]=step(i);sc.draw(p,c,1/60);last=i}};window.ready=true
