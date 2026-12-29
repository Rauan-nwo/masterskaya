# Гардероб стиля «аниме»: все вещи на одной фигуре-основе (героиня P010), каждая - отдельные части. На другие фигуры их сажают ползунки (three/lib/konstr.js).
# <python с numpy> -X utf8 tools/garderob/garderob.py [часть,часть] -> tools/garderob/chasti/*.npz; без имён - всё, чего ещё нет; потом сшить: sshit.py
import sys,os,time; TUT=os.path.dirname(os.path.abspath(__file__)); KOR=os.path.join(TUT,'../..'); P10=os.path.join(KOR,'production/P010-novyy-geroy'); ARG=sys.argv[1:]; sys.argv=['x',P10]; sys.path[:0]=[os.path.join(P10,'telo'),os.path.join(KOR,'tools/telo')]
from telo import *; import telo as OS
KUDA=os.path.join(TUT,'chasti'); os.makedirs(KUDA,exist_ok=True)
Q_=lambda P:np.stack([np.abs(X(P)),Y(P),Z(P)],-1)
def dyrka(d,vn,g=.002): return srez(d,-vn,g) # вычесть нутро: видно изнанку, а не пробку
def noga_t(P,T,n=2.2,g=0.): y=np.clip(Y(P),T[0,0],T[-1,0]); o,i,f,b=[tab(T,k,y) for k in (1,2,3,4)]; return stolb(np.abs(X(P))-(o+i)/2,Z(P)-(f+b)/2,(o-i)/2+g,(f-b)/2+g,n)
def cr_noga(L): return plavno([(y,c+r,c-r,f,b) for y,c,r,f,b in L]) # высота, середина ноги, полуширина, вперёд, назад
def skl(P,L,d,T=None):
    Q=Q_(P)
    for a,b,g,s in L: d=d+skladka(Q,A3(*a),A3(*b),g,s)
    return d
# ---------- кожа: торс с руками и шеей, ноги, кисть без перчатки
TEL=plavno([(.98,.128,.102,-.066),(1.03,.1195,.102,-.056),(1.085,.1085,.103,-.043),(1.1286,.0975,.099,-.040),(1.172,.084,.0985,-.040),(1.20,.0842,.1005,-.044),(1.24,.0885,.103,-.052),(1.2805,.0935,.108,-.062),(1.3245,.0985,.105,-.071),(1.3456,.100,.096,-.075),(1.3636,.101,.083,-.077),(1.389,.099,.064,-.075),(1.4107,.092,.049,-.071),(1.4324,.074,.040,-.065),(1.454,.055,.031,-.060),(1.476,.041,.026,-.055)])
GR=plavno([(-.03,.0395,.0425),(0,.0395,.0435),(.05,.0370,.0410),(.10,.0335,.0372),(.16,.0303,.0338),(.205,.0290,.0320),(.235,.0300,.0315),(.27,.0305,.0328),(.31,.0290,.0312),(.36,.0245,.0278),(.41,.0192,.0236),(.43,.0178,.0221),(.46,.0172,.0215)])
def sheya_k(P,g=0.): return srez(kapsula(P,(0,1.38,-.022),(0,1.515,-.0135),.0368+g,.0371+g),Y(P)-1.4775,.0015)
def ruka_k(P,g=0.): t,o,z=ruka(P); u=np.clip(t,-.03,.46); return srez(srez(stolb(o,z,tab(GR,1,u)+g,tab(GR,2,u)+g,2.05),-t-.034,.04),t-.452,.004)
def telo_k(P,g=0.): Q=Q_(P); d=splav(srez(korpus(P,TEL,2.35,g),Y(P)-1.46,.012),kapsula(Q,(.030,1.412,-.014),(.112,1.390,-.018),.026+g,.0325+g),.030); return splav(d,ruka_k(P,g),.022)
def tors(P): return srez(splav(telo_k(P),sheya_k(P),.030),1.0-Y(P),.004)
NOGI=cr_noga([(.075,.139,.0225,.0240,-.0320),(.12,.139,.0240,.0250,-.0335),(.20,.134,.0265,.0270,-.0350),(.30,.1265,.0340,.0385,-.0480),(.40,.1185,.0415,.0460,-.0570),(.47,.1130,.0430,.0530,-.0545),(.54,.1085,.0400,.0630,-.0380),(.583,.1060,.0410,.0710,-.0300),(.62,.1030,.0425,.0740,-.0300),(.70,.0960,.0480,.0850,-.0370),(.80,.0890,.0540,.0960,-.0450),(.88,.0860,.0590,.1000,-.0540)])
def nogi_k(P): return srez(noga_t(P,NOGI,2.05),np.maximum(Y(P)-.86,.082-Y(P)),.004)
def kist_k(P):
    t,o,z=ruka(P); d=ladon(P)
    for n in PAL: d=splav(d,palec(P,n),.007)
    d=splav(d,bolshoy(P),.016); return splav(d,srez(stolb(o,z,.0172,.0215,2.05),np.abs(t-.43)-.03,.004),.012)
