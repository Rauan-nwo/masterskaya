// Где лежат three.js, управление Chrome и сборщик: переменная HUMANOIT, иначе node_modules рядом с мастерской (npm install)
import {existsSync} from 'node:fs'; import {fileURLToPath} from 'node:url'
const R=fileURLToPath(new URL('../',import.meta.url)).replace(/\\/g,'/')
const HUM=[process.env.HUMANOIT,R].filter(Boolean).map(x=>x.replace(/\\/g,'/').replace(/\/?$/,'/')).find(x=>existsSync(x+'node_modules/three'))
if(!HUM){console.error('Не нашёл three.js. Запусти в папке мастерской: npm install');process.exit(1)}
export default HUM
