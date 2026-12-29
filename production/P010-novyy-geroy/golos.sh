# страница с голосами одним файлом: bash golos.sh -> golos.html (список голосов - golos/golosa.json)
cd "$(dirname "$0")"; cat > _s/esb2.mjs <<'J'
import {createRequire} from 'node:module'; import {readFileSync as r,writeFileSync as w} from 'node:fs'; import path from 'node:path'
const HUM=path.resolve('../..')+'/',es=createRequire(HUM+'package.json')('esbuild'),lib=path.resolve('../../three/lib'),o=await es.build({entryPoints:['golos/golos.js'],bundle:true,format:'esm',minify:true,write:false,logLevel:'error',plugins:[{name:'p',setup(b){b.onResolve({filter:/^\/lib\//},a=>({path:path.join(lib,a.path.slice(5))}));b.onResolve({filter:/^three$/},()=>({path:HUM+'node_modules/three/build/three.module.js'}));b.onResolve({filter:/^three\/addons\//},a=>({path:HUM+'node_modules/three/examples/jsm/'+a.path.slice(13)}))}}]})
const G=JSON.parse(r('golos/golosa.json','utf8')),D=[];const add=(id,b)=>D.push(`<script type="text/plain" id="${id}">${b.toString('base64')}</script>`);for(const f of ['lico.json','golova.bin','volosy.bin','uho.bin','rot.json'])add(f,r(f));for(const g of G){g.say=JSON.parse(r(`golos/say_${g.file}.json`,'utf8'));add('mp3_'+g.id,r(`golos/audio/mix_${g.file}.mp3`))}add('golosa',Buffer.from(JSON.stringify(G)))
let h=r('golos/golos.html','utf8').replace('DATA',()=>D.join('')).replace('>CODE<',()=>'>'+o.outputFiles[0].text.replace(/<\/script/g,'<\\/script')+'<');w('golos.html',h);console.log('страница, МБ',(h.length/1e6).toFixed(1))
J
node _s/esb2.mjs
