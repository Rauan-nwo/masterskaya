# Поправить голову по контурам правилом (живой 0 ... аниме 1). python -X utf8 dostroit.py kontur.npz merki.json zakon.npz ползунок|авто:точная.npz out.npz
import sys,json,numpy as np
sys.argv,A=[sys.argv[0],'_s/ucheba'],sys.argv; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import zakon as Z
R=np.load(A[1])['R']; R=(R+R[:,Z.mir])/2; m=json.load(open(A[2],encoding='utf8')); q=np.load(A[3]); s=A[4]
if s[:4]=='авто': t=np.load(s[5:])['R']; s=Z.polzunok(R,m,q['zhivoe'],q['anime'],Z.glub((t+t[:,Z.mir])/2,m))
s=float(s); np.savez(A[5],R=Z.popravka(R,m,q['zhivoe'],q['anime'],s)); print('ползунок',round(s,2))
