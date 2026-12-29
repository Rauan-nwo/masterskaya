# второй дубль каждой реплики и выбор живее: из golos/: python -X utf8 fish/voice.py Вера Кира -> fish/v_<голос>.json
import sys,glob; sys.path[:0]=['fish','../../../tools/fish']; from fishlib import *; from cast import VO,LN
import numpy as np,parselmouth
from concurrent.futures import ThreadPoolExecutor
NW=[7,3,4,3,7,3]
def live(p):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,'<f4').astype(float); f=parselmouth.Sound(a,16000).to_pitch(time_step=.01,pitch_floor=65,pitch_ceiling=700).selected_array['frequency']; f=f[f>0]; return 12*np.log2(np.percentile(f,92)/np.percentile(f,8)),float(np.median(f))
if __name__=='__main__':
    VS=sys.argv[1:]; t=time.time(); J=[(v,l) for v in VS for l in LN]; os.makedirs('fish/takes',exist_ok=True)
    def odna(a): r=stamped(LN[a[1]],VO[a[0]],f'fish/takes/{a[0]}_{a[1]}_2'); print(a[0],a[1],round(time.time()-t),flush=True); return r
    with ThreadPoolExecutor(5) as ex: list(ex.map(odna,J))
    for v in VS:
        out=[]
        for i,l in enumerate(LN):
            T=[]
            for p in glob.glob(f'fish/cast/{v}_{l}_*.mp3')+glob.glob(f'fish/takes/{v}_{l}_2_*.mp3'):
                w=json.load(open(p+'.json',encoding='utf8'))
                if len(w)==NW[i]: g,f=live(p); T.append((g,p,w,f))
            assert T,f'{v} {l}: слов не столько, сколько в тексте'
            g,p,w,f=max(T,key=lambda x:x[0]); out.append({'id':i+1,'file':p,'w':w,'t':LN[l]}); print(v,l,'размахи',[round(x[0]) for x in T],'взят','второй' if 'takes' in p else 'первый','высота',round(f),'|',' '.join(f"{x[0]} {x[1]:.2f}-{x[2]:.2f}" for x in w))
        json.dump(out,open(f'fish/v_{v}.json','w',encoding='utf8'),ensure_ascii=False)
