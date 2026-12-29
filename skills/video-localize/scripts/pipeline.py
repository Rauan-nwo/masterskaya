"""Локализация шортса за 4 команды (запуск системным python; рабочая папка создаётся сама):
  python pipeline.py prep "<путь к mp4>" <slug>   — папка ./video-jobs/<год>/<slug>, Whisper, Demucs, поиск текста, склейки
  (Claude пишет ru_lines.json — перевод с метками S2)
  python pipeline.py voice <slug> [voice_id]      — Fish, подгонка по таймингу, проверка Whisper, сведение с фонограммой
  python pipeline.py captions <slug>              — фрагменты подписей, русский текст по ним, ru.srt
  (Claude правит chunks.json по chunks_log.txt)
  python pipeline.py render <slug> [имя файла]    — стирание LaMa + русские подписи + звук, копия в Downloads, проверка OCR
Надписи внутри сцены (таблички, вывески) — только по просьбе пользователя: planar/overlays/textboxes в job.json, см. SKILL.md."""
import sys, os, subprocess, json, shutil, datetime, time

SK = os.path.dirname(os.path.abspath(__file__))
FW = os.path.expanduser('~/.claude/skills/faster-whisper/.venv/Scripts/python.exe')
SEP = '../sep-venv/Scripts/python.exe'
GPU = '../propainter-venv/Scripts/python.exe'   # torch cu128 — для LaMa
SYS = sys.executable
VOICE = '61a282fd80014a9d9e98af25b6c3a8ef'                # Wan04, рассказчик RU


def jobdir(slug):
    return f'./video-jobs/{datetime.date.today().year}/{slug}'


def sc(name):
    return os.path.join(SK, name)


def run(cmd, **k):
    t = time.time()
    r = subprocess.run(cmd, **k)
    label = os.path.basename(str(cmd[2] if cmd[1] == '-I' else cmd[1])) if len(cmd) > 2 else cmd[0]
    print(f'  [{round(time.time() - t)} с] {label}', flush=True)
    if r.returncode:
        sys.exit(f'ОШИБКА: {cmd}')
    return r


def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    return float([l for l in r.stderr.splitlines() if l.strip().startswith('I:')][-1].split()[1])


def prep(src, slug):
    D = jobdir(slug)
    os.makedirs(D + '/src', exist_ok=True)
    os.chdir(D)
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                    '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
    if (pr['width'], pr['height']) == (720, 1280):
        shutil.copy(src, 'src/in.mp4')
    else:   # скрипты рассчитаны на 720×1280
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf',
             'scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2', '-c:a', 'copy', 'src/in.mp4'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'src/in.mp4', '-ac', '1', '-ar', '16000', 'in16.wav'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'src/in.mp4', '-ar', '44100', 'mix.wav'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'src/in.mp4', '-vf', 'fps=1/3,scale=180:-1,tile=8x3', '-frames:v', '1', 'sheet.png'])
    bg = [subprocess.Popen([SEP, '-I', '-m', 'demucs', '-n', 'htdemucs', '--two-stems=vocals', '-o', 'sep', 'mix.wav'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
          subprocess.Popen([SYS, '-I', sc('det_all.py'), 'src/in.mp4', 'det_all.json', '2'], stdout=subprocess.DEVNULL)]
    run([FW, '-I', sc('transcribe_words.py'), 'in16.wav'], stderr=subprocess.DEVNULL)
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=start_time', '-select_streams', 'v:0', '-of', 'csv=p=0',
                        'src/in.mp4'], capture_output=True, text=True)
    st = float(r.stdout.strip() or 0)
    n_, d_ = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', 'src/in.mp4'], capture_output=True, text=True).stdout.strip().split('/')
    fps = float(n_) / float(d_)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'src/in.mp4', '-vf', "select='gt(scene,0.2)',showinfo", '-f', 'null', '-'],
                       capture_output=True, text=True)
    cuts = sorted({round(float(x.split('pts_time:')[1].split()[0]) * fps) - round(st * fps) for x in r.stderr.splitlines() if 'pts_time:' in x})
    json.dump({'cuts': cuts, 'overlay_zones': [], 'sign_frames': []}, open('job.json', 'w'), indent=1)
    for p in bg:
        p.wait()
    print('ГОТОВО prep:', D, '— дальше перевод в ru_lines.json (en.json — исходный текст, sheet.png — кадры)')


