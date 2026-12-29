# bash rech.sh "эмоция,..." [угол] - каждая эмоция произносит А, О, У, И, М -> _s/rech_<угол>.png (строка - эмоция)
a=${2:-0}; E=$1; n=$(echo "$E" | tr ',' '\n' | wc -l); i=0
bash look.sh rech_$a "$(seq -s, 0 $((n*5-1)))" "m=rech&e=$E&ug=$a&z=.36&cy=1.70&cz=.04" 420 420 5 2>&1 | grep -io "error.*\|ошибок.*" | cut -c1-300