# ---------- футболка, майка, свитер
FUT=plavno([(.945,.1600,.1310,-.0800),(1.0,.1520,.1310,-.0745),(1.05,.1405,.1310,-.0660),(1.10,.1275,.1290,-.0590),(1.16,.1185,.1270,-.0570),(1.22,.1140,.1280,-.0630),(1.28,.1125,.1290,-.0730),(1.3245,.1130,.1235,-.0820),(1.3456,.1130,.1110,-.0845),(1.3636,.1125,.0955,-.0850),(1.389,.1100,.0740,-.0825),(1.4107,.1010,.0575,-.0775),(1.4324,.081,.0500,-.0710),(1.454,.061,.0385,-.0650)])
def vorot_k(P,rx,rz,y0,zc=-.013): return np.maximum(stolb(X(P),Z(P)-zc,rx,rz),y0-Y(P)) # столб вокруг шеи: вырез
def vyrez(P,rx,rz,y0,y1,zc=-.012): # вырез у шеи: воронка поперёк ткани, поэтому край ровный. y0 - высота края спереди, y1 - сзади
    a=np.arctan2(X(P),Z(P)-zc); k=.5-.5*np.cos(a); return np.maximum((np.hypot(X(P)/rx,(Z(P)-zc)/rz)-1-(Y(P)-(y0+(y1-y0)*k))*13)*.055,1.36-Y(P))
def vyrez2(P,yf,yb,r=.050): return np.where(Z(P)>-.012,np.hypot(X(P),np.minimum(Y(P)-yf,0))-r,np.hypot(X(P),np.minimum(Y(P)-yb,0))-r) # глубокий вырез спереди и сзади, насквозь
SKF=[((.110,1.335,.060),(.070,1.290,.120),.0035,.011),((.112,1.330,-.060),(.075,1.270,-.070),.0035,.011),((.128,1.12,.040),(.085,1.155,.110),.0040,.012),((.128,1.08,-.02),(.090,1.13,-.055),.0040,.012),((.140,1.02,.06),(.105,1.075,.115),.0040,.013),((.150,.985,-.03),(.115,1.045,-.065),.0040,.013)]
RUF=plavno([(-.03,.0455,.0500),(.03,.0462,.0510),(.08,.0480,.0530),(.13,.0500,.0560),(.18,.0515,.0580)])
def rukav_k(P,T,g=0.): t,o,z=ruka(P); u=np.clip(t,T[0,0],T[-1,0]); return srez(stolb(o,z,tab(T,1,u)+g,tab(T,2,u)+g,2.1),-t-.036,.045)
def verh_t(P,T,g=0.,sh=0.): Q=Q_(P); return splav(srez(korpus(P,T,2.45,g),Y(P)-1.462,.012),kapsula(Q,(.030,1.413,-.014),(.113,1.391,-.018),.0305+sh+g,.0345+sh+g),.030)
def futbolka(P):
    t,o,z=ruka(P); d=splav(verh_t(P,FUT),srez(rukav_k(P,RUF),t-.150,.0050),.024); d=skl(P,SKF,d); d=srez(d,.962-Y(P),.004)
    d=dyrka(d,np.maximum(korpus(P,FUT,2.45,-.0070),Y(P)-1.01)); d=dyrka(d,np.maximum(rukav_k(P,RUF,-.0070),.108-t)); return dyrka(d,vyrez(P,.066,.057,1.418,1.440),.008)
def mayka(P):
    Q=Q_(P); d=verh_t(P,TEL,.0050,.0035); d=srez(d,1.035-Y(P),.004); pr=np.maximum(kapsula(Q,SH0-AD*.012+A3(.006,-.012,0),SH0+AD*.35+AO*.1,.056,.30),1.27-Y(P)); d=dyrka(d,pr,.007)
    return dyrka(d,vyrez2(P,1.385,1.425),.007)
RUS=np.c_[GR[:,0],GR[:,1:]+.0068]
def vodolazka(P): return splav(sviter0(P),stolb_gorla(P),.012)
def stolb_gorla(P): y=np.clip(Y(P),1.425,1.492); return srez(stolb(X(P),Z(P)-tab(GO,3,y),tab(GO,1,y)+.0012,tab(GO,2,y)+.0022,2.1),np.maximum(1.42-Y(P),Y(P)-(1.488-(Z(P)+.014)*.22)),.006)
def sviter(P): return dyrka(sviter0(P),vyrez(P,.060,.053,1.424,1.442),.008)
def sviter0(P):
    t,o,z=ruka(P); d=splav(verh_t(P,TEL,.0085,.006),srez(rukav_k(P,RUS),t-.440,.0050),.026); d=skl(P,[((.105,1.335,.050),(.060,1.290,.110),.0030,.010),((.105,1.33,-.055),(.070,1.27,-.065),.0030,.010),((.100,1.105,.030),(.070,1.14,.095),.0030,.011)],d)
    Q=Q_(P)
    for a,b,g,s in [((.205,-25),(.150,75),.0030,.009),((.232,-10),(.205,95),.0032,.009),((.250,-20),(.300,70),.0030,.009),((.420,20),(.370,60),.0022,.007),((.425,95),(.370,120),.0022,.007),((.425,180),(.380,150),.0022,.007)]:
        T=lambda t_,a_:SH0+AD*t_+AO*tab(RUS,1,t_)*np.sin(np.deg2rad(a_))+A3(0,0,1)*tab(RUS,2,t_)*np.cos(np.deg2rad(a_)); d=d+skladka(Q,T(*a),T(*b),g,s)
    return srez(d,1.035-Y(P),.004)