def voice(slug, vid):
    D = jobdir(slug)
    os.chdir(D)
    if vid.startswith('vg:'):   # VoiceGen (Cartesia): vg:<voice_id>[:скорость_%]
        parts = vid.split(':')
        run([SYS, sc('synth_vg.py'), D, parts[1], parts[2] if len(parts) > 2 else '105'], stdout=subprocess.DEVNULL)
    else:
        run([SYS, '-I', sc('synth.py'), D, vid, '1.08', '0.7'], stdout=subprocess.DEVNULL)
    r = run([SYS, '-I', sc('trim.py'), D], capture_output=True, text=True)
    over = [l for l in r.stdout.splitlines() if 'ratio' in l and float(l.split('ratio')[1]) > float(os.environ.get('MAXR', '1.10'))]
    if over:
        print('СОКРАТИ фразы (не влезают даже с ускорением 1.10):\n' + '\n'.join(over))
        sys.exit(2)
    run([SYS, '-I', sc('build_voice.py'), D], stdout=subprocess.DEVNULL)
    run([FW, '-I', sc('chk.py'), 'ru_voice.wav', 'chk_ru.txt'], stderr=subprocess.DEVNULL)
    g = lufs('sep/htdemucs/mix/vocals.wav') - lufs('ru_voice.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'sep/htdemucs/mix/no_vocals.wav', '-i', 'ru_voice.wav', '-filter_complex',
         f'[1]volume={g:.2f}dB,aformat=channel_layouts=stereo[v];[0][v]amix=inputs=2:normalize=0,alimiter=limit=0.95:level=false[a]',
         '-map', '[a]', '-ar', '44100', 'ru_mix.wav'])
    print('ГОТОВО voice. Сверь chk_ru.txt (распознанный русский голос) с ru_lines.json.')


def captions(slug):
    D = jobdir(slug)
    os.chdir(D)
    for s in ('capboxes.py', 'chunks_en2.py', 'filter_boxes.py'):
        run([SYS, '-I', sc(s)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    run([SYS, sc('ru_chunks.py')], stdout=subprocess.DEVNULL)
    C = json.load(open('chunks.json', encoding='utf-8'))
    J = json.load(open('job.json'))
    with open('chunks_log.txt', 'w', encoding='utf-8') as f:
        for i, c in enumerate(C):
            f.write(f"{i:2d} {c['a'] / J['fps']:5.1f}-{(c['b'] + 1) / J['fps']:5.1f} s{c['sent']:2d} | {c['ru']}\n")
    run([SYS, '-I', sc('make_srt.py')], stdout=subprocess.DEVNULL)
    print('ГОТОВО captions: проверь разрывы в chunks_log.txt, правки — в chunks.json (поле ru).')


def render(slug, name):
    D = jobdir(slug)
    os.chdir(D)
    run([GPU, '-I', sc('final.py'), 'out_ru.mp4'])
    dl = os.path.expanduser('~/Downloads')
    shutil.copy('out_ru.mp4', os.path.join(dl, name + '.mp4'))
    shutil.copy('ru.srt', os.path.join(dl, name + '.srt'))
    run([SYS, '-I', sc('verify_en.py'), 'out_ru.mp4', '5', 'verify.json'])
    run([SYS, sc('verify_filter.py'), 'verify.json'])
    print('ГОТОВО render:', os.path.join(dl, name + '.mp4'))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'prep':
        prep(sys.argv[2], sys.argv[3])
    elif c == 'voice':
        voice(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else VOICE)
    elif c == 'captions':
        captions(sys.argv[2])
    elif c == 'render':
        render(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else sys.argv[2] + ' - RU')
    else:
        print(__doc__)
