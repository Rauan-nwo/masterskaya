# Тело героини по листам: python -X utf8 telo/telo.py <папка героя> [только,эти,части] -> telo.bin (точки, нормали, вид краски, кости и веса)
import sys,os,json,time; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools/telo')); from pole import *; from merki import *
from scipy.ndimage import map_coordinates
GER=sys.argv[1]; TOLKO=sys.argv[2].split(',') if len(sys.argv)>2 else None; NG=nogi(os.path.join(GER,'refs/telo')); X,Y,Z=[(lambda P,i=i:P[...,i]) for i in range(3)]
A3=lambda *a:np.array(a,float); zer=lambda P,m:P*A3(-1,1,1) if m else P
# ---------- тело и одежда: таблицы (высота, полуширина, вперёд, назад)
KUR=plavno([(1.10,.106,.119,-.066),(1.18,.1085,.120,-.068),(1.237,.108,.123,-.072),(1.2805,.108,.130,-.080),(1.3245,.111,.127,-.0885),(1.3456,.1115,.115,-.0905),(1.3636,.1115,.099,-.0910),(1.389,.110,.077,-.0885),(1.4107,.102,.061,-.083),(1.4324,.082,.054,-.076),(1.454,.062,.042,-.070),(1.476,.049,.034,-.064)])
TOP_=plavno([(1.04,.112,.108,-.044),(1.085,.1115,.108,-.044),(1.105,.109,.1065,-.043),(1.1286,.100,.104,-.041),(1.15,.0915,.103,-.040),(1.172,.0868,.103,-.041),(1.20,.087,.105,-.045),(1.24,.091,.107,-.052)])
RUK=plavno([(-.03,.046,.050),(0,.0465,.0515),(.04,.0455,.052),(.09,.0425,.0495),(.15,.0405,.0465),(.195,.0405,.0455),(.226,.0432,.0468),(.255,.0415,.0450),(.30,.0402,.0432),(.335,.0410,.0430),(.362,.0422,.0435),(.380,.0385,.0400),(.394,.0310,.0330)])
def ruka(P): Q=np.stack([np.abs(X(P)),Y(P),Z(P)],-1)-SH0; return Q@AD,Q@AO,Z(Q)
def korpus(P,T=KUR,n=2.45,g=0.): y=np.clip(Y(P),T[0,0],T[-1,0]); f,b=tab(T,2,y),tab(T,3,y); return stolb(X(P),Z(P)-(f+b)/2,tab(T,1,y)+g,(f-b)/2+g,n)
def plechi(P): Q=np.stack([np.abs(X(P)),Y(P),Z(P)],-1); return kapsula(Q,(.030,1.414,-.014),(.113,1.390,-.018),.032,.0345)
def rukav(P): t,o,z=ruka(P); u=np.clip(t,-.03,.394); return srez(stolb(o,z,tab(RUK,1,u),tab(RUK,2,u),2.1),-t-.036,.045)
def tochka(t,a,g=0.): a=np.deg2rad(a); return SH0+AD*t+AO*(tab(RUK,1,t)+g)*np.sin(a)+A3(0,0,1)*(tab(RUK,2,t)+g)*np.cos(a) # точка на рукаве: 0 - вперёд, 90 - наружу
SKR=[((.205,-25),(.150,75),.0045,.010),((.222,-10),(.205,95),.0050,.010),((.236,-10),(.262,85),.0050,.010),((.250,-30),(.305,60),.0040,.010),((.232,-50),(.190,-120),.0040,.010),((.240,-60),(.280,-130),.0035,.010),
     ((.385,20),(.335,60),.0035,.008),((.387,95),(.330,110),.0035,.008),((.386,170),(.340,150),.0035,.008),((.386,-60),(.335,-30),.0035,.008),((.386,-130),(.345,-150),.0030,.008),((.030,-20),(.085,35),.0030,.010)]
SKK=[]
def kurtka(P):
    t,o,z=ruka(P); Q=np.stack([np.abs(X(P)),Y(P),Z(P)],-1); c=splav(srez(korpus(P),Y(P)-1.462,.012),plechi(P),.030); r=srez(rukav(P),t-.394,.010)
    c=srez(c,1.180-Y(P),.008); c=srez(c,-np.maximum(korpus(P)+.0125,Y(P)-1.212),.004) # низ куртки полый: видно изнанку, а не пробку
    d=splav(c,r,.026)
    for a,b,g,s in SKR: d=d+skladka(Q,tochka(*a),tochka(*b),g,s)
    for a,b,g,s in SKK: d=d+skladka(Q,A3(*a),A3(*b),g,s)
    return d
def manzheta(P): t,o,z=ruka(P); return srez(stolb(o,z,.0300,.0325,2.15),np.abs(t-.404)-.024,.004)
def top(P): return srez(korpus(P,TOP_,2.35),np.maximum(1.06-Y(P),Y(P)-1.225),.004)
def vorot(P): y=np.clip(Y(P),1.425,1.50); T=VOR; d=stolb(X(P),Z(P)-tab(T,3,y),tab(T,1,y),tab(T,2,y),2.2); d=srez(d,np.maximum(1.4285-Y(P),Y(P)-(1.4845+(-Z(P)-.014)*.19)),.0065); return srez(d,-np.maximum(stolb(X(P),Z(P)-tab(T,3,y),tab(T,1,y)-.0070,tab(T,2,y)-.0070,2.2),1.447-Y(P)),.005)
VOR=plavno([(1.425,.0655,.0590,-.018),(1.440,.0580,.0550,-.0165),(1.455,.0515,.0515,-.015),(1.475,.0485,.0492,-.014),(1.50,.0475,.0485,-.014)])
# ---------- ноги
def noga(P,g=0.): y=np.clip(Y(P),NG[0,0],NG[-1,0]); o,i,f,b=[tab(NG,k,y) for k in (1,2,3,4)]; s=ss(.895,.950,y); i=i*(1-s)-.004*s; return stolb(np.abs(X(P))-(o+i)/2,Z(P)-(f+b)/2,(o-i)/2+g,(f-b)/2+g,2.2)
def taz(P,g=0.): y=np.clip(Y(P),.90,1.049); o,f,b=[tab(NG,k,y) for k in (1,3,4)]; return stolb(X(P),Z(P)-(f+b)/2,o+g,(f-b)/2+g,2.45)
SKN=[((.075,.600,-.030),(.140,.640,.010),.0050,.011),((.080,.580,-.032),(.145,.560,.000),.0050,.011),((.110,.595,-.032),(.066,.640,.010),.0045,.011),((.115,.575,-.034),(.075,.520,.005),.0045,.011),((.090,.530,.070),(.125,.470,.050),.0040,.012),
     ((.100,.285,.045),(.140,.345,.030),.0055,.011),((.155,.290,.010),(.150,.370,.030),.0050,.011),((.130,.280,-.045),(.095,.350,-.020),.0055,.011),((.092,.290,.000),(.105,.380,-.020),.0045,.011),((.150,.285,-.030),(.160,.340,-.020),.0045,.011)]
