import json,subprocess,os,sys,time
PP=os.environ.get('PROPAINTER','../ProPainter'); PY=os.environ.get('PROPAINTER_PY','../propainter-venv/Scripts/python.exe')
S=json.load(open('pp/segs.json')); W=os.getcwd()
only=set(map(int,sys.argv[1].split(','))) if len(sys.argv)>1 else None
for k,s in enumerate(S):
    if only is not None and k not in only: continue
    d=os.path.join(W,s['dir']); res=os.path.join(d,'res')
    if os.path.exists(os.path.join(res,'img','frames')): continue
    n=len(os.listdir(os.path.join(d,'img')))
    if n==1:  # ProPainter не принимает отрезок из одного кадра — дублируем кадр
        import shutil
        for sub in ('img','mask'): shutil.copy(os.path.join(d,sub,'00000.png'),os.path.join(d,sub,'00001.png'))
        n=2
    t=time.time()
    r=subprocess.run([PY,'inference_propainter.py','-i',os.path.join(d,'img'),'-m',os.path.join(d,'mask'),'-o',res,
        '--fp16','--save_frames','--mask_dilation','2','--subvideo_length','60','--neighbor_length','10','--ref_stride','10'],cwd=PP,capture_output=True,text=True)
    print(k,n,'frames',round(time.time()-t,1),'s', 'OK' if r.returncode==0 else 'FAIL '+r.stderr[-400:],flush=True)
