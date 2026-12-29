// Позы стоя и жесты: руки по направлениям костей, поэтому плавно смешиваются. pozy(h)(t,{pokoy:1,daet:.5},{gr}) ставит всё тело.
import * as T from 'three'
const V=(x,y,z)=>new T.Vector3(x,y,z)
// плечо, предплечье (x - наружу), кулак, ладонь куда и насколько слушаться
export const ZHEST={pokoy:{L:[[.23,-1,-.03],[.13,-1,.20],.14],R:[[.23,-1,-.03],[.13,-1,.20],.14]},
  daet:{R:[[.16,-.95,.30],[-.10,.02,1],.12,[0,1,.1],1]},
  kulaki:{L:[[.32,-1,-.16],[.02,-.70,.80],1],R:[[.32,-1,-.16],[.02,-.70,.80],1]},
  oy:{L:[[.26,-1,.20],[-.12,.95,.62],-.45,[-.1,.1,1],.9],R:[[.26,-1,.20],[-.12,.95,.62],-.45,[-.1,.1,1],.9]},
  bok:{L:[[.72,-1,-.34],[-.80,-.42,.30],.55]}}
export const pozy=h=>{const q=new T.Quaternion(),a=V(),b=V(),hip=h.B.Hips.p.clone(),napr=(o,ch,d)=>{o.getWorldPosition(a);ch.getWorldPosition(b);b.sub(a).normalize();const w=o.getWorldQuaternion(new T.Quaternion()).premultiply(q.setFromUnitVectors(b,d));h.setWQ(o,w)}
  return(t,w={pokoy:1},{sila=0,head=[0,0,0]}={})=>{h.reset();const br=Math.sin(t*1.75),sw=Math.sin(t*.62);h.B.Hips.o.position.set(hip.x,hip.y,hip.z);h.turn('Spine',.5*br*.4,1.2*sw,0);h.turn('Spine1',-.9*br+sila*1.5,.8*sw,0);h.turn('Spine2',-.7*br+sila*2,0,0);h.turn('Neck',.8*br*.5,-1.2*sw,0);h.B.Head.o.rotation.set(...head);h.hero.updateMatrixWorld(true)
    const gq=h.hero.getWorldQuaternion(new T.Quaternion());for(const [S,s] of [['Left',1],['Right',-1]]){const k=S[0],A=V(0,0,0),F=V(0,0,0),P=V(0,0,0);let f=0,pk=0,W=0;for(const n in w){const z=ZHEST[n][k]||ZHEST.pokoy[k],g=w[n];if(g<=0)continue;W+=g;A.addScaledVector(V(...z[0]).normalize(),g);F.addScaledVector(V(...z[1]).normalize(),g);f+=g*z[2];if(z[3]){P.addScaledVector(V(...z[3]),g);pk+=g*z[4]}}
      A.x*=s;F.x*=s;P.x*=s;A.y+=br*.004;A.normalize().applyQuaternion(gq);F.normalize().applyQuaternion(gq);napr(h.B[S+'Arm'].o,h.B[S+'ForeArm'].o,A);napr(h.B[S+'ForeArm'].o,h.B[S+'Hand'].o,F);if(pk>.02)h.aimHand(S,F.clone(),P.normalize().applyQuaternion(gq),pk/W);h.fingers(S,f/W)}
    h.hero.updateMatrixWorld(true)}}
