# bash look.sh имя "кадр,кадр" "m=...&a=90" [ширина высота столбцов] - кадры на одном листе
cd "$(dirname "$0")"; mkdir -p _s/$1; rm -f _s/$1/*.png; node ../../three/record.mjs . _s/$1.mp4 --png _s/$1 --list $2 --q "$3" --w ${4:-480} --h ${5:-480}
python -X utf8 - _s/$1 ${6:-6} <<'P'
import sys,glob; from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.png')); n=int(sys.argv[2]); I=[Image.open(x).convert('RGB') for x in f]; w,h=I[0].size; W=Image.new('RGB',(w*n,h*((len(I)+n-1)//n)))
for i,q in enumerate(I): W.paste(q,(i%n*w,i//n*h))
W.save(sys.argv[1]+'.png')
P
