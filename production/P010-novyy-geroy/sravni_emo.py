# лист эмоций сверху, мой кадр снизу: python -X utf8 sravni_emo.py имя_папки_кадров выход.png эмоция,эмоция   (кадры: look.sh имя ... "m=emo&e=...&z=.383&cy=1.6955&cz=.07" 560 560 3)
import sys,json,glob; from PIL import Image
C=json.load(open('listy_emo.json',encoding='utf8')); E=sys.argv[3].split(','); F=sorted(glob.glob(f'_s/{sys.argv[1]}/*.png')); n=len(E); W=Image.new('RGB',(3*560*min(2,n),1120*((n+1)//2)))
for i,e in enumerate(E):
    f,r=C['рты'][e]; I=Image.open('refs/emo/'+f).convert('RGB'); H_=C['высота']; mm=C['мм']; mb=C.get('мм_сбоку',.905); y=round(C['верх']+r*512+(.715-.335)*286/mm)
    for v,cx in enumerate(C.get('виды',(258.5,706,1196))):
        s=560/191.5*(mm if v<2 else mb); h=560/s; q=I.crop((round(cx-h/2),y,round(cx+h/2),round(y+h))).resize((560,560),3); W.paste(q,((i%2*3+v)*560,i//2*1120)); W.paste(Image.open(F[i*3+v]).convert('RGB').resize((560,560)),((i%2*3+v)*560,i//2*1120+560))
W.save(sys.argv[2])
