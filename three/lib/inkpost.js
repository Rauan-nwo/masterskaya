// Обработка кадра под рисованный вид: чернильный контур мира по глубине и повороту граней, мягкая тень в углах, свечение ламп, размытие дали, цвет.
// Героя в контур не берём (у него свой): его части - в списке actors, они лежат на слое 1.
import * as T from 'three'
const VS=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`
export function makeInk(R,W,H,{lw=1.5,line='#161533'}={}){
  const hf={type:T.HalfFloatType},rtC=new T.WebGLRenderTarget(W,H,{...hf,samples:4}),rtN=new T.WebGLRenderTarget(W*2,H*2,{...hf,minFilter:T.NearestFilter,magFilter:T.NearestFilter}),rtA=new T.WebGLRenderTarget(W>>1,H>>1,hf),rtI=new T.WebGLRenderTarget(W,H,hf),b1=new T.WebGLRenderTarget(W>>2,H>>2,hf),b2=b1.clone(),c1=new T.WebGLRenderTarget(W>>4,H>>4,hf),c2=c1.clone()
  // повороты граней и расстояние одним проходом; ink=0 - герой
  const nm=ink=>new T.ShaderMaterial({side:T.DoubleSide,uniforms:{ink:{value:ink}},vertexShader:`#include <common>
   #include <morphtarget_pars_vertex>
   #include <skinning_pars_vertex>
   varying vec3 vN;varying float vZ;void main(){
   #include <beginnormal_vertex>
   #include <morphinstance_vertex>
   #include <skinbase_vertex>
   #include <skinnormal_vertex>
   #include <defaultnormal_vertex>
   #include <begin_vertex>
   #include <morphtarget_vertex>
   #include <skinning_vertex>
   #include <project_vertex>
   vN=transformedNormal;vZ=-mvPosition.z;}`,fragmentShader:`varying vec3 vN;varying float vZ;uniform float ink;void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;gl_FragColor=vec4(ink>.5?n:vec3(0.),vZ);}`})
  const bloomFrom={value:.86},mW=nm(1),mA=nm(0),oc=new T.OrthographicCamera(-1,1,1,-1,0,1),qs=new T.Scene(),quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;qs.add(quad)
  const px=new T.Vector2(1/W,1/H),sm=(f,u)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:f,depthTest:false,depthWrite:false,toneMapped:false})
  const UA={N:{value:rtN.texture},px:{value:px},pr:{value:new T.Vector2()},rad:{value:.55}}
  const mAO=sm(`varying vec2 u;uniform sampler2D N;uniform vec2 px,pr;uniform float rad;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   vec3 P(vec2 q,float z){return vec3((q*2.-1.)*pr*z,-z);}void main(){vec4 c=texture2D(N,u);if(c.a<.01||c.a>70.){gl_FragColor=vec4(1.);return;}vec3 p=P(u,c.a);vec3 n=dot(c.rgb,c.rgb)<.1?normalize(cross(dFdx(p),dFdy(p))):c.rgb;float a0=h(gl_FragCoord.xy)*6.283,o=0.,w=0.;
   for(int i=0;i<14;i++){float f=(float(i)+.5)/14.,a=a0+float(i)*2.4;vec2 d=vec2(cos(a),sin(a))*sqrt(f)*rad/(c.a*pr);vec2 q=u+d*.5;float z=texture2D(N,q).a;if(z<.01)continue;vec3 v=P(q,z)-p;float l=length(v);o+=max(0.,dot(v,n)/(l+.02)-.12)*smoothstep(rad*1.6,rad*.4,l);w+=1.;}gl_FragColor=vec4(vec3(1.-clamp(o/max(w,1.)*2.6,0.,1.)),1.);}`,UA)
  const UI={C:{value:rtC.texture},N:{value:rtN.texture},A:{value:rtA.texture},px:{value:px},lw:{value:lw},line:{value:new T.Color(line)},aoC:{value:new T.Color('#5a4fa0')},aoK:{value:.55},far:{value:46},inkK:{value:1}}
  const mI=sm(`varying vec2 u;uniform sampler2D C,N,A;uniform vec2 px;uniform float lw,aoK,far,inkK;uniform vec3 line,aoC;
   // край по расстоянию и повороту грани; четыре выборки внутри точки дают гладкую линию
   float edge(vec2 q){vec4 n=texture2D(N,q);if(dot(n.rgb,n.rgb)<.1&&n.a>.01)return 0.;float z=n.a<.01?999.:n.a;if(z>900.)return 0.;float w=lw*mix(1.25,.55,smoothstep(3.,26.,z)),dd=0.,nn=0.;
    for(int i=0;i<8;i++){float a=float(i)*.7854;vec4 s=texture2D(N,q+vec2(cos(a),sin(a))*px*w);if(dot(s.rgb,s.rgb)<.1&&s.a>.01)return 0.;float zs=s.a<.01?999.:s.a;dd=max(dd,(zs-z)/z);nn=max(nn,1.-dot(s.rgb,n.rgb));}
    float face=max(.12,abs(n.z));return max(smoothstep(.035/face,.07/face,dd),smoothstep(.35,.60,nn)*.72*smoothstep(34.,12.,z))*mix(1.,.0,smoothstep(far*.35,far,z));}
   void main(){vec4 c=texture2D(C,u),n=texture2D(N,u);float ao=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)ao+=texture2D(A,u+vec2(x,y)*px*2.2).r;ao/=9.;float hero=step(dot(n.rgb,n.rgb),.1)*step(.01,n.a);ao=smoothstep(0.,.92,ao);c.rgb*=mix(vec3(1.),mix(aoC,vec3(1.),ao),aoK*(1.-.55*hero)*smoothstep(60.,20.,n.a));
    float z=n.a<.01?999.:n.a,e=0.;for(int k=0;k<4;k++)e+=edge(u+vec2(k<2?-.25:.25,(k==0||k==2)?-.25:.25)*px)*.25;
    gl_FragColor=vec4(mix(c.rgb,line,e*inkK),z);}`,UI)
  const UB={C:{value:null},d:{value:new T.Vector2()},th:{value:0}},mB=sm(`varying vec2 u;uniform sampler2D C;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);vec3 c=texture2D(C,u+d*float(i)).rgb;if(th>0.)c=max(vec3(0.),c-th)*step(0.,c.r);s+=min(c,vec3(3.))*k;w+=k;}gl_FragColor=vec4(s/w,1.);}`,UB)
  const UF={C:{value:rtI.texture},B1:{value:b1.texture},B2:{value:c1.texture},px:{value:px},foc:{value:5},dof:{value:0},near:{value:0},bl:{value:new T.Vector2(.55,.42)},vig:{value:.34},t:{value:0},fade:{value:0},flash:{value:0},sat:{value:1.06},knee:{value:.82},pause:{value:0}}
  const mF=sm(`varying vec2 u;uniform sampler2D C,B1,B2;uniform vec2 px,bl;uniform float foc,dof,near,vig,t,fade,flash,sat,pause,knee;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   float coc(float z){return clamp(max((1.-foc/z)*dof,(foc/z-1.)*near),0.,1.);}void main(){vec4 c0=texture2D(C,u);float r=coc(c0.a);vec3 s=c0.rgb;float w=1.;if(dof+near>.001)for(int i=1;i<34;i++){float f=sqrt(float(i)/33.),a=float(i)*2.39996;vec2 o=vec2(cos(a),sin(a))*f*13.*px*(px.y>0.?1.:1.)*(1./(px.y*1080.));vec4 q=texture2D(C,u+o*max(r,.0));float rq=q.a<c0.a?coc(q.a):r;float k=step(f*.95,max(rq,.0)+.02)*step(.01,r);s+=q.rgb*k;w+=k;}s/=w;
    s+=texture2D(B1,u).rgb*bl.x+texture2D(B2,u).rgb*bl.y;vec2 q=u-.5;s*=1.-vig*smoothstep(.25,.95,length(q*vec2(1.25,1.05)));float l=dot(s,vec3(.3,.59,.11));s=mix(vec3(l),s,sat);if(pause>0.){s=mix(s,vec3(l)*vec3(.86,.93,1.12)*1.03,pause*.55);}
    s=s/(1.+max(vec3(0.),s-knee)*.75);s=mix(s,vec3(1.),flash);s*=1.-fade;s+=(h(gl_FragCoord.xy+t)-.5)*.010*sqrt(max(vec3(.004),s));gl_FragColor=vec4(s,1.);
    #include <colorspace_fragment>
   }`,UF)
  const pass=(m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(qs,oc)}
  const render=(scene,cam,{actors=[],hide=[],over=null}={})=>{const ac=R.autoClear;R.autoClear=false; // actors - корни героев, hide - прозрачное, что не идёт в контур (снег)
    const bg=scene.background;R.setRenderTarget(rtC);R.setClearColor(0,1);R.clear();R.render(scene,cam)
    const v=hide.map(o=>o.visible),va=actors.map(o=>o.visible),au=R.shadowMap.autoUpdate;R.shadowMap.autoUpdate=false;scene.background=null;/* иначе цвет фона читается как поворот грани и темнеет */hide.forEach(o=>o.visible=false);R.setRenderTarget(rtN);R.setClearColor(0,0);R.clear();actors.forEach(o=>o.visible=false);scene.overrideMaterial=mW;R.render(scene,cam);actors.forEach((o,i)=>o.visible=va[i]);const sv=[];for(const c of scene.children)if(!actors.includes(c)){sv.push([c,c.visible]);c.visible=false}scene.overrideMaterial=mA;R.render(scene,cam);sv.forEach(([c,k])=>c.visible=k);scene.overrideMaterial=null;scene.background=bg;hide.forEach((o,i)=>o.visible=v[i]);R.shadowMap.autoUpdate=au
    const th=Math.tan(cam.fov*Math.PI/360);UA.pr.value.set(th*cam.aspect,th);pass(mAO,rtA);pass(mI,rtI);if(over){R.setRenderTarget(rtI);R.render(over,cam)} // over - пыль, следы, вспышки: поверх контура, под свечением (vfx.js)
    UB.C.value=rtI.texture;UB.th.value=bloomFrom.value;UB.d.value.set(4/W,0);pass(mB,b1);UB.th.value=0;UB.C.value=b1.texture;UB.d.value.set(0,4/H);pass(mB,b2);UB.C.value=b2.texture;UB.d.value.set(12/W,0);pass(mB,c1);UB.C.value=c1.texture;UB.d.value.set(0,14/H);pass(mB,c2);UF.B1.value=b2.texture;UF.B2.value=c2.texture;pass(mF,null);R.autoClear=ac}
  return {N:rtN.texture,res:new T.Vector2(W,H),render,ink:UI,fin:UF,ao:UA,bloomFrom,mats:{mI,mF}}}
