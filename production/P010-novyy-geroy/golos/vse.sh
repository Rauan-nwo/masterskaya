# все шаги после озвучки сразу для трёх голосов: из golos/: bash vse.sh Вера Кира Кассандра
cd "$(dirname "$0")"; for v in "$@"; do (python -X utf8 say.py $v && python -X utf8 mix.py $v) & done; wait
