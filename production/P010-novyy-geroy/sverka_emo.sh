# bash sverka_emo.sh имя эмоция,эмоция[,эмоция,эмоция] -> _s/имя_sr.png
n=$(echo "$2" | tr ',' '\n' | wc -l); bash look.sh $1 "$(seq -s, 0 $((n*3-1)))" "m=emo&e=$2&z=.383&cy=1.6955&cz=.07$3" 560 560 3 2>&1 | grep -i "error\|ошибок" | cut -c1-200; python -X utf8 sravni_emo.py $1 _s/$1_sr.png $2
