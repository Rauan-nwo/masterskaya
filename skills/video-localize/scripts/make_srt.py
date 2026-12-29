"""ru.srt из ru_synth.json: фраза делится на куски ≤30 знаков по знакам препинания, время — пропорционально буквам
внутри реального звучания фразы (start/end после build_voice.py)."""
import json,re
L=json.load(open('ru_synth.json',encoding='utf-8')); MAX=30
def split(t):
    ws=t.split(); out=[]; cur=''
    for w in ws:
        c=(cur+' '+w).strip()
        if len(c)>MAX and cur: out.append(cur); cur=w
        else:
            cur=c
            if re.search(r'[.,:!?»]$',w) and len(cur)>=12: out.append(cur); cur=''
    if cur: out.append(cur)
    return out
ev=[]
for l in L:
    cs=split(l['sub']); tot=sum(len(c) for c in cs); t=l['start']; span=l['end']-l['start']
    for c in cs: d=span*len(c)/tot; ev.append([t,t+d,c]); t+=d
for i in range(len(ev)-1):
    if ev[i+1][0]-ev[i][1]<0.4: ev[i][1]=ev[i+1][0]
def ts(x): return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x%1)*1000))%1000:03d}"
with open('ru.srt','w',encoding='utf-8') as f:
    for i,(a,b,c) in enumerate(ev,1): f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{c}\n\n")
print(len(ev),'subtitles')