GO=plavno([(1.425,.0600,.0550,-.0175),(1.438,.0525,.0500,-.0165),(1.452,.0475,.0465,-.0155),(1.470,.0455,.0452,-.0145),(1.492,.0450,.0450,-.0135)])
def gorlo(P,g=0.): y=np.clip(Y(P),1.425,1.492); d=stolb(X(P),Z(P)-tab(GO,3,y),tab(GO,1,y)+g,tab(GO,2,y)+g,2.1); d=srez(d,np.maximum(1.428-Y(P),Y(P)-(1.487-(Z(P)+.014)*.22)),.005); return dyrka(d,np.maximum(stolb(X(P),Z(P)-tab(GO,3,y),tab(GO,1,y)-.0050,tab(GO,2,y)-.0050,2.1),1.455-Y(P)),.003)
# ---------- худи: мешковатое, капюшон лежит на плечах, карман спереди, шнурки
HUD=plavno([(.945,.1530,.1330,-.0800),(.975,.1535,.1335,-.0800),(1.000,.1640,.1430,-.0880),(1.03,.1620,.1435,-.0850),(1.08,.1490,.1410,-.0740),(1.14,.1330,.1370,-.0660),(1.20,.1240,.1365,-.0680),(1.27,.1210,.1375,-.0790),(1.3245,.1205,.1320,-.0890),(1.3456,.1200,.1200,-.0915),(1.3636,.1190,.1040,-.0920),(1.389,.1160,.0820,-.0890),(1.4107,.1060,.0650,-.0830),(1.4324,.086,.0560,-.0760),(1.454,.066,.0440,-.0700)])
RUH=np.c_[RUK[:,0],RUK[:,1:]+.0065]
def hudi0(P,g=0.): return splav(verh_t(P,HUD,g,.006),srez(rukav_k(P,RUH,g),ruka(P)[0]-.392,.008),.030)
def hudi(P):
    d=hudi0(P); Q=Q_(P)
    for a,b,g,s in SKR: d=d+skladka(Q,tochka(*a,.0065),tochka(*b,.0065),g*1.1,s*1.1)
    d=skl(P,[((.130,1.12,.050),(.090,1.165,.120),.0050,.014),((.125,1.10,-.03),(.090,1.16,-.06),.0050,.014),((.150,1.045,.05),(.100,1.075,.125),.0050,.014),((.112,1.335,.065),(.070,1.285,.125),.0045,.013)],d)
    d=srez(d,.948-Y(P),.004); d=dyrka(d,np.maximum(korpus(P,HUD,2.45,-.0085),Y(P)-.985)); return dyrka(d,vorot_k(P,.0520,.0500,1.38),.004)
def manzheta_h(P): t,o,z=ruka(P); return srez(stolb(o,z,.0288,.0318,2.15),np.abs(t-.412)-.028,.004)
def kapyushon(P):
    zc=-.020; a=np.arctan2(X(P),Z(P)-zc); k=ss(1.,-1.,np.cos(a)); rx,rz=.066+.010*k,.063+.014*k; y=1.420+.030*k; r=.0135+.0165*k; C=np.stack([np.sin(a)*rx,y,zc+np.cos(a)*rz],-1); d=np.linalg.norm((P-C)*A3(1,.92,1),axis=-1)-r
    E=(P-A3(0,1.372,-.104))/A3(.098,.078,.036); l=np.linalg.norm(E,axis=-1)+1e-9; m=(l-1)*l/(np.linalg.norm(E/A3(.098,.078,.036),axis=-1)+1e-9); d=splav(d,m,.030)
    d=dyrka(d,np.maximum(stolb(X(P),Z(P)+.016,.052,.051),1.385-Y(P)),.006) # проход для шеи
    return d+.0040*np.exp(-((Z(P)+.135-(1.41-Y(P))*.0)/.02)**2)*np.exp(-(X(P)/.006)**2)
