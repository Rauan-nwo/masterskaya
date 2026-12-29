# голос + тиканье и звонок будильника (всё считаем сами) -> audio/mix_<голос>.wav и .mp3, громкость -14 LUFS, пик ниже -1 дБ. python -X utf8 mix.py Вера
import sys,json,wave,re,subprocess,numpy as np
V=sys.argv[1]; SR=48000; S=json.load(open(f'say_{V}.json',encoding='utf8')); L=S['lines']; w=wave.open(f'audio/voice_{V}.wav'); v=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; n=len(v); fx=np.zeros(n); rng=np.random.default_rng(4)
def put(t,x,g):
    i=int(t*SR); x=x[:max(0,n-i)]; fx[i:i+len(x)]+=x*g
def tick(f): t=np.arange(int(.05*SR))/SR; return (np.sin(2*np.pi*f*t)*.6+rng.normal(size=len(t))*.35)*np.exp(-t*160)
a,b=L[1][1]+.12,L[4][0]-.62; k=0
while a+k*.25<b-.05: put(a+k*.25,tick(2900 if k%2 else 2300),.055*min(1,.45+k*.05)); k+=1
t=np.arange(int(.52*SR))/SR; z=sum(q*np.sin(2*np.pi*f*t) for f,q in((2093,1),(2637,.8),(4186,.35),(5400,.2)))*(.35+.65*np.exp(-((t*22)%1)*3.2))*np.minimum(1,t/.004)*np.clip((.52-t)/.06,0,1); put(b,z,.045) # звонок
m=v/np.abs(v).max()*.9+fx; m[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR)); f=f'audio/mix_{V}.wav'
def save(x): o=wave.open(f,'wb'); o.setparams((1,2,SR,0,'NONE','')); o.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); o.close()
def meas(): e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
# крик не должен упираться в потолок: мягко прижимаем верх и доводим до нормы
g=1.
for _ in range(4): x=np.tanh(m*g*1.15)/np.tanh(1.15) if g>1 else m*g; save(x*.79); I,P=meas(); g*=10**((-14-I)/20)
print(V,'громкость',I,'LUFS, пик',P,'дБ, тиков',k); subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-b:a','128k',f'audio/mix_{V}.mp3'])
