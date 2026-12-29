# Шаблоны промптов

Все промпты — по-английски. Стадии 4 (реестр), 6 (лист), 7 (кейфреймы),
8 (анимация), плюс правка.

---

## Стадия 4 · Реестр элементов

| `@tag` | Файл | Что берём | Что ИСКЛЮЧАЕМ | Постоянное | Переменное | Шоты |
|---|---|---|---|---|---|---|
| `@hero` | `refs/hero-sheet.png` | лицо, причёска, телосложение | фон, подписи, вторую панель | форма, гардероб | поза, состояние | 1–7 |
| `@product` | `refs/pack-3q.png` | упаковку, этикетку, материал | фон, тени, руки | всё | — | 3, 8, 12 |
| `@loc-kitchen` | `refs/kitchen.png` | архитектуру, свет, палитру | случайные предметы на столе | планировка | время суток | 1–4 |

**Колонка «что исключаем» — обязательная.** Именно она лечит перенос фона,
плашки с именами и двоящегося героя.

**Колонки «постоянное / переменное» — вторая обязательная пара.** Референс
сильнее прозы: если на листе объект в одном состоянии, а в тексте сцены в другом,
модель скопирует лист. Переменное свойство отдаётся сцене явным override прямо
в промпте:

```
Do NOT copy which window is lit from the reference: the CONTINUITY line at the end
of this prompt is the only authority on that, and it overrides the sheet.
```

**Референсы держатся на КАДР, а не на шот.** У шота два кадра, и состав между
ними может смениться. Если персонажа в конечном кадре быть не должно — его лист
не прикладывается вовсе.

**Короткий ограничитель области сильнее длинного предложения.** Рабочие формы:
`Environment only.` · `Voice only.` · `Creature only.` · `Set dressing only.`

---

## T1 · Лист персонажа

Отдать скиллу `character-sheet`: одно изображение 16:9, три панели — портрет /
фулл-боди фронт / фулл-боди спина, чистый белый студийный фон. Отдельный лист на
каждый образ гардероба и на каждое **состояние** (трансформация, ранение, другой
костюм) — базовый лист активно тянет героя обратно к дефолту.

Порядок слотов внутри промпта неслучаен, **модели весят ранние токены сильнее**:

```
композиция → «тот же самый оригинальный персонаж на всех видах» → фон →
идентичность → лицо → глаза → брови → волосы → модуль рендера → тело →
гардероб сверху вниз → свет → хвост качества → негативный хвост
```

Три обязательных элемента:
1. `the identical original character in every view` — иначе виды разъезжаются;
2. гардероб **сверху вниз без пропусков**: верх → слои → низ → пояс → обувь →
   украшения → сумка. Пропуск = импровизация модели;
3. негативный хвост: `no text, no watermark, no logos, no frame borders` +
   `single subject only, exactly one person`.

**Альтернативная спека, если лист идёт под фотореалистичного человека:**
одно изображение 16:9, три панели — плотный резкий крупный план головы /
фигура целиком фронт **с обрезанной головой** / фигура целиком спина
**с обрезанной головой**. Голову обрезают, потому что маленькое лицо в полный
рост портит референс: модель достраивает по нему детали лица.
У существ голову НЕ обрезать ни на одной панели.

---

## T2 · Элемент, продукт, пропс

```
Studio product sheet, pure white seamless background, 16:9.
Three panels, left to right: 3/4 hero angle, straight-on front, top-down.
Subject: <product, exact material and finish, exact label text>.
Lighting: soft large key from upper left, subtle rim, true-to-life color.
No props, no hands, no shadows on the backdrop, no text overlays, no logos other
than the product's own.
```

---

## T3 · Локация

```
Location plate, <aspect>, no characters in frame.
<location, architecture, materials, time of day, weather, light direction>.
Lens: <focal length>, <depth>. Palette: 60% <dominant> / 30% <secondary> / 10% <accent>.
<RENDER MODE — выбрать одно, НЕ оставлять по умолчанию>
No people, no characters, no figures, no text, no watermark.
```

**Render mode** — обязательное решение, не умолчание:
- фотореалистичный мир → `Photoreal, cinematic`;
- стилизованный мир → назвать язык рендера, например
  `Stylized 3D animated feature-film CGI, soft matte surfaces`.

⚠️ `Photoreal, cinematic` в стилизованном проекте — анти-лок: воюет со стилем мира.

Два приёма, которые стоят дёшево и почти не используются:
- **двухпанельный лист локации** — фронтальный вид сверху и вид изнутри снизу,
  склеенные в одно изображение. Есть к чему якорить камеру, и не надо грузить
  два файла;
- **стресс-тест локации** — прогнать один шот через 5–6 вариантов плейта и выбрать
  тот, где движение читается правдоподобнее. Локация выбирается как техническая
  переменная, а не как арт-дирекшн.

Плейты снимать **в три четверти, не в лоб** — так они переиспользуются под разные
ракурсы сцены.

⚠️ Ракурс «через плечо» без объявленного персонажа **заставляет модель придумать
человека**. В безлюдных кадрах OTS не писать.

---