def karman_h(P): x=np.abs(X(P)); y=Y(P); b=np.maximum(np.abs(y-1.088)-.052,x-(.098-.62*np.maximum(y-1.090,0)-.0)); return srez(np.maximum(hudi0(P)-.0062,np.maximum(-(hudi0(P)+.004),.03-Z(P))),b,.004)
# ---------- пальто: длинное, открыто спереди внизу
PAL_T=plavno([(.50,.2350,.1650,-.1420),(.62,.2180,.1580,-.1320),(.75,.1980,.1520,-.1200),(.88,.1790,.1470,-.1040),(.98,.1650,.1440,-.0900),(1.06,.1480,.1410,-.0760),(1.12,.1330,.1370,-.0670),(1.18,.1240,.1350,-.0670),(1.27,.1200,.1360,-.0780),(1.3245,.1205,.1310,-.0880),(1.3456,.1200,.1190,-.0905),(1.3636,.1190,.1030,-.0910),(1.389,.1160,.0810,-.0885),(1.4107,.1060,.0645,-.0825),(1.4324,.086,.0560,-.0755),(1.454,.066,.0440,-.0695)])
RUP=np.c_[RUK[:,0],RUK[:,1:]+.0050]; RUP=np.r_[RUP[RUP[:,0]<.36],[[.37,.0465,.0490],[.44,.0480,.0510]]]
def palto(P):
    t,o,z=ruka(P); d=splav(verh_t(P,PAL_T,0.,.0065),srez(rukav_k(P,RUP),t-.432,.003),.028); Q=Q_(P)
    for a,b,g,s in SKR[:6]: d=d+skladka(Q,tochka(*a,.005),tochka(*b,.005),g,s)
    d=skl(P,[((.160,.95,.02),(.215,.55,.03),.0036,.024),((.10,.95,-.095),(.13,.55,-.13),.0036,.024),((.05,.90,-.105),(.045,.55,-.14),.0030,.022)],d)
    d=srez(d,.515-Y(P),.003); d=dyrka(d,np.maximum(korpus(P,PAL_T,2.45,-.0120),Y(P)-1.03)); d=dyrka(d,np.maximum(rukav_k(P,RUP,-.0110),.405-t))
    d=dyrka(d,np.maximum(np.maximum(np.abs(X(P))-.0015-.105*np.clip(1.035-Y(P),0,1),-(Z(P)-.02)),Y(P)-1.035),.002); d=dyrka(d,np.maximum((np.abs(X(P))-.30*np.maximum(Y(P)-1.300,0)-.0005)*.95,.0-Z(P)),.002); return dyrka(d,vyrez(P,.062,.054,1.424,1.448),.007)
OTV=Plosk([(.0005,1.292),(.030,1.392),(.040,1.432),(.052,1.470),(.080,1.470),(.092,1.418),(.0835,1.385),(.0700,1.398),(.0760,1.372),(.040,1.318)],False)
def palto0(P): return verh_t(P,PAL_T,0.,.0065)
def lackan(P): d=np.abs(palto0(P)-.0030)-.0034; k=np.where(Z(P)>-.012,OTV(np.abs(X(P)),Y(P)),np.maximum(1.394-Y(P),np.abs(X(P))-.10)); d=srez(d,k,.0025); return dyrka(d,vyrez(P,.060,.052,1.428,1.453),.006)
def lackan_old(P): # отложной воротник пальто
    zc=-.018; a=np.arctan2(X(P),Z(P)-zc); k=ss(1.,-1.,np.cos(a)); C=stolb(X(P),Z(P)-zc,.0600+.012*(1.470-Y(P))/.05,.0590+.012*(1.470-Y(P))/.05); return srez(np.abs(C)-.0032,np.maximum(Y(P)-(1.452+.022*k),(1.405+.012*k)-Y(P)),.0025)
# ---------- низ: джинсы, спортивки, шорты, юбка
DZH=plavno([(.035,.1990,.0850,.0700,-.0820),(.10,.1960,.0850,.0650,-.0780),(.20,.1890,.0850,.0590,-.0660),(.32,.1800,.0800,.0580,-.0590),(.45,.1690,.0690,.0640,-.0550),(.55,.1590,.0610,.0760,-.0440),(.583,.1560,.0580,.0800,-.0400),(.65,.1510,.0480,.0880,-.0380),(.75,.1510,.0290,.1050,-.0440),(.85,.1530,.0100,.1150,-.0530),(.90,.1540,.0020,.1175,-.0610),(.95,.1500,.0,.1180,-.0690),(1.0,.1385,.0,.1185,-.0630),(1.049,.1235,.0,.1190,-.0440)])
def niz(P,T,g=0.):
    y=np.clip(Y(P),T[0,0],T[-1,0]); o,i,f,b=[tab(T,k,y) for k in (1,2,3,4)]; s=ss(.875,.935,y); i=i*(1-s)-.004*s; n=stolb(np.abs(X(P))-(o+i)/2,Z(P)-(f+b)/2,(o-i)/2+g,(f-b)/2+g,2.2); y=np.clip(Y(P),.90,1.049); o,f,b=[tab(T,k,y) for k in (1,3,4)]; t=stolb(X(P),Z(P)-(f+b)/2,o+g,(f-b)/2+g,2.45); return splav(srez(n,Y(P)-1.0,.03),srez(t,.920-Y(P),.03),.022)
