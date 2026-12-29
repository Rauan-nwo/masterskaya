# страница конструктора одним файлом: bash konstruktor/sborka.sh -> konstruktor/atelye.html (открывается двойным щелчком). Картинки вещей - bash konstruktor/ikonki.sh
cd "$(dirname "$0")"; mkdir -p _s; [ -f _s/ikonki.webp ] || bash ikonki.sh; node sborka.mjs
