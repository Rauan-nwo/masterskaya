# bash krupno_emo.sh "эмоция,..." ["&lip=...&bl=..."] - глаза спереди (gz), рты вполоборота (rt) и сбоку (rb) крупно
E=$1; n=$(echo "$E" | tr ',' '\n' | wc -l); s(){ seq -s, $1 3 $((n*3-1)); }
bash look.sh gz "$(s 0)" "m=emo&e=$E&z=.16&cy=1.752&cz=.07$2" 1000 420 2 2>&1 | grep -io "error.*\|ошибок.*" | cut -c1-300
bash look.sh rt "$(s 1)" "m=emo&e=$E&z=.17&cy=1.655&cz=.075$2" 700 600 3 2>&1 | grep -io "error.*\|ошибок.*" | cut -c1-300
bash look.sh rb "$(s 2)" "m=emo&e=$E&z=.17&cy=1.655&cz=.085$2" 700 600 3 2>&1 | grep -io "error.*\|ошибок.*" | cut -c1-300