SKD=[((.080,.590,-.030),(.140,.625,.010),.0045,.010),((.085,.570,-.034),(.145,.545,.000),.0045,.010),((.085,.905,.110),(.140,.880,.060),.0040,.012),((.100,.110,.055),(.150,.160,.045),.0050,.012),((.165,.090,.03),(.160,.150,.045),.0045,.012),((.110,.10,-.055),(.150,.17,-.045),.0050,.012)]
def dzhinsy(P): d=skl(P,SKD,niz(P,DZH)); d=srez(d,np.maximum(.040-Y(P),Y(P)-1.070),.004); return dyrka(d,np.maximum(noga_t(P,DZH,2.2,-.0105),Y(P)-.12),.004)
SPO=plavno([(.085,.1720,.1060,.0320,-.0420),(.14,.1800,.0960,.0440,-.0530),(.22,.1840,.0880,.0540,-.0590),(.35,.1770,.0790,.0590,-.0590),(.47,.1680,.0680,.0650,-.0550),(.583,.1560,.0590,.0790,-.0400),(.65,.1520,.0490,.0880,-.0380),(.75,.1520,.0300,.1050,-.0440),(.85,.1540,.0110,.1160,-.0540),(.90,.1550,.0020,.1190,-.0620),(.95,.1510,.0,.1190,-.0700),(1.0,.1395,.0,.1195,-.0640),(1.049,.1245,.0,.1200,-.0450)])
def sportivki(P): d=skl(P,SKD[:3]+[((.105,.165,.045),(.150,.225,.040),.0050,.012),((.170,.155,.010),(.165,.225,.030),.0050,.012),((.115,.155,-.045),(.150,.225,-.040),.0050,.012)],niz(P,SPO)); return srez(d,np.maximum(.122-Y(P),Y(P)-1.070),.005)
def rezinka_s(P): return srez(stolb(np.abs(X(P))-.139,Z(P)+.004,.0315,.0355,2.),np.abs(Y(P)-.108)-.022,.003)
SHO=plavno([(.60,.1800,.0180,.1200,-.0580),(.70,.1735,.0140,.1220,-.0590),(.80,.1650,.0070,.1230,-.0600),(.88,.1590,.0010,.1230,-.0650),(.95,.1540,.0,.1215,-.0715),(1.0,.1410,.0,.1215,-.0650),(1.049,.1250,.0,.1210,-.0455)])
def shorty(P): d=skl(P,[((.085,.905,.112),(.145,.880,.060),.0045,.013),((.150,.66,.06),(.120,.72,.11),.0045,.014),((.165,.66,-.01),(.150,.74,-.03),.0045,.014)],niz(P,SHO)); d=srez(d,np.maximum(.640-Y(P),Y(P)-1.070),.003); return dyrka(d,np.maximum(noga_t(P,SHO,2.2,-.0080),Y(P)-.74))
def yubka(P,g=0.): # складки: гармошка по кругу
    y=Y(P); k=np.clip((1.05-y)/.37,0,1); a=np.arctan2(X(P),Z(P)-.030); w=a*24/(2*np.pi); f=np.abs((w%1)-.35); f=np.where((w%1)<.35,(w%1)/.35,1-((w%1)-.35)/.65); r=1+(.075*(f-.5))*ss(.10,.7,k); d=stolb(X(P)/r,(Z(P)-.030)/r,.1245+.082*k**.85+g,.0880+.070*k**.85+g,2.25)*.88; d=srez(d,np.maximum(.690-y,y-1.066),.002); return dyrka(d,np.maximum(stolb(X(P)/r,(Z(P)-.030)/r,.1245+.082*k**.85-.009,.0880+.070*k**.85-.009,2.25)*.88,y-1.02))
def podshort(P): return srez(srez(noga_t(P,NOGI,2.05,.0030),Y(P)-.93,.02) if False else splav(srez(noga_t(P,NOGI,2.05,.0030),Y(P)-.90,.03),srez(korpus(P,plavno([(.86,.146,.100,-.056),(.93,.146,.100,-.064),(.98,.132,.100,-.063),(1.03,.120,.102,-.052)]),2.3),.885-Y(P),.02),.02),np.maximum(.775-Y(P),Y(P)-1.02),.003)
# ---------- кроссовки и носок
VEK=Plosk([(-.064,.016),(-.0670,.045),(-.0625,.078),(-.0545,.0960),(-.030,.0905),(.005,.0900),(.030,.1010),(.046,.1000),(.064,.0850),(.086,.0715),(.112,.0635),(.134,.0545),(.149,.0420),(.1545,.0180)],False)
PRK=Plosk([(-.074,.003),(-.070,0),(.100,0),(.140,.0040),(.163,.0115),(.1665,.0240),(.150,.0300),(.110,.0285),(.050,.0290),(-.010,.0320),(-.050,.0360),(-.0745,.0380)],False)
def krossovok(P):
    u,y,w=stopa(P); d=srez(POD(u,w)+.0030,VEK(w,y),.030)-.0018; d=srez(d,.018-y,.003); return dyrka(d,np.maximum(stolb(u,w+.012,.0272,.0385,2.3),.058-y),.004)
