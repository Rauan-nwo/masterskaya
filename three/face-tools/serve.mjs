import HUM from '../koren.mjs'; import {createRequire} from 'node:module'
const {chromium}=createRequire(HUM+'package.json')('playwright-core')
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']})
const c=await b.newContext({viewport:{width:1000,height:1000},acceptDownloads:true}); const p=await c.newPage()
p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300))); p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text().slice(0,300))})
await p.goto('http://127.0.0.1:5848/editor.html?qa=1',{timeout:90000,waitUntil:'commit'}); console.log('открыто')
import {existsSync,readFileSync,writeFileSync,unlinkSync} from 'node:fs'
const H=process.argv[1].replace(/[^/\\]*$/,''), AF=Object.getPrototypeOf(async()=>{}).constructor; p.setDefaultTimeout(50000)
for(;;){
  if(existsSync(H+'cmd.js')){const c=readFileSync(H+'cmd.js','utf8'); unlinkSync(H+'cmd.js'); let r
    try{r=await new AF('p','H',c)(p,H); r=typeof r==='string'?r:JSON.stringify(r,null,1)}catch(e){r='FAIL '+e.message.slice(0,800)}
    writeFileSync(H+'res.txt',String(r))}
  await new Promise(r=>setTimeout(r,200))
}
