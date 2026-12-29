// открыть дорожку лица поверх живой стойки; talkFrame(i) ставит кадр i
window.talkSetup=async tr=>{
  const {loadClip}=await import('/src/motion/clip.js'),{animateIdentity}=await import('/src/motion/frame.js'),T=await import('/@id/three').catch(()=>import('/node_modules/three/build/three.module.js'))
  const c=forma,root=c.runtime.root,clip=await loadClip('Idle'),names=root.head.rawControls,ids=Object.fromEntries(names.map((k,i)=>[k,i])),J=Object.fromEntries(root.jointNames.map((k,i)=>[k,i])),D=Math.PI/180,q=new T.Quaternion(),p=new T.Quaternion(),e=new T.Euler()
  const rows=Object.entries(tr.raw).filter(([k])=>k in ids).map(([k,v])=>[ids[k],v]), lost=Object.keys(tr.raw).filter(k=>!(k in ids))
  const at=(v,x)=>{const i=Math.min(tr.n-1,Math.floor(x)),j=Math.min(tr.n-1,i+1);return v[i]+(v[j]-v[i])*(x-i)}
  const custom={...clip,face:true}
  custom.sampler=o=>{const s=clip.sampler({...o,animateEyes:false}),hd=[0,1,2].map(a=>tr.head.map(r=>r[a]));return t=>{const k=s(t+6),raw=new Float32Array(names.length),x=Math.min(tr.n-1,t*tr.fps);for(const [i,v] of rows)raw[i]=at(v,x)
    const h=hd.map(v=>at(v,x)),sh=at(tr.shrug,x),turn=(n,a,b,d)=>{const i=J[n]*4;q.fromArray(k.rotations,i).multiply(p.setFromEuler(e.set(a*D,b*D,d*D,'ZYX'))).toArray(k.rotations,i)}
    turn('head',h[0]*.55,h[1]*.6,h[2]*.6);turn('neck_02',h[0]*.25,h[1]*.25,h[2]*.25);turn('neck_01',h[0]*.2,h[1]*.15,h[2]*.15);turn('spine_04',h[0]*.12,0,h[2]*.10)
    turn('clavicle_l',0,2.2*sh,-3.5*sh);turn('clavicle_r',0,2.2*sh,-3.5*sh)
    return {...k,raw}}}
  const a=animateIdentity(root,c.model,c.s,custom,{ground:true,bodyTrack:true,faceTrack:true}); window.__a=a
  window.talkFrame=(i,seek)=>{const f=a.pose(i/tr.fps,!!seek);c.stage.update({...f,hairPlayback:true},c.s.look,false);window.cam&&window.cam(i);c.stage.render()}
  return {lost,n:tr.n,joints:['head','neck_02','clavicle_l'].map(k=>J[k])}
}
