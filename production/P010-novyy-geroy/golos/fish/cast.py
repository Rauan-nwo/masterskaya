# пробы голосов героини: из golos/: python -X utf8 fish/cast.py -> fish/cast.json, потом VERH=700 python ../../../tools/fish/measure.py fish/cast.json
import sys; sys.path[:0]=['fish','../../../tools/fish']; from fishlib import *
from concurrent.futures import ThreadPoolExecutor
VO={'Кира':'911cdc7841634850ba72d88f5ed8c576','Полина':'bf75c2e80b0e441485eeec20330a75fa','Екатерина':'6d23d3209d6849e0b24ddae6f734afe9','Мария':'7adab54c80d34cba8c11463ab1502c9a','Алина':'cde09f575c314ecaa801614c94a738af','Вера':'9871b8df280442ca85831cc470c08043','Алёна':'34d923cdf67f41b1b53b52c0d12a8786','Кассандра':'228ecfe3736543c7b01ee3aed5220fa0'}
LN={'1скука':'[устало, с сарказмом] Пятый этаж... [break] И лифт, конечно, не работает.','2радость':'[бодро, приветливо, с улыбкой] Здравствуйте! [break] Вам посылка.','3страх':'[настороженно, тихо] Стоп. [break] [в панике, испуганно] Почему она тикает?!','4крик':'[кричит от злости] Кто это отправил?!','5смех':'[laughing] Это же будильник! [с облегчением, тепло] А я уже испугалась.','6дерзко':'[дерзко, с усмешкой] Распишитесь. [break] Вот здесь.'}
def odna(a):
    p=stamped(LN[a[1]],VO[a[0]],f'fish/cast/{a[0]}_{a[1]}')[0]; print(a[0],a[1],round(time.time()-t),flush=True); return a[0],a[1],p
if __name__=='__main__':
    os.makedirs('fish/cast',exist_ok=True); J=[(v,l) for v in (sys.argv[1:] or VO) for l in LN]; t=time.time()
    with ThreadPoolExecutor(5) as ex: R=list(ex.map(odna,J))
    R=[(*r,dur(r[2])) for r in R]; json.dump(R,open('fish/cast.json','w',encoding='utf8'),ensure_ascii=False); print(len(R),'реплик за',round(time.time()-t),'с')
