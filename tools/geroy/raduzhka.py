# Неяркие глаза (серые, зелёные, чёрные): радужку не видно по цвету, и команда её не находит. Закрашиваем её оранжевым на рабочей копии листа -> refs/k1b_m.png; razmetka.py и obvodka.py берут эту копию сами, в рисунок героя краска не попадает.
# python -X utf8 raduzhka.py <папка героя> x,y,rx,ry,верх ...   Числа - в пикселях листа по lupa.py: середина, радиусы, верх = где кончаются ресницы над радужкой. Нужны три глаза: оба спереди и глаз сбоку.
import sys,numpy as np; from PIL import Image
G=sys.argv[1].rstrip('/')+'/'; a=np.asarray(Image.open(G+'refs/k1b.png').convert('RGB')).copy(); y,x=np.mgrid[:a.shape[0],:a.shape[1]]
for g in sys.argv[2:]:
    cx,cy,rx,ry,t=map(float,g.split(',')); m=((x-cx)/rx)**2+((y-cy)/ry)**2<=1; m&=y>=t+.9*((x-cx)/rx)**2; a[m]=(226,128,30); print('закрашено точек',int(m.sum()))
Image.fromarray(a).save(G+'refs/k1b_m.png')
