import json,sys,os,subprocess
W=sys.argv[1]
L=json.load(open(os.path.join(W,'ru_synth.json'),encoding='utf-8'))
E=json.load(open(os.path.join(W,'en.json'),encoding='utf-8'))
os.makedirs(os.path.join(W,'trim'),exist_ok=True)
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
tot=0
for i,l in enumerate(L):
    o=os.path.join(W,'trim',f'{i:02d}.wav')
    af='silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse'
    subprocess.run(['ffmpeg','-v','error','-y','-i',l['file'],'-af',af,'-ar','44100','-ac','1',o],check=True)
    d=dur(o); l['trim']=o; l['tdur']=d
    s=E[i]['start']; nxt=E[i+1]['start'] if i+1<len(E) else float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',os.path.join(W,'src','in.mp4')],capture_output=True,text=True).stdout)
    slot=nxt-s-0.15
    print(f"{i:2d} ru {d:5.2f} slot {slot:5.2f} ratio {d/slot:4.2f}")
json.dump(L,open(os.path.join(W,'ru_synth.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
