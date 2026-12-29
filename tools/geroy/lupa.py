# Кусок листа крупно с линейкой в пикселях листа: красная черта каждые 50, зелёная каждые 10. По ней глазами снимают точки (пряди, ухо, складки).
# python -X utf8 lupa.py <папка героя> refs/k1.png x0 y0 x1 y1 [увеличение 5] [имя] -> _s/lupa_<имя>.png
import sys,os; from PIL import Image,ImageDraw,ImageFont
G=sys.argv[1].rstrip('/')+'/'; x0,y0,x1,y1=map(int,sys.argv[3:7]); K=int(sys.argv[7]) if len(sys.argv)>7 else 5; N=sys.argv[8] if len(sys.argv)>8 else 'a'
B=Image.open(G+sys.argv[2]).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*K,(y1-y0)*K),3); D=ImageDraw.Draw(B,'RGBA'); F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
for a,b,o in ((x0,x1,0),(y0,y1,1)):
    for v in range(-(-a//10)*10,b,10):
        p=(v-a)*K; c=(255,0,0,150) if v%50==0 else (0,150,0,60); D.line((p,0,p,B.height) if o==0 else (0,p,B.width,p),fill=c)
        if v%50==0: D.text((p+2,1) if o==0 else (2,p+1),str(v),fill=(200,0,0,255),font=F)
os.makedirs(G+'_s',exist_ok=True); B.save(G+f'_s/lupa_{N}.png'); print(B.size)