def podoshva_k(P): u,y,w=stopa(P); d=srez(POD(u,w)-.0015,PRK(w,y),.005); return d+.0014*np.exp(-((y-.0145)/.0022)**2)
def yazyk_k(P): u,y,w=stopa(P); c=.0335-(y-.095)*.50; return srez(stolb(u,w-c,.0205,.0052,3.2),np.maximum(.070-y,y-.1200),.004)
def nosok(P): u,y,w=stopa(P); t=ss(.112,.086,y); return srez(noga_t(P,NOGI,2.1,.0034)*(1-t)+stolb(u,w+.011,.0256,.0355,2.1)*t,np.maximum(.052-y,y-.150),.003) # выше щиколотки - по ноге, ниже - внутри кроссовка
def v_shchik(P): W=v_nogi(P); k=(Y(P)<.22)[:,None]; W.w=np.where(k,v_bot(P).w,W.w); return W # у щиколотки кожа, носок и штанина сгибаются вместе, иначе одно вылезает из другого
def v_yubka(P): W=v_nogi(P); W.w*=0; x,y=X(P),Y(P); h=ss(.99,.72,y)*.86; l=ss(-.075,.075,x); W.pl('Hips',1-h); W.pl('LeftUpLeg',h*l); W.pl('RightUpLeg',h*(1-l)); return W
def v_palto(P): V=v_telo(P); W=v_yubka(P); k=ss(1.02,.93,Y(P))*(np.abs(X(P))<.30)*(ruka(P)[1]<.30); t,o,z=ruka(P); r=rukav_k(P,RUP); k=k*(r>.004); V.w=V.w*(1-k)[:,None]+W.w*k[:,None]; return V
def v_tors(P): W=v_telo(P); k=ss(1.425,1.474,Y(P))*(np.abs(X(P))<.10); W.w*=(1-k)[:,None]; return W.pl('Neck',k) # у стыка с головой шея идёт за головой, иначе при повороте видна щель
VB2=((-.50,.93,-.12),(.50,1.52,.17)); HB2=(np.array(HB[0])-.008,np.array(HB[1])+.008); VB=((-.50,.93,-.12),(.50,1.47,.17)); VT=((-.17,1.02,-.10),(.17,1.45,.14)); NB=((.0,.02,-.10),(.24,1.08,.16)); NN=((-.24,.02,-.11),(.24,1.08,.16)); SB=((.02,-.006,-.10),(.255,.17,.20))
# имя, краска, поле, ящик, шаг, треугольников, веса, зеркало, толщина контура, на чём лежит (линия стыка)
NOV=[('торс','telo',tors,((-.46,.98,-.10),(.46,1.49,.13)),.0036,34000,v_tors,0,1.,None),('ноги голые','nogi',nogi_k,((.02,.07,-.08),(.20,.88,.12)),.0036,16000,v_shchik,1,1.,None),('кисть голая','kozha',kist_k,HB2,.0018,17000,v_kist,1,.85,None),
 ('футболка','futbolka',futbolka,VB,.0036,42000,v_telo,0,1.,None),('майка','mayka',mayka,VT,.0026,26000,v_telo,0,1.,None),('свитер','sviter',sviter,VB,.0040,40000,v_telo,0,1.,None),('водолазка','sviter',vodolazka,VB2,.0040,40000,v_telo,0,1.,None),('горло','gorlo',gorlo,((-.08,1.415,-.09),(.08,1.51,.06)),.0028,9000,v_vorot,0,1.,sviter),
 ('худи','hudi',hudi,VB,.0044,44000,v_telo,0,1.,None),('манжета худи','hudi_m',manzheta_h,b3(SH0+AD*.41,.055),.003,3500,v_telo,1,1.,lambda P:hudi0(P)),('капюшон','kapyushon',kapyushon,((-.13,1.27,-.16),(.13,1.50,.08)),.0036,16000,v_telo,0,1.,None),('карман худи','hudi_k',karman_h,((-.12,1.02,.02),(.12,1.16,.17)),.0032,9000,v_telo,0,.9,None),
 ('пальто','palto',palto,((-.50,.49,-.17),(.50,1.47,.19)),.0050,56000,v_palto,0,1.,None),('воротник пальто','lackan',lackan,((-.12,1.27,-.12),(.12,1.49,.17)),.0026,15000,v_telo,0,1.,None),
 ('джинсы','dzhinsy',dzhinsy,NN,.0048,46000,v_nogi,0,1.,None),('спортивки','sportivki',sportivki,NN,.0048,44000,v_shchik,0,1.,None),('резинка спорт','sport_r',rezinka_s,((.09,.08,-.06),(.19,.14,.05)),.003,2600,v_shchik,1,1.,sportivki),
 ('шорты','shorty',shorty,((-.22,.62,-.10),(.22,1.08,.15)),.0044,30000,v_nogi,0,1.,None),('юбка','yubka',yubka,((-.27,.67,-.18),(.27,1.08,.24)),.0040,40000,v_yubka,0,1.,None),('под юбкой','podshort',podshort,((-.17,.76,-.08),(.17,1.03,.13)),.0044,14000,v_nogi,0,1.,None),
 ('кроссовок','krossovok',krossovok,SB,.0022,20000,v_bot,1,1.,podoshva_k),('подошва кроссовка','kros_p',podoshva_k,SB,.0024,14000,v_bot,1,1.,None),('язык кроссовка','kros_ya',yazyk_k,((.09,.06,-.01),(.20,.13,.07)),.0022,3000,v_bot,1,.8,None),('носок','nosok',nosok,((.09,.04,-.05),(.19,.16,.05)),.0028,5000,v_bot,1,.9,None)]
