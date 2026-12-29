# bash gen.sh boy1 boy2 ... : эскизы через Codex по подписке; к каждому приложен лист героя hero.png как образец стиля
cd "$(dirname "$0")/emo"; D="$(pwd -W)"
one(){ T="Use the built-in image_gen tool directly. Do NOT write scripts, do NOT use API keys, curl, python or node, do NOT copy the file and do NOT run shell commands: just generate the image and print the full path of the generated file.
${NOTE:-The attached image is a STYLE REFERENCE ONLY (line, two-tone shading). Do NOT draw that character.}
Size: landscape 3:2, maximum quality.
Prompt for image_gen, use verbatim:

$(cat $1.txt)"
codex exec -m ${MODEL:-gpt-6.1-terra} --enable image_generation -C "$D" -s read-only --skip-git-repo-check -i ${REF:-hero.png} -- "$T" > $1.log 2>&1 < /dev/null; P=$(grep -oE '[A-Za-z]:\\[^"`]*generated_images\\[^"`]+\.png' $1.log | tail -1); [ -n "$P" ] && cp "$(cygpath -u "$P")" $1.png && echo "$1 готово" || { echo "$1 нет картинки"; tail -4 $1.log | cut -c1-300; return 1; }; }
p=(); for k in "$@"; do one $k & p+=($!); done; e=0; for q in "${p[@]}"; do wait $q || e=1; done; exit $e
