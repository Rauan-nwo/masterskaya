# Озвучка -> губы и звуковая дорожка, общее для всех героев.
# python -X utf8 tools/fish/guby.py реплики.json выход.json выход.wav
# реплики.json: {"lines":[{"file":"a.mp3","w":[[слово,начало,конец],...],"st":["пя́тый",...],"gap":.5}],"tail":1.2}; st - те же слова с ударением, gap - тишина перед репликой
# выход.json: fps, dur, lines [[начало,конец]], words [[слово,начало,конец,номер реплики]], ch {s говорит, o открыт, w широко, r трубочкой, p сжаты, h смех или вздох без слов}
import json,subprocess,sys,os,tempfile,numpy as np,wave
SR=48000; J=json.load(open(sys.argv[1],encoding='utf8')); L=J['lines']; HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(HERE,'..','..','three','face-tools','')
def wav(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'<f4').astype(float)
A=[wav(l['file']) for l in L]; t=0; start=[]; inp=[]; lin=[]
for i,(l,a) in enumerate(zip(L,A)):
    assert len(l['w'])==len(l['st']),f"реплика {i+1}: слов {len(l['w'])}, с ударением {len(l['st'])}: {[x[0] for x in l['w']]}"
    e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same')); on=np.where(e>e.max()*.05)[0]; b,z=on[0]/SR,on[-1]/SR; t+=l['gap']; start.append(t-b); lin.append([t,t+z-b]); inp.append({'id':i+1,'dur':len(a)/SR,'w':[[q,x,c] for q,(_,x,c) in zip(l['st'],l['w'])]}); t+=z-b
DUR=t+J.get('tail',1.2); n=int(DUR*60); T=np.arange(n)/60; ch={k:np.zeros(n) for k in 'owrulph'}; voice=np.zeros(int(DUR*SR)+SR); spk=np.zeros(n); tmp=tempfile.mktemp('.json')
r=subprocess.run([sys.executable,'-X','utf8',F+'say.py',tmp,F+'track.py'],input=json.dumps(inp).encode(),capture_output=True); assert r.returncode==0,r.stderr.decode('utf8','ignore')[-500:]
S=json.load(open(tmp)); os.remove(tmp)
for i,(l,o,a) in enumerate(zip(L,start,A)):
    # громкость реплик подтягиваем друг к другу, но крик остаётся громче шёпота
    e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same')); act=e>e.max()*.08; lv=20*np.log10(np.sqrt((a[act]**2).mean())); a=a*10**((-14+.45*(lv+14)-lv)/20); i0=int(o*SR); q=a[max(0,-i0):]; i0=max(0,i0); q=q[:len(voice)-i0]; voice[i0:i0+len(q)]+=q
    c={k:np.array(v) for k,v in S[str(i+1)]['ch'].items()}; f0=int(round(o*60)); k0=max(0,-f0); f1=f0+k0; m=min(len(c['jawOpen'])-k0,n-f1); E=np.array([e[min(len(e)-1,int((x+k0)/60*SR))] for x in range(m)]); E=np.convolve(np.pad(E/np.percentile(e[act],95),2,'edge'),np.ones(5)/5,'valid'); g=np.clip(.62+.55*E,.5,1.15)
    # рот открыт, только пока слышен голос
    zv=np.clip((np.maximum.reduce([np.roll(E,j) for j in (-3,-2,-1,0,1,2,3)])-.03)/.06,0,1); C=lambda k:c[k][k0:k0+m]
    def put(k,v): ch[k][f1:f1+m]=np.maximum(ch[k][f1:f1+m],np.clip(v[:m],0,1))
    put('o',C('jawOpen')/.46*g*zv); put('r',(1.1*C('mouthPucker')+.55*C('mouthFunnel'))*zv); put('w',C('mouthStretchLeft')/.34*zv); put('u',C('mouthUpperUpLeft')/.20*zv); put('l',C('mouthLowerDownLeft')/.30*zv); put('p',C('mouthPressLeft')/.50)
    for _,b,d in l['w']: spk=np.maximum(spk,np.clip(np.minimum((T-o-b+.16)/.12,(d+o+.18-T)/.16),0,1))
    # звук до первого слова и между словами дальше 0,3 с - смех или вздох: рот ведёт громкость
    ed=[(lin[i][0]-o,l['w'][0][1])]+[(x[2],y[1]) for x,y in zip(l['w'],l['w'][1:])]+[(l['w'][-1][2]+.10,lin[i][1]-o)]
    for b,d in ed:
        if d-b<.30: continue
        fa,fb=int((o+b)*60),int((o+d)*60)-2; fa=max(0,fa); fb=min(n,fb); k=fb-fa
        if k<12: continue
        x=np.array([e[min(len(e)-1,max(0,int((q/60-o)*SR)))] for q in range(fa,fb)])/np.percentile(e[act],95)
        if x.mean()<.12: continue # это тишина
        z=np.clip(np.arange(k)/5,0,1)*np.clip((k-np.arange(k))/6,0,1); q=np.clip(x*1.1,0,1); ch['h'][fa:fb]=np.maximum(ch['h'][fa:fb],q*z); ch['o'][fa:fb]=np.maximum(ch['o'][fa:fb],(.50+.45*q)*z); ch['w'][fa:fb]=np.maximum(ch['w'][fa:fb],.8*z); spk[fa:fb]=np.maximum(spk[fa:fb],z)
ch['s']=spk*spk*(3-2*spk); words=[[x[0],round(x[1]+o,3),round(x[2]+o,3),i] for i,(l,o) in enumerate(zip(inp,start)) for x in l['w']]
json.dump({'fps':60,'dur':n/60,'lines':[[round(a,3),round(b,3)] for a,b in lin],'words':words,'ch':{k:v.round(3).tolist() for k,v in ch.items()}},open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False)
voice=voice[:int(DUR*SR)]; voice/=np.abs(voice).max(); w=wave.open(sys.argv[3],'wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((voice*.95*32767).astype('<i2').tobytes()); w.close(); print('длина',round(DUR,2),'с; реплики',lin and ' '.join(f'{a:.2f}-{b:.2f}' for a,b in lin))
