# Лист рисунков (голова без волос: спереди, вполоборота, сбоку, сзади) -> контуры для po_konturam.py. python -X utf8 list_v_maski.py mery.json куда
# mery.json: list - картинка; vidy: {имя:{x:[от,до], verh, podb - строки макушки и подбородка, vorot - где начинается воротник, uho:[[строка от, строка до],...] - где из контура торчит ухо, os - строка середины черепа}}
import sys,os,json,numpy as np
from PIL import Image; from scipy.ndimage import binary_erosion,binary_fill_holes,label
C=np.array([0,1.735,.010]); S,H=.17,640; HH,TOP=.286,1.900; UP=4; TUSH=1.3 # линия туши лежит снаружи формы: столько пикселей снимаем
def kraya(v,im,bg):
    x0,x1=v['x']; q=Image.fromarray(im[:,x0:x1]).resize(((x1-x0)*UP,im.shape[0]*UP),Image.BICUBIC); m=np.abs(np.asarray(q).astype(int)-bg).max(2)>40; m=binary_fill_holes(m); l,n=label(m); m=l==(1+np.argmax(np.bincount(l.ravel())[1:])); m=binary_erosion(m,iterations=round(TUSH*UP))
    y=(np.arange(len(m))+.5)/UP; ok=m.any(1); L=np.where(ok,m.argmax(1),np.nan)/UP+x0; R=np.where(ok,m.shape[1]-m[:,::-1].argmax(1),np.nan)/UP+x0; vv=v['vorot'] if isinstance(v['vorot'],list) else [v['vorot']]*2 # воротник слева и справа бывает на разной высоте
    for E,vo in zip((L,R),vv): f=(y>vo-16)&(y<vo-3); lo=y>=vo-3; E[lo]=np.polyval(np.polyfit(y[f],E[f],1),y[lo]) # под воротником шея идёт дальше так же
    for a,b,st in v.get('uho',[]): # вместо уха - плавный мост между краями головы
        E=L if st=='L' else R; z=(y>a)&(y<b); n=((y>a-14)&(y<=a))|((y>=b)&(y<b+14)); E[z]=np.polyval(np.polyfit(y[n],E[n],3),y[z])
    v['m']=m; return y,L,R
def k_metram(v,y,L,R,os_,z0): k=HH/(v['podb']-v['verh']); return TOP-(y-v['verh'])*k,(L-os_)*k+z0,(R-os_)*k+z0
def maska(Y,a,b): # левый и правый край в метрах картинки -> 640x640
    yy=C[1]+S-(np.arange(H)+.5)/H*2*S; i=np.argsort(Y); g=np.isfinite(a[i])&np.isfinite(b[i]); A=np.interp(yy,Y[i][g],a[i][g],left=np.nan,right=np.nan); B=np.interp(yy,Y[i][g],b[i][g],left=np.nan,right=np.nan); xx=-S+(np.arange(H)+.5)/H*2*S; return (xx[None]>A[:,None])&(xx[None]<B[:,None])
def vidy(mery):
    J=json.load(open(mery,encoding='utf8')); im=np.asarray(Image.open(os.path.join(os.path.dirname(mery),J['list'])).convert('RGB')); bg=np.median(im[:60].reshape(-1,3),0).astype(int); return J,im,{n:kraya(v,im,bg) for n,v in J['vidy'].items()}
if __name__=='__main__':
    J,im,E=vidy(sys.argv[1]); out=sys.argv[2]; os.makedirs(out,exist_ok=True); V=J['vidy']; zm=J.get('os_z',.0085); save=lambda n,m:Image.fromarray((m*255).astype('u1')).save(f'{out}/{n}.png')
    y,L,R=E['pered']; Y,a,b=k_metram(V['pered'],y,L,R,0,0); w=(b-a)/2; Y0,w0=Y,w; save('0001',maska(Y,-w,w)) # спереди: каждая строка по своей середине
    y,L,R=E['bok']; v=V['bok']; r=(y>v['os']-8)&(y<v['os']+8); mid=np.nanmean((L[r]+R[r])/2); Y,a,b=k_metram(v,y,L,R,mid,0); z1,z2=-b+zm,-a+zm # лицо смотрит влево: влево = вперёд
    # сбоку берём сам контур, а не крайние точки строк: иначе низ челюсти заливается до уровня подбородка
    m=v['m']; k=HH/(v['podb']-v['verh']); yy=C[1]+S-(np.arange(H)+.5)/H*2*S; xx=-S+(np.arange(H)+.5)/H*2*S; row=((TOP-yy)/k+v['verh'])*UP; col=((xx-C[2]+zm)/k+mid-v['x'][0])*UP
    i=np.clip(row.round().astype(int),0,len(m)-1); j_=np.clip(col.round().astype(int),0,m.shape[1]-1); full=m[i][:,j_]&((col>=0)&(col<m.shape[1]))[None]; ext=maska(Y,C[2]-z2,C[2]-z1); vL,vR=v['vorot'] if isinstance(v['vorot'],list) else [v['vorot']]*2; ry=row/UP; bok=np.where((ry>max(vL,vR)-3)[:,None],ext,full); mz=(ry>vR-3)&(ry<=vL-3); bok[mz]=np.where((col/UP+v['x'][0]>mid)[None],ext[mz],full[mz]); save('0002',bok); save('0003',bok[:,::-1]); print('сбоку: длина черепа мм',round(float(np.nanmax((b-a)[r]))*1000,1),'спереди: ширина мм',round(float(np.nanmax(w[(Y>1.78)]))*2000,1))
    vi=[[0,0],[90,0],[270,0]]
    if 'chelyust' in V['pered']: # линия челюсти поверх шеи: [полуширина, высота] в тысячных высоты головы
        q=np.array(V['pered']['chelyust'])/1000; Yq,wq=TOP-q[:,1]*HH,q[:,0]*HH; lo=Y0<Yq.max(); w2=np.where(lo,np.interp(Y0,Yq[::-1],wq[::-1],left=-1),w0); save('chelyust',maska(Y0,-w2,w2))
    if 'ugol' in V.get('pol',{}): # вполоборота: только дальний край лица; сдвиг - по кончику носа, угол - по расстоянию между зрачками
        v=V['pol']; a_=np.radians(v['ugol']); k=HH/(v['podb']-v['verh']); y,L,R=E['pol']; Y=TOP-(y-v['verh'])*k; z_nos=C[2]-np.nanmin((C[2]-z2)[(y>V['bok']['verh']+.608*(V['bok']['podb']-V['bok']['verh']))&(y<V['bok']['verh']+.797*(V['bok']['podb']-V['bok']['verh']))]); X=(L-v['nos'])*k-(z_nos-C[2])*np.sin(a_); X=np.where(Y<1.620,-S,X); a1=maska(Y,X,np.full_like(X,S)); a1[(C[1]+S-(np.arange(H)+.5)/H*2*S)<1.620]=True; n=len(vi); save(f'{n+1:04d}',a1); save(f'{n+2:04d}',a1[:,::-1]); vi+=[[v['ugol'],0],[360-v['ugol'],0]]; print('кончик носа вперёд, мм',round(z_nos*1000,1))
    np.savez(f'{out}/kraya.npz',**{n:np.stack(k_metram(V[n],*E[n],0,0)) for n in E}); json.dump(dict(S=S,C=C.tolist(),VI=vi),open(f'{out}/kam.json','w'))