def shtany(P):
    Q=np.stack([np.abs(X(P)),Y(P),Z(P)],-1); d=splav(srez(noga(P),Y(P)-1.0,.03),srez(taz(P),.920-Y(P),.03),.022)
    for a,b,g,s in SKN: d=d+skladka(Q,A3(*a),A3(*b),g,s)
    return srez(d,np.maximum(.256-Y(P),Y(P)-1.070),.007)
def remen0(P): return stolb(X(P),Z(P)-.0335,.1185-.004*np.clip((Y(P)-1.058)/.045,0,1),.0835,2.4)
def remen(P): return srez(remen0(P)-.0035,np.abs(Y(P)-1.0805)-.0225,.0065)
def rezinka(P): return srez(stolb(np.abs(X(P))-.138,Z(P)-.002,.0325,.0345,2.),np.abs(Y(P)-.235)-.035,.003)
SHEST=None
def nakol(P,ob): # шестиугольная чашка на колене; ob - кант или пластина
    x=np.abs(X(P))-.1055+(Y(P)-.58)*.05; y=Y(P)-.5795; h=SHEST(x,y)-.011; f=np.maximum(noga(P)-.0125,-(noga(P)+.004)); f=np.maximum(f,-Z(P)+.02)
    return srez(f,h,.005) if ob=='кант' else srez(np.maximum(noga(P)-.0158,-(noga(P)+.002)),h+.0075,.005)
def karman(P,kl): y=Y(P); z=Z(P)-.026; b=np.maximum(np.maximum(np.abs(z)-.0575,np.abs(y-.806)-.092),.098-np.abs(X(P))) if not kl else np.maximum(np.maximum(np.abs(z)-.0595,np.abs(y-.871)-.031),.098-np.abs(X(P))); return srez(np.maximum(noga(P)-(.0195 if kl else .0150),-(noga(P)+.004)),b,.007)
def remeshok(P): return srez(np.maximum(noga(P)-.0042,-(noga(P)+.004)),np.maximum(np.abs(Y(P)-.754-.10*(X(P)-.09))-.0185,-X(P)),.003)
# ---------- ботинки: силуэты сбоку и сверху, скруглённое пересечение
PSI=np.deg2rad(12.); FO=A3(.139,0,-.004)
def stopa(P): x=np.abs(X(P))-FO[0]; z=Z(P)-FO[2]; return x*np.cos(PSI)-z*np.sin(PSI),Y(P),x*np.sin(PSI)+z*np.cos(PSI)
class Plosk: # расстояние до замкнутого контура на плоскости, заранее посчитано на сетке
    def __init__(s,p,gl=True,h=.0006,m=.07):
        p=np.asarray(p,float)
        if gl:
            from scipy.interpolate import CubicSpline; q=np.r_[p,p[:1]]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1)**.6)]; p=CubicSpline(l,q,bc_type='periodic')(np.linspace(0,l[-1],160)[:-1])
        s.lo=p.min(0)-m; n=np.ceil((p.max(0)+m-s.lo)/h).astype(int)+1; s.h=h; g=np.stack(np.meshgrid(np.arange(n[0]),np.arange(n[1]),indexing='ij'),-1)*h+s.lo; d=np.full(n,9.); w=np.zeros(n,bool)
        for a,b in zip(p,np.roll(p,-1,0)):
            e=b-a; q=g-a; t=np.clip((q@e)/(e@e+1e-15),0,1); d=np.minimum(d,((q-t[...,None]*e)**2).sum(-1)); c=(a[1]>g[...,1])!=(b[1]>g[...,1]); w^=c&(g[...,0]<(b[0]-a[0])*(g[...,1]-a[1])/(b[1]-a[1]+1e-15)+a[0])
        s.d=np.sqrt(d)*np.where(w,-1,1)
    def __call__(s,a,b): return map_coordinates(s.d,[((a-s.lo[0])/s.h).ravel(),((b-s.lo[1])/s.h).ravel()],order=1,mode='nearest').reshape(np.shape(a))
POD=Plosk([(0,-.071),(.022,-.066),(.034,-.050),(.037,-.028),(.036,0),(.038,.030),(.045,.060),(.049,.090),(.0485,.115),(.042,.137),(.029,.153),(.010,.162),(-.012,.162),(-.031,.152),(-.042,.135),(-.046,.110),(-.0455,.085),(-.040,.058),(-.034,.030),(-.034,0),(-.037,-.028),(-.034,-.050),(-.022,-.066)])
VER=Plosk([(-.064,.020),(-.066,.060),(-.060,.095),(-.050,.125),(-.044,.150),(.050,.150),(.060,.127),(.074,.109),(.092,.0975),(.112,.0900),(.132,.0800),(.147,.0660),(.1545,.0480),(.155,.020)],False)
PRO=Plosk([(-.072,.004),(-.069,0),(-.014,0),(-.010,.0195),(.014,.0165),(.040,.0015),(.050,0),(.118,0),(.150,.0045),(.166,.012),(.168,.024),(.166,.0385),(.140,.0335),(.100,.0300),(.055,.0305),(.020,.0365),(-.020,.0475),(-.050,.0545),(-.070,.0560),(-.073,.050)],False)
SHA=plavno([(.10,.036,.052,-.050),(.135,.0355,.050,-.0465),(.165,.0360,.0475,-.0445),(.19,.0375,.0465,-.0450),(.212,.0385,.0465,-.0460)])
SHEST=Plosk([(-.0125,.0445),(.0125,.0445),(.0315,.0140),(.0115,-.0445),(-.0115,-.0445),(-.0315,.0140)],False)
def golenishche(P): u,y,w=stopa(P); q=np.clip(y,.10,.212); f,b=tab(SHA,2,q),tab(SHA,3,q); return stolb(u,w-(f+b)/2,tab(SHA,1,q),(f-b)/2,2.25)
def botinok(P): u,y,w=stopa(P); f=srez(POD(u,w)+.0045,VER(w,y),.040)-.0018; d=splav(f,srez(golenishche(P),.095-y,.03),.028); d=srez(d,np.maximum(.022-y,y-.211),.004); d=srez(d,-np.maximum(golenishche(P)+.005,.200-y),.002); return splav(d,srez(golenishche(P)-.0025,np.abs(y-.1985)-.0125,.006),.002)
def podoshva(P):
    u,y,w=stopa(P); d=srez(POD(u,w),PRO(w,y),.008)
    for c in (-.052,-.030,.062,.086,.110,.134): d=srez(d,-np.maximum(np.abs(w-c+.22*np.abs(u))-.0030,y-.0110-.09*np.maximum(w-.12,0)),.001)
    return d
