"""Параметры конкретного ролика: job.json в рабочей папке (cwd). Всё, что зависит от ролика, — здесь."""
import json,os,subprocess
def _probe():
    r=subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames,width,height,r_frame_rate','-of','json','src/in.mp4'],capture_output=True,text=True)
    s=json.loads(r.stdout)['streams'][0]; a,b=map(int,s['r_frame_rate'].split('/'))
    return {'n_frames':int(s['nb_read_frames']),'w':s['width'],'h':s['height'],'fps':a/b}
J={'cuts':[],'overlay_zones':[],'sign_frames':[]}
if os.path.exists('job.json'): J.update(json.load(open('job.json',encoding='utf-8')))
if 'n_frames' not in J:
    J.update(_probe()); json.dump(J,open('job.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
N=J['n_frames']; W=J['w']; H=J['h']; FPS=J['fps']
