// Сшить куски записей одного скелета в одну: стопы потом закрепит bindMove сразу по всей длине, поэтому на стыках ничего не едет.
// const s=splice([{mv,from:20,to:60,speed:1.1},{mv:mv2,from:30,to:70,blend:.14}]); bindMove(h,s.mv,{fps:60}); s.at(1,41) - секунда, когда во втором куске идёт кадр записи 41
import * as T from 'three'
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=x=>{x=cl(x);return x*x*x*(x*(x*6-15)+10)}
export function splice(list,fps=60){
  let t=0;const S=list.map((s,i)=>{const f=s.mv.fps,o={sp:1,...s,speed:s.speed??1,blend:i?s.blend??.14:0};o.len=(s.to-s.from)/f/o.speed;o.t0=t;t+=o.len-(i<list.length-1?(list[i+1].blend??.14):0);return o}),D=S.at(-1).t0+S.at(-1).len,N=Math.floor(D*fps)+1,m0=list[0].mv,nb=m0.names.length
  const lerp=(a,b,u)=>a.map((x,k)=>x+(b[k]-x)*u),smp=(s,t)=>{const x=cl(s.from+(t-s.t0)*s.mv.fps*s.speed,0,s.mv.frames-1),i=Math.min(s.mv.frames-2,x|0),u=x-i;return{i,u}}
  const pos=(s,t)=>{const {i,u}=smp(s,t);return lerp(s.mv.pos[i][0],s.mv.pos[i+1][0],u)},con=(s,t)=>{const {i,u}=smp(s,t);return lerp(s.mv.contacts[i],s.mv.contacts[i+1],u)},qa=new T.Quaternion(),qb=new T.Quaternion(),rot=(s,t,b,q)=>{const {i,u}=smp(s,t);return q.fromArray(s.mv.rot[i][b]).slerp(qb.fromArray(s.mv.rot[i+1][b]),u)}
  S.forEach((s,i)=>{const p=pos(s,s.t0);if(!i){s.o=[0,0];return}const a=S[i-1],q=pos(a,s.t0);s.o=[q[0]+a.o[0]-p[0],q[2]+a.o[1]-p[2]]}) // таз продолжает путь с того же места
  const out={fps,names:m0.names,rest:m0.rest,hands:m0.hands,frames:N,pos:[],rot:[],contacts:[]},qc=new T.Quaternion()
  for(let n=0;n<N;n++){const t=n/fps;let i=S.length-1;while(i&&t<S[i].t0)i--;const s=S[i],a=i&&t<s.t0+s.blend?S[i-1]:null,u=a?ss((t-s.t0)/s.blend):1,P=(z)=>{const p=pos(z,t);return[p[0]+z.o[0],p[1],p[2]+z.o[1]]};out.pos.push([a?lerp(P(a),P(s),u):P(s)]);out.contacts.push(a?lerp(con(a,t),con(s,t),u):con(s,t));const R=[];for(let b=0;b<nb;b++){rot(s,t,b,qa);if(a){rot(a,t,b,qc);qc.slerp(qa,u);R.push(qc.toArray())}else R.push(qa.toArray())}out.rot.push(R)}
  return{mv:out,dur:D,at:(i,f)=>S[i].t0+(f-S[i].from)/S[i].mv.fps/S[i].speed}}
