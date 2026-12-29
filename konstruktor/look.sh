# bash konstruktor/look.sh имя "set=verh&ug=0,180" [ширина высота столбцов кадры] - лист проверки _s/имя.png
cd "$(dirname "$0")"; mkdir -p _s/$1; rm -f _s/$1/*.png; F=${6:-$(node -e "const u=new URLSearchParams(process.argv[1]);const n=k=>(u.get(k)||'').split(',').length;import('./nabory.js').then(m=>{const c=(u.get('z')?JSON.parse(u.get('z')):m.NABORY[u.get('set')||'pervyy']).length*(u.get('ug')?n('ug'):4)*n('p')*n('m');console.log([...Array(c).keys()].join())})" "$2")}
node ../three/record.mjs . _s/$1.mp4 --png _s/$1 --list $F --q "$2" --w ${3:-300} --h ${4:-520} | cut -c1-600
python -X utf8 - _s/$1 ${5:-8} <<'P'
import sys,glob; from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.png')); n=int(sys.argv[2]); I=[Image.open(x).convert('RGB') for x in f]; w,h=I[0].size; W=Image.new('RGB',(w*min(n,len(I)),h*((len(I)+n-1)//n)))
for i,q in enumerate(I): W.paste(q,(i%n*w,i//n*h))
W.save(sys.argv[1]+'.png'); print(sys.argv[1]+'.png',W.size)
P
