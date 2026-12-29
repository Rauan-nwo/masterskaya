// Своё тело "белая эмаль" (tools/telo/emal.py -> telo.bin): форма, рисунок и скелет без Hunyuan. Отдаёт то же, что hero.glb, поэтому краска, лицо и движения hero3.js работают без перемен
import * as T from 'three'
export async function loadTeloEmal(url){
  const buf=await (await fetch(url)).arrayBuffer(),n=new Uint32Array(buf,0,1)[0],H=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n))),f=(k,A=Float32Array)=>new A(buf,4+n+H.ch[k][0],H.ch[k][1]/A.BYTES_PER_ELEMENT)
  const hero=new T.Group(),bones=H.kosti.map(([nm,,t,r])=>{const b=new T.Bone();b.name=nm;b.position.set(...t);b.quaternion.set(...r);return b});H.kosti.forEach(([,p],i)=>(p<0?hero:bones[p]).add(bones[i]));hero.updateMatrixWorld(true)
  const g=new T.BufferGeometry(),a=(k,q,s)=>g.setAttribute(k,new T.BufferAttribute(q,s));a('position',f('P'),3);a('normal',f('N'),3);a('rest',f('rest'),3);a('uv',f('uv'),2);a('skinIndex',f('J',Uint16Array),4);a('skinWeight',f('W'),4);g.setIndex(new T.BufferAttribute(f('F',Uint32Array),1))
  const map=new T.Texture(await createImageBitmap(new Blob([new Uint8Array(buf,4+n+H.ch.png[0],H.ch.png[1])],{type:'image/png'})));map.colorSpace=T.SRGBColorSpace;map.flipY=false;map.needsUpdate=true
  const body=new T.SkinnedMesh(g,new T.MeshLambertMaterial({map}));body.bind(new T.Skeleton(bones),new T.Matrix4());body.morphTargetInfluences=[0];body.frustumCulled=false;body.castShadow=body.receiveShadow=true;hero.add(body)
  // голова хранит точки в мерках белого героя: её кости переносят и растягивают так же, как тело
  body.userData.headSkeleton=new T.Skeleton(bones,bones.map((b,i)=>b.matrixWorld.clone().invert().multiply(new T.Matrix4().fromArray(H.kosti[i][4]))))
  return{scene:hero,body,H}}
