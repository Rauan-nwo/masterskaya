# Чем живая голова отличается от аниме: средние мерки в долях высоты головы. python -X utf8 pravila.py out.json (из папки, где _s/ucheba)
import sys,os,json,io,contextlib,numpy as np
out=sys.argv[1]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['x','_s/ucheba']
with contextlib.redirect_stdout(io.StringIO()): import zakon as Z
def one(n):
    R,_,m=Z.Z[n]; P=Z.C0+Z.D*R[...,None]; P=P.copy(); y=Z.canon(R,m); x=P[...,0]/Z.HH; z=P[...,2]/Z.HH; f=np.cos(Z.T)>.2; at=lambda X,V:float(z[f][np.argsort((np.abs(x[f])-X)**2+(y[f]-V)**2)[:12]].mean()); w=lambda v:float(2*np.abs(x[np.abs((Z.TOP-P[...,1])/Z.HH-v)<.012]).max()); top=(Z.TOP-P[...,1])/Z.HH<.5
    return dict(глаза=m['глаза'],низ_носа=m['низ_носа'],рот=m['рот'],крылья_носа=2*m['крыло'],ширина_рта=2*m['рот_пол'],глаз_глубже_переносицы=at(0,.5685)-at(.155,.5685),нос_над_щекой=at(0,.735)-at(.08,.735),ширина_черепа=w(.35),ширина_челюсти=w(.84),длина_черепа=float(z[top].max()-z[top].min()))
A={n:one(n) for n in Z.names}; g=lambda S,k:[A[n][k] for n in S]; o={}
print(f'{"":24s}  живой        аниме        твой герой')
for k in A['H']: l,a=g(Z.liv,k),g([n for n in Z.ani if n!='H'],k); o[k]=[round(float(v),3) for v in (np.mean(l),np.mean(a),A['H'][k])]; print(f'{k:24s} {np.mean(l):.3f} ±{np.std(l):.3f}  {np.mean(a):.3f} ±{np.std(a):.3f}  {A["H"][k]:.3f}')
json.dump(o,open(out,'w',encoding='utf8'),ensure_ascii=False); mean=lambda S:np.exp(np.mean([np.log(Z.Z[n][0]) for n in S],0)); np.savez('_s/srednie.npz',zhivoy=mean([n for n in Z.liv if n!='A']),anime=mean([n for n in Z.ani if n in 'EHK']))
