# несколько листов сразу: bash konstruktor/para.sh "имя|запрос|ширина|высота|столбцов" ... (не больше трёх браузеров разом)
cd "$(dirname "$0")"; n=0; for a in "$@"; do IFS='|' read -r i q w h c <<<"$a"; (bash look.sh "$i" "$q" "${w:-300}" "${h:-520}" "${c:-8}" 2>&1 | grep -v 404 | cut -c1-400) & n=$((n+1)); [ $((n%3)) = 0 ] && wait; done; wait
