# bash telo/vidy.sh - крупные планы разом: грудь, пояс, ботинки, кисти -> _s/k1..k4.png
cd "$(dirname "$0")/.."
(bash look.sh k1 "0,1,2" "m=telo&ug=0,40,180&z=2.7&cy=1.28&lw=2" 700 760 3 | tail -1) & (sleep .3; bash look.sh k2 "0,1,2" "m=telo&ug=25,90,215&z=4.5&cy=1.02&lw=2" 700 700 3 | tail -1) &
(sleep .6; bash look.sh k3 "0,1,2,3" "m=telo&ug=20,90,180,-60&z=5.5&cy=.14&lw=2" 640 560 4 | tail -1) & (sleep .9; bash look.sh k4 "0,1,2,3,4,5" "m=telo&p=pokoy,kulak&ug=60,240,0&na=LeftHand&cx=.06&cz=0&z=8&lw=2" 600 560 3 | tail -1) & wait
