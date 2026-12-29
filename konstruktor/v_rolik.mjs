// Герой из ателье - в папку ролика: node konstruktor/v_rolik.mjs "путь/Имя.geroy.json" P014-imya -> production/P014-imya: герой, сцена-образец и проба out/proba.mp4
import {readFileSync as r,existsSync as ex,mkdirSync,copyFileSync as cp} from 'node:fs'; import {spawnSync} from 'node:child_process'; import path from 'node:path'; import {fileURLToPath} from 'node:url'
const R=fileURLToPath(new URL('../',import.meta.url)),[F,N]=process.argv.slice(2),stop=t=>{console.log(t);process.exit(1)};if(!F||!N||!ex(F))stop('нужно: файл героя и имя папки')
let z;try{z=JSON.parse(r(F,'utf8'))}catch{}if(!z?.лицо||!z.низ)stop('это не файл героя из ателье');console.log('герой:',z.имя);const P=path.join(R,'production',N)
if(ex(P+'/geroy.json')&&path.resolve(F)!==path.resolve(P+'/geroy.json')){cp(P+'/geroy.json',P+'/geroy_prezhniy.json');console.log('прежний герой сохранён: geroy_prezhniy.json')}
for(const d of ['moves','out','_s'])mkdirSync(path.join(P,d),{recursive:true});if(path.resolve(F)!==path.resolve(P+'/geroy.json'))cp(F,P+'/geroy.json');for(const f of ['index.html','clip.js'])if(!ex(P+'/'+f))cp(R+'konstruktor/obrazec/'+f,P+'/'+f)
const M=[R+'konstruktor/obrazec/moves/028_beckon.json',R+'production/P010-novyy-geroy/moves/028_beckon.json'].find(ex);if(M&&!ex(P+'/moves/028_beckon.json'))cp(M,P+'/moves/028_beckon.json')
const e=process.env;process.exit(spawnSync('node',[R+'three/record.mjs','.','out/proba.mp4','--fps','60','--w',e.W||'960','--h',e.H||'540','--mbit','12'],{cwd:P,stdio:'inherit'}).status??1)
