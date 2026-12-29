# Голова с листа целиком: bash tools/geroy/golova.sh <папка героя> [--glaz=L|R] [--konch=12]   (около минуты)
# Мерки -> кривые лица -> сборка -> четыре вида рядом с листом. --glaz - какой глаз на рисунке спереди без шрама и пряди; --konch - для растрёпанных коротких волос.
# --bystro - обмер не повторять: только поправки из lico_pravki.json, волосы, вещи и кадры (вдвое быстрее, для подгонки)
# ВНИМАНИЕ: переписывает mery, cherty, glubina, lico, uho и виды в pricheska. Ручные поправки лица держать в lico_pravki.json, пряди - в volosy_pryadi.py: они применяются здесь же после обводки.
cd "$(dirname "$0")/../.."; G=${1%/}; shift; GL=--glaz=R; KO=; BY=; for a in "$@"; do case $a in --glaz=*) GL=$a;; --konch=*) KO=$a;; --bystro) BY=1;; esac; done; PY="${PY:-python} -X utf8"
[ -n "$BY" ] || { $PY tools/geroy/razmetka.py $G --pishi $KO | tail -n +2 && $PY tools/geroy/obvodka.py $G $GL --pishi; } || exit 1
cd $G; python -X utf8 - <<'P'
import json,os
if os.path.exists('lico_pravki.json'):
    L=json.load(open('lico.json',encoding='utf8')); Q=json.load(open('lico_pravki.json',encoding='utf8'))
    def sl(a,b):
        for k,v in b.items():
            if isinstance(v,dict) and isinstance(a.get(k),dict): sl(a[k],v)
            elif k!='_': a[k]=v
    sl(L,Q); open('lico.json','w',encoding='utf8',newline='\n').write(json.dumps(L,ensure_ascii=False)+'\n'); print('применены поправки lico_pravki.json')
P
python -X utf8 ../../tools/geroy/glaz_s_lista.py . && python -X utf8 ../../tools/geroy/tatu.py .; python -X utf8 ../../tools/geroy/kozha.py .; [ -f volosy_pryadi.py ] && python -X utf8 volosy_pryadi.py || echo "ВОЛОСЫ И ВОРОТ ПОКА ОТ ОБРАЗЦА: описать пряди в volosy_pryadi.py (пример - tools/geroy/stili/<стиль>/volosy_pryadi_obrazec.py). До этого смотреть только sr0.png"; bash sborka.sh | grep "край\|уши\|прядей\|Error"; [ -f veshi_geroya.py ] && $PY veshi_geroya.py | tail -1; bash kadry.sh 2>&1 | grep -i "error\|ошибок"; echo "смотреть: $G/_s/razmetka.png, obvodka.png, obvodka_chel.png, sr0.png (без волос), sr.png (с волосами)"
