// Своя причёска: короткие виски, текстурный верх с чёлкой набок. Волосы растут от макушки, как у людей.
window.makeHair=async(opt={})=>{
  const {hairline}=await import('/src/portrait/scalp.js'), {settings}=await import('/src/hair-studio/curves.js'), {fitDefaults}=await import('/src/hair-studio/import.js')
  const N=24,ST=N*3,COUNT=20000,G=480,{sin,cos,PI,abs,max,min,hypot,exp}=Math
  let seed=opt.seed??77123; const R=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}, S=(a,b,x)=>{const t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)}
  const norm=v=>{const l=hypot(...v)||1;return v.map(q=>q/l)}, cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
  const whorl=norm([-.16,.86,-.48]), side=opt.side??1, top=opt.top??44, temple=opt.temple??15
  const wob=a=>.022*sin(23*a+1.3)+.016*sin(41*a+.4)+.012*sin(67*a)
  function root(){for(;;){
    const a=PI*(2*R()-1),y=R()*1.76-.76,ear=S(1.29,1.39,abs(a))*(1-S(1.85,1.99,abs(a))),b=Math.asin(y)
    const edge=b-hairline(a,true)-.075*ear+wob(a)+(opt.low??.055)*S(1.25,.7,abs(a))*(abs(a)<1.2?1:.4)
    if(edge<0||R()>.30+.70*S(0,.05,edge))continue           // к краю волос меньше
    const u=[sin(a)*cos(b),y,cos(a)*cos(b)], tm=S(.46,.83,abs(u[0]))*(1-S(.15,.63,y)); const wh=hypot(...u.map((q,i)=>q-whorl[i])); if(R()>.55+.4*tm+.45*S(.85,.1,wh)+.2*S(.2,-.5,u[2])+.12*S(.5,.9,abs(u[0])))continue
    return {u,edge,a}}}
  function field(u){
    const crown=S(.36,.74,u[1]+.20*u[2]-.10*abs(u[0])), front=S(.25,.85,u[2])
    let away=u.map((q,i)=>q*dot(u,whorl)-whorl[i]); away=norm(away)                    // прочь от макушки
    const swirl=cross(u,away); let d=away.map((q,i)=>q+swirl[i]*.42)
    d=[d[0]+side*crown*(.16+.34*front),d[1]-(1-crown)*.75,d[2]+(1-crown)*.10*(u[2]>-.2?1:-1)]
    const k=dot(d,u); return {d:norm(d.map((q,i)=>q-k*u[i])),crown,front}}
  function fiber(r,v,out,k){ // v: поворот, длина, подъём, волна
    const {d,crown,front}=field(r.u), sideV=cross(r.u,d), tw=v.turn*(.35+.65*crown), c=cos(tw),s=sin(tw), t0=d.map((q,i)=>q*c+sideV[i]*s), bi=cross(r.u,t0)
    const back=S(.05,-.45,r.u[2]), near=S(.55,.12,hypot(...r.u.map((q,i)=>q-whorl[i]))), grow=.55+.45*S(0,.12,r.edge), fade=S(-.28,.36,r.u[1]), L=(crown*(top+10*front)+(1-crown)*(temple*(.45+.9*fade)+2+back*(6+13*S(-.35,.35,r.u[1]))))*grow*v.len, lift=(crown*(17+7*front)+(1-crown)*(1.1+3*back)+near*9)*grow*v.lift
    for(let j=0;j<N;j++){const t=j/(N-1),arc=t*L/100, rise=(.35+.85*crown)*S(0,.08,t)+lift*(2.1*t*(1-t)+.55*t*t*(1-t)+.16*t), bend=v.wave*L*.09*sin(t*PI*1.35+v.ph)*t+L*.10*t*t*v.hook
      const rad=100+rise,x=[0,1,2].map(i=>r.u[i]*rad*cos(arc)+t0[i]*rad*sin(arc)+bi[i]*bend)
      for(let i=0;i<3;i++)out[k+3*j+i]=x[i]}}
  const src=new Float32Array(G*ST),fibers=new Float32Array(COUNT*ST),links=new Uint16Array(COUNT),gl=new Int32Array(G),rl=new Int32Array(COUNT),fol=new Uint32Array(COUNT)
  const guides=[]
  for(let g=0;g<G;g++){let r,best=-1;for(let q=0;q<9;q++){const c=root();let m=9;for(const o of guides)m=min(m,hypot(...c.u.map((x,i)=>x-o.r.u[i])));if(m>best){best=m;r=c}}
    const v={turn:(R()-.5)*(opt.mess??.62),len:.84+.34*R(),lift:.72+.62*R(),wave:.5+1.0*R(),ph:R()*6.28,hook:(R()-.5)*1.6}; guides.push({r,v}); fiber(r,v,src,g*ST); gl[g]=g}
  const own=new Float32Array(ST)
  for(let n=0;n<COUNT;n++){
    const r=root(); let g=0,m=9; for(let q=0;q<G;q++){const o=guides[q].r.u,e=(o[0]-r.u[0])**2+(o[1]-r.u[1])**2+(o[2]-r.u[2])**2;if(e<m){m=e;g=q}}
    const slot=n*7919%COUNT,k=slot*ST,V=guides[g].v,fly=R()<.05
    fiber(r,{turn:V.turn+(R()-.5)*(fly?.9:.24),len:V.len*(.80+.32*R()),lift:V.lift*(fly?1.35:.86+.28*R()),wave:V.wave,ph:V.ph+(R()-.5)*.7,hook:V.hook},own,0)
    const cr=field(r.u).crown,cl=fly?0:(opt.clump??.34)*cr*S(.12,.5,hypot(...r.u.map((q,i)=>q-whorl[i])))*(.6+.4*R())
    for(let j=0;j<N;j++){const t=j/(N-1),w=cl*S(.12,1,t);for(let i=0;i<3;i++)fibers[k+3*j+i]=own[3*j+i]*(1-w)+(src[g*ST+3*j+i]+(own[i]-src[g*ST+i])*.30)*w}
    links[slot]=g;rl[slot]=g;fol[slot]=n}
  const O=[0,1.61,.01]; for(const A of [src,fibers])for(let i=0;i<A.length;i+=3){A[i]=O[0]+A[i]*.001*.84;A[i+1]=O[1]+A[i+1]*.001*1.11;A[i+2]=O[2]+A[i+2]*.001*1.05}
  const {rootHold}=await import('/src/hair-studio/flow.js')
  const groom={...settings('custom'),source:'authored',title:'Своя стрижка',fit:{...fitDefaults,follow:false},strandOnly:true,pending:false,density:COUNT,clump:0,frizz:3,coverage:150,hold:rootHold(fibers),renderMode:'strands',strandDetail:true,width:opt.width??112,gloss:opt.gloss??20,roots:30,tips:8,rootLength:0,rootColor:opt.rootColor??'#1d130e',accent:'#6b4a35',edits:[]}
  return {groom,data:{strandOnly:true,src,fibers,links,guideLockId:gl,renderLockId:rl,follicleIds:fol},color:opt.color??'#3b281e'}
}
window.wearHair=async opt=>{
  const {setHairStyle}=await import('/src/hair-studio/library.js'), {encodeAsset}=await import('/src/hair-studio/import.js'), h=await makeHair(opt)
  const mods=await Promise.all(['/src/app/storage.js','/src/state/assets.js','/src/hair-studio/library.js'].map(u=>import(u).catch(()=>({})))), save=mods.map(m=>m.saveAsset).find(Boolean)
  const item=await save(encodeAsset(h.data),'own-cut'), next=forma.snapshot(); setHairStyle(next,{groom:h.groom,color:h.color,item,name:'Своя стрижка'}); next.look.shade=forma.s.look.shade
  await forma.replace(next,{fit:false,id:forma.saveId}); return forma.s.look.groom.cut
}
