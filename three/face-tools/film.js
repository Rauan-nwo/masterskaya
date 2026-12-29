const fs=await import('fs'); await p.evaluate(fs.readFileSync(H+'talk.js','utf8')); const tr=JSON.parse(fs.readFileSync(H+'track.json','utf8'))
await p.evaluate(async()=>{await forma.edit(s=>{Object.assign(s.look,{skinOil:6,skinLines:26,skinNormal:78,skinPoreScale:112,skinSpots:7,skinMottle:46})})}); await p.waitForTimeout(1500)
await p.getByLabel('Focus area').selectOption({label:'Head'}); await p.waitForTimeout(900)
await p.locator('select').filter({has:p.locator('option',{hasText:'Three-quarter'})}).first().selectOption({label:'Front'}); await p.waitForTimeout(1200)
await p.setViewportSize({width:1920,height:1080}); await p.addStyleTag({content:'.canvas-host{position:fixed!important;left:0;top:0;width:1920px!important;height:1080px!important;max-width:none!important;max-height:none!important;z-index:2147483000!important;background:#1b2230}'}); await p.waitForTimeout(2200)
await p.evaluate(t=>talkSetup(t),tr)
const r=await p.evaluate(async([A,B])=>{
  const v=forma.stage,R=v.renderer,gl=R.getContext(),cv=R.domElement,px=new Uint8Array(4),o=v.orbit,cam=v.camera,tgt=o.target.clone(),off=cam.position.clone().sub(tgt),W=cv.width&~1,Hh=cv.height&~1,chunks=[];let err=null
  const scene=v.scene||forma.stage.scene, bg0=scene?.background
  const enc=new VideoEncoder({output:c=>{const b=new Uint8Array(c.byteLength);c.copyTo(b);chunks.push(b)},error:e=>err=e.message})
  enc.configure({codec:'avc1.640028',width:W,height:Hh,framerate:30,bitrate:18e6,hardwareAcceleration:'prefer-hardware',avc:{format:'annexb'},latencyMode:'quality'})
  window.cam=i=>{const u=i/403,a=.30-.34*u,c=Math.cos(a),s=Math.sin(a),k=.95-.15*u;cam.position.set(tgt.x+(off.x*c+off.z*s)*k,tgt.y+off.y*k+.012,tgt.z+(-off.x*s+off.z*c)*k);cam.lookAt(tgt.x,tgt.y-.004,tgt.z)}
  const C2=new OffscreenCanvas(W,Hh),g=C2.getContext('2d'),BG=new OffscreenCanvas(W+240,Hh+80),b=BG.getContext('2d');
  const lg=b.createLinearGradient(0,0,W+240,Hh);lg.addColorStop(0,'#1c2636');lg.addColorStop(.5,'#2a2a38');lg.addColorStop(1,'#3a2a24');b.fillStyle=lg;b.fillRect(0,0,W+240,Hh+80);
  let sd=9;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647;b.filter='blur(16px)';for(let i=0;i<46;i++){const x=rn()*(W+240),y=rn()*Hh*.86,q=22+rn()*62,col=['255,176,96','255,140,84','120,170,255','255,214,150'][(rn()*4)|0];b.fillStyle=`rgba(${col},${.08+.24*rn()})`;b.beginPath();b.arc(x,y,q,0,7);b.fill()}b.filter='none'
  const vg=g.createRadialGradient(W/2,Hh*.46,Hh*.45,W/2,Hh*.5,Hh*1.12);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.5)');
  const T0=performance.now(); talkFrame(A,true)
  for(let i=A;i<B;i++){talkFrame(i,false);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);g.globalAlpha=1;g.drawImage(BG,-120+90*(i/403-.5),-40);g.drawImage(cv,0,0,W,Hh);g.fillStyle=vg;g.fillRect(0,0,W,Hh);const f=new VideoFrame(C2,{timestamp:Math.round(i*1e6/30),visibleRect:{x:0,y:0,width:W,height:Hh}});enc.encode(f,{keyFrame:(i-A)%30===0});f.close();if((i&7)===0)await new Promise(r=>setTimeout(r,0))}
  await enc.flush();const T=performance.now()-T0;enc.close();let n=0;for(const b of chunks)n+=b.length;const all=new Uint8Array(n);let k=0;for(const b of chunks){all.set(b,k);k+=b.length}
  let st='';for(let i=0;i<n;i+=32768)st+=String.fromCharCode.apply(null,all.subarray(i,i+32768));window.__v=btoa(st);cam.position.copy(tgt).add(off);cam.lookAt(tgt)
  return {W,Hh,err,frames:chunks.length,total_s:+(T/1000).toFixed(1),per:+(T/(B-A)).toFixed(0)}},JSON.parse(fs.readFileSync(H+'range.json','utf8')))
fs.writeFileSync(H+'talk.h264',Buffer.from(await p.evaluate(()=>window.__v),'base64')); return r
