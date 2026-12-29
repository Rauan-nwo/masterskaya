# Fish Audio: поиск голосов и озвучка. Ключ читается из закрытой папки, в код и вывод не попадает.
import json,re,base64,urllib.request,urllib.parse,urllib.error,os,time,hashlib,subprocess
KEY=open(next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','raw','_secrets','fish-api-key.txt'),os.path.expanduser('~/.fish-api-key.txt')) if os.path.exists(p)),encoding='utf-8').read().strip(); API='https://api.fish.audio'
HERO='2911dfe1c9d54419b24ed8c4a1489355' # голос героя «белая эмаль», Дмитрий: выбрал заказчик 25.12.2026
GEROINYA='9871b8df280442ca85831cc470c08043' # голос новой героини P010, Вера: выбрал заказчик 29.12.2026
def get(path,**q):
    r=urllib.request.Request(API+path+('?'+urllib.parse.urlencode(q,doseq=True) if q else ''),headers={'Authorization':'Bearer '+KEY}); return json.loads(urllib.request.urlopen(r,timeout=60).read())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout or 0)
def tts(text,voice,out,model='s3-pro-free',**kw):
    """text с метками [angry] и т.п.; возвращает длину. Одинаковый запрос второй раз не отправляется."""
    body={'text':text,'reference_id':voice,'format':'mp3','mp3_bitrate':192,'language':'ru',**kw}; h=hashlib.sha1((model+json.dumps(body,sort_keys=True,ensure_ascii=False)).encode()).hexdigest()[:10]; p=f'{out}_{h}.mp3'
    if os.path.exists(p): return p,dur(p)
    for a in range(5):
        try:
            r=urllib.request.Request(API+'/v1/tts',data=json.dumps(body).encode(),method='POST',headers={'Authorization':'Bearer '+KEY,'model':model,'Content-Type':'application/json'}); d=urllib.request.urlopen(r,timeout=180).read(); open(p,'wb').write(d); return p,dur(p)
        except urllib.error.HTTPError as e:
            m=e.read()[:300].decode('utf8','ignore'); 
            if e.code!=429: raise SystemExit(f'HTTP {e.code} {m}')
            time.sleep(3*2**a)
    raise SystemExit('Fish занят, попробуйте позже')
def stamped(text,voice,out,model='s3-pro-free'):
    """звук и время каждого слова: (файл, [[слово, начало, конец], ...])"""
    b={'text':text,'reference_id':voice,'format':'mp3','mp3_bitrate':192,'language':'ru'}; h=hashlib.sha1((model+json.dumps(b,sort_keys=True,ensure_ascii=False)).encode()).hexdigest()[:8]; p=f'{out}_{h}.mp3'
    if os.path.exists(p+'.json'): return p,json.load(open(p+'.json',encoding='utf8'))
    for a in range(14):
        try:
            r=urllib.request.Request(API+'/v1/tts/stream/with-timestamp',data=json.dumps(b).encode(),method='POST',headers={'Authorization':'Bearer '+KEY,'model':model,'Content-Type':'application/json'}); au=b''; C={}
            for L in urllib.request.urlopen(r,timeout=120):
                L=L.decode('utf8').strip()
                if L.startswith('data:'):
                    d=json.loads(L[5:]); au+=base64.b64decode(d.get('audio_base64') or ''); al=d.get('alignment')
                    if al: C[d['chunk_seq']]=[[s['text'],s['start']+d['chunk_audio_offset_sec'],s['end']+d['chunk_audio_offset_sec']] for s in al['segments']]
            w=[x for k in sorted(C) for x in C[k] if re.search('[а-яё]',x[0].lower())]; open(p,'wb').write(au); json.dump(w,open(p+'.json','w',encoding='utf8'),ensure_ascii=False); return p,w
        except urllib.error.HTTPError as e:
            if e.code!=429: raise SystemExit(f'HTTP {e.code} '+e.read()[:200].decode('utf8','ignore'))
            time.sleep(float(e.headers.get('Retry-After') or 0) or min(12,4+2*a))
    raise SystemExit('Fish занят, попробуйте позже')
