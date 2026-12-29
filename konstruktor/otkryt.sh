# открыть ателье героев: bash konstruktor/otkryt.sh (страницы нет - сначала соберёт)
cd "$(dirname "$0")"; [ -f atelye.html ] || bash sborka.sh; start "" "$(cygpath -w "$PWD/atelye.html")" && echo открыто