def vesha(im,V,N,T,ves,ln,osn,zk): # части с зеркалом: сразу обе стороны
    out=[]
    for s in ((1,-1) if zk else (1,)):
        m=A3(s,1,1); v=V*m; w=ves(v).w; i=np.argsort(-w,1)[:,:4]; q=np.take_along_axis(w,i,1); b=np.maximum(osn(V),-.01) if osn else np.ones(len(V)); assert (q.sum(1)>.5).all(),('без костей',im); out.append((v,N*m,T if s>0 else T[:,::-1],i,q/q.sum(1,keepdims=True),b))
    n=np.cumsum([0]+[len(o[0]) for o in out]); return dict(V=np.concatenate([o[0] for o in out]).astype('f4'),N=np.concatenate([o[1] for o in out]).astype('f4'),T=np.concatenate([o[2]+k for o,k in zip(out,n)]).astype('u4'),SI=np.concatenate([o[3] for o in out]).astype('u2'),SW=np.concatenate([o[4] for o in out]).astype('f4'),B=np.concatenate([o[5] for o in out]).astype('f4'),ln=np.float32(ln))
def rovno(f,V,N,T,kr=8): # после упрощения сетки часть треугольников вывернута: они дают чёрные точки. Их вершины - в середину соседей и обратно на поверхность
    from pole import sosedi,pritianut; A=sosedi(T,len(V)); g=lambda V:grad(f,V,.0008)
    def plohie(V,N): fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; return (fn*N[T].mean(1)).sum(1)<.15
    b=plohie(V,N); n0=int(b.sum())
    for _ in range(kr):
        if not b.any(): break
        i=np.unique(T[b]); V=V.copy(); V[i]=(A@V)[i]; V[i]=.5*V[i]+.5*(A@V)[i]; q=g(V[i]); N=N.copy(); N[i]=q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12); b=plohie(V,N)
    return V,N,n0,int(b.sum())
def zagib(f,V,N,T,ugol=.60,mn=.0016,kr=9): # загиб ткани (подол, ворот, край лацкана) тоньше треугольников сетки, поэтому вблизи рваный: делим рёбра, на которых поверхность круто поворачивает, и кладём новые точки на поверхность
    from pole import pritianut,razglad; n0=len(V); g=lambda P:(lambda q:q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12))(grad(f,P,.0008)); N=g(V); porog=np.cos(ugol)
    for _ in range(kr):
        n=len(V); E=np.stack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1); key=np.sort(E,2); key=key[...,0].astype(np.int64)*n+key[...,1]; u,j,c=np.unique(key.ravel(),return_inverse=True,return_counts=True); j=j.reshape(-1,3); a,b=u//n,u%n; L=np.linalg.norm(V[a]-V[b],axis=1); w=np.where((c==2)&((N[a]*N[b]).sum(1)<porog)&(L>mn*2),L+1e-9*np.arange(len(u)),0.)
        W=w[j]; m=W.max(1); best=np.zeros(len(u)); np.add.at(best,j.ravel(),((W==m[:,None])&(W>0)).ravel()); d=best==2 # делим ребро, если оно самое длинное из крутых у обоих соседей
        if not d.any(): break
        nn=-np.ones(len(u),int); nn[d]=n+np.arange(d.sum()); P=pritianut(f,.5*(V[a[d]]+V[b[d]]),3); V=np.concatenate([V,P]); N=np.concatenate([N,g(P)]); D=nn[j]; r=D.max(1)>=0; k=np.argmax(D[r],1); t=T[r]; i=np.arange(len(t)); A,B,C,M=t[i,k],t[i,(k+1)%3],t[i,(k+2)%3],D[r].max(1); T=np.concatenate([T[~r],np.stack([A,M,C],1),np.stack([M,B,C],1)])
    return V,N,T,len(V)-n0
