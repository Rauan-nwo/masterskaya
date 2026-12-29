const fs=await import('fs'); await p.evaluate(fs.readFileSync(H+'hairgen.js','utf8')); const O=JSON.parse(fs.readFileSync(H+'hairopt.json','utf8'))
await p.setViewportSize({width:1300,height:1000}); const r=[]
r.push(await p.evaluate(async o=>{try{return await wearHair(o)}catch(e){return 'FAIL '+e.stack.slice(0,500)}},O)); await p.waitForTimeout(3000)
const c=p.locator('.canvas-host canvas').first(); await p.getByLabel('Focus area').selectOption({label:'Head'}); await p.waitForTimeout(1200)
const v=p.locator('select').filter({has:p.locator('option',{hasText:'Three-quarter'})}).first(); r.push(await v.locator('option').allInnerTexts())
for(const n of ['Front','Three-quarter','Right','Back']){try{await v.selectOption({label:n},{timeout:2500}); await p.waitForTimeout(1300); await c.screenshot({path:H+'my_'+n+'.png'})}catch(e){r.push(n+' нет')}}
return r
