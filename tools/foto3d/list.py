# Сложить листы друг под другом: python -I list.py выход.png масштаб имя имя ...
import sys; from PIL import Image
o,k,n=sys.argv[1],float(sys.argv[2]),sys.argv[3:]; I=[Image.open(f'_s/{x}.png') for x in n]; W=Image.new('RGB',(I[0].width,sum(i.height for i in I))); y=0
for i in I: W.paste(i,(0,y)); y+=i.height
W.resize((int(W.width*k),int(W.height*k))).save(o)
