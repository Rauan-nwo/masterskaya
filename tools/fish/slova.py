# Точное время слов: сервис озвучки иногда ошибается на полсекунды («отправил» за 0,08 с), поэтому время берём из самого звука.
# python -X utf8 tools/fish/slova.py реплики.json  - [{"file","w":[[слово,начало,конец]],"t":текст с метками}] -> то же, w исправлено, прежнее в w0
import sys,json,re,subprocess,difflib,numpy as np
from faster_whisper import WhisperModel
SY=lambda s:max(1,len(re.findall('[аоуэиыяёюе]',s.lower()))); cl=lambda s:re.sub('[^а-я]','',s.lower().replace('ё','е'))
def wav(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,'<f4')
def fix(m,l):
    w0=l.get('w0') or l['w']; a=wav(l['file']); s,_=m.transcribe(a,language='ru',word_timestamps=True,beam_size=5,initial_prompt=re.sub(r'\[[^\]]*\]\s*','',l['t'])); W=[[cl(w.word),w.start,w.end] for x in s for w in x.words]; A=[cl(x[0]) for x in w0]
    if [x[0] for x in W]!=A and (len(W)!=len(A) or min(difflib.SequenceMatcher(None,x[0],y).ratio() for x,y in zip(W,A))<.6): raise SystemExit(f"{l['file']}: услышано {[x[0] for x in W]}, а в тексте {A}")
    e=np.sqrt(np.convolve(a.astype(float)**2,np.ones(320)/320,'same')); th=e.max()*.035; on=lambda t:e[min(len(e)-1,max(0,int(t*16000)))]>th; out=[]
    for i,((_,b,c),(q,fb,fc)) in enumerate(zip(W,w0)):
        n=SY(q); b0=b
        while c>b+.08 and not on(c): c-=.01
        # реплика начинается смехом или вздохом - первое слово ближе к своему концу; иначе слово начинается там, где слышен голос
        if i==0 and re.search('laugh|смех|смеёт|sigh|вздох',l['t'][:40].lower()): b=fb if fb>b+.2 and c-fb>.07*n else max(b,c-.18*n)
        elif i and c-b>.42*n: b=c-.42*n
        while b<c-.08 and not on(b): b+=.01
        b=max(b0,min(b,c-.17*n)) if i or b-b0<.3 else b # тихие «с», «п», «т» в начале тоже часть слова
        out.append([q,round(b,3),round(c,3)])
    for x,y in zip(out,out[1:]): x[2]=min(x[2],y[1]) if y[1]>x[1]+.05 else x[2]
    l['w0']=w0; l['w']=out; return max(abs(x[1]-y[1]) for x,y in zip(w0,out))
if __name__=='__main__':
    m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
    for f in sys.argv[1:]:
        L=json.load(open(f,encoding='utf8')); D=[fix(m,l) for l in L]; json.dump(L,open(f,'w',encoding='utf8'),ensure_ascii=False); print(f,'сервис ошибался до',' '.join(f'{d:.2f}' for d in D),'с'); [print('   ',' '.join(f'{x[0]} {x[1]:.2f}-{x[2]:.2f}' for x in l['w'])) for l in L]
