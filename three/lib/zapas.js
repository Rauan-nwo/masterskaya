// Запас конструктора: сжатые числа из tools/garderob/sshit.py -> обычные массивы и файлы, которые понимает lico.js
const TIP={u8:Uint8Array,u16:Uint16Array,u32:Uint32Array,f32:Float32Array,q16:Uint16Array,i16:Int16Array}
export function otkryt(buf){const n=new Uint32Array(buf,0,1)[0],H=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n))),kesh={}
  const f=k=>{if(kesh[k])return kesh[k];const [o,m,t,mn,sh]=H.ch[k],a=new TIP[t](buf,4+n+o,m);if(t!=='q16'&&t!=='i16')return kesh[k]=a;const r=new Float32Array(m);for(let i=0;i<m;i++)r[i]=t==='i16'?a[i]*sh:mn+a[i]*sh;return kesh[k]=r}
  return{H,f,est:k=>k in H.ch}}
// собрать прежний файл .bin: заголовок и куски подряд
const bin=(h,ch)=>{const c={},q=[];let o=0;for(const k in ch){const a=ch[k],b=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);c[k]=[o,b.length];q.push([o,b]);o+=b.length+(-b.length&3)}
  let j=new TextEncoder().encode(JSON.stringify({...h,ch:c}));const n=j.length+(-j.length&3),r=new Uint8Array(4+n+o);r.fill(32,4,4+n);new Uint32Array(r.buffer,0,1)[0]=n;r.set(j,4);for(const [p,b] of q)r.set(b,4+n+p);return r}
const url=(a,t='application/octet-stream')=>URL.createObjectURL(new Blob([a],{type:t})),u32=a=>Uint32Array.from(a)
export function licoFayly(Z){const {H,f}=Z;return Z.fayly??={'rot.json':url(JSON.stringify(H.rot)),
  'golova.bin':url(bin(H.golova,{P:f('g.P'),I:u32(f('g.I')),T:f('g.T'),side:f('g.side'),mp:u32(f('g.mp')),jaw:f('g.jaw'),nor:new Float32Array(0),n0:f('g.n0'),J:u32(f('g.J')),W:f('g.W'),Z:f('g.Z'),png:f('g.png')})),
  'uho.bin':url(bin({},{P:f('u.P'),N:f('u.N'),U:f('u.U'),I:u32(f('u.I')),png:f('u.png')}))}}
export const volosyFayl=(Z,P)=>url(bin({},{P,N:Z.f('N'),S:Z.f('S'),S2:Z.f('S2'),K:Z.f('K'),I:Z.f('I'),png:Z.f('png')}))
export const veshiFayl=(Z,P,C,D,I,sheya)=>url(bin({sheya},{P,N:Z.f('N'),C,D,I}))
export const jsonFayl=o=>url(JSON.stringify(o),'application/json')
// радиус головы по направлению: на сколько кожа одного лица дальше другого - на столько едет чужая причёска
const NA=96,NY=56,E0=-1.05,E1=Math.PI/2
export const radius=(M,x,y,z)=>{const r=Math.hypot(x,y,z)||1e-9,a=((Math.atan2(x,z)+Math.PI)/(2*Math.PI)*NA-.5+NA)%NA,e=Math.min(NY-1.001,Math.max(0,(Math.asin(y/r)-E0)/(E1-E0)*(NY-1))),i=a|0,j=e|0,p=a-i,q=e-j,i1=(i+1)%NA;return(M[j*NA+i]*(1-p)+M[j*NA+i1]*p)*(1-q)+(M[(j+1)*NA+i]*(1-p)+M[(j+1)*NA+i1]*p)*q}
