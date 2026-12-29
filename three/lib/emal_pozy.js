// Позы для проверки сгибов: кость поворачивается так, чтобы смотреть в заданную сторону. postavit(герой,'sid')
import * as T from 'three'; import {V} from '/lib/hero3.js'
const q=new T.Quaternion(),S2=[['Left',1],['Right',-1]]
export const napr=(h,a,b,to)=>{const o=h.B[a].o,d=h.wpos(h.B[b].o).sub(h.wpos(o)).normalize(),w=o.getWorldQuaternion(new T.Quaternion()).premultiply(q.setFromUnitVectors(d,to.clone().normalize()));h.setWQ(o,w)}
const ruki=(h,a,b)=>{for(const [S,s] of S2){napr(h,S+'Arm',S+'ForeArm',V(s*a[0],a[1],a[2]));if(b)napr(h,S+'ForeArm',S+'Hand',V(s*b[0],b[1],b[2]))}},nogi=(h,a,b)=>{for(const [S,s] of S2){napr(h,S+'UpLeg',S+'Leg',V(s*a[0],a[1],a[2]));if(b)napr(h,S+'Leg',S+'Foot',V(s*b[0],b[1],b[2]))}}
export const POZY={T:()=>{},stoit:h=>{ruki(h,[.22,-1,.02],[.16,-1,.12]);for(const [S] of S2)h.fingers(S,.3)},vverh:h=>ruki(h,[.35,1,.05]),vpered:h=>ruki(h,[.1,-.05,1]),lokot:h=>{ruki(h,[.35,-1,.1],[-.05,.8,1]);for(const [S] of S2)h.fingers(S,1)},
 sid:h=>{ruki(h,[.25,-1,.2],[.1,-.5,1]);nogi(h,[.14,-.02,1],[.03,-1,.03])},prised:h=>{ruki(h,[.2,-.4,1],[-.1,.2,1]);nogi(h,[.4,.15,1],[0,-1,-.6]);h.lean('Spine',20);h.lean('Spine1',16)},naklon:h=>{ruki(h,[.3,-1,.1]);h.lean('Spine',14,14);h.lean('Spine1',14,16);h.lean('Spine2',10,14)},
 udar:h=>{napr(h,'RightUpLeg','RightLeg',V(-.1,.35,1));napr(h,'RightLeg','RightFoot',V(-.05,.2,1));ruki(h,[.4,-.7,.5],[-.3,.7,.8]);for(const [S] of S2)h.fingers(S,1);h.lean('Spine',-10)}}
export function postavit(h,n){h.reset();h.hero.updateMatrixWorld(true);POZY[n](h);h.hero.updateMatrixWorld(true)}
