import json,sys,os,hashlib,urllib.request,urllib.error,time,subprocess
W=sys.argv[1]; vid=sys.argv[2]; speed=float(sys.argv[3]); temp=float(sys.argv[4])
KEY=open(os.path.expanduser('~/.fish-api-key.txt'),encoding='utf-8').read().strip()
lines=json.load(open(os.path.join(W,'ru_lines.json'),encoding='utf-8'))
os.makedirs(os.path.join(W,'tts'),exist_ok=True)
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
for i,l in enumerate(lines):
    h=hashlib.sha1(f"{vid}|{speed}|{temp}|{l['t']}".encode()).hexdigest()[:10]
    p=os.path.join(W,'tts',f'{i:02d}_{h}.mp3')
    if not os.path.exists(p):
        body=json.dumps({'text':l['t'],'reference_id':vid,'format':'mp3','temperature':temp,'top_p':0.75,'prosody':{'speed':speed}}).encode()
        for a in range(6):
            try:
                req=urllib.request.Request('https://api.fish.audio/v1/tts',data=body,method='POST',headers={'Authorization':'Bearer '+KEY,'model':'s2.1-pro-free','Content-Type':'application/json'})
                d=urllib.request.urlopen(req,timeout=180).read(); open(p,'wb').write(d); break
            except urllib.error.HTTPError as e:
                print('HTTP',e.code,e.read()[:200]); 
                if e.code in (400,401,402,403): raise
                time.sleep(3*2**a)
            except Exception as e: print(e); time.sleep(3*2**a)
    l['file']=p; l['dur']=dur(p); print(i, round(l['dur'],2), l['sub'][:50],flush=True)
json.dump(lines,open(os.path.join(W,'ru_synth.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
