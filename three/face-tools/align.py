import sys,json
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=8)
s,_=m.transcribe('voice.wav',language='ru',word_timestamps=True,beam_size=5,initial_prompt='Привет! Я живу внутри твоего ноутбука. Ещё утром я был манекеном... А теперь умею удивляться! Злиться! И даже улыбаться. Ну что, снимаем первый ролик?')
W=[[w.word.strip(),round(w.start,3),round(w.end,3)] for x in s for w in x.words]
json.dump(W,open('words.json','w',encoding='utf-8'),ensure_ascii=False); print(len(W)); print(W)
