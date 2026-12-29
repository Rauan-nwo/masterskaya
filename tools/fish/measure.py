# живость голоса числами: высота, её размах, громкость по эмоциям, разборчивость. Из talk/: python ../../../tools/fish/measure.py fish/cast.json
import sys,os,json,subprocess,re,numpy as np,parselmouth,difflib
from faster_whisper import WhisperModel
R=json.load(open(sys.argv[1],encoding='utf8')); W=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=8); sys.path.insert(0,'fish'); from cast import LN
def wav(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,'<f4').astype(float)
cl=lambda s:re.sub(r'[^а-я ]','',re.sub(r'\[[^\]]*\]','',s.lower().replace('ё','е'))).split(); D={}
for v,l,p,d in R:
    a=wav(p); f=parselmouth.Sound(a,16000).to_pitch(time_step=.01,pitch_floor=65,pitch_ceiling=int(os.environ.get('VERH',500))).selected_array['frequency']; f=f[f>0]; e=np.sqrt(np.convolve(a*a,np.ones(400)/400,'same')); act=e>e.max()*.08; s,_=W.transcribe(a.astype('f4'),language='ru',beam_size=1); tx=' '.join(x.text for x in s)
    q=dict(f0=np.median(f) if len(f) else 0,rng=12*np.log2(np.percentile(f,95)/np.percentile(f,5)) if len(f)>5 else 0,db=20*np.log10(np.sqrt((a[act]**2).mean())),noise=20*np.log10(np.percentile(e,3)+1e-6),ok=difflib.SequenceMatcher(None,cl(LN.get(l,l)),cl(tx)).ratio(),tx=tx,d=d); D.setdefault(v,{})[l]=q
print('голос | высота по эмоциям, Гц | размах, полутонов | громкость, дБ | понятность | шум')
for v,L in sorted(D.items(),key=lambda x:-(np.mean([q['rng'] for q in x[1].values()])+12*np.log2(max(q['f0'] for q in x[1].values())/min(q['f0'] for q in x[1].values())))):
    z=list(L.values()); print(v,'|',' '.join(str(int(q['f0'])) for q in z),'|',' '.join(f"{q['rng']:.0f}" for q in z),'|',' '.join(f"{q['db']:.0f}" for q in z),'|',round(np.mean([q['ok'] for q in z]),2),'|',round(np.mean([q['noise'] for q in z])),'|',' '.join(f"{q['d']:.1f}" for q in z))
    [print('    не то:',l,q['tx']) for l,q in L.items() if q['ok']<.85]
