# Рисунок тела слоями: тень, глубокая тень, чернила, ткань, складки ткани. Каждый слой - плавное число вокруг края (128 - сам край), поэтому край ровный при любом размере, а силу рисунка мышц можно менять.
# python -X utf8 sloi.py <list0.png> <mery.npz> <куда sloi.npz>
import sys,time; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G,binary_opening,binary_dilation,grey_closing,label,distance_transform_edt as edt; from chast import zagruzit; from karta import *
from concurrent.futures import ThreadPoolExecutor
def disk(r): y,x=np.mgrid[-r:r+1,-r:r+1]; return x*x+y*y<=r*r
def kray(m,s): # мягкая доля 0..1 -> расстояние до ровного края, точек; плюс внутри
    q=G(m.astype('f4'),s); b=q>.5; d=np.where(b,edt(b)-.5,.5-edt(~b)); near=np.abs(d)<2.5; g=np.hypot(*np.gradient(q))+1e-4; return np.where(near,np.clip((q-.5)/g,-3,3),d) # у самого края - точнее пикселя
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def krupnoe(m,n): # крошки меньше n точек убрать
    q,_=label(m>.4,np.ones((3,3))); return np.where(np.bincount(q.ravel())[q]>=n,m,0)*(q>0)
def sloi(a,Y,verh=None): # a - цвет куска 0..255, Y - высота точки тела, м; verh - где чёрных пятен не бывает, только линии (верх стопы и пальцев)
    l=a@np.array([.3,.6,.1],'f4'); cl=binary_opening(l<66,disk(8)); cl=binary_dilation(cl,disk(8))&(l<80)&(Y>.112)&(Y<1.118); cl=G(cl.astype('f4'),3)>.5; ls=np.where(cl,250,l); lc=np.where(cl,l,46)
    t=1-st(196,232,ls); d=1-st(150,172,ls); d*=1; k=1-st(70,132,ls); ct=1-st(33,41,lc); ck=1-st(9,21,lc)
    ch=lambda q,r:grey_closing(q,size=(r,r))-q # тонкий тёмный штрих: темнее всего, что вокруг, и темнее самой тени (184) - иначе узкий хвост тени станет чёрным
    k=krupnoe(np.maximum(k,st(24,52,ch(G(ls,.6),15))*(1-st(138,164,ls))),45); ck=krupnoe(np.maximum(ck,st(7,14,ch(G(lc,.6),13))*(1-st(17,24,lc))),60); t=krupnoe(t,60)
    d=np.where(binary_opening(d>.5,disk(5)),d,0) # глубокая тень - только пятнами, а не каймой линий
    if verh is not None: p=binary_dilation(binary_opening(k>.4,disk(5)),disk(3))&verh; k=np.where(p,0,k); d=np.where(verh,0,d)
    return np.stack([kray(np.maximum(t,k),1.7),kray(d,2.2),kray(k,.8),kray(cl,2.),kray(ct,1.7),kray(ck,.8)],-1)
def pokrasit(S,sila=1.,c=dict(svet='#f6f6fc',ten='#bdb8c9',glub='#a396a6',chern='#1c1a24',tkan='#2d2e31',tkan_ten='#1c1b1e',tkan_chern='#050507')): # слои -> готовый цвет; sila - сила рисунка мышц: 1 как на листе, меньше - линии тоньше и пропадают
    h=lambda x:np.array([int(x[i:i+2],16) for i in (1,3,5)],'f4'); a=lambda d,o=0:np.clip(d+o+.5,0,1)[...,None]; o=(sila-1)*np.array([14,14,5]); q=h(c['svet'])+0*S[...,:1]; q=q+(h(c['ten'])-q)*a(S[...,0],o[0]); q=q+(h(c['glub'])-q)*a(S[...,1],o[1]); q=q+(h(c['chern'])-q)*a(S[...,2],o[2])
    t=h(c['tkan'])+0*S[...,:1]; t=t+(h(c['tkan_ten'])-t)*a(S[...,4]); t=t+(h(c['tkan_chern'])-t)*a(S[...,5]); return np.clip(q+(t-q)*a(S[...,3]),0,255).astype('u1')
def kraska(S,sila=1.,c=None): # то же полосами в несколько потоков, S - целые из sloi.npz
    f=lambda b:pokrasit(b.astype('f4')/8,sila,**({'c':c} if c else {})); return np.concatenate(list(ThreadPoolExecutor(6).map(f,np.array_split(S,24))))
if __name__=='__main__':
    t0=time.time(); A=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype('f4'); L=zagruzit(sys.argv[2]); M,(w,h)=plan(L); out=np.full((h,w,6),-127,'i1')
    def one(n):
        c=L[n]; x,y,w_,h_=M[n]; s=np.s_[y-ZAP:y+h_+ZAP,x-ZAP:x+w_+ZAP]; u,t=list_v_ut(c,M[n]); O,d=c.luchi(u,t[::8]); R=c.iz(c.R,np.repeat(u[:,None],len(t[::8]),1),np.repeat(t[None,::8]%TAU,len(u),0)); Y=np.repeat((O+d*R[...,None])[...,1],8,1)[:,:len(t)]; ver=np.repeat(d[...,1]>-.25,8,1)[:,:len(t)] if n[:3]=='nog' and n[3:].isdigit() or n=='stopa' else None; out[s]=np.clip(sloi(A[s],Y,ver)*8,-127,127).round()
    list(ThreadPoolExecutor(4).map(one,L)); np.savez_compressed(sys.argv[3],S=out); Image.fromarray(kraska(out)).save(sys.argv[3].replace('.npz','.png')); print(f'{time.time()-t0:.1f} с')
