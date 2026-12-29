# Сшить части гардероба и запас голов в маленькие файлы для конструктора: python -X utf8 tools/garderob/sshit.py -> konstruktor/zapas/*.bin
# Числа сжаты: точка 16 бит (шаг 0,03 мм), нормаль 16 бит, вес 8 бит. Читает three/lib/zapas.js
import sys,os,glob,json; import numpy as np
KOR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'); OUT=os.path.join(KOR,'konstruktor/zapas'); os.makedirs(OUT,exist_ok=True)
def pisat(f,h,ch): # заголовок и числа подряд
    b=bytearray(); h['ch']={}
    for k,(a,tip,mn,sh) in ch.items(): h['ch'][k]=[len(b),int(a.size),tip,mn,sh]; b+=a.tobytes(); b+=b'\0'*(-len(b)%4)
    j=json.dumps(h,ensure_ascii=False).encode(); j+=b' '*(-(4+len(j))%4); open(os.path.join(OUT,f),'wb').write(np.uint32(len(j)).tobytes()+j+bytes(b)); print(f,round((len(b)+len(j))/1e6,1),'МБ')
def q16(a,mn=None,mx=None): a=np.asarray(a,'f8').ravel(); mn=float(a.min()) if mn is None else mn; mx=float(a.max()) if mx is None else mx; sh=(mx-mn)/65535 or 1e-9; return np.round((np.clip(a,mn,mx)-mn)/sh).astype('<u2'),'q16',mn,sh
def syr(a,t): return np.asarray(a).astype(t).ravel(),{'<u4':'u32','<u2':'u16','u1':'u8','<f4':'f32'}[t],0,1
def garderob():
    H=dict(chasti=[]); A={k:[] for k in 'P N B SI SW I'.split()}; v=i=0; b=open(os.path.join(KOR,'production/P010-novyy-geroy/telo.bin'),'rb').read(); n=int(np.frombuffer(b[:4],'<u4')[0]); h=json.loads(b[4:4+n]); KR=[]
    for f in sorted(glob.glob(os.path.join(KOR,'tools/garderob/chasti/*.npz'))):
        D=np.load(f); kr=str(D['kr']); KR.append(kr) if kr not in KR else 0; im=os.path.basename(f)[:-4]; H['chasti'].append([im,kr,v,len(D['V']),i,D['T'].size,round(float(D['ln']),2)]); assert len(D['V'])<65536
        for k,a in zip(A,(D['V'],D['N'],D['B'],D['SI'],np.round(D['SW']*255),D['T'])): A[k].append(np.asarray(a).ravel())
        v+=len(D['V']); i+=D['T'].size
    c={k:np.concatenate(x) for k,x in A.items()}; H.update({k:h[k] for k in ('kosti','pol','kach','kachn','golova','ruka','sumka','chas')},kraski=KR,nv=v)
    pisat('garderob.bin',H,dict(P=q16(c['P']),N=q16(c['N'],-1,1),B=q16(c['B'],-.012,.02),SI=syr(c['SI'],'u1'),SW=syr(c['SW'],'u1'),I=syr(c['I'],'<u2'))); print('частей',len(H['chasti']),'точек',v,'треугольников',i//3)
# ---------- головы: лицо, причёска, уши, наушники - отдельно, чтобы любую причёску надеть на любое лицо
LICA={'1':'P010-novyy-geroy','2':'P011-kurer'}; PRICH={'каре':'P010-novyy-geroy','лохматая':'P011-kurer','ёжик':'P012-naushniki'}
VOL=('уши','тень_от_волос','вырез_волос','вихры','ворот_гладкий') # что в lico.json относится к причёске, а не к лицу
def chit(p): b=open(p,'rb').read(); n=int(np.frombuffer(b[:4],'<u4')[0]); h=json.loads(b[4:4+n]); return h,lambda k,t='<f4':np.frombuffer(b,t,h['ch'][k][1]//np.dtype(t).itemsize,4+n+h['ch'][k][0])
def i16(a): a=np.asarray(a,'f8').ravel(); sh=(np.abs(a).max() or 1e-9)/32767; return np.round(a/sh).astype('<i2'),'i16',0,sh # ноль остаётся ровно нулём
def karta(P,na=96,ny=56): # расстояние от середины головы до кожи по направлениям: насколько подвинуть чужую причёску
    C=np.array([0,1.735,-.010]); q=P-C; r=np.linalg.norm(q,axis=1); a=np.arctan2(q[:,0],q[:,2]); e=np.arcsin(q[:,1]/r); A=(np.arange(na)+.5)/na*2*np.pi-np.pi; E=np.linspace(-1.05,np.pi/2,ny); M=np.zeros((ny,na))
    from scipy.spatial import cKDTree
    d=np.stack([np.cos(E)[:,None]*np.sin(A),np.sin(E)[:,None]*np.ones(na),np.cos(E)[:,None]*np.cos(A)],-1).reshape(-1,3); t=cKDTree(q/r[:,None]); D,I=t.query(d,k=6); w=1/(D+.004); R=r[I]; return ((R*w).sum(1)/w.sum(1)).reshape(ny,na)
def zapasGolov():
    for k,g in LICA.items():
        d=os.path.join(KOR,'production',g); L=json.load(open(d+'/lico.json',encoding='utf8')); hg,G=chit(d+'/golova.bin'); hu,U=chit(d+'/uho.bin'); P=G('P').reshape(-1,3); L={q:v for q,v in L.items() if q not in VOL}; h={q:v for q,v in hg.items() if q!='ch'}; h['names']=[]
        ch={'g.P':q16(P),'g.I':syr(G('I','<u4'),'<u2'),'g.T':syr(G('T'),'<f4'),'g.side':syr(G('side'),'<f4'),'g.mp':syr(G('mp','<u4'),'<u2'),'g.jaw':i16(G('jaw')),'g.n0':i16(G('n0')),'g.J':syr(G('J','<u4'),'u1'),'g.W':syr(G('W'),'<f4'),'g.Z':syr(G('Z'),'<f4'),'g.png':syr(G('png','u1'),'u1'),
            'u.P':q16(U('P')),'u.N':i16(U('N')),'u.U':q16(U('U')),'u.I':syr(U('I','<u4'),'<u2'),'u.png':syr(U('png','u1'),'u1'),'karta':syr(karta(P[P[:,1]>1.60]),'<f4')}
        pisat(f'lico_{k}.bin',dict(lico=L,rot=json.load(open(d+'/rot.json',encoding='utf8')),golova=h),ch)
    for i,(k,g) in enumerate(PRICH.items()):
        d=os.path.join(KOR,'production',g); L=json.load(open(d+'/lico.json',encoding='utf8')); hv,G=chit(d+'/volosy.bin'); K=G('K').reshape(-1,2); I=G('I','<u4').reshape(-1,3); I=I[(K[I,0]<2.5).all(1)]; u,ix=np.unique(I,return_inverse=True); ix=ix.reshape(-1); nm={c:G(c).reshape(-1,3)[u] for c in ('P','N','S','S2')}; gh,GG=chit(d+'/golova.bin'); GP=GG('P').reshape(-1,3)
        pisat(f'volosy_{i+1}.bin',dict(imya=k,lico={q:L[q] for q in VOL if q in L},chyolka={q:L['кривые'][q] for q in ('чёлка_п','чёлка_л')},cveta={q:v for q,v in L.get('цвета',{}).items() if q in ('волосы','тень_волос','блик','прядь','тень_пряди')}),{'P':q16(nm['P']),'N':i16(nm['N']),'S':i16(nm['S']),'S2':i16(nm['S2']),'K':syr(K[u],'<f4'),'I':syr(ix,'<u4'),'png':syr(G('png','u1'),'u1'),'karta':syr(karta(GP[GP[:,1]>1.60]),'<f4')})
    d=os.path.join(KOR,'production/P012-naushniki'); h,G=chit(d+'/veshi.bin'); C=np.round(np.c_[G('C').reshape(-1,3),G('D').reshape(-1,3)],4); pal,ip=np.unique(C,axis=0,return_inverse=True); gh,GG=chit(d+'/golova.bin'); GP=GG('P').reshape(-1,3); assert len(pal)<256
    pisat('naushniki.bin',dict(sheya=h.get('sheya',0),palitra=pal.tolist()),{'P':q16(G('P')),'N':i16(G('N')),'C':syr(ip,'u1'),'I':syr(G('I','<u4'),'<u4'),'karta':syr(karta(GP[GP[:,1]>1.60]),'<f4')})
if __name__=='__main__':
    if 'odezhda' in sys.argv or len(sys.argv)<2: garderob()
    if 'golovy' in sys.argv or len(sys.argv)<2: zapasGolov()
