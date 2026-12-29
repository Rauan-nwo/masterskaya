import json,sys
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cuda",compute_type="float16")
segs,_=m.transcribe(sys.argv[1],language="en",word_timestamps=True,vad_filter=False)
out=[]
for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[[w.start,w.end,w.word] for w in s.words]})
json.dump(out,open("en.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for s in out: print(f"{s['start']:6.2f}-{s['end']:6.2f} {s['text']}")
