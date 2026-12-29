"""Озвучка через VoiceGen API (Cartesia Sonic). python synth_vg.py <dir> <voice_id> <speed_percent> [voice_source]
Те же входы/выходы, что у synth.py: ru_lines.json -> tts/NN_*.mp3 + ru_synth.json. Метки S2 [..] вырезаются. Ключ: ~/.voicegen-api-key.txt"""
import json,sys,os,re,hashlib,time,subprocess,uuid,urllib.request
from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]; vid=sys.argv[2]; speed=int(sys.argv[3]); src=sys.argv[4] if len(sys.argv)>4 else 'auto'
KEY=open(__import__('os').path.expanduser('~/.voicegen-api-key.txt')).read().strip()
H={'Authorization':'Bearer '+KEY}; B='https://api.qw1voicegencore.pro'
lines=json.load(open(os.path.join(W,'ru_lines.json'),encoding='utf-8')); os.makedirs(os.path.join(W,'tts'),exist_ok=True)
def http(method,url,body=None):
    req=urllib.request.Request(url if url.startswith('http') else B+url,data=json.dumps(body).encode() if body is not None else None,method=method,headers={**H,'Content-Type':'application/json'})
    return urllib.request.urlopen(req,timeout=120).read()
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def one(a):
    i,l=a; txt=re.sub(r'\[[^\]]*\]\s*','',l['t']).strip()
    h=hashlib.sha1(f"vg|{vid}|{src}|{speed}|{txt}".encode()).hexdigest()[:10]; p=os.path.join(W,'tts',f'{i:02d}_{h}.mp3')
    if os.path.exists(p): return i,p
    rid=str(uuid.uuid5(uuid.NAMESPACE_URL,h))
    for t in range(4):
        try:
            tk=json.loads(http('POST','/api/v1/client/tasks',{'text':txt,'voice_id':vid,'voice_source':src,'voice_engine':'cartesia','model_id':'sonic-3.6','voice_engine_settings':{'speed':speed,'volume':100},'filename':f'{i}.mp3','client_task_id':rid}))['task']
            while tk['status'] in ('queued','running'):
                time.sleep(1.5); tk=json.loads(http('GET','/api/v1/client/tasks/'+tk['task_id']))['task']
            if tk['status']!='done': raise RuntimeError(tk.get('error_message') or tk['status'])
            u=tk.get('public_download_url') or tk.get('download_url'); u=u if u.startswith('http') else B+u
            a=urllib.request.urlopen(urllib.request.Request(u,headers={} if tk.get('public_download_url') else H),timeout=120).read()   # S3 не принимает Authorization
            open(p,'wb').write(a); return i,p
        except Exception as e: print(i,'retry',e,getattr(e,'read',lambda:b'')()[:300].decode('utf-8','replace'),flush=True); time.sleep(3*(t+1)); rid=str(uuid.uuid4())
    raise SystemExit(f'фраза {i} не озвучена')
with ThreadPoolExecutor(6) as ex: res=dict(ex.map(one,enumerate(lines)))
for i,l in enumerate(lines): l['file']=res[i]; l['dur']=dur(res[i]); print(i,round(l['dur'],2),l['sub'][:50])
json.dump(lines,open(os.path.join(W,'ru_synth.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
