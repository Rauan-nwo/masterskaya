# Вещи на голове (наушники, очки, кепка): части-поверхности -> veshi.bin рядом с головой. Подключает файл героя veshi_geroya.py; в lico_pravki.json нужно "вещи":true.
# from veshi import *; sobrat('veshi.bin',[dict(f=поле(P),lo=[..],hi=[..],h=.0016,cel=6000,cvet='#26262b',ten='#141418'), ...])   Размеры в метрах: макушка y=1.900, подбородок 1.614, лицо смотрит в +z, лево зрителя - минус x.
import sys,os,json; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../telo')); from pole import *
def lin(c): c=np.array([int(c[i:i+2],16) for i in (1,3,5)])/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def zerkalo(f): return lambda P:f(np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1))
def trubka(P,r,m=8): # тонкая круглая нить вдоль точек P; r - толщина в каждой точке (цепочка: r волной)
    P=np.asarray(P,float); r=np.broadcast_to(r,len(P)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); a=np.cross(T,[0,1.,0]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(T,a); t=np.arange(m)/m*2*np.pi; N=(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None]); V=P[:,None]+N*r[:,None,None]
    i=(np.arange(len(P)-1)[:,None]*m+np.arange(m)[None]).ravel(); j=(np.arange(len(P)-1)[:,None]*m+(np.arange(m)[None]+1)%m).ravel(); I=np.concatenate([np.stack([i,j,j+m],1),np.stack([i,j+m,i+m],1)]); V,N=V.reshape(-1,3),N.reshape(-1,3); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); return V,N,I if (f*N[I[:,0]]).sum()>0 else I[:,::-1]
def sobrat(put,chasti): # часть с "sheya":1 держится за шею, а не за голову (цепочка, шарф)
    PP,NN,CC,DD,II=[],[],[],[],[]; n=0; chasti=sorted(chasti,key=lambda c:-c.get('sheya',0)); sh=0
    for c in chasti:
        V,N,T=c['setka'] if 'setka' in c else setka(c['f'],c['lo'],c['hi'],c.get('h',.0016),c.get('cel'))
        PP.append(V);NN.append(N);CC.append(np.tile(lin(c['cvet']),(len(V),1)));DD.append(np.tile(lin(c['ten']),(len(V),1)));II.append(np.asarray(T)+n);n+=len(V);sh+=len(V)*bool(c.get('sheya')); print(c.get('imya','часть'),'точек',len(V),'x',V[:,0].min().round(3),V[:,0].max().round(3),'y',V[:,1].min().round(3),V[:,1].max().round(3),'z',V[:,2].min().round(3),V[:,2].max().round(3))
    ch=[(k,np.concatenate(a).astype(t).tobytes()) for k,a,t in (('P',PP,'<f4'),('N',NN,'<f4'),('C',CC,'<f4'),('D',DD,'<f4'),('I',II,'<u4'))]; hd={'ch':{},'sheya':sh}; off=0
    for k,b in ch: hd['ch'][k]=[off,len(b)]; off+=len(b)
    h=json.dumps(hd).encode(); h+=b' '*((-len(h))%4)
    with open(put,'wb') as fo: fo.write(np.uint32(len(h)).tobytes()+h); [fo.write(b) for _,b in ch]
    print('вещи: частей',len(chasti),'точек',n,'треугольников',sum(len(i) for i in II))
