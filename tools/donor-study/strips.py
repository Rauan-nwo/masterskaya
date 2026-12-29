import sys,glob,os,subprocess
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]
def f(p):
    c=os.path.basename(p)[:-4]; o=f"{D}/sh/{c}.jpg"
    if os.path.exists(o): return
    try: d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    except: return
    subprocess.run(["ffmpeg","-v","error","-y","-i",p,"-vf",f"fps=5/{d:.3f},scale=106:188:force_original_aspect_ratio=decrease,pad=106:188:(ow-iw)/2:(oh-ih)/2,tile=5x1","-frames:v","1",o])
with ThreadPoolExecutor(4) as e: list(e.map(f,sorted(glob.glob(D+"/*.mp4"))))
print(len(glob.glob(D+"/sh/*.jpg")))
