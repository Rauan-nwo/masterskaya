import sys,glob,os,time
os.add_dll_directory(sys.argv[2]); os.environ["PATH"]=sys.argv[2]+os.pathsep+os.environ["PATH"]
from faster_whisper import WhisperModel, BatchedInferencePipeline
D=sys.argv[1]; m=BatchedInferencePipeline(WhisperModel("medium",device="cuda",compute_type="int8_float16"))
t0=time.time(); idle=0; n=0
while time.time()-t0<3000 and idle<20:
    todo=[f for f in sorted(glob.glob(D+"/*.mp4"),key=os.path.getmtime,reverse=True) if not os.path.exists(D+"/txt/"+os.path.basename(f)[:-4]+".txt")]
    if not todo:
        if not os.path.exists(D+"/MORE"): break
        idle+=1; time.sleep(6); continue
    idle=0; f=todo[0]; o=D+"/txt/"+os.path.basename(f)[:-4]+".txt"
    try:
        seg,i=m.transcribe(f,batch_size=4); r=f"[m {i.language} {i.duration:.0f}s] "+" ".join(s.text.strip() for s in seg)+"\n"
    except Exception as e: r="ERR "+str(e)[:150]
    open(o,"w",encoding="utf-8").write(r); n+=1
print("DONE",n,round(time.time()-t0),flush=True)
