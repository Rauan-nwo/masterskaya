# голос -> губы, звук, общий файл: из golos/: python -X utf8 say.py Вера -> say_Вера.json, audio/voice_Вера.wav
import sys,json,subprocess,os
V=sys.argv[1]; L=json.load(open(f'fish/v_{V}.json',encoding='utf8')); os.makedirs('audio',exist_ok=True)
ST=[['пя́тый','эта́ж','и','ли́фт','коне́шно','не','рабо́тает'],['здра́ствуйте','ва́м','посы́лка'],['сто́п','почему́','она́','ти́кает'],['кто́','э́то','отпра́вил'],['э́то','же','буди́льник','а','я́','уже́','испуга́лась'],['распиши́тесь','во́т','зде́сь']]; GAP=[.45,.75,.60,.38,1.05,.70]
json.dump({'tail':1.6,'lines':[{'file':l['file'],'w':l['w'],'st':s,'gap':g} for l,s,g in zip(L,ST,GAP)]},open(f'audio/zakaz_{V}.json','w',encoding='utf8'),ensure_ascii=False)
r=subprocess.run([sys.executable,'-X','utf8','../../../tools/fish/guby.py',f'audio/zakaz_{V}.json',f'say_{V}.json',f'audio/voice_{V}.wav'],capture_output=True,text=True,encoding='utf8'); print(V,r.stdout.strip(),r.stderr.strip()[-600:]); sys.exit(r.returncode)
