# Ходьба и бег для всех аниме-героев: bash tools/motion/pohodki.sh -> three/lib/hodba/{shag_m,shag_zh,beg,sprint}.json и таблица мерок (0! = всё в норме)
# Числа - поверх таблицы аниме-пилота (tools/motion/tablica.mjs). Смысл: sit - насколько таз ниже стойки, м; bounce - ход таза вверх-вниз; swing - плечо назад и вперёд, °; bend - локоть сзади и спереди;
# off - рука от бока: плечо, предплечье сзади, рядом, спереди (минус - к середине); curl - пальцы; tilt - таз вбок; wide - стопа от середины, м; lean - наклон таза, груди, головы
cd "$(dirname "$0")/../.."; O=three/lib/hodba; N="node tools/motion/tablica.mjs"
$N $O/shag_m.json Walk_Loop Stroll_Loop .3 '{"stay":0.575,"sit":0.012,"bounce":0.019,"ahead":0.425,"off":[13,12,8,-3],"curl":0.42,"tilt":2.0,"sway":0.018,"wide":0.066,"lean":[2,2,0.5],"swing":[-24,18],"bend":[12,32],"knee":[0.36,60]}' &
$N $O/shag_zh.json Walk_Loop Stroll_Loop .3 '{"stay":0.575,"sit":0.010,"bounce":0.018,"ahead":0.418,"off":[12,13,9,-7],"curl":0.34,"tilt":4.0,"sway":0.024,"wide":0.045,"twist":[7.5,8.5],"lean":[1,0.5,0.5],"swing":[-24,16],"bend":[12,34]}' &
$N $O/beg.json Jog_Loop Trot_Loop .3 '{"speed":3.6,"stay":0.27,"curl":0.60,"bend":[80,106],"off":[17,15,6,-5],"swing":[-50,20]}' &
$N $O/sprint.json Sprint_Loop '{"curl":0.66,"bend":[82,112],"off":[16,14,4,-6]}' &
wait; python -X utf8 tools/motion/pohodka.py $O/shag_m.json $O/shag_zh.json $O/beg.json $O/sprint.json