def yazyk(P): u,y,w=stopa(P); f=tab(SHA,2,np.clip(y,.10,.212)); return srez(stolb(u,w-f+.0055,.0185,.0055,3.5),np.maximum(.17-y,y-.229),.004)
def zad_lenta(P): u,y,w=stopa(P); return srez(np.maximum(splav(golenishche(P),botinok(P),.01)-.0022,w+.02),np.maximum(np.abs(u)-.0085,np.maximum(.112-y,y-.2115)),.002)
# ---------- кисть: ладонь и пальцы в плоскости, большой вперёд; l - вдоль, z - вперёд, o - тыл
KI0=SH0+AD*(UP+LOW); KP=lambda l,z,o=0.:KI0+AD*l+A3(0,0,1)*z+AO*o
PAL={'Index':((.0660,.0170),(.1640,.0300),.0088,.0070),'Middle':((.0650,-.0010),(.1745,.0025),.0090,.0071),'Ring':((.0630,-.0175),(.1650,-.0250),.0086,.0068),'Pinky':((.0580,-.0315),(.1390,-.0480),.0077,.0060)}
BOL=[KP(.016,.017,-.008),KP(.050,.041,-.013),KP(.080,.0495,-.0155),KP(.1045,.0555,-.017)]; FAL=(.0,.45,.75,1.)
LAD=plavno([(-.03,.0225,.0170,.000),(0,.0228,.0165,.000),(.02,.0270,.0158,.001),(.045,.0345,.0140,.0),(.065,.0375,.0122,-.0035),(.082,.0360,.0100,-.0060),(.096,.0330,.0082,-.0075)])
def ladon(P,g=0.): t,o,z=ruka(P); l=t-UP-LOW; q=np.clip(l,-.03,.096); return srez(stolb(z-tab(LAD,3,q),o,tab(LAD,1,q)+g,tab(LAD,2,q)+g,2.3),l-.092-g,.010)
def palec(P,n,g=0.,do=1.): (a,b,ra,rb)=PAL[n]; A,B=KP(*a),KP(*b); d,t=otrezok(P,A,B); r=ra+(rb-ra)*t+g+.0006*np.exp(-((t-.45)/.06)**2)+.0004*np.exp(-((t-.75)/.05)**2); f=d-r; return f if do>=1 else srez(f,((P-A)@(B-A))/np.linalg.norm(B-A)-do*np.linalg.norm(B-A),.0015)
def bolshoy(P,g=0.,do=None): a=kapsula(P,BOL[0],BOL[1],.0125+g,.0108+g); q=B1=BOL[1]; e=(BOL[2]-B1)/np.linalg.norm(BOL[2]-B1); c=splav(kapsula(P,BOL[1],BOL[2],.0104+g,.0090+g),kapsula(P,BOL[2],BOL[3],.0092+g,.0076+g),.004); c=c if do is None else srez(c,(P-B1)@e-do,.0015); return splav(a,c,.006)
def zerk(f): return lambda P:f(np.stack([np.abs(X(P)),Y(P),Z(P)],-1))
def kozha_ruki(P):
    t,o,z=ruka(P); d=ladon(P)
    for n in PAL: d=splav(d,palec(P,n),.007)
    d=splav(d,bolshoy(P),.016); d=splav(d,srez(stolb(o,z,.0172,.0215,2.05),np.abs(t-.43)-.03,.004),.012); return np.maximum(d,-(perchatka(P)+.0008)) # под перчаткой кожи нет: нечему пролезать
def perchatka(P):
    g=.0013; t,o,z=ruka(P); l=t-UP-LOW; d=ladon(P,g)
    for n in PAL: d=splav(d,palec(P,n,g,.40),.007)
    d=splav(d,bolshoy(P,g,.013),.016); d=srez(d,-.004-l,.003); return splav(d,srez(stolb(o,z,.0212,.0256,2.1),np.abs(l+.001)-.0085,.0025),.004)
def nogot(P,n):
    A,B=(BOL[2],BOL[3]) if n=='Thumb' else [KP(*q) for q in PAL[n][:2]]; r=.0076 if n=='Thumb' else PAL[n][3]; e=(B-A)/np.linalg.norm(B-A); up=(AO+A3(0,0,1)*.55) if n=='Thumb' else AO; up=up-e*(up@e); up/=np.linalg.norm(up); s=np.cross(e,up); Q=P-(B-e*.0005+up*(r-.0014)); return srez(stolb(Q@s,Q@e,r*.62,r*.86,2.6),np.abs(Q@up)-.0021,.0012)