def cep(n=260,m=8): # цепочка: лежит на ключицах, каждая точка найдена лучом от оси шеи до кожи
    a=np.linspace(0,2*np.pi,n,endpoint=False); k=.5+.5*np.cos(a); y=1.457-.021*k**1.6; D=np.stack([np.sin(a),a*0,np.cos(a)],1); C=np.stack([a*0,y,a*0-.0195],1); q=np.linspace(.03,.12,700); d=tors((C[:,None]+D[:,None]*q[None,:,None]).reshape(-1,3)).reshape(n,-1)
    r=q[np.argmax(d>0,1)]; r=np.convolve(np.r_[r[-4:],r,r[:4]],np.ones(9)/9,'valid'); O=C+D*r[:,None]; G=grad(tors,O,.002); G/=np.linalg.norm(G,axis=1,keepdims=True); O=O+G*.0019; t=np.roll(O,-1,0)-np.roll(O,1,0); t/=np.linalg.norm(t,axis=1,keepdims=True); B=np.cross(t,G); u=np.linspace(0,2*np.pi,m,endpoint=False)
    N=G[:,None]*np.cos(u)[None,:,None]+B[:,None]*np.sin(u)[None,:,None]; R=.0021+.0006*np.cos(a*65)[:,None,None]; V=O[:,None]+N*R; i=np.arange(n)[:,None]*m+np.arange(m)[None]; i1=np.roll(i,-1,0); j=np.roll(i,-1,1); j1=np.roll(i1,-1,1); T=np.concatenate([np.stack([i,i1,j],-1).reshape(-1,3),np.stack([j,i1,j1],-1).reshape(-1,3)]); V=V.reshape(-1,3); N=N.reshape(-1,3)
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T if (f*N[T[:,0]]).sum()>0 else T[:,::-1]; return V,N,T
def sobrat(c):
    im,kr,f,(lo,hi),h,cel,ves,zk,ln,osn=c; t0=time.time(); V,N,T=setka(f,lo,hi,h,cel); V,N,p0,p1=rovno(f,V,N,T); V,N,T,zg=zagib(f,V,N,T); np.savez_compressed(os.path.join(KUDA,im+'.npz'),kr=kr,**vesha(im,V,N,T,ves,ln,osn,zk)); return f'{im:18s} {len(V):6d} точек {len(T):6d} тр. {time.time()-t0:5.1f} с  вывернуто {p0}->{p1}  на загибы +{zg}  ящик {V.min(0).round(3)} {V.max(0).round(3)}'
STAR=[(c[0],c[1],c[2],HB2 if c[0]=='кожа рук' else c[3],c[4],c[5],c[6],c[7],c[8],OS.OSN.get(c[0])) for c in OS.CAST]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    VSE={c[0]:c for c in STAR+NOV}; est=lambda n:os.path.exists(os.path.join(KUDA,n+'.npz')); imena=[n for a in ARG for n in a.split(',')] or [n for n in VSE if not est(n)]
    if not ARG or 'ленты' in imena: # ремень через плечо, янтарная лента, шнурки ботинок
        L=[('ремень через плечо','remen2',lenta(OS.RP,OS.RN,.027,.0042),v_remni,1.,0),('янтарная лента','yazyk_sumki',lenta(*OS.provis(),.0235,.0026),v_yazyk,.9,0)]; q=[lenta(P,N,.0052,.0030) for P,N in OS.shnurki()]; k=np.cumsum([0]+[len(a[0]) for a in q]); L.append(('шнурки','shnurok',(np.concatenate([a[0] for a in q]),np.concatenate([a[1] for a in q]),np.concatenate([a[2]+j for a,j in zip(q,k)])),v_bot,.5,1))
        for n,kr,(V,N,T),ves,ln,zk in L: np.savez_compressed(os.path.join(KUDA,n+'.npz'),kr=kr,**vesha(n,V,N,T,ves,ln,None,zk))
        for s,n in ((1,'шнурок худи'),):
            pts=[]; 
            for y in np.linspace(1.402,1.285,16): z=np.linspace(.0,.2,900); p=np.stack([z*0+.026+.006*(1.40-y)/.12,z*0+y,z],-1); j=len(z)-1-np.argmax(hudi(p)[::-1]<0); g=grad(hudi0,p[j:j+1],.003)[0]; g/=np.linalg.norm(g); pts.append((p[j]+g*.0022,g))
            V,N,T=lenta(np.array([a for a,_ in pts]),np.array([b for _,b in pts]),.0052,.0042); np.savez_compressed(os.path.join(KUDA,n+'.npz'),kr='shnur_h',**vesha(n,V,N,T,v_telo,.6,None,1))
        np.savez_compressed(os.path.join(KUDA,'цепь.npz'),kr='cep',**vesha('цепь',*cep(),v_tors,.6,None,0))
        imena=[n for n in imena if n!='ленты']
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(sobrat,[VSE[n] for n in sorted(imena,key=lambda n:-VSE[n][5])]): print(r,flush=True)
