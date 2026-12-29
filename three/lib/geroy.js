// Герой из ателье - в ролик: const h=await izAtelye('geroy.json',st); sc.add(h.hero). Дальше как с любым героем: bindMove(h,запись), h.setFace, h.swing(dt), h.fingers.
// Файл скачивается со страницы (вкладка «Герой»), папку ролика готовит bash konstruktor/v_rolik.sh. Запас частей запись отдаёт сама по адресу /zapas/.
import {konstruktor} from '/lib/konstr.js'
export async function izAtelye(fayl,st){const z=typeof fayl==='string'?await (await fetch(fayl)).json():fayl,K=await konstruktor(async n=>(await fetch('/zapas/'+n)).arrayBuffer(),st),h=await K.sobrat(z);h.imya=z.имя;return h}