# ---------- часы-терминал на левом предплечье
CD=np.deg2rad(46); CN=AO*np.cos(CD)+A3(0,0,1)*np.sin(CD); CHO=lambda t,h:os_ch(t,h)
def os_ch(t,h): c=SH0+AD*t+CN*h; y=np.cross(CN,AD); return c,np.stack([AD,y,CN],1)
def chasy(P): t,o,z=ruka(P); Q=v_osi(P,os_ch(.4195,.0345)); b=srez(stolb(o,z,.0335,.0355,2.3),np.abs(t-.4195)-.0275,.004); k=yashchik(Q,(.0285,.0225,.0085),.0045); u=yashchik(Q-A3(0,0,-.004),(.013,.0265,.006),.003); return splav(splav(b,k,.004),u,.002)
def obod(P): Q=v_osi(P,os_ch(.4175,.0435)); return srez(disk(Q,.0212,.0052,.0022),-disk(Q-A3(0,0,.006),.0170,.0040,.001),.001)
def cifer(P): return disk(v_osi(P,os_ch(.4175,.0452)),.0171,.0016,.0008)
def knopka(P): return yashchik(v_osi(P,os_ch(.4425,.0430)),(.0030,.0085,.0022),.0014)
# ---------- сумка, подсумки, пряжки
FI=np.deg2rad(45); BN=A3(np.sin(FI),0,-np.cos(FI)); BE=A3(np.cos(FI),0,np.sin(FI)); SUM=plavno([(-.0740,.020,.018),(-.0700,.040,.029),(-.0600,.057,.0360),(-.0420,.0685,.0405),(-.0100,.0765,.0430),(.0200,.0790,.0435),(.0360,.0770,.0425),(.0520,.0690,.0385),(.0640,.0540,.0310),(.0705,.0340,.0210),(.0725,.018,.012)])
def telo_vsyo(P): return np.minimum(np.minimum(splav(srez(srez(korpus(P),Y(P)-1.462,.012),1.180-Y(P),.006),plechi(P),.03),top(P)),np.minimum(remen(P),shtany(P)))
def mesto_sumki():
    r=.05
    for r in np.arange(.08,.25,.002):
        c=A3(0,1.030,.0)+BN*r; g=[c+BE*a*.065+A3(0,b,0)-BN*.043 for a in (-1,-.5,0,.5,1) for b in (-.06,-.02,.03,.055)]
        if min(shtany(np.array(g)).min(),remen(np.array(g)).min())>.0025: return c
SC=mesto_sumki(); SO=(SC,np.stack([BE,A3(0,1,0),np.cross(BE,A3(0,1,0))],1))
if SO[1][:,2]@BN<0: SO=(SC,np.stack([-BE,A3(0,1,0),np.cross(-BE,A3(0,1,0))],1))
def sumka(P): Q=v_osi(P,SO); y=np.clip(Y(Q),SUM[0,0],SUM[-1,0]); return srez(stolb(X(Q),Z(Q),tab(SUM,1,y),tab(SUM,2,y),2.55),np.abs(Y(Q)+.0008)-.0735,.012)
def poyas_sumki(P): Q=v_osi(P,SO); y=np.clip(Y(Q),SUM[0,0],SUM[-1,0]); return srez(stolb(X(Q),Z(Q),tab(SUM,1,y)+.0025,tab(SUM,2,y)+.0025,2.55),np.abs(Y(Q)-.0225)-.0095,.003)
def na_sumke(x,y,h=.0): z=np.linspace(0,.08,400); q=np.stack([z*0+x,z*0+y,z],-1)@SO[1].T+SO[0]; k=np.argmax(sumka(q)>0); return SO[0]+SO[1]@A3(x,y,z[k]+h)
ZAM=(na_sumke(0,.019,.0035),SO[1]); YA0=na_sumke(0,-.036,.0042); YAP=(YA0,SO[1]); KOL=[SO[0]+SO[1]@A3(s*.0905,.026,-.020) for s in (1,-1)]
def zamok(P): return ramka(v_osi(P,ZAM),.042,.024,.0052,.006,.0022)
def yaz_pr(P): return ramka(v_osi(P,YAP),.031,.027,.0048,.006,.0022)
def kolca(P): return np.minimum(*[ramka(v_osi(P,o),.036,.026,.0050,.0055,.0022) for o in KOS])
def pod_os(a): # подсумок стоит на ремне: угол от переда к её правому боку
    a=np.deg2rad(a); n=A3(-np.sin(a),0,np.cos(a)); r=np.linspace(0,.2,900); q=A3(0,1.0545,.0335)+r[:,None]*n; k=np.argmax(np.minimum(remen0(q)-.0035,shtany(q-A3(0,.035,0)))>0); g=grad(lambda p:remen0(p),q[k:k+1])[0]*A3(1,0,1); g/=np.linalg.norm(g); return q[k]+g*.0165,np.stack([np.cross(A3(0,1,0),g),A3(0,1,0),g],1)
PO=[pod_os(35),pod_os(67)]
def podsumok(P): return np.minimum(*[yashchik(v_osi(P,o),(.0255,.0455,.0165),.0065) for o in PO])
def klapan(P): return np.minimum(*[np.maximum(yashchik(v_osi(P,o)-A3(0,.0225,.0012),(.0272,.0255,.0175),.0075),-9) for o in PO])
def knopki(P): return np.minimum(*[disk(v_osi(P,o)-A3(0,.006,.0188),.0042,.0022,.0014) for o in PO])
def na_front(f,x,y,dz=0.): z=np.linspace(.02,.2,900); q=np.stack([z*0+x,z*0+y,z],-1); k=len(z)-1-np.argmax(f(q)[::-1]<0); g=grad(f,q[k:k+1])[0]; g/=np.linalg.norm(g); s=np.cross(A3(0,1,0),g); s/=np.linalg.norm(s); return q[k]+g*dz,np.stack([s,np.cross(g,s),g],1)
PR=na_front(remen,0,1.0805,.002); PN=na_front(remeshok,.0665,.7515,.002)
def pryazhka(P): Q=v_osi(P,PR); return np.minimum(ramka(Q,.060,.053,.0085,.0070,.0030),yashchik(Q-A3(-.0135,0,.0010),(.0095,.0024,.0024),.0016))
def pr_nogi(P): return ramka(v_osi(P,PN),.033,.043,.0070,.0062,.0026)
def petli(P): # шлёвки
    d=np.full(P.shape[:-1],9.)
    for a in (37,-37,95,-95,180): n=A3(np.sin(np.deg2rad(a)),0,np.cos(np.deg2rad(a))); q=P-A3(0,0,.0335); s=q@np.cross(A3(0,1,0),n); d=np.minimum(d,np.maximum(np.maximum(np.abs(s)-.0065,-(q@n)),remen0(P)-.0068))
    return srez(np.maximum(d,-(remen0(P)+.004)),np.abs(Y(P)-1.079)-.0285,.003)
