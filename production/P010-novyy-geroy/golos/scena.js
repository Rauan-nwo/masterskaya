// Сцена с говорящей головой: общая для ролика (film.js) и страницы (golos.js)
import * as T from 'three'; import {makeInk} from '/lib/inkpost.js'; import {loadHero,style} from '/lib/lico.js'
export const makeScena=async(R,url)=>{R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NoToneMapping;const S=new T.Scene();S.background=new T.Color('#c3cad9');const key=new T.DirectionalLight('#fff',3.2);key.target.position.set(0,1.73,0);S.add(key,key.target)
  const st=style(),h=await loadHero(url,st,{hair:true}),g=new T.Group();g.add(h.hero);S.add(g);const cam=new T.PerspectiveCamera(16,1,.1,40);let post,W,H,lt=-1
  const size=(w,k)=>{W=w;H=k;cam.aspect=W/H;cam.fov=W/H<.8?25:16;cam.updateProjectionMatrix();post=makeInk(R,W,H);post.fin.vig.value=0;post.ink.aoK.value=0;post.fin.bl.value.set(0,0);post.fin.knee.value=9;post.fin.sat.value=1;st.U.res.value.set(W,H)}
  // p - поза из igra, c - камера [обход, высота, дальность, x, y, крен], dt - шаг времени, cut - склейка (волосы без рывка)
  const draw=(p,c,dt,cut=false)=>{let [yaw,pit,dist,x,y,roll]=c;if(W/H<.8){dist*=1.12;y-=.045}const f=new T.Vector3(Math.sin(yaw)*Math.cos(pit),Math.sin(pit),Math.cos(yaw)*Math.cos(pit)),r=new T.Vector3(Math.cos(yaw),0,-Math.sin(yaw));cam.position.set(x,y,0).addScaledVector(f,2.35*dist);cam.lookAt(x,y,0);cam.rotateZ(roll);cam.updateMatrixWorld()
    S.background.setRGB(p.bg[0],p.bg[1],p.bg[2],T.SRGBColorSpace);const fl=new T.Vector3(Math.sin(yaw),0,Math.cos(yaw));st.U.keyD.value.copy(fl).multiplyScalar(.80).addScaledVector(r,lt*.48).add(new T.Vector3(0,.52,0)).normalize();key.position.copy(key.target.position).addScaledVector(st.U.keyD.value,3)
    h.setFace(p.mood,p.opt);h.head.rotation.set(...p.head);g.updateMatrixWorld(true);h.swing(dt,cut);post.render(S,cam,{actors:[g]})}
  return{draw,size,h}}
