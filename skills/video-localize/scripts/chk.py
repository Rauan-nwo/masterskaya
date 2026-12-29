import sys
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cuda",compute_type="float16")
segs,_=m.transcribe(sys.argv[1],language="ru")
with open(sys.argv[2],"w",encoding="utf-8") as f:
    for s in segs: f.write(f"{s.start:6.2f}-{s.end:6.2f} {s.text}\n")
