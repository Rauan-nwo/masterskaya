# Листы рисунков через ChatGPT (Codex, по подписке, без доплаты). Общее для всех героев.
# REF="a.png,b.png" NOTE="что на приложенных картинках" bash tools/listy/gen.sh <папка с *.txt> имя1 имя2 ... -> имя1.png рядом с имя1.txt
# Готовая картинка не перерисовывается: чтобы сделать заново, убрать png. Несколько имён идут одновременно, по 2-5 минут.
cd "$1" || exit 1; shift; D="$(pwd -W)"; IM=(); IFS=',' read -ra RR <<< "$REF"; for r in "${RR[@]}"; do [ -f "$r" ] || { echo "нет образца $r"; exit 1; }; IM+=(-i "$r"); done
one(){ [ -f $1.png ] && { echo "$1 уже есть"; return 0; }; T="Use the built-in image_gen tool directly. Do NOT write scripts, do NOT use API keys, curl, python or node, do NOT copy the file and do NOT run shell commands: just generate the image and print the full path of the generated file.
$NOTE
Size: ${SIZE:-landscape 3:2}, maximum quality.
Prompt for image_gen, use verbatim:

$(cat $1.txt)"
codex exec -m ${MODEL:-gpt-6.1-terra} --enable image_generation -C "$D" -s read-only --skip-git-repo-check "${IM[@]}" -- "$T" > $1.log 2>&1 < /dev/null; P=$(grep -oE '[A-Za-z]:\\[^"`]*generated_images\\[^"`]+\.png' $1.log | tail -1); [ -n "$P" ] && cp "$(cygpath -u "$P")" $1.png && echo "$1 готово" || { echo "$1 нет картинки"; tail -4 $1.log | cut -c1-300; return 1; }; }
p=(); for k in "$@"; do one $k & p+=($!); done; e=0; for q in "${p[@]}"; do wait $q || e=1; done; exit $e
