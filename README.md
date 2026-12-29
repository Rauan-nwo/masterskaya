# Мастерская

Инструменты, которыми мы делаем 3D-ролики кодом: аниме-герой ползунками, ходьба, бег и драка, рендер three.js, герой с нуля и скиллы для Claude Code.

**Сайт с игрой и папками: https://rauan-nwo.github.io/masterskaya/**

## Самое быстрое
Ателье героев работает прямо в браузере, ставить ничего не надо: https://rauan-nwo.github.io/masterskaya/atelye.html

## Поставить всё
Нужны Windows, [Node.js 20+](https://nodejs.org), Google Chrome и ffmpeg (`winget install Gyan.FFmpeg`).

```
git clone --depth 1 https://github.com/Rauan-nwo/masterskaya
cd masterskaya
npm install
node start.mjs proverka
```

Без git: скачай архив «Мастерская целиком» на сайте, распакуй и дважды щёлкни `ustanovit.cmd`.
Последняя команда снимет пробный ролик на 7 секунд. Снялся — значит, всё работает.

Есть Claude Code? Скажи ему: «Поставь https://github.com/Rauan-nwo/masterskaya по README, запусти проверку и поставь скиллы».

## Что можно
| Команда | Что будет |
|---|---|
| `node start.mjs atelye` | ателье героев в браузере |
| `node start.mjs rolik "файл.geroy.json" imya` | герой из ателье в ролик |
| `node start.mjs skilly` | скиллы автора — в Claude Code |
| `node start.mjs avtory` | скиллы других авторов, прямо из их репозиториев |

## Что где
- `konstruktor/` — ателье: страница, запас лиц, волос и одежды, сцена-образец.
- `three/` — рендер и готовые части: движение, удар, огонь, дождь, улица, площадь. Шпаргалка — `three/README.md`.
- `tools/` — герой с нуля, голова, тело, одежда, движение и его проверка, голос, разбор канала.
- `spravochnik/` — правила ремесла. Начни с `human-motion.md` и `hero-constructor.md`.
- `skills/` — скиллы для Claude Code. `production/P010-novyy-geroy` — герой-образец с нуля.

## Честно о пределах
- Проверено на Windows 11 с видеокартой NVIDIA. Mac и Linux не проверяли.
- Листы рисунков для героя с нуля делает ChatGPT Plus, голос — Fish Audio. Аккаунты и ключи нужны свои.
- Ключ Fish Audio положи в файл `.fish-api-key.txt` в своей домашней папке.
- Скрипты `.sh` запускаются в Git Bash. Для `tools/` нужен Python: `pip install -r trebovaniya.txt`.
- Для губ и мимики с нуля скачай [ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit) в папку рядом с мастерской, под именем `ict-facekit`.

## Лицензия
Наш код — MIT, см. `LICENSE`. Чужое внутри и его лицензии — `STORONNIE.md`. Инструменты и скиллы других авторов мы не раздаём, а даём ссылки на них.
