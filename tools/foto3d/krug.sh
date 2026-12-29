# Модель кругом на одном листе: bash krug.sh имя модель.glb [clay=1] [zoom=head]   -> _s/имя.png
cd "$(dirname "$0")"; n=$1; f=$2; shift 2; mkdir -p _m _s/$n; cp "$f" _m/$n.glb; rm -f _s/$n/*.png; q="f=_m/$n.glb"; for a in "$@"; do q="$q&$a"; done
node ../../three/record.mjs . _s/$n.mp4 --png _s/$n --list 0,1,2,3,4,5,6 --q "$q" --w 520 --h 560 && python -X utf8 -I - _s/$n <<'P'
import sys,glob; from PIL import Image
I=[Image.open(x).convert('RGB') for x in sorted(glob.glob(sys.argv[1]+'/*.png'))]; w,h=I[0].size; W=Image.new('RGB',(w*len(I),h))
for i,q in enumerate(I): W.paste(q,(i*w,0))
W.save(sys.argv[1]+'.png')
P
