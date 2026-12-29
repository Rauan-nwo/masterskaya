# Лист сверху, моя голова снизу, один масштаб: python sravni.py лист.png кадры.png выход.png [z=1] - кадры сняты look.sh имя "0,1,2,3" "" 640 760 4
import sys,json; from PIL import Image
P=json.load(open('pricheska.json',encoding='utf8'))['vidy']; E=json.load(open('mery.json',encoding='utf8')); V=E['vidy']; zc=(E['os_z']-.0)
VI=E.get('sravni') or [(E.get('os_lica',P['pered']['os']),V['pered']['verh'],.286/(V['pered']['podb']-V['pered']['verh'])),(sum(V['pol']['x'])/2,V['pol']['verh'],.286/(V['pol']['podb']-V['pol']['verh'])),(P['bok']['nos']+P['bok']['z']/P['bok']['k'],V['bok']['verh'],P['bok']['k']),(P['zad']['os'],V['zad']['verh'],P['zad']['k'])] # ось вида, строка макушки, метров в пикселе
L=Image.open(sys.argv[1]).convert('RGB'); M=Image.open(sys.argv[2]).convert('RGB'); w,h=M.width//4,M.height; mm=.5/h; O=Image.new('RGB',(M.width,h*2))
# вид: пиксель оси, верх головы (1.900), мм на пиксель
for i,(ax,top,k) in enumerate(VI):
    f=mm/k; x0=ax-w/2*f; y0=top-(1.900-1.735-.25)*-1/k*-1 if 0 else top+(1.900-(1.735+.25))/k; O.paste(L.transform((w,h),Image.AFFINE,(f,0,x0,0,f,y0),Image.BICUBIC),(i*w,0))
O.paste(M,(0,h)); O.save(sys.argv[3])