def sheya(P): return srez(kapsula(P,(0,1.38,-.022),(0,1.515,-.0135),.037,.0375),Y(P)-1.473,.004)
def beg_molnii(P): c=na_front(kurtka,0,1.418,.002); Q=v_osi(P,c); return np.minimum(yashchik(Q,(.0050,.0105,.0026),.0018),yashchik(Q-A3(0,-.0165,0),(.0032,.0080,.0016),.0012))
# ---------- ремень через плечо и ленты
def put(k,n=130,m=.0042,it=14,kon=True): # ремень ложится на одежду: сглаживаем и выталкиваем наружу
    from scipy.interpolate import CubicSpline
    k=np.array(k,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))]; p=CubicSpline(l,k)(np.linspace(0,l[-1],30)); e=(p[0].copy(),p[-1].copy())
    for j in range(-90,it): # сначала редкие точки - натянуть, потом частые - уложить
        if j==0: l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; p=CubicSpline(l,p)(np.linspace(0,l[-1],n))
        q=p.copy(); q[1:-1]=p[1:-1]*.2+(p[:-2]+p[2:])*.4; a=ss(1.41,1.34,Y(p))[:,None]; p=p+(q-p)*a
        for _ in range(4): d=telo_vsyo(p); g=grad(telo_vsyo,p,.002); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; p=p+g*np.maximum(m-d,0)[:,None]
        if kon: p[0],p[-1]=e
    g=grad(telo_vsyo,p,.006); 
    for _ in range(12): g[1:-1]=(g[:-2]+g[1:-1]*2+g[2:])/4
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; g/=np.linalg.norm(g,axis=1,keepdims=True)
    return p,g/np.linalg.norm(g,axis=1,keepdims=True)
def nad(x,y,z,m=.004): # точку на тело: по лучу от оси
    c=A3(0,y,.02); e=A3(x,y,z)-c; r=np.linspace(0,1.8,700); q=c+r[:,None]*e; k=len(r)-1-np.argmax(telo_vsyo(q)[::-1]<0); return q[k]+e/np.linalg.norm(e)*m
def cherez_plecho():
    a,b=KOL; (a,b)=(a,b) if Z(a)>Z(b) else (b,a); u=A3(0,0,0)
    return put([a+u,nad(.128,1.085,.020),nad(.095,1.140,.085),nad(.055,1.205,.13),nad(.018,1.268,.14),nad(-.036,1.351,.13),nad(-.068,1.408,.07),A3(-.086,1.4520,-.012),nad(-.076,1.395,-.09),nad(-.040,1.318,-.1),nad(.010,1.215,-.1),nad(.046,1.135,-.08),b+u])
RP,RN=cherez_plecho(); KOS=[osi(RP[e]+t*.004,np.cross(RN[e],t),t) for e,t in ((0,RP[0]-RP[4]),(-1,RP[-1]-RP[-5])) for t in (t/np.linalg.norm(t),)]
i=np.argmin(np.linalg.norm(RP-A3(-.036,1.351,.12),axis=1)); _t=RP[i+1]-RP[i-1]; PP=osi(RP[i]+RN[i]*.0025,_t,np.cross(RN[i],_t))
def pr_plecha(P): return ramka(v_osi(P,PP),.036,.040,.0068,.0062,.0026)
def provis(): n=22; s=np.linspace(0,1,n); return np.array([YA0+SO[1][:,2]*(.0015-.003*k)-A3(0,.004+.152*k-.018,0) for k in s]),np.repeat(SO[1][:,2][None],n,0)
def shnurki():
    R=[]; w=lambda y:np.interp(y,[.098,.110,.127,.150,.165,.19],[.088,.0735,.0600,.0515,.0480,.0465])
    def pt(u,y): 
        x=np.linspace(.0,.14,500); q=np.stack([u*np.cos(PSI)+x*np.sin(PSI)+FO[0],x*0+y,-u*np.sin(PSI)+x*np.cos(PSI)+FO[2]],-1); k=len(x)-1-np.argmax(botinok(q)[::-1]<0); g=grad(botinok,q[k:k+1])[0]; return q[k]+g/np.linalg.norm(g)*.0012,g/np.linalg.norm(g)
    h=[.1040,.1205,.1390,.1575,.1760]
    for i in range(4):
        for s in (1,-1): z=[pt(s*u,h[i]+(h[i+1]-h[i])*(u/.034+.5)*-1+(h[i+1]-h[i])) for u in np.linspace(-.0165,.0165,9)]; P=np.array([a for a,_ in z]); N=np.array([b for _,b in z]); P=P+N*(.0011 if s>0 else 0)*np.exp(-(np.linspace(-1,1,9)/.35)**2)[:,None]; R.append((P,N))
    return R
# ---------- кости: в покое без поворотов; половинки суставов держат объём на сгибе
B={}; RO={}
def kost(n,p,r=None): B[n]=A3(*p); RO[n]=r
CH=dict(Hips=None,Spine='Hips',Spine1='Spine',Spine2='Spine1'); 
for n in CH: kost(n,KOST[n],CH[n])
kost('Neck',(0,1.560*KG['k']+KG['y'],-.012*KG['k']+KG['z']),'Spine2'); kost('Head',(0,1.648*KG['k']+KG['y'],-.006*KG['k']+KG['z']),'Neck')
for S,m in (('Left',1),('Right',-1)):
    q=lambda p:A3(p[0]*m,p[1],p[2]); kost(S+'Shoulder',q(KOST['LeftShoulder']),'Spine2'); kost(S+'Arm',q(SH0),S+'Shoulder'); kost(S+'ForeArm',q(SH0+AD*UP),S+'Arm'); kost(S+'Hand',q(KI0),S+'ForeArm')
    for f,(a,b,_,_) in PAL.items():
        A,E=KP(*a),KP(*b)
        for i in range(3): kost(S+'Hand'+f+str(i+1),q(A+(E-A)*FAL[i]),S+'Hand' if i==0 else S+'Hand'+f+str(i))
    for i in range(3): kost(S+'HandThumb'+str(i+1),q(BOL[i]),S+'Hand' if i==0 else S+'HandThumb'+str(i))
    kost(S+'UpLeg',q(KOST['LeftUpLeg']),'Hips'); kost(S+'Leg',q(KOST['LeftLeg']),S+'UpLeg'); kost(S+'Foot',q(KOST['LeftFoot']),S+'Leg'); kost(S+'ToeBase',q(KOST['LeftToeBase']),S+'Foot')
