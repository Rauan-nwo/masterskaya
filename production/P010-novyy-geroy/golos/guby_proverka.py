# губы против звука числами: python -X utf8 golos/guby_proverka.py (нужна собранная golos.html). Рот берём с самой модели, не из файла губ
import json,subprocess,sys,wave,numpy as np
G=json.load(open('golos/golosa.json',encoding='utf8')); js="""import {createRequire} from 'node:module';const {chromium}=createRequire(process.cwd()+'/x.js')('playwright-core');const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--mute-audio']});const p=await b.newPage({viewport:{width:320,height:200}});await p.goto('STRANICA');await p.waitForFunction('window.page&&document.body.classList.contains("ok")',null,{timeout:20000});console.log(JSON.stringify(await p.evaluate(n=>Array.from({length:n},(_,i)=>page.rot(i)),%d)));await b.close()""".replace('STRANICA',__import__('pathlib').Path('golos.html').resolve().as_uri())%len(G)
open('_s/rot.mjs','w',encoding='utf8').write(js); O=json.loads(subprocess.run(['node','_s/rot.mjs'],capture_output=True,text=True,encoding='utf8').stdout)
for g,o in zip(G,O):
    S=json.load(open(f"golos/say_{g['file']}.json",encoding='utf8')); w=wave.open(f"golos/audio/voice_{g['file']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; o=np.array(o); n=len(o); r=np.array([np.sqrt((a[int(max(0,i/60-.012)*48000):int((i/60+.012)*48000)]**2).mean()) for i in range(n)]); q=r/np.percentile(r[r>.01],95); T=np.arange(n)/60; line=np.zeros(n,int)-1
    for i,(b,e) in enumerate(S['lines']): line[(T>=b)&(T<=e)]=i
    P=np.array(S['ch']['p'][:n]); pk=[i for i in range(2,n-2) if P[i]>.55 and P[i]==P[i-2:i+3].max() and line[i]>=0]; zak=[o[max(0,i-3):i+4].min() for i in pk]
    # громко по-своему в каждой реплике: шёпот тоже должен открывать рот
    gr=np.zeros(n,bool)
    for i in range(6): m=line==i; gr|=m&(r>.55*np.percentile(r[m],95))
    z=gr&(o<.6); i=0; plo=[]
    while i<n:
        if z[i]:
            j=i
            while j<n and z[j]: j+=1
            if j-i>=4: plo.append('%s %.2f-%.2f'%(next((w[0] for w in S['words'] if w[1]-.02<=(i+j)/120<=w[2]+.02),'?'),i/60,j/60))
            i=j
        i+=1
    # сдвиг губ относительно звука
    x=np.convolve(o,np.ones(5)/5,'same'); y=np.convolve(q,np.ones(5)/5,'same'); sp=line>=0; best=max(range(-12,13),key=lambda k:np.corrcoef(np.roll(x,k)[sp],y[sp])[0,1])
    L=S['lines']; tih=[round(float(np.median(o[(T>L[i][1]+.12)&(T<(L[i+1][0]-.12 if i<5 else L[i][1]+.8))])),1) for i in range(6)]; sv=np.mean([np.corrcoef(x[line==i],y[line==i])[0,1] for i in range(6)])
    print(g['file'],'| громко, а рот закрыт: %.0f%% кадров'%(100*(o[gr]<.6).mean()),'| М П Б: сомкнуты %d из %d'%(sum(z<.6 for z in zak),len(zak)),'| связь рта и громкости внутри реплики %.2f, сдвиг %+d мс'%(sv,-best*1000/60),'| рот после каждой реплики',tih,'| наибольшее открытие по репликам',' '.join('%.1f'%o[line==i].max() for i in range(6)),'| закрыт дольше 0,06 с на громком:',plo)
