# Не сломался ли стиль: снимает героев стиля и сверяет с сохранёнными снимками точка в точку. bash tools/geroy/etalon.sh [anime] [--zapomnit]
# Запускать после любой правки общих частей (three/lib/lico.js, golova.js, rot.js, telo.js, tools/golova). --zapomnit - сохранить новый вид, когда перемена сделана нарочно и показана заказчику.
cd "$(dirname "$0")/../.."; ST=anime; Z=0; for a in "$@"; do [ "$a" = --zapomnit ] && Z=1 || ST=$a; done; R=$PWD; E=$R/tools/geroy/stili/$ST/etalon; mkdir -p $E; bad=0
for g in $(python -X utf8 -c "import json;print(*json.load(open('tools/geroy/stili/$ST/stil.json',encoding='utf8'))['geroi'])"); do n=$(basename $g); cd $R/$g; [ -f golova.bin ] || { echo "$n: голова не собрана (bash sborka.sh)"; continue; }
  bash look.sh et1 "0,1,2,3" "" 320 380 4 | grep -i "error"; bash look.sh et2 "$(seq -s, 0 17)" "m=emo&e=злость,крик,смех,хохот,грусть,скука&z=.383&cy=1.6955&cz=.07" 210 210 6 | grep -i "error"
  python -X utf8 - $E/$n $Z <<'P' || bad=1
import sys,os,numpy as np; from PIL import Image
b,z=sys.argv[1],sys.argv[2]=='1'; r=0; n=os.path.basename(b)
for k in ('et1','et2'):
    a=Image.open(f'_s/{k}.png').convert('RGB'); f=f'{b}_{k}.png'
    if z or not os.path.exists(f): a.save(f,optimize=True); print(n,k,'сохранён как эталон'); continue
    e=Image.open(f).convert('RGB'); d=np.abs(np.asarray(a).astype(int)-np.asarray(e).astype(int)).max(-1) if a.size==e.size else np.full((1,1),255); print(n,k,'отличается точек',int((d>0).sum()),'самое большое отличие',int(d.max())); r|=int((d>24).sum()>20)
sys.exit(r)
P
  cd $R; done; [ $bad = 0 ] && echo "стиль $ST цел" || echo "СТИЛЬ $ST ИЗМЕНИЛСЯ: посмотреть _s/et1.png и et2.png героя и эталон в $E"; exit $bad
