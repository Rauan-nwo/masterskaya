H="$(cd "$(dirname "$0")" && pwd -W)"; rm -f $H/res.txt; cat > $H/cmd.tmp; mv $H/cmd.tmp $H/cmd.js
for i in $(seq 1 ${1:-110}); do [ -f $H/res.txt ] && { sleep .1; cut -c1-6000 $H/res.txt; exit; }; sleep .5; done; echo "нет ответа"; tail -3 $H/serve.log
