// Сглаживание движения, снятого с видео: убирает «замер — догнал» каждые несколько кадров.
// import {smoothClip,jerk} from '/smooth-motion.mjs'; smoothClip(clip, 2.2) — сила в кадрах при 30 к/с
export function smoothClip(clip,sigma=2.2){
  for(const t of clip.tracks){const n=t.times.length,k=t.values.length/n; if(n<12||t.name.endsWith('.scale'))continue
    const quat=t.name.endsWith('.quaternion'),src=Float64Array.from(t.values),r=Math.ceil(sigma*3),w=Array.from({length:2*r+1},(_,i)=>Math.exp(-((i-r)**2)/(2*sigma*sigma)))
    if(quat)for(let i=1;i<n;i++){let d=0;for(let c=0;c<4;c++)d+=src[i*4+c]*src[i*4-4+c];if(d<0)for(let c=0;c<4;c++)src[i*4+c]*=-1}
    for(let i=0;i<n;i++){let W=0;const o=new Array(k).fill(0);for(let j=-r;j<=r;j++){const q=Math.min(n-1,Math.max(0,i+j)),g=w[j+r];W+=g;for(let c=0;c<k;c++)o[c]+=g*src[q*k+c]}
      let l=1;if(quat){l=Math.hypot(...o);W=1}for(let c=0;c<k;c++)t.values[i*k+c]=o[c]/(quat?l:W)}}
  return clip}
// рывок = средний перепад скорости / средняя скорость. Плавно < 0.2
export function jerk(clip,frames=480){const m=new Float64Array(frames-1);let N=0
  for(const t of clip.tracks){if(!t.name.endsWith('.quaternion')||t.times.length<frames)continue;const v=t.values,s=[];for(let i=0;i<frames-1;i++){let d=0;for(let c=0;c<4;c++)d+=v[i*4+c]*v[i*4+4+c];s.push(2*Math.acos(Math.min(1,Math.abs(d))))}const a=s.reduce((x,y)=>x+y)/s.length;if(a<3e-4)continue;N++;s.forEach((x,i)=>m[i]+=x/a)}
  let a=0,b=0;for(let i=0;i<m.length;i++){b+=m[i];if(i)a+=Math.abs(m[i]-m[i-1])}const p=[0,0,0,0,0];m.forEach((x,i)=>p[i%5]+=x);const z=p.reduce((x,y)=>x+y)/5;return{рывок:+(a/b).toFixed(3),по5:p.map(x=>+(x/z).toFixed(2))}}