## T4 · Лист раскадровки (6 панелей)

Полностью — `storibord.md`. Скелет:

```
BOARD DISCIPLINE: draw exactly the 6 panels described below, in this order, and
nothing else. No revision fields, no notes column, no prop strip, no extra panels,
no studio letterhead.

Storyboard sheet, 6 panels in a 3x2 grid, reading order left to right then top to
bottom. Clean white background, thin black panel borders, even white gutters,
equal panel sizes. Simple confident line art, minimal shading, no colour.
No text inside the panels.

CHARACTER LOCK — identical in every panel: <идентичность + гардероб сверху вниз>.

Panel 1: <крупность и ракурс>. <что происходит>. <движение камеры>. <эффект>.
Panel 2: ...
```

---

## T5 · Кейфрейм шота

**SHOT LOCK обязателен.** Без него плотное описание внешности заставляет модель
скопировать формат листа персонажа: шапку, плашки с именами, полосу эмоций — и
герой двоится.

```
SHOT LOCK: this is a single frame of a film, not a character sheet. No panels,
no labels, no name plates, no emotion strips, no borders. One continuous scene.

Shot <NN>, <aspect ratio>. <Shot size, angle, lens>.
Subject: <@tag> — matches the reference exactly.
Reference use: @Image 1 defines <face / wardrobe / product>. Do not use its
background, layout, or any text from it.
Scene: <blocking — where each subject stands relative to the location and to each other>.
Light: <direction, quality, motivation>. Palette 60:30:10.
<STYLE LOCK — редакция «под кадр»>
Frame this as the FIRST frame of the shot — the action has not happened yet.
CONTINUITY — the state of THIS EXACT FRAME: <что уже произошло к этому моменту
и что ещё нет; состояние расходуемых элементов — заряд, урон, реквизит в руке>.
```

Для последнего кадра — тот же шаблон, но:
```
Frame this as the LAST frame of the shot — the action has just completed.
CONTINUITY — the state of THIS EXACT FRAME: <конечное состояние>.
```

### Сквозной лок непрерывности живёт в двух редакциях

| | T5 · кейфрейм | T6/T7 · анимация |
|---|---|---|
| Что описывает | **состояние на кадре** | **что меняется за шот** |
| Пример | «окно горит, прожилок ещё нет» | «окно пустеет, прожилки зажигаются» |

Один и тот же текст в обоих даёт прямое противоречие внутри промпта, а
конфликтующие указания гасят друг друга. Держать две таблицы — `STATE_FIRST` и
`STATE_ARC` — и вклеивать каждую в свой шаблон. Собирать скриптом, не руками.

### Актёрская задача — отдельным блоком

Из промпта первой теряется именно то, что делает кадр драматургией. Модель ставит
персонажу дефолтное выражение с листа. Лечится прямым запретом на дефолт:

```
NO SMIRK IN THIS SHOT. Eyes locked hard onto the pellet, both brows driven DOWN,
mouth a flat tense line. A confident grin here is a defect.
```

Описывать **эмоцию, а не действие**: «Я не описываю точные действия — я описываю
эмоции, которые персонаж должен испытывать, выполняя эти действия.»
> `slower than tired, slower than exhausted; so slow it barely reads as walking —
> more like being dragged forward by grief`

---

## T6 · Промпт анимации Seedance 2.5

Один шот = один самодостаточный промпт. Пишется в `08-seedance/S<NN>-2.5.txt`.

```
@Image 1 is the first frame. It defines the framing, the character's face and
wardrobe, and the location. Do not add elements that are not in it.
@Image 2 is the last frame. It shows <конечное состояние>.
@Image 3 defines <product> only. Do not use its background.

THIS IS ONE CONTINUOUS SHOT. Do not split it, do not cut, do not change angle.

<SUBJECT> <ACTION — one continuous motion arc>.
<SCENE — only what changes; do not re-describe what is already visible.>

[Stage 1]
Initial state: <...>. Primary event: <...>. End state: <...>.
[Stage 2]
Continue from the previous stage: <what must stay identical>. Primary event: <...>.
End state: <...>.

Camera: <одно движение, ЗАПУСКАЕМОЕ СОБЫТИЕМ — «наезд не начинается, пока не …»>.
Staging: <лок геометрии>. Geography never flips.
Motion: <ТАЙМИНГ движения — отдельный слот>.
Style: <lens, depth, light direction, grade 60:30:10>.
Audio: (<music or ambience>) <<SFX>> {<dialogue>}. Dialogue language: <...>.
No music.
No dialogue and no voices.
```

Правила заполнения:
- **`THIS IS ONE CONTINUOUS SHOT` — первой строкой после референсов**, если шот
  задуман непрерывным. Не помогло — усилить: `It needs to be one continuous shot.
  Don't split it.`;
- **фазы без привязки к секундам**, если шот непрерывный; целые секунды — только
  когда монтаж внутри генерации нужен намеренно;
- у каждой стадии **одно изменение и одно конечное состояние**;
- **одно основное движение камеры на стадию** — конфликтующие команды гасят друг друга;
- **собственность на предмет** проговаривать в каждой стадии («чашка остаётся
  в правой руке»);
