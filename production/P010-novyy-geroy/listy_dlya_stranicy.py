# строки листов эмоций (GPT) для страницы: python -X utf8 listy_dlya_stranicy.py -> _s/listy.json {эмоция: jpg}
import json,io,base64; from PIL import Image
C=json.load(open('listy_emo.json',encoding='utf8'))['рты']; o={}
for e,(f,r) in C.items():
    q=Image.open('refs/emo/'+f).convert('RGB').crop((0,r*512,1536,r*512+512)).resize((1080,360),Image.LANCZOS); b=io.BytesIO(); q.save(b,'JPEG',quality=82); o[e]='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
json.dump(o,open('_s/listy.json','w',encoding='utf8'),ensure_ascii=False); print(len(o),'строк',sorted(o))
