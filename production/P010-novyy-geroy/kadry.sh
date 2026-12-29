# оба набора кадров и сверка с листом: _s/sr0.png без волос, _s/sr.png с волосами
cd "$(dirname "$0")"; PY="${PY:-python} -X utf8"
(bash look.sh l0 "0,1,2,3" "hair=0" 640 760 4 | tail -2) & (sleep .3; bash look.sh l1 "0,1,2,3" "" 640 760 4 | tail -2) & wait; $PY sravni.py refs/k1b.png _s/l0.png _s/sr0.png & $PY sravni.py refs/k1.png _s/l1.png _s/sr.png; wait
