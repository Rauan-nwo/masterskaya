# Брови с листов эмоций: центр и толщина брови на коже справа -> сдвиги B (внутр., внешн., дуга, толщина) относительно кривых lico.json
# python -X utf8 brovi.py listy_emo.json lico.json rot.json _s/brovi.png
import sys,json; import numpy as np; from PIL import Image,ImageDraw
C=json.load(open(sys.argv[1],encoding='utf8')); L_=json.load(open(sys.argv[2],encoding='utf8')); L=L_['кривые']; BX=L_.get('лицо',{}).get('бровь_x'); R=json.load(open(sys.argv[3],encoding='utf8'))['глаза']
HH=C['высота']; g0,g1,gy=C.get('глаз',[.078,.305,0]); MX=lambda q:g0+(q-.078)*(g1-g0)/.227 if 'глаз' in C else q; EX=lambda x:x if not BX else .078+(BX[0]+(x-.054)*(BX[1]-BX[0])/.24-g0)*.227/(g1-g0); MX=(lambda f:lambda x:f(EX(x)))(MX); cv=lambda k,x:np.interp(x,[p[0]/1000 for p in L[k]],[p[1]/1000 for p in L[k]]); pic=[]; IT={}
for nm in list(C['рты'])[:12] if 'глаза' not in C else [n for n in R if n!='x']:
    f,r=C['рты'][nm]; I=Image.open(C['папка']+'/'+f).convert('RGB'); A=np.asarray(I).astype(float); y0=C['верх']+r*C['ряд']; D=A.sum(2)<330; X=np.linspace(.10,.285,64); P=[]
    for x in X:
        px=round(C['ось']+MX(x)*HH); d0=np.interp(EX(x),np.linspace(*R['x'],39),R[nm][0]); yb=round(y0+(cv('ресницы',EX(x))+d0-.004-gy)*HH); yt=round(y0+(.345-gy)*HH); c=D[yt:yb,px]; e=np.flatnonzero(np.diff(np.r_[0,c.astype(int),0])); runs=[(a,b) for a,b in zip(e[::2],e[1::2]) if a>0 and .0095<=(b-a)/HH<=.055]
        if runs: a,b=runs[-1]; P.append((x,(yt+(a+b)/2-y0)/HH+gy,(b-a)/HH))
    P=np.array(P) if P else np.zeros((0,3)); B=[0,0,0,1]
    if len(P)>8:
        for _ in range(4):
            u=np.clip((P[:,0]-.054)/.240,0,1); bm=(cv('бровь_верх',P[:,0])+cv('бровь_низ',P[:,0]))/2; M=np.c_[1-u,u,-np.sin(np.pi*u)]; s,*_=np.linalg.lstsq(np.r_[M,[[.02,0,0],[0,.02,0],[0,0,.25]]],np.r_[P[:,1]-bm,0,0,0],rcond=None); e=np.abs(M@s-(P[:,1]-bm)); k=e<max(.006,2.2*np.median(e)); 
            if k.all(): break
            P=P[k]
        bh=(cv('бровь_низ',P[:,0])-cv('бровь_верх',P[:,0])); B=[*np.round(s,4),round(float(np.median(P[:,2]/bh)),2)]
    IT[nm]=(B,len(P),float(np.median(e)) if len(P)>8 else 9.); print(nm,'B',B,'точек',len(P),'ошибка',round(float(np.median(e)),4) if len(P)>8 else '-')
    J=I.crop((round(C['ось']+MX(-.02)*HH),round(y0+(.33-gy)*HH),round(C['ось']+MX(.33)*HH),round(y0+(.62-gy)*HH))).resize((560,464),3); d=ImageDraw.Draw(J); to=lambda x,y:((x+.02)/.35*560,(y-.33)/.29*464)
    xs=np.linspace(.054,.294,60); u=(xs-.054)/.24; dy=B[0]*(1-u)+B[1]*u-B[2]*np.sin(np.pi*u); m=(cv('бровь_верх',xs)+cv('бровь_низ',xs))/2+dy; h=(cv('бровь_низ',xs)-cv('бровь_верх',xs))/2*B[3]; d.line([to(*q) for q in zip(xs,m-h)],fill=(255,0,0),width=2); d.line([to(*q) for q in zip(xs,m+h)],fill=(255,0,0),width=2); [d.ellipse((*[v-2 for v in to(x,y)],*[v+2 for v in to(x,y)]),fill=(0,200,0)) for x,y,_ in P]; d.text((8,8),nm,fill=(200,0,200)); pic.append(J)
if '--pishi' in sys.argv: # брови в lico.json: сдвиг от спокойного лица этого же листа; где бровь не разобралась - остаётся образец
    F=json.load(open(sys.argv[2],encoding='utf8')); z=IT.get('спокойно',([0,0,0,1],99,0))[0]; E=F.setdefault('эмоции',{}); ne=[]
    for nm,(B,n,e) in IT.items():
        if nm!='спокойно' and n>=20 and e<=.002: E.setdefault(nm,{})['B']=[round(float(B[i]-z[i]),4) for i in range(3)]+[round(float(B[3]/z[3]),2)]
        elif nm!='спокойно': E.get(nm,{}).pop('B',None); ne.append(nm)
    open(sys.argv[2],'w',encoding='utf8',newline='\n').write(json.dumps(F,ensure_ascii=False)+'\n'); print('брови записаны; от образца остались:',ne)
W=Image.new('RGB',(560*4,464*3)); [W.paste(j,(i%4*560,i//4*464)) for i,j in enumerate(pic[:12])]; W.save(sys.argv[4])