POL={}
for S in ('Left','Right'):
    for n,r in (('Arm','Shoulder'),('ForeArm','Arm'),('UpLeg',None),('Leg','UpLeg'),('Foot','Leg')): kost(S+n+'Pol',B[S+n],S+r if r else 'Hips'); POL[S+n+'Pol']=S+n
    kost(S+'Kisty',B[S+'Hand'],S+'ForeArm'); POL[S+'Kisty']='~'+S+'Hand' # кручение предплечья: половина поворота кисти вокруг руки
YAZ=provis()[0]; kost('Sumka',KOL[0]*.5+KOL[1]*.5+A3(0,.02,0),'Hips')
for i,k in enumerate((3,9,15)): kost('Lenta'+str(i+1),YAZ[k],'Sumka' if i==0 else 'Lenta'+str(i))
IM=list(B); NOM={n:i for i,n in enumerate(IM)}
class Ves:
    def __init__(s,n): s.w=np.zeros((n,len(IM)))
    def pl(s,n,v): s.w[:,NOM[n]]+=v; return s
    def pol(s,a,b,h,k,v=1.): # плавный переход кость a -> половинка h -> кость b, k от 0 до 1
        s.pl(a,np.clip(1-2*k,0,1)*v); s.pl(h,(1-np.abs(2*k-1))*v); s.pl(b,np.clip(2*k-1,0,1)*v)
def v_telo(P): # корпус, рукава
    W=Ves(len(P)); L=X(P)>=0; t,o,z=ruka(P); u=np.clip(t,-.02,.5); r=rukav(P); r=np.where(t<-.02,np.hypot(r,t+.02),r); c=splav(korpus(P),plechi(P),.03); k=ss(.036,-.034,r-np.maximum(c,-.03)); y=Y(P); a=1-k
    # половина плеча: доля k<.5 ещё наполовину от ключицы
    kl=ss(.030,.105,np.abs(X(P)))*ss(1.270,1.385,y)*.75; e=ss(-.050,.050,t-UP); kr=ss(UP+.07,UP+LOW-.03,t)
    base=np.clip(1-2*k,0,1); hal=1-np.abs(2*k-1); arm=np.clip(2*k-1,0,1)
    lv=[1.105,1.205,1.305]; s=[1]+[ss(q-.045,q+.045,y) for q in lv]+[0]
    for i,n in enumerate(('Hips','Spine','Spine1','Spine2')): W.pl(n,(s[i]-s[i+1])*base*(1-kl))
    for S,g in (('Left',L),('Right',~L)):
        W.pl(S+'Shoulder',base*kl*g); W.pl(S+'ArmPol',hal*g); W.pl(S+'Arm',arm*np.clip(1-2*e,0,1)*g); W.pl(S+'ForeArmPol',arm*(1-np.abs(2*e-1))*g); f=arm*np.clip(2*e-1,0,1)*g; W.pl(S+'ForeArm',f*(1-kr)); W.pl(S+'Kisty',f*kr)
    return W
def v_nogi(P):
    W=Ves(len(P)); x,y=X(P),Y(P); l=ss(-.022,.022,x); h=ss(.062,-.062,y-.958-.16*(np.abs(x)-.09)); k=ss(.052,-.052,y-.583)
    for S,g in (('Left',l),('Right',1-l)): W.pl('Hips',np.clip(1-2*h,0,1)*g); W.pl(S+'UpLegPol',(1-np.abs(2*h-1))*g); b=np.clip(2*h-1,0,1)*g; W.pol(S+'UpLeg',S+'Leg',S+'LegPol',k,b)
    return W
def v_bot(P):
    W=Ves(len(P)); u,y,w=stopa(P); f=ss(.185,.092,y); T=stopa(A3(*KOST['LeftToeBase'])[None])[2][0]; q=ss(-.022,.022,w-T)*ss(.12,.09,y)
    for S,g in (('Left',X(P)>=0),('Right',X(P)<0)): W.pl(S+'Leg',np.clip(1-2*f,0,1)*g); W.pl(S+'FootPol',(1-np.abs(2*f-1))*g); b=np.clip(2*f-1,0,1)*g; W.pl(S+'Foot',b*(1-q)); W.pl(S+'ToeBase',b*q)
    return W
def v_kist(P):
    Q=np.stack([np.abs(X(P)),Y(P),Z(P)],-1); W=Ves(len(P)); t,_,_=ruka(P); l=t-UP-LOW; ds=[];ps=[]
    for n,(a,b,ra,rb) in PAL.items(): A,E=KP(*a),KP(*b); d,_=otrezok(Q,A,E); ds.append(d-ra); ps.append(((Q-A)@(E-A))/((E-A)@(E-A)))
    ds=np.array(ds); e=np.exp(-(ds-ds.min(0))/.0022); e/=e.sum(0); th=np.minimum(kapsula(Q,BOL[0],BOL[1],.0125,.0108),np.minimum(kapsula(Q,BOL[1],BOL[2],.0104,.009),kapsula(Q,BOL[2],BOL[3],.0092,.0076))); kt=ss(.007,-.007,th-np.maximum(np.minimum(ladon(Q),ds.min(0)),-.004)); wr=ss(-.026,.012,l)
    for S,g in (('Left',X(P)>=0),('Right',X(P)<0)):
        W.pl(S+'Kisty',(1-wr)*g); hand=wr*g; r=hand*(1-kt)
        for i,n in enumerate(PAL): L=np.linalg.norm(KP(*PAL[n][1])-KP(*PAL[n][0])); p=ps[i]*L; s=[ss(-.013,.011,p)]+[ss(-.0055,.0055,p-FAL[j]*L) for j in (1,2)]+[0]; W.pl(S+'Hand',r*e[i]*(1-s[0])); [W.pl(S+'Hand'+n+str(j+1),r*e[i]*(s[j]-s[j+1])) for j in range(3)]
        j=[1.]; 
        for a,b in ((0,1),(1,2)): v=(BOL[b+0]-BOL[a])/np.linalg.norm(BOL[b]-BOL[a]); v2=(BOL[b+1]-BOL[b])/np.linalg.norm(BOL[b+1]-BOL[b]); j.append(ss(-.007,.007,(Q-BOL[b])@((v+v2)/2)))
        j.append(0); j0=ss(-.02,.012,(Q-BOL[0])@(BOL[1]-BOL[0])/np.linalg.norm(BOL[1]-BOL[0])); W.pl(S+'Hand',hand*kt*(1-j0)); [W.pl(S+'HandThumb'+str(i+1),hand*kt*j0*(j[i]-j[i+1])) for i in range(3)]
    return W
