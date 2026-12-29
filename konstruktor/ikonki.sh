# картинки вещей, причёсок и готовых героев для страницы: bash konstruktor/ikonki.sh -> _s/ikonki.webp и _s/ikonki.json (в три окна)
cd "$(dirname "$0")"; mkdir -p _s; N=$(node -e "import('./nabory.js').then(m=>console.log(m.IKONKI.length))"); K=$(((N+2)/3))
for t in 0 1 2; do F=$(node -e "const[a,k,n]=process.argv.slice(1).map(Number);console.log([...Array(k).keys()].map(i=>a*k+i).filter(i=>i<n).join())" $t $K $N); (bash look.sh ik$t "set=ikonki&ug=20&p=vniz&bg=%23e9edf5&lw=1.6" 264 264 8 "$F" | grep -v 404 | cut -c1-200) & done; wait
node -e "import('./nabory.js').then(m=>require('fs').writeFileSync('_s/ikonki.json',JSON.stringify(m.IKONKI.map(i=>i._n))))" 2>/dev/null || node --input-type=module -e "import {IKONKI} from './nabory.js';import fs from 'node:fs';fs.writeFileSync('_s/ikonki.json',JSON.stringify(IKONKI.map(i=>i._n)))"
python -X utf8 - <<'P'
import glob,json; from PIL import Image
N=json.load(open('_s/ikonki.json',encoding='utf8')); f=[x for t in range(3) for x in sorted(glob.glob(f'_s/ik{t}/*.png'))]; assert len(f)==len(N),(len(f),len(N)); W=Image.new('RGB',(132*10,132*((len(f)+9)//10)),'#e9edf5')
for i,x in enumerate(f): W.paste(Image.open(x).convert('RGB').resize((132,132),Image.LANCZOS),(i%10*132,i//10*132))
W.save('_s/ikonki.webp',quality=86); W.save('_s/ikonki.png'); print('картинок',len(f),W.size)
P
