# Заказать листы у ChatGPT с правильными образцами: bash tools/geroy/zakaz.sh <папка героя> <шаг> [имена]
# golova [k1 k2 k3] - голова с волосами · lysaya [k1] - та же голова без волос, получится k1b · emo - 9 листов эмоций · telo [t1 t2 t3] - в полный рост · detali [t1] - 6 листов деталей с выбранного листа
# Идёт по подписке, 2-5 минут на лист, все сразу. Готовое не перерисовывается: чтобы сделать заново, убрать png.
G=$1; w=$2; shift 2; cd "$(dirname "$0")/../.."; L=tools/listy/gen.sh; PY="python -X utf8"
case $w in
golova) for k in "$@"; do [ -f $G/refs/$k.txt ] || cp $G/refs/k1.txt $G/refs/$k.txt; done; REF=hero.png NOTE="The attached image is a STYLE REFERENCE ONLY (line, two-tone shading). Do NOT draw that character." bash $L $G/refs ${@:-k1};;
lysaya) k=${1:-k1}; [ $k = k1 ] || cp -n $G/refs/k1b.txt $G/refs/${k}b.txt; REF=$k.png NOTE="The attached image is the character sheet to edit. Match it exactly except for the change described." bash $L $G/refs ${k}b;;
emo) $PY tools/geroy/obrazec_emo.py $G && REF=base.png NOTE="The attached image is the character sheet to EDIT." bash $L $G/refs/emo ${@:-e0 e1 e2 e3 e4 e5 e6 e7 e8};;
telo) for t in "$@"; do [ -f $G/refs/telo/$t.txt ] || cp $G/refs/telo/t1.txt $G/refs/telo/$t.txt; done; k=$($PY -c "import json;print(json.load(open('$G/mery.json',encoding='utf8'))['list_volosy'])"); cp $G/$k $G/refs/telo/golova.png; REF=golova.png NOTE="The attached image is the head sheet of THIS character: keep exactly this face, hair and collar. Draw the same person in full body." bash $L $G/refs/telo ${@:-t1};;
detali) k=${1:-t1}; cp $G/refs/telo/$k.png $G/refs/telo/obrazec.png; REF=obrazec.png NOTE="The attached image is the approved full-body model sheet of THIS character: keep exactly this design." bash $L $G/refs/telo d_kurtka d_shtany d_botinki d_kisti d_snaryaga d_figura;;
*) echo "шаг: golova | lysaya | emo | telo | detali"; exit 1;; esac
