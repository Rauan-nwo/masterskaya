# Развёртка: у каждой части свой прямоугольник (угол вправо, ось вниз), всё вместе - один лист. Руки, кисти и стопы - один рисунок на обе стороны
import numpy as np; TAU=2*np.pi; PX=.0005; ZAP=24 # метров в точке; запас по краям, чтобы шов не был виден
def plan(L,W=4096): # место каждой части на листе
    R={}
    for n,c in L.items(): r=np.percentile(np.where(c.obrez,np.nan,c.R)[~c.obrez],85); R[n]=[int(np.ceil(TAU*r/PX)),int(np.ceil((c.U[-1]-c.U[0])/PX))]
    x=y=h=0; M={}
    for n in sorted(R,key=lambda n:-R[n][1]):
        w_,h_=R[n]; w2,h2=w_+2*ZAP,h_+2*ZAP
        if x+w2>W: x=0; y+=h; h=0
        M[n]=(x+ZAP,y+ZAP,w_,h_); x+=w2; h=max(h,h2)
    return M,(W,y+h)
def na_list(c,m,u,t): x,y,w,h=m; return x+t/TAU*w,y+(u-c.U[0])/(c.U[-1]-c.U[0])*h # (u,угол) -> точка листа
def list_v_ut(c,m): x,y,w,h=m; X=np.arange(-ZAP,w+ZAP)+.5; Y=np.arange(-ZAP,h+ZAP)+.5; return np.clip(c.U[0]+Y/h*(c.U[-1]-c.U[0]),c.U[0],c.U[-1]),X/w*TAU # строки u, столбцы угла прямоугольника вместе с запасом
