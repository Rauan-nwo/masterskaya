# Сверка тела с листом: python -X utf8 sverka.py <папка героя> <снимок 4 видов по 480x1024> -> накладка и таблица расхождений в мм
# Лист, середины видов и полосы записаны в <папка героя>/telo/merki.py
import sys,os,numpy as np; from PIL import Image
G,F=sys.argv[1:3]; sys.path.insert(0,os.path.join(G,'telo')); from merki import maska,S,LIST,CX,LIM,POLOSY
L=Image.open(G+'/refs/telo/'+LIST).convert('RGB'); R=Image.open(F).convert('RGB'); ML=maska(G+'/refs/telo/'+LIST); a=np.asarray(R).astype(int); MR=np.abs(a-a[2,2]).max(-1)>14; out=Image.new('RGB',(1920,2048),'white')
for i,c in enumerate(CX):
    x0=int(round(c-240)); l=L.crop((x0,0,x0+480,1024)); r=R.crop((i*480,0,i*480+480,1024)); out.paste(Image.blend(l,r,.5),(i*480,0)); m=np.zeros((1024,480),bool); a0=max(0,x0); m[:,a0-x0:min(ML.shape[1],x0+480)-x0]=ML[:,a0:min(ML.shape[1],x0+480)]
    lim=LIM[i]; q=np.arange(480)+x0; m[:,(q<lim[0])|(q>lim[1])]=0; n=MR[:,i*480:i*480+480]; d=np.full((1024,480,3),255,np.uint8); d[m&n]=(205,205,205); d[m&~n]=(230,60,60); d[n&~m]=(60,90,230); out.paste(Image.fromarray(d),(i*480,1024))
    e=[]
    for y0,y1,nm in POLOSY:
        k=[]
        for y in range(y0,y1,4):
            p,t=np.where(m[y])[0],np.where(n[y])[0]
            if len(p) and len(t): k.append((t[0]-p[0],t[-1]-p[-1]))
        k=np.array(k)*S*1000; e.append(f"{nm} {k[:,0].mean():+.0f}/{k[:,1].mean():+.0f}")
    print(['спереди','вполоборота','сбоку','сзади'][i],'| лев/прав край, мм:',', '.join(e),'| совпало',round((m&n).sum()/(m|n).sum(),3))
out.save(F.replace('.png','_sv.png'))