def zhestko(n): return lambda P:Ves(len(P)).pl(n,np.ones(len(P)))
def v_vorot(P): W=v_telo(P); W.w*=0; k=ss(1.445,1.500,Y(P))*.55; return W.pl('Spine2',1-k).pl('Neck',k)
def v_remni(P): # ремень через плечо идёт за курткой, у колец - за сумкой
    W=v_telo(P); a=ss(.075,.012,np.minimum(*[np.linalg.norm(P-k,axis=1) for k in KOL])); W.w*=(1-a)[:,None]; return W.pl('Sumka',a)
def v_yazyk(P): W=Ves(len(P)); y=Y(P); j=[1]+[ss(B['Lenta'+str(i)][1]+.012,B['Lenta'+str(i)][1]-.012,y) for i in (1,2,3)]+[0]; [W.pl(n,j[i]-j[i+1]) for i,n in enumerate(('Sumka','Lenta1','Lenta2','Lenta3'))]; return W
def v_predpl(S): return lambda P:Ves(len(P)).pl(S+'Kisty',np.ones(len(P)))
# ---------- список частей: имя, краска, поле, ящик, шаг, сколько треугольников, веса, зеркало, толщина контура
b3=lambda c,h:(np.asarray(c)-h,np.asarray(c)+h); KR=lambda:0
hl,hh=np.minimum(KP(-.02,-.07,-.05),KP(.19,.08,.03)),np.maximum(KP(-.02,-.07,-.05),KP(.19,.08,.03)); lh=np.minimum(hl,KP(-.06,0,0)); hh=np.maximum(hh,KP(-.06,0,.03)); HB=(lh-.01,hh+.01); CB=b3(SH0+AD*.41+CN*.02,.075); BB=((.03,-.006,-.09),(.245,.24,.20)); LB=((.02,.24,-.10),(.21,1.08,.16))
CAST=[('куртка','kurtka',kurtka,((-.50,1.05,-.11),(.50,1.47,.15)),.0042,46000,v_telo,0,1.),('манжета','manzheta',manzheta,b3(SH0+AD*.404,.05),.003,3000,v_telo,1,1.),('топ','top',top,((-.13,1.05,-.07),(.13,1.24,.13)),.005,5000,v_telo,0,1.),('ворот','vorot',vorot,((-.08,1.415,-.09),(.08,1.51,.06)),.0028,9000,v_vorot,0,1.),('шея','kozha',sheya,((-.05,1.37,-.07),(.05,1.495,.04)),.004,2500,v_vorot,0,.0),
 ('штаны','shtany',shtany,((-.20,.24,-.12),(.20,1.08,.16)),.0050,44000,v_nogi,0,1.),('резинка','rezinka',rezinka,((.09,.19,-.05),(.19,.28,.05)),.004,2000,v_nogi,1,1.),('ремень','remen',remen,((-.14,1.05,-.07),(.14,1.112,.14)),.0028,12000,zhestko('Hips'),0,1.),('шлёвки','shtany2',petli,((-.14,1.045,-.07),(.14,1.112,.14)),.0024,6000,zhestko('Hips'),0,.8),
 ('кант','kant',lambda P:nakol(P,'кант'),((.04,.50,.0),(.18,.66,.15)),.0026,7000,v_nogi,1,1.),('пластина','plastina',lambda P:nakol(P,'пластина'),((.04,.50,.0),(.18,.66,.15)),.0030,5000,v_nogi,1,.8),
 ('карман','karman',lambda P:karman(P,0),((.08,.70,-.06),(.21,.91,.11)),.0032,8000,v_nogi,1,1.),('клапан кармана','karman2',lambda P:karman(P,1),((.08,.82,-.06),(.21,.92,.11)),.0030,6000,v_nogi,1,1.),('ремешок','remeshok',remeshok,((.0,.70,-.08),(.20,.80,.14)),.0030,5000,v_nogi,0,.9),
 ('ботинок','botinok',botinok,BB,.0032,16000,v_bot,1,1.),('подошва','podoshva',podoshva,BB,.0019,30000,v_bot,1,1.),('язык ботинка','yazyk',yazyk,((.08,.15,.0),(.20,.24,.08)),.0024,2500,v_bot,1,.8),
 ('кожа рук','kozha',kozha_ruki,HB,.0018,16000,v_kist,1,.85),('перчатка','perchatka',perchatka,HB,.0018,15000,v_kist,1,.85),
 ('часы','chasy',chasy,CB,.0022,9000,v_predpl('Left'),0,.9),('обод','obod',obod,CB,.0016,5000,v_predpl('Left'),0,.8),('циферблат','cifer',cifer,CB,.0014,2500,v_predpl('Left'),0,.4),('кнопка','metall',knopka,CB,.0014,900,v_predpl('Left'),0,.5),
 ('сумка','sumka',sumka,b3(SC,.115),.0034,12000,zhestko('Sumka'),0,1.),('пояс сумки','sumka2',poyas_sumki,b3(SC,.115),.0028,9000,zhestko('Sumka'),0,.9),('замок','metall',zamok,b3(ZAM[0],.032),.0016,3500,zhestko('Sumka'),0,.7),('пряжка языка','metall',yaz_pr,b3(YA0,.030),.0016,3500,zhestko('Sumka'),0,.7),('кольца','metall',kolca,b3(SC,.125),.0018,6000,zhestko('Sumka'),0,.7),
 ('подсумок','podsumok',podsumok,(np.minimum(PO[0][0],PO[1][0])-.06,np.maximum(PO[0][0],PO[1][0])+.06),.0028,8000,zhestko('Hips'),0,1.),('клапан','podsumok2',klapan,(np.minimum(PO[0][0],PO[1][0])-.06,np.maximum(PO[0][0],PO[1][0])+.06),.0028,7000,zhestko('Hips'),0,1.),('кнопки','metall',knopki,(np.minimum(PO[0][0],PO[1][0])-.06,np.maximum(PO[0][0],PO[1][0])+.06),.0012,1600,zhestko('Hips'),0,.5),
 ('пряжка','metall',pryazhka,b3(PR[0],.042),.0018,6000,zhestko('Hips'),0,.9),('пряжка ноги','metall',pr_nogi,b3(PN[0],.034),.0017,4000,v_nogi,0,.7),('пряжка плеча','metall',pr_plecha,b3(PP[0],.034),.0017,4000,v_telo,0,.8),('бегунок','metall',beg_molnii,((-.012,1.38,.03),(.012,1.435,.10)),.0012,1800,v_telo,0,.5)]