- **`Motion:` — отдельный слот, и это принципиально.** Стиль владеет тем, КАК
  ВЫГЛЯДИТ; движение — тем, КАК ДВИЖЕТСЯ. Стилевые слова внутри описания действия
  размывают хореографию, слова движения внутри стиля не исполняются;
- ⚠️ **`film grain` в слоте Style — только для live-action.** В стилизованной
  анимации это анти-лок;
- **не переописывать то, что уже видно на первом кадре.**

Токены слота `Motion:` по семейству стиля — `stili.md`.

---

## T7 · Промпт анимации Seedance 2.0

Тот же шот, другая грамматика. Пишется в `08-seedance/S<NN>-2.0.txt`.

```
<STYLE — стилевая шапка одной плотной строкой: рендер, свет, палитра 60:30:10,
оптика, шаттер, зерно (если live-action)>

@image_1 is the character reference AND the first keyframe — match it 100%.
Use image_1 only for the character; use image_2 for the environment.

<SCENE — одним абзацем: где, кто, что происходит>

Shot 1: <крупность, оптика, движение>. <что происходит>. <эффект inline: [VFX: ...]>.
Shot 2: <...>
Shot 3: <...>

CONSTRAINTS: <aspect>, <slow-motion opt-in или отказ>, no on-screen text,
no logos, no IP characters.
AUDIO: diegetic SFX only. No music. No dialogue.
SFX: <список через запятую>
POSITIVE LOCKS: <что обязано остаться тем же во всех катах>
FORBIDDEN: <список запретов>

Total: <N>s / <N> shots / <aspect>
```

Правила:
- **структура объявляется сверху и повторяется хвостом `Total:`** — это закон 2.0;
- хардкаты внутри генерации здесь **сила, а не слабость**; не тащить сюда `[Stage N]`;
- рампа скорости маркерами `RAMPS TO SLOW MOTION … SNAPS BACK`;
- для POV обязательно писать, **чего камера не делает**:
  `no cuts, no zoom, natural head movement`;
- жанровая подсказка задаётся параметром генерации (`action / horror / comedy /
  noir / drama / epic`), не текстом;
- финал в 4K → `Bitrate = High` (даёт 10-bit цвет).

Мост между версиями, слот в слот — `grammatika-2-0.md`, §«Мост 2.5 ⇄ 2.0».

---

## T8 · Правка и расширение готового клипа (только 2.5)

```
[Edit Goal]
Edit @Video 1. Only from <A>-<B> seconds, <что именно поменять>.

[Source Video Role]
@Video 1 is the sole editing master. It defines the character, room layout, actions,
composition, camera movement, audio, and event order.

[Edit Scope]
Change only <точная область>.

[Content to Preserve]
Keep the character's identity, clothing, expression, position, motion, room structure,
camera movement, dialogue, and ambience.
```

Расширение вперёд стыкуется по последнему кадру исходника; при расширении назад
первый кадр исходника объявляется конечным состоянием.

В 2.0 расширение делается **инструкцией в промпте**, а не режимом:
```
Extend @video1. Continue exactly from the white flash of the last frame.
```

---

## T9 · VFX поверх собственного футажа (только 2.0)

Полный набор блоков и дословные образцы — `grammatika-2-0.md`.
Скелет:

```
=== <НАЗВАНИЕ> — V2V on <<<video_1>>> (~<N>s) ===

⚠️ SOURCE LOCK — READ FIRST ⚠️
Build on <<<video_1>>>. KEEP 1:1: identity, FACE, the EXACT performance and timing;
the exact CAMERA — framing, shot scale, lens, moves, speed; and the source EDIT/cuts.
Do NOT re-frame/re-time/re-angle.

⚡ <ЧТО МЕНЯЕМ — мир, гардероб, добавленный элемент>

⚡ HARD COLOR / LIGHT MATCH
<новые элементы в том же свете, тумане, экспозиции, цветовой температуре и зерне>
Never pasted, never crisper or a different color temp.

⚡ PROPORTION LOCK
<анатомия держится в каждом кадре, без морфинга>

⚡ ANTI-SLOP
<документальный вид вместо чистого CGI>

⚡ SITUATIONAL SFX (diegetic, mandatory)
<звук, синхронный действию>

FORBIDDEN: <список>

~<N>s. <aspect> (match <<<video_1>>>). Diegetic SFX only. No music. No on-screen text.
```

---

## Дисциплина сборки промптов

- **Промпты собираются скриптом из одного источника** (`shots.py` → `build.py`),
  а не пишутся руками в каждый файл. Локи, палитра и лок непрерывности живут в
  одном месте на проект.
- **Не править один и тот же промпт по кругу.** Промпт, распухший от заплаток,
  выбрасывается и переписывается с нуля с теми же handles референсов: «он стал
  слишком длинным и просто перегружает модель».
- **Проверять правку grep'ом по собранному файлу**, а не по намерению:
  правка не закончена, пока не удалено то, что она отменяет.
- **Порядок референсов зафиксировать один раз** и держать во всех шотах.
- Просить у LLM **не больше 5 промптов за раз**.
