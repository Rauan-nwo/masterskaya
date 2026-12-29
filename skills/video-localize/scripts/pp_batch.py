"""Ускоренный ProPainter: один процесс на все отрезки, модели грузятся один раз, RAFT 10 итераций, без записи mp4.
Запуск из рабочей папки ролика:  <propainter-venv>/python pp_batch.py [raft_iter]
Пропускает отрезки, у которых уже есть res/img/frames. Отрезок из одного кадра дублируется (ProPainter требует ≥2)."""
import os,sys,json,time,runpy,shutil
PP=os.environ.get('PROPAINTER','../ProPainter')
RAFT_ITER=sys.argv[1] if len(sys.argv)>1 else '10'
W=os.getcwd(); S=json.load(open(os.environ.get('PP_SEGS','pp/segs.json')))
sys.path.insert(0,PP); os.chdir(PP)
import imageio
imageio.mimwrite=lambda *a,**k: None          # видео-превью не нужны
import model.modules.flow_comp_raft as m1, model.recurrent_flow_completion as m2, model.propainter as m3
cache={}
def cached(mod,name):
    cls=getattr(mod,name); orig_init=cls.__init__
    def __new__(c,*a,**k):
        return cache[name] if name in cache else object.__new__(c)
    def __init__(self,*a,**k):
        if getattr(self,'_pp_cached',False): return
        orig_init(self,*a,**k); self._pp_cached=True; cache[name]=self
    cls.__new__=__new__; cls.__init__=__init__
cached(m1,'RAFT_bi'); cached(m2,'RecurrentFlowCompleteNet'); cached(m3,'InpaintGenerator')
import tqdm as _t; _t.tqdm=lambda it,*a,**k: it
t0=time.time(); done=0
for k,s in enumerate(S):
    d=os.path.join(W,s['dir']); res=os.path.join(d,'res')
    if os.path.exists(os.path.join(res,'img','frames')): continue
    n=len(os.listdir(os.path.join(d,'img')))
    if n==1:
        for sub in ('img','mask'): shutil.copy(os.path.join(d,sub,'00000.png'),os.path.join(d,sub,'00001.png'))
        n=2
    t=time.time()
    sys.argv=['inference_propainter.py','-i',os.path.join(d,'img'),'-m',os.path.join(d,'mask'),'-o',res,'--fp16','--save_frames',
              '--mask_dilation','2','--subvideo_length','60','--neighbor_length','10','--ref_stride','10','--raft_iter',RAFT_ITER]
    try:
        import contextlib,io
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(os.path.join(PP,'inference_propainter.py'),run_name='__main__')
        print(k,n,'frames',round(time.time()-t,1),'s OK',flush=True); done+=n
    except Exception as e:
        print(k,n,'FAIL',repr(e)[:300],flush=True)
    finally:
        import gc,torch; gc.collect(); torch.cuda.empty_cache()
print('total',round(time.time()-t0,1),'s for',done,'frames',flush=True)
