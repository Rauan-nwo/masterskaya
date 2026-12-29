# Папка нового героя: bash tools/geroy/novyy.sh P011-imya anime   (из корня репо; второе слово - стиль, список - python -X utf8 tools/geroy/stili.py)
# Берёт порядок и код у героя-образца этого стиля: просьбы пишутся из refs/opisanie.json, мерки образца остаются черновиком и по шагам заменяются своими (что ещё чужое - bash tools/geroy/gde.sh папка).
set -e; cd "$(dirname "$0")/../.."; N=${1:?имя папки, например P011-kuznec}; ST=${2:?какой стиль: python -X utf8 tools/geroy/stili.py}; O=$(python -X utf8 tools/geroy/stili.py $ST) || { echo "$O"; exit 1; }; G=production/$N; [ $ST = emal ] && exec bash tools/geroy/emal.sh novyy $G; [ -e $G ] && { echo "$G уже есть"; exit 1; }
mkdir -p $G/{refs/emo,refs/telo,telo,golos/fish,moves,_s,out}
for f in .gitignore index.html look.sh kadry.sh krupno.sh krupno_emo.sh rech.sh sborka.sh sravni.py sravni_emo.py nalozh.py sverka_emo.sh test.js smotr.html smotr.js smotr.sh proverka.mjs listy_dlya_stranicy.py cherty.json glubina.json lico.json rot.json uho.json listy_emo.json pricheska.json geroy.json; do cp $O/$f $G/; done
cp $O/telo/*.{js,py,sh,mjs,html} $G/telo/; cp $O/golos/{film.js,igra.js,golos.html,golos.js,guby_proverka.py,mix.py,proverka.mjs,say.py,scena.js,vse.sh,golosa.json} $G/golos/; cp $O/golos/fish/{cast.py,voice.py} $G/golos/fish/; cp $O/golos.sh $G/; cp $O/moves/*.json $G/moves/; cp $O/refs/hero.png $G/refs/ 2>/dev/null || cp production/P002-hero/refs/list-geroya.png $G/refs/hero.png
cp tools/geroy/stili/$ST/shablony/opisanie.json $G/refs/opisanie.json; (cd $G && md5sum *.json telo/telo.py telo/merki.py telo/risunok.js golos/scena.js golos/say.py golos/fish/cast.py refs/opisanie.json > .chernovik)
python -X utf8 - $G $ST <<'P'
import json,sys; f=sys.argv[1]+'/geroy.json'; J=json.load(open(f,encoding='utf8')); J.update(stil=sys.argv[2],imya='Новый герой',golos='',stranica='geroy_telo.html',imya_golovy='',golova='golova.html'); open(f,'w',encoding='utf8',newline='\n').write(json.dumps(J,ensure_ascii=False,indent=1)+'\n')
P
echo "папка $G готова. Дальше: описать героя в $G/refs/opisanie.json и python -X utf8 tools/geroy/prosby.py $G"