CAST+=[('ноготь '+n,'nogot',(lambda P,n=n:nogot(P,n)),b3(BOL[3] if n=='Thumb' else KP(*PAL[n][1]),.016),.0010,500,v_kist,1,.35) for n in list(PAL)+['Thumb']]
OSN={'манжета':rukav,'ворот':kurtka,'шлёвки':remen,'кант':shtany,'пластина':lambda P:nakol(P,'кант'),'карман':shtany,'клапан кармана':lambda P:np.minimum(shtany(P),karman(P,0)),'ремешок':shtany,'ботинок':podoshva,'обод':chasy,'кнопка':chasy,'пояс сумки':sumka,'замок':poyas_sumki,'пряжка языка':sumka,'подсумок':lambda P:np.minimum(remen(P),shtany(P)),'клапан':podsumok,'кнопки':klapan,'пряжка':remen,'пряжка ноги':remeshok,'бегунок':kurtka,'резинка':shtany}
def main():
    KRA=[]; out=[]; otch=[]
    zerk_t=lambda V:np.c_[np.abs(V[:,0]),V[:,1:]]; NES={'карман','клапан кармана','кант','пластина','манжета','ботинок','язык ботинка','резинка'}
    def dob(im,kr,V,N,T,ves,ln):
        zk_=im in NES
        if kr not in KRA: KRA.append(kr)
        w=ves(V).w; i=np.argsort(-w,1)[:,:4]; q=np.take_along_axis(w,i,1); s=q.sum(1,keepdims=True); 
        b=np.maximum(OSN[im](zerk_t(V) if zk_ else V),-.01) if im in OSN else np.full(len(V),1.)
        if (s<.5).any(): print('  !! без костей:',im,(s<.5).sum())
        out.append((V,N,T,np.full(len(V),KRA.index(kr)),np.full(len(V),ln),i,q/np.maximum(s,1e-9),b)); otch.append((im,len(V),len(T)))
    from concurrent.futures import ThreadPoolExecutor
    SP=[c for c in CAST if not TOLKO or c[0] in TOLKO]; ex=ThreadPoolExecutor(6); RZ={c[0]:ex.submit(setka,c[2],*c[3],c[4],c[5]) for c in sorted(SP,key=lambda c:-c[5])}
    for im,kr,f,(lo,hi),h,cel,ves,zk,ln in SP:
        t0=time.time(); V,N,T=RZ[im].result(); dob(im,kr,V,N,T,ves,ln)
        if zk: dob(im,kr,V*A3(-1,1,1),N*A3(-1,1,1),T[:,::-1],ves,ln)
        print(f'{im:16s} {len(V):6d} точек {len(T):6d} тр. {time.time()-t0:4.1f} с  ящик {V.min(0).round(3)} {V.max(0).round(3)}',flush=True)
    if not TOLKO or 'ленты' in TOLKO:
        dob('ремень через плечо','remen2',*lenta(RP,RN,.027,.0042),v_remni,1.); dob('янтарная лента','yazyk_sumki',*lenta(*provis(),.0235,.0026),v_yazyk,.9)
        for P,N in shnurki():
            V,Nn,T=lenta(P,N,.0052,.0030); dob('шнурок','shnurok',V,Nn,T,v_bot,.5); dob('шнурок','shnurok',V*A3(-1,1,1),Nn*A3(-1,1,1),T[:,::-1],v_bot,.5)
    n=0; I=[]
    for o in out: I.append(o[2]+n); n+=len(o[0])
    c=lambda k,t:np.concatenate([o[k] for o in out]).astype(t); ch={'P':c(0,'<f4'),'N':c(1,'<f4'),'K':np.stack([c(3,'<f4'),c(4,'<f4')],1).astype('<f4'),'I':np.concatenate(I).astype('<u4'),'SI':c(5,'<u2'),'SW':c(6,'<f4'),'B':c(7,'<f4')}
    # что качается само: [кость, длина до конца (0 - до следующей кости), упругость, торможение, тянет вниз 0..1, предел угла, не ближе к телу, твёрдая ли вещь]; kachn - наружу от тела
    KACH=[['Sumka',.11,170,8,.45,.24,-.03,1],['Lenta1',0,300,10,.9,1.1,.02,0],['Lenta2',0,240,9,.95,1.2,0,0],['Lenta3',.05,190,8,.97,1.3,0,0]]
    h={'ch':{},'kach':KACH,'kachn':SO[1][:,2].tolist(),'kosti':[[k,B[k].round(6).tolist(),RO[k]] for k in IM],'pol':POL,'kraski':KRA,'golova':KG,'chasti':otch,'ruka':{'S':SH0.tolist(),'UP':UP,'LOW':LOW},'sumka':{'c':SC.tolist(),'m':SO[1].tolist()},'chas':{'c':os_ch(.4175,.0452)[0].tolist(),'x':AD.tolist(),'y':np.cross(CN,AD).tolist()}}; b=b''
    for k,v in ch.items(): q=v.tobytes(); h['ch'][k]=[len(b),len(q)]; b+=q+b'\0'*(-len(q)%4)
    j=json.dumps(h,ensure_ascii=False).encode(); j+=b' '*(-(4+len(j))%4); open(os.path.join(GER,'telo.bin'),'wb').write(np.uint32(len(j)).tobytes()+j+b); print('всего',n,'точек',len(np.concatenate(I)),'треугольников',round(len(b)/1e6,1),'МБ')
if __name__=='__main__': main()
