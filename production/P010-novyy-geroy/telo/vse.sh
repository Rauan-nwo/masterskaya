# Всё тело одной командой: собрать, сверить с листом, снять крупно и в сгибах, прогнать движения, собрать и проверить страницу.
# bash telo/vse.sh   - после него посмотреть глазами листы _s/tl_sv.png, k1..k4, s1, s2, d1..d4 и открыть страницу (имя - в geroy.json)
cd "$(dirname "$0")/.."; PY="${PY:-python}"; A=0,1,2,3,4,5,6,7
($PY -X utf8 telo/telo.py . | grep -E "всего|!!") || { echo "сборка упала"; exit 1; }
look(){ bash look.sh "$@" | grep -v '^$' | tail -${T:-1}; }
(look tl 0,1,2,3 "m=telo&v=list" 480 1024 4; $PY -X utf8 ../../tools/telo/sverka.py . _s/tl.png) & (sleep .4; bash telo/vidy.sh) & wait
(look s1 0,1,2,3,4,5,6,7,8,9,10,11 "m=telo&p=T,vverh,vpered,lokot&ug=20,100,200&z=2&cy=1.35&lw=1.6" 480 420 6) & (sleep .3; look s2 0,1,2,3,4,5,6,7,8,9 "m=telo&p=sid,udar,prised,naklon,vniz&ug=40,140&z=1.0&cy=.88&lw=1.6" 480 560 5) &
(sleep .6; T=3 look d1 $A,8,9,10,11,12,13,14,15 "m=dv&mv=shag_zh,beg&n=8&z=1.75&to=60&chk=1" 360 520 8) & (sleep .9; T=3 look d2 $A "m=dv&mv=074_roundhouse_kick&n=8&ug=50&z=1.6&from=20&to=62&chk=1" 480 480 4) & wait
bash telo/stranica.sh && node telo/proverka.mjs
