// Записанное движение на нашем герое. Перенос поворотов, стопа катится по полу без скольжения, тело не проваливается в пол.
// const mv=await loadMove('moves/run.json'); const m=bindMove(h,mv,{fps:60}); m.pose(кадр)  -  кадр может быть дробным. m.check() - числа.
// Записи готовит tools/motion/pack.py (npz из MotionBricks или любой BVH, в том числе мокап с видео).
import * as T from 'three'
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion(),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}
const MAP={Hips:'Hips',Spine1:'Spine',Spine2:'Spine1',Chest:'Spine2',Neck1:'Neck',Head:'Head',LeftShoulder:'LeftShoulder',LeftArm:'LeftArm',LeftForeArm:'LeftForeArm',LeftHand:'LeftHand',RightShoulder:'RightShoulder',RightArm:'RightArm',RightForeArm:'RightForeArm',RightHand:'RightHand',LeftLeg:'LeftUpLeg',LeftShin:'LeftLeg',LeftFoot:'LeftFoot',LeftToeBase:'LeftToeBase',RightLeg:'RightUpLeg',RightShin:'RightLeg',RightFoot:'RightFoot',RightToeBase:'RightToeBase'}
const NEXT={LeftArm:'LeftForeArm',LeftForeArm:'LeftHand',RightArm:'RightForeArm',RightForeArm:'RightHand',LeftLeg:'LeftShin',LeftShin:'LeftFoot',RightLeg:'RightShin',RightShin:'RightFoot'}
// общие ходьба и бег лежат в /lib/hodba: shag_m, shag_zh, beg, sprint (tools/motion/pohodki.sh). Нет записи в папке ролика - берём оттуда
export const loadMove=async url=>{let r=await fetch(url);if(!r.ok)r=await fetch('/lib/hodba/'+url.split('/').pop());return await r.json()}
// повтор: у ровного круга шаг продолжается без стыка, герой gr идёт дальше. null - запись кончилась, начинать заново
export const dalshe=(M,f,gr)=>{if(!M.krug)return f>=M.N-1?null:f;if(f<3*M.krug)return f;gr.position.add(M.where(3*M.krug).sub(M.where(M.krug)).setY(0));return f-2*M.krug}
const gauss=(a,s)=>{const r=Math.ceil(s*3),n=a.length;return a.map((_,i)=>{let S=0,W=0;for(let j=-r;j<=r;j++){const g=Math.exp(-j*j/(2*s*s));S+=g*a[cl(i+j,0,n-1)];W+=g}return S/W})}
export function bindMove(h,mv,{fps=60,from=0,to=mv.frames-1,smooth=.7,face=0,at=[0,0],lean=0,armK=1,floor=true,lock=true,proby=900}={}){
  // face - куда смотрит в первом кадре, градусов; at - где стоит; lean - добавить наклон корпуса вперёд
  const {hero,B,wpos,setWQ,reach}=h,I=Object.fromEntries(mv.names.map((n,i)=>[n,i])),bones=mv.names.filter(n=>MAP[n]&&B[MAP[n]]);h.reset();hero.updateMatrixWorld(true)
  const R0={},P0={};for(const n of bones){const o=B[MAP[n]].o;R0[n]=o.getWorldQuaternion(Q());P0[n]=wpos(o)}
  // поза покоя записи и героя чуть разная: руки и ноги доворачиваем по направлению кости
  const rs=n=>V(...mv.rest[I[n]]);for(const n in NEXT){const a=P0[NEXT[n]].clone().sub(P0[n]).normalize(),b=rs(NEXT[n]).sub(rs(n)).normalize();const d=Q().setFromUnitVectors(a,b);R0[n].premultiply(d);
    // кисть доворачивается вместе с предплечьем: в покое руки героя опущены, а в записи разведены, иначе кисть отгибается наружу
    if(!mv.hands&&/ForeArm$/.test(n)&&R0[NEXT[n]])R0[NEXT[n]].premultiply(d)}
  // набор с описанием кистей (Unreal): в покое руки опущены. Доворачиваем плечо и предплечье по сгибу локтя, кисть - по ладони, иначе кулак бьёт ребром
  if(mv.hands){const bs=(a,b)=>{const x=a.clone().normalize(),z=x.clone().cross(b).normalize(),y=z.clone().cross(x);return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))};['Left','Right'].forEach((S,i)=>{const k=i?-1:1,A=[S+'Arm',S+'ForeArm',S+'Hand'],p=A.map(rs),u=p[1].clone().sub(p[0]).normalize(),f=p[2].clone().sub(p[1]).normalize(),ax=u.clone().cross(f),hq=n=>B[MAP[n]].o.getWorldQuaternion(Q()),hx=V(0,-k,0);
    R0[A[0]]=bs(u,ax).multiply(bs(P0[A[1]].clone().sub(P0[A[0]]),hx).invert()).multiply(hq(A[0]));R0[A[1]]=bs(f,ax).multiply(bs(P0[A[2]].clone().sub(P0[A[1]]),hx).invert()).multiply(hq(A[1]));
    const w=P0[A[2]],g=n=>wpos(B[S+'Hand'+n].o),d=g('Middle1').sub(w),n=d.clone().cross(g('Index1').sub(g('Pinky1'))).normalize();if(n.dot(g('Thumb3').sub(w))<0)n.negate();R0[A[2]]=bs(V(...mv.hands[i][0]),V(...mv.hands[i][1])).multiply(bs(d,n).invert()).multiply(hq(A[2]))})}
  const leg=(p)=>p('LeftLeg').distanceTo(p('LeftShin'))+p('LeftShin').distanceTo(p('LeftFoot')),K=leg(n=>P0[n])/leg(rs),hip0=P0.Hips.y,src0=mv.rest[0][1]
  // подошва по самой модели: точки, которые окажутся самыми нижними при любом наклоне стопы (от удара пяткой до толчка носком)
  const body=h.parts.body,pa=body.geometry.attributes.position,sole={};{const sk=body.geometry.attributes.skinIndex,sw=body.geometry.attributes.skinWeight,bn=body.skeleton.bones;for(const S of ['Left','Right']){const f=bn.indexOf(B[S+'Foot'].o),t=bn.indexOf(B[S+'ToeBase'].o),P=[];for(let i=0;i<pa.count;i++){if(pa.getY(i)>.07)continue;let a=0,b=0;for(let k=0;k<4;k++){const n=sk.getComponent(i,k),w=sw.getComponent(i,k);if(n===f)a+=w;else if(n===t)b+=w}if(a+b>.9)P.push([V().fromBufferAttribute(pa,i),b])}
    const pick=new Set();for(let e=-60;e<=80;e+=5)for(const z of [-20,-8,0,8,20]){const d=V(Math.sin(z*Math.PI/180),-1,Math.tan(cl(e,-75,75)*Math.PI/180)).normalize();for(const toe of [0,1]){let m=-9,k=-1;P.forEach((q,n)=>{if((q[1]>.5)!==!!toe)return;const v=q[0].dot(d);if(v>m){m=v;k=n}});if(k>=0)pick.add(k)}}
    const T0=P0[S+'ToeBase'],F0=P0[S+'Foot'],inv=R0[S+'Foot'].clone().invert(),ti=R0[S+'ToeBase'].clone().invert();sole[S]=[...pick].map(k=>({w:P[k][1],a:P[k][0].clone().sub(F0).applyQuaternion(inv),b:P[k][0].clone().sub(T0).applyQuaternion(ti)}))}}
  const step=mv.fps/fps,N=Math.floor((to-from)/step)+1,q=Q(),yaw=Q(),org=V(...mv.pos[from][0])
  {const f=V(0,0,1).applyQuaternion(q.fromArray(mv.rot[from][0]));yaw.setFromAxisAngle(V(0,1,0),face*Math.PI/180-Math.atan2(f.x,f.z))}
  // запись -> кадр: взвешенное среднее соседних кадров, поэтому между кадрами нет ступенек
  const near=x=>{const r=[];let W=0;for(let j=Math.floor(x-3*smooth);j<=x+3*smooth+1;j++){const g=Math.exp(-((j-x)**2)/(2*smooth*smooth));r.push([cl(j,0,mv.frames-1),g]);W+=g}return r.map(([j,g])=>[j,g/W])}
  const rot=(x,b,w)=>{let a=0,c=0,d=0,e=0,f=null;for(const [j,g] of w){const v=mv.rot[j][b];const s=f&&(v[0]*f[0]+v[1]*f[1]+v[2]*f[2]+v[3]*f[3])<0?-g:g;f??=v;a+=v[0]*s;c+=v[1]*s;d+=v[2]*s;e+=v[3]*s}return new T.Quaternion(a,c,d,e).normalize().premultiply(yaw)}
  const hipAt=w=>{const p=V();for(const [j,g] of w)p.addScaledVector(V(...mv.pos[j][0]),g);const y=hip0+(p.y-src0)*K;p.sub(org).applyQuaternion(yaw).multiplyScalar(K);return V(p.x+at[0],y,p.z+at[1])}
  const con=(w,i)=>w.reduce((s,[j,g])=>s+mv.contacts[j][i]*g,0)
  const F=[];for(let i=0;i<N;i++){const w=near(from+i*step),o={r:{},hip:hipAt(w),c:[0,1,2,3].map(k=>con(w,k))};for(const n of bones)o.r[n]=rot(0,I[n],w);
    if(lean)for(const n of ['Spine1','Spine2','Chest','Neck1','Head'])o.r[n].premultiply(Q().setFromAxisAngle(V(1,0,0).applyQuaternion(o.r.Hips).setY(0).normalize(),lean*(n==='Spine1'?.4:n==='Spine2'?.7:1)*(/Neck|Head/.test(n)?.4:1)*Math.PI/180));F.push(o)}
  const fk=(o,dy=0)=>{h.reset();const H=B.Hips.o,l=o.hip.clone();l.y+=dy;H.parent.worldToLocal(l);H.position.copy(l);hero.updateMatrixWorld(true);for(const n of bones)setWQ(B[MAP[n]].o,o.r[n].clone().multiply(R0[n]))}
  const pt=(o,S,i)=>{const p=sole[S][i],a=p.a.clone().applyQuaternion(o.r[S+'Foot'].clone().multiply(R0[S+'Foot']));return p.w<.01?a:a.multiplyScalar(1-p.w).addScaledVector(V().subVectors(P0[S+'ToeBase'],P0[S+'Foot']).applyQuaternion(o.r[S+'Foot']).add(p.b.clone().applyQuaternion(o.r[S+'ToeBase'].clone().multiply(R0[S+'ToeBase']))),p.w)} // от щиколотки до точки подошвы
  // 1) куда щиколотки приходят сами
  for(const o of F){fk(o);o.a={Left:wpos(B.LeftFoot.o),Right:wpos(B.RightFoot.o)};o.kn={Left:wpos(B.LeftLeg.o),Right:wpos(B.RightLeg.o)};o.th={Left:wpos(B.LeftUpLeg.o),Right:wpos(B.RightUpLeg.o)}}
  // 2) стопа: в опоре катится через нижнюю точку, поэтому точка касания стоит; в воздухе поправка плавно уходит
  const legL=P0.LeftLeg.distanceTo(P0.LeftShin)+P0.LeftShin.distanceTo(P0.LeftFoot),MS=x=>Math.round(x*fps)
  for(const [S,c0] of [['Left',0],['Right',2]]){const low=F.map(o=>{let m=9,k=0;for(let i=0;i<sole[S].length;i++){const y=pt(o,S,i).y;if(y<m){m=y;k=i}}return[m,k]})
    // опора: так сказано в записи или точка подошвы у пола и почти не едет (конец толчка носком)
    const rec=F.map(o=>Math.max(o.c[c0],o.c[c0+1])>.55),on=F.map((o,i)=>{if(rec[i])return true;if(!i||o.a[S].y+low[i][0]>.006)return false;const k=low[i][1],d=o.a[S].clone().add(pt(o,S,k)).sub(F[i-1].a[S]).sub(pt(F[i-1],S,k));return Math.hypot(d.x,d.z)*fps<1});const runs=(v,min,set)=>{for(let i=0;i<N;){let j=i;while(j<N&&on[j]===on[i])j++;if(on[i]===v&&j-i<min&&i>0&&j<N)for(let k=i;k<j;k++)on[k]=set;i=j}};runs(false,MS(.05),true);runs(true,MS(.06),false)
    const off=V();let left=0,off0=V();
    F.forEach((o,i)=>{const a=o.a[S],g=a.clone();
      // толчок носком держим, только пока нога достаёт без просадки таза
      if(on[i]&&!rec[i]&&i&&on[i-1]){const k=low[i][1],p=F[i-1],w=p.goal[S].clone().add(pt(p,S,k)).sub(pt(o,S,k));w.y=-low[i][0];if(w.distanceTo(o.th[S])>legL*.985)for(let j=i;j<N&&on[j]&&!rec[j];j++)on[j]=false}
      (o.on??={})[S]=on[i];if(lock&&on[i]){if(i&&on[i-1]){const p=F[i-1];g.x=g.z=0;for(const k of [low[i][1],low[i-1][1]]){const u=p.goal[S].clone().add(pt(p,S,k)).sub(pt(o,S,k));g.x+=u.x/2;g.z+=u.z/2}}/* держим место между точкой, нижней сейчас, и нижней кадром раньше: стопа проворачивается, но не едет */else{g.x+=off.x;g.z+=off.z}off.set(g.x-a.x,0,g.z-a.z);left=0;off0.copy(off)}
      else if(off0.lengthSq()>0){left++;let L=1;while(i+L<N&&!on[i+L])L++;const u=left/(left+L);off.copy(off0).multiplyScalar(1-sm(0,.85,u));g.add(off)}
      (o.goal??={})[S]=g});
    // высота: в опоре нижняя точка подошвы ровно на полу, в воздухе не ниже пола
    const dy=F.map((o,i)=>{const y=o.a[S].y+low[i][0];return !lock?0:o.on[S]?-y:Math.max(0,-y)}),ds=gauss(dy,fps*.02);F.forEach((o,i)=>{o.goal[S].y=!lock?o.a[S].y:o.on[S]?-low[i][0]:Math.max(-low[i][0]+(floor?0:-9),o.a[S].y+ds[i])})}
  // 3) нога не дотягивается - опустить таз, а не тянуть ногу
  const need=F.map(o=>{let d=0;for(const S of ['Left','Right']){const v=o.goal[S].clone().sub(o.th[S]),hz=Math.hypot(v.x,v.z),mx=legL*(mv.krug?.998:.992);if(o.on[S]||v.length()>mx){const y=Math.sqrt(Math.max(0,mx*mx-hz*hz));d=Math.max(d,-v.y-y)}}return Math.max(0,d)}),wide=need.map((_,i)=>{let m=0;for(let j=-MS(.06);j<=MS(.06);j++)m=Math.max(m,need[cl(i+j,0,N-1)]);return m}),drop=gauss(wide,fps*.035)
  const solve=(o,dy)=>{fk(o,dy);const err={};for(const S of ['Left','Right']){const th=wpos(B[S+'UpLeg'].o),kn=wpos(B[S+'Leg'].o),g=o.goal[S],mid=th.clone().lerp(g,.5),pole=kn.clone().addScaledVector(V(0,0,1).applyQuaternion(o.r[S+'Leg']),.25);err[S]=reach(S+'UpLeg',S+'Leg',S+'Foot',g,pole);for(const n of ['Foot','ToeBase'])setWQ(B[S+n].o,o.r[S+n].clone().multiply(R0[S+n]))}return err}
  // 4) тело не ниже пола (падение, лёжа): поднять на глубину провала
  const vs=[];{const v=V();for(let i=0;i<pa.count;i+=Math.ceil(pa.count/proby))vs.push(i)}
  const under=()=>{let m=9;const v=V();body.skeleton.update();for(const i of vs){body.getVertexPosition(i,v).applyMatrix4(body.matrixWorld);if(v.y<m)m=v.y}return m}
  let lift=F.map(()=>0);if(floor){lift=F.map((o,i)=>{if(o.hip.y>hip0*.62)return 0;solve(o,-drop[i]);hero.updateMatrixWorld(true);return Math.max(0,-under())});const w=lift.map((_,i)=>{let m=0;for(let j=-MS(.05);j<=MS(.05);j++)m=Math.max(m,lift[cl(i+j,0,N-1)]);return m});lift=gauss(w,fps*.03)}
  const names=Object.keys(B),bake=F.map((o,i)=>{const e=solve(o,lift[i]-drop[i]);return{e,q:names.map(n=>B[n].o.quaternion.clone()),p:B.Hips.o.position.clone(),w:wpos(B.Hips.o)}})
  const pose=x=>{x=cl(x,0,N-1);const i=Math.min(N-2,Math.floor(x)),u=x-i,a=bake[i],b=bake[i+1];h.reset();names.forEach((n,k)=>B[n].o.quaternion.slerpQuaternions(a.q[k],b.q[k],u));B.Hips.o.position.lerpVectors(a.p,b.p,u);hero.updateMatrixWorld(true)}
  const where=x=>{x=cl(x,0,N-1);const i=Math.min(N-2,Math.floor(x));return bake[i].w.clone().lerp(bake[i+1].w,x-i)}
  // числа по самой поверхности модели, отдельно от расчёта выше
  const check=()=>{const mk={};for(const S of ['Left','Right']){const k=S==='Left'?1:-1,v=V();mk[S]=[];for(let i=0;i<pa.count;i+=7){v.fromBufferAttribute(pa,i);if(v.y<.012&&v.x*k>0)mk[S].push(i)}if(mk[S].length>60)mk[S]=mk[S].filter((_,i)=>i%Math.ceil(mk[S].length/60)===0)}
    let slide=[0,-1],deep=[0,-1],sl=[],knee=[180,0],prev=null,track=[];const v=V();for(let i=0;i<N;i++){pose(i);body.skeleton.update();const now={};for(const S of ['Left','Right']){now[S]=mk[S].map(j=>body.getVertexPosition(j,V()).applyMatrix4(body.matrixWorld));
        if(prev&&F[i].on[S]&&F[i-1].on[S]){let m=9;now[S].forEach((p,j)=>{const r=prev[S][j];if(p.y<.02&&r.y<.02)m=Math.min(m,Math.hypot(p.x-r.x,p.z-r.z))});if(m<9){sl.push(m*1000);if(m*1000>slide[0])slide=[+(m*1000).toFixed(2),i]}}
        const a=wpos(B[S+'UpLeg'].o).sub(wpos(B[S+'Leg'].o)),b=wpos(B[S+'Foot'].o).sub(wpos(B[S+'Leg'].o)),an=180-a.angleTo(b)*180/Math.PI;knee=[Math.min(knee[0],an),Math.max(knee[1],an)]}
      const u=under();if(-u*1000>deep[0])deep=[+(-u*1000).toFixed(1),i];track.push([...now.Left[0].toArray()]);prev=now}
    const spd=bake.map((b,i)=>{if(!i)return 0;let s=0;b.q.forEach((q,k)=>s+=q.angleTo(bake[i-1].q[k]));return s}).slice(1);let a=0,b=0;spd.forEach((s,i)=>{b+=s;if(i)a+=Math.abs(s-spd[i-1])});
    let jump=[0,-1];for(let i=2;i<N;i++){const d=bake[i].w.clone().sub(bake[i-1].w).sub(bake[i-1].w.clone().sub(bake[i-2].w)).length()*1000;if(d>jump[0])jump=[+d.toFixed(1),i]}
    // то же без отметок записи: самая нижняя точка стопы у пола (до 3 мм) и насколько она уехала; быстрее 1 м/с - это уже мах, не опора
    const ft={};for(const S of ['Left','Right']){const k=S==='Left'?1:-1;ft[S]=[];for(let i=0;i<pa.count;i++)if(pa.getY(i)<.05&&pa.getX(i)*k>0)ft[S].push(i)}let rub=[0,-1],hang=[0,-1],niz=[0,-1],pv=null;for(let i=0;i<N;i++){pose(i);body.skeleton.update();const nw={};for(const S in ft){nw[S]=ft[S].map(j=>body.getVertexPosition(j,V()).applyMatrix4(body.matrixWorld));if(pv){let k=0;pv[S].forEach((p,j)=>{if(p.y<pv[S][k].y)k=j});const a=pv[S][k],b=nw[S][k],d=Math.hypot(a.x-b.x,a.z-b.z)*1000;if(a.y<.003&&b.y<.006&&d*fps/1000<1&&d>rub[0])rub=[+d.toFixed(1),i];if(F[i].on[S]&&F[i-1].on[S]&&d>niz[0])niz=[+d.toFixed(2),i];if(F[i].on[S]&&F[i-1].on[S]&&a.y*1000>hang[0])hang=[+(a.y*1000).toFixed(1),i]}}pv=nw}
    const fly=F.filter(o=>!o.on.Left&&!o.on.Right).length/N;return{кадров:N,'скольжение стопы, мм/кадр':slide,'среднее, мм':+(sl.reduce((x,y)=>x+y,0)/(sl.length||1)).toFixed(2),'низ стопы едет, мм/кадр':niz,'носок трётся, мм/кадр':rub,'висит в опоре, мм':hang,'под полом, мм':deep,рывок:+(a/b).toFixed(3),'колено, °':knee.map(x=>+x.toFixed(0)),'таз: рывок, мм/кадр²':jump,'таз опущен до, мм':+(Math.max(...drop)*1000).toFixed(0),'в полёте, %':+(fly*100).toFixed(0),'не дотянулась, мм':+(Math.max(...bake.map(b=>Math.max(b.e.Left,b.e.Right)))*1000).toFixed(1)}}
  return {N,fps,krug:mv.krug?mv.krug/step:0,pose,where,check,F,K,contact:(i,S)=>F[cl(Math.round(i),0,N-1)].on[S],goal:(i,S)=>F[cl(Math.round(i),0,N-1)].goal[S]}}
