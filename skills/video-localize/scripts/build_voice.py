import json,sys,os,subprocess
W=sys.argv[1]
L=json.load(open(os.path.join(W,'ru_synth.json'),encoding='utf-8'))
E=json.load(open(os.path.join(W,'en.json'),encoding='utf-8'))
TOT=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',os.path.join(W,'src','in.mp4')],capture_output=True,text=True).stdout)
os.makedirs(os.path.join(W,'fit'),exist_ok=True)
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
inputs=[];flt=[];place=[]
for i,l in enumerate(L):
    s=E[i]['start']; nxt=E[i+1]['start'] if i+1<len(E) else TOT
    slot=nxt-s-0.15
    k=min(1.10,max(1.0,l['tdur']/slot))
    o=os.path.join(W,'fit',f'{i:02d}.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-i',l['trim'],'-af',f'atempo={k:.4f}','-ar','44100',o],check=True)
    d=dur(o)
    st=max(s, place[-1][1]+0.12) if place else s
    place.append((st,st+d)); l['fit']=o; l['start']=st; l['end']=st+d; l['tempo']=k
    print(f"{i:2d} {st:6.2f}-{st+d:6.2f} (en {s:6.2f}-{nxt:6.2f}) tempo {k:.3f}")
args=['ffmpeg','-v','error','-y']
for l in L: args+=['-i',l['fit']]
fc=''.join(f"[{i}]adelay={int(l['start']*1000)}|{int(l['start']*1000)}[a{i}];" for i,l in enumerate(L))
fc+=''.join(f'[a{i}]' for i in range(len(L)))+f'amix=inputs={len(L)}:normalize=0,apad,atrim=0:{TOT}[v]'
args+=['-filter_complex',fc,'-map','[v]','-ar','44100','-ac','1',os.path.join(W,'ru_voice.wav')]
subprocess.run(args,check=True)
json.dump(L,open(os.path.join(W,'ru_synth.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
