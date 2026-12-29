// Быстрая запись three.js-сцены в MP4 на видеокарте, без PNG.
// node record.mjs <папка со сценой> <out.mp4> [--from 0] [--to N] [--audio voice.wav] [--w 1920 --h 1080 --fps 30 --mbit 18]
// Сцена: index.html, который задаёт window.scene3 = {canvas, frames, frame(i)} (frame может быть async) и window.ready = true.
import HUM from './koren.mjs'; import {createServer} from 'node:http'; import {createRequire} from 'node:module'; import {readFile,stat} from 'node:fs/promises'; import {createWriteStream,unlinkSync,writeFileSync,mkdirSync} from 'node:fs'
import {spawnSync} from 'node:child_process'; import path from 'node:path'; import {fileURLToPath} from 'node:url'
const [dir,out,...r]=process.argv.slice(2), o={w:1920,h:1080,fps:30,mbit:18,from:0}; for(let i=0;i<r.length;i+=2)o[r[i].slice(2)]=['audio','png','list','q'].includes(r[i].slice(2))?r[i+1]:+r[i+1]
if(o.png)mkdirSync(o.png,{recursive:true}) // --png папка --list 0,40,80: отдельные кадры без сжатия, без видео
const {chromium}=createRequire(HUM+'package.json')('playwright-core'), root=path.resolve(dir), raw=path.resolve(out)+'.h264', file=createWriteStream(raw); let bytes=0
const mime={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.jpg':'image/jpeg','.png':'image/png','.hdr':'application/octet-stream','.wasm':'application/wasm'}
// ход рендера: сколько кадров готово -> three/_run/progress.json (его читает гирлянда в окне Claude Code)
let got=0,told=0,total=0; const RUN=fileURLToPath(new URL('./_run/',import.meta.url)), tell=state=>{if(o.png)return;told=Date.now();try{mkdirSync(RUN,{recursive:true});writeFileSync(RUN+'progress.json',JSON.stringify({file:path.basename(out),done:got,total,at:told,state}))}catch{}}
tell('run'); process.on('exit',c=>tell(c?'bad':'ok'))
const srv=createServer(async(q,a)=>{try{
  if(q.method==='POST'&&q.url.startsWith('/png/')){const c=[];for await(const x of q)c.push(x);writeFileSync(path.join(o.png,q.url.slice(5)+'.png'),Buffer.concat(c));a.end('ok');return}
  if(q.method==='POST'){for await(const c of q){bytes+=c.length;file.write(c)} got++;if(Date.now()-told>400)tell('run');a.end('ok');return}
  const u=decodeURIComponent(q.url.split('?')[0]), LIB=fileURLToPath(new URL('./lib',import.meta.url)), ZAP=fileURLToPath(new URL('../konstruktor/zapas',import.meta.url)) /* части героев из ателье */, base=u.startsWith('/three/')?HUM+'node_modules/three':u.startsWith('/lib/')?LIB:u.startsWith('/zapas/')?ZAP:root, f=path.join(base,u.startsWith('/three/')?u.slice(7):u.startsWith('/lib/')?u.slice(5):u.startsWith('/zapas/')?u.slice(7):u==='/'?'index.html':u)
  if(!path.resolve(f).startsWith(path.resolve(base))){a.writeHead(403).end();return} await stat(f); a.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'}).end(await readFile(f))}catch{a.writeHead(404).end()}}).listen(0,'127.0.0.1')
await new Promise(k=>srv.on('listening',k)); const url=`http://127.0.0.1:${srv.address().port}/`
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}), p=await b.newPage({viewport:{width:o.w,height:o.h}}); let bad=0
p.on('pageerror',e=>{bad++;console.log('ОШИБКА',e.message.slice(0,300))}); p.on('console',m=>{if(m.type()==='error')console.log('консоль',m.text().slice(0,200))}); p.on('requestfailed',q=>console.log('не загрузилось',q.url()))
const t0=Date.now(); await p.goto(url+(o.q?'?'+o.q:'')); await Promise.race([p.waitForFunction('window.ready===true',null,{timeout:60000}),new Promise((_,no)=>{if(bad)no(Error('ошибка на странице'));p.on('pageerror',()=>no(Error('ошибка на странице')))})]).catch(async e=>{console.log('СТОП',e.message.slice(0,200));await b.close();process.exit(1)}); const load=(Date.now()-t0)/1000
if(o.png){const w=await p.evaluate(async l=>{const S=window.scene3,t=[];for(const i of l){const a=performance.now();await S.frame(i,true);const b=await new Promise(r=>S.canvas.toBlob(r,'image/png'));t.push(Math.round(performance.now()-a));await fetch('/png/'+String(i).padStart(4,'0'),{method:'POST',body:b})}return t},(o.list||'0').split(',').map(Number));await b.close();srv.close();file.end();unlinkSync(raw);console.log(JSON.stringify({кадры:o.list,мс:w,ошибок:bad}));process.exit(bad?1:0)}
total=(o.to??await p.evaluate('window.scene3.frames'))-o.from; tell('run')
const s=await p.evaluate(async o=>{
  const S=window.scene3,cv=S.canvas,to=o.to??S.frames,W=cv.width&~1,H=cv.height&~1,gl=cv.getContext('webgl2'),px=new Uint8Array(4),dt=[];let err=null,chain=Promise.resolve(),n=0
  const send=c=>{const b=new Uint8Array(c.byteLength);c.copyTo(b);n++;chain=chain.then(()=>fetch('/chunk',{method:'POST',body:b}))}
  const enc=new VideoEncoder({output:send,error:e=>err=e.message}); enc.configure({codec:'avc1.640028',width:W,height:H,framerate:o.fps,bitrate:o.mbit*1e6,hardwareAcceleration:'prefer-hardware',avc:{format:'annexb'},latencyMode:'quality'})
  const T=performance.now(); for(let i=o.from;i<to;i++){const a=performance.now();await S.frame(i);gl&&gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);dt.push(performance.now()-a);const f=new VideoFrame(cv,{timestamp:Math.round(i*1e6/o.fps),visibleRect:{x:0,y:0,width:W,height:H}});enc.encode(f,{keyFrame:(i-o.from)%o.fps===0});f.close();while(enc.encodeQueueSize>6)await new Promise(r=>setTimeout(r,1))}
  await enc.flush();await chain;enc.close();dt.sort((a,b)=>a-b);const all=performance.now()-T;return{W,H,err,кадров:n,ждали:to-o.from,кадр_мс:+dt[dt.length>>1].toFixed(1),всего_с:+(all/1000).toFixed(2),с_на_кадр:+(all/1000/(to-o.from)).toFixed(4)}},o)
await b.close(); srv.close(); await new Promise(k=>file.end(k))
const ff=spawnSync('ffmpeg',['-v','error','-y','-framerate',o.fps,'-i',raw,...(o.audio?['-i',o.audio,'-c:a','aac','-b:a','192k','-shortest']:[]),'-c:v','copy','-bsf:v',`setts=pts=N/(${o.fps}*TB_OUT):dts=N/(${o.fps}*TB_OUT):duration=1/(${o.fps}*TB_OUT)`,'-movflags','+faststart',out].map(String),{encoding:'utf8'}); if(ff.stderr)console.log(ff.stderr)
const len=+spawnSync('ffprobe',['-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',out],{encoding:'utf8'}).stdout, okLen=Math.abs(len-s.ждали/o.fps)<.1 // длина файла должна совпасть с числом кадров
const ok=okLen&&!s.err&&!bad&&s.кадров===s.ждали&&ff.status===0; if(ok)unlinkSync(raw); console.log(JSON.stringify({...s,загрузка_с:+load.toFixed(1),длина_с:len,МБ:+(bytes/1e6).toFixed(1),итог:ok?'ГОТОВО':'ЕСТЬ ОШИБКИ'})); process.exit(ok?0:1)
