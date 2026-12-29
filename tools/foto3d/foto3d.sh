# Фото -> модель -> лист «кругом». bash foto3d.sh фото.png имя [512|1024] [зёрна "1 2 3"]. Выход: _out/имя-зерно.glb и _s/имя.png
# 512 - предметы, около 1-3 минут; 1024 - герой, около 4 минут и 7,7 ГБ видеопамяти. Один запуск за раз, рядом рендер не держать.
set -e; IN="$(realpath "$1")"; N=$2; RES=${3:-512}; SEEDS=${4:-"42 7"}; cd "$(dirname "$0")"; T="${TRELLIS:?укажи папку trellis.cpp: export TRELLIS=...}"; mkdir -p _out; L=()
for s in $SEEDS; do S=$(date +%s); $T/bin/trellis-cli.exe -i "$(cygpath -w "$IN")" -o "$(cygpath -w "$PWD/_out/$N-$s.glb")" -m "$(cygpath -w $T/models)" --res $RES --atlas 2048 --seed $s > _out/$N-$s.log 2>&1; echo "$N-$s: $(( $(date +%s)-S )) с"; bash krug.sh $N-$s _out/$N-$s.glb | grep -v '"ошибок":0' || true; L+=($N-$s); done
python -X utf8 -I list.py _s/$N.png .55 "${L[@]}"; echo "смотреть: tools/foto3d/_s/$N.png"
