# Стили — каталог с готовыми формулировками

Стиль выбирается на стадии 3 и после этого **не обсуждается в каждом промпте**:
он живёт в одном месте (`03-canon/style-lock.md`) и подставляется во все промпты
скриптом. Лок держится в двух редакциях — под кадр и под клип ([[F03]]).

> ⚠️ **Уровень доверия файла — самый низкий из всех справочников.**
> Целевой ресёрч по стилевым формулировкам и словам-магнитам фотореализма
> **проверяемых источников не нашёл вообще**: ни одного вендорского или
> исследовательского документа, который бы связывал конкретные слова с конкретным
> поведением видеомодели. Официальная формула шести слотов написана под фотореализм
> и об анимационном тайминге, squash & stretch и стилизованных эффектах не говорит
> ничего.
>
> Что здесь есть на самом деле: формулировки из опубликованных продакшн-библиотек
> (Higgsfield, AtlasCloud) — то есть **то, что практики ПИШУТ**, — плюс перенос
> классического ремесла на промпт, плюс наши прогоны. Это рабочий материал, а не
> справочник поведения модели. **Каждый лок проверяется одним черновым кадром
> до того, как уйдёт в пакет.**

Все формулировки — по-английски, вставляются в слот `Style` (2.5) или в стилевую
шапку (2.0).

---

## Главное правило: стиль держится рендер-процессом, а не именем студии

«Ghibli style» — пожелание. `cel shading, flat color tones, clean manga-style
outlines, no gradients` — задание. Имена студий и режиссёров работают **как
довесок** к описанию процесса, а не вместо него.

Обратное тоже верно: имя оператора или режиссёра несёт целый визуальный язык
одним токеном (`Villeneuve register`, `Deakins lighting`) — но только поверх
описанной механики.

---

## Магниты фотореализма — слова, которые ломают стилизацию

Каждое из них включает фотографию, даже если рядом написано «cartoon».
**В стилизованном проекте вычищать из промптов целиком.**

| Группа | Слова |
|---|---|
| Разрешение и детализация | `8k` · `4k` · `ultra detailed` · `hyperdetailed` · `sharp focus` · `high detail texture` |
| Фотоаппарат | `DSLR` · `raw photo` · `85mm f/1.4` · `ARRI ALEXA` · `shot on …` |
| Кожа и материал | `subsurface scattering` · `skin texture` · `pore-level realism` · `vellus hair` · `capillary flush` |
| Свет и рендер | `photorealistic` · `realistic lighting` · `perfect lighting` · `Unreal Engine` · `ray-traced` · `volumetric lighting` |
| Плёнка | **`film grain`** · `halation` · `chromatic aberration` · `focus breathing` |
| Общее | `cinematic` без адреса источника света · `flawless skin` · `vibrant` |

Три пояснения, без которых список вреден:

1. **`film grain` — не универсальный враг.** В live-action он лечит «слишком
   чистую ИИ-картинку». В стилизованной анимации он анти-лок. Возвращается
   осознанно и пишется отдельной строкой, а не живёт в дефолтном префиксе.
2. **`3D render` в негативе держат только ПЛОСКИЕ 2D-стили.** Для объёмных
   (клэй, стоп-моушн, 3D-игрушка) его выбрасывают — он дерётся с нужным видом.
   А `photorealism` в негативе остаётся всегда.
3. **`4k / 8k / ultra detailed` включают пластик, а не выключают его.** Апскейл
   пластик усиливает. Лечится просьбой о фактуре:
   `visible surface texture, uneven tone, worn edges, natural colour balance.
   No glamorization, no heavy retouching.`

**Конструкция «zero X»** — самый жёсткий способ снять магнит. Пишется в одну
строку с форматом:

```
2D manga animation. 16:9. 15s. Black and white only — zero color.
Flat 2D hand-drawn ink — zero 3D, zero CGI.
```

Работающие варианты: `zero color` · `zero 3D, zero CGI` · `no animation styles` ·
`no grey` · `no gradients`.

⚠️ Помни, что негатив в 2.5 официально поддержан только для субтитров и звука
(`grammatika-2-5.md`). Негатив по стилю **обязан идти в паре с позитивом**:
сказать не только чего нет, но и что есть вместо этого.

---

## Каталог стилей

### 2D cel-аниме

```
bold 2D anime illustration, cel-shaded flat coloring, thick confident outlines,
warm amber and muted earth tones with cool electric blue holographic accents,
anime speed lines and impact frames, 2.35:1 widescreen, 24fps
```

Словарь рендера: `cel shading` · `soft line art` · `flat color tones` ·
`clean manga-style outlines` · `limited color palette` · `held frames`.

Тайминг — отдельно от стиля и это принципиально:
```
Punchy anime timing with held frames, not constant motion.
```

Анти-магниты для аниме: `avoid: photorealistic, 3D render, western cartoon style,
realistic skin texture, oversaturated colors`.

Символические эффекты — самый дешёвый слой выразительности: капли пота, знаки
удивления, линии скорости. Передают эмоцию и удар без всякой физики.

### Ч/б сэйнэн-манга

```
2D manga animation. 16:9. Black and white only — zero color. Flat 2D hand-drawn ink
— zero 3D, zero CGI. Hard ink outlines, variable stroke weight. Halftone dots in all
midtone regions. Scanline noise grain every frame.
```

Для листа персонажа под этот стиль:
```
STYLE: 1980s–90s seinen manga ink — bold black lines, cross-hatching, screentone dots,
no color, no grey. High contrast black & white on aged paper. Thick pen nib linework,
ink bleed on heavy blacks.
```

Звук можно давать кандзи-ономатопеей прямо в промпт (`ドスッ` на приземление,
`カチッ` на щелчок) — приём из опубликованной библиотеки.

### Западная ТВ-мультипликация

```
flat 2D television animation, bold uniform outlines, simple shapes, limited palette
of flat fills, no gradients, no rendering, simple limited animation on twos,
soft bouncy easing
```

Слот движения: `simple limited animation on twos, soft bouncy easing`.

### 3D CG полного метра (Pixar / DreamWorks)

```
montage, multi-shot 3D animated feature film, vibrant glossy CGI render,
Pixar-quality stylized animation, expressive cartoon performance, cinematic lighting,
depth of field mastery, dappled bright daylight, lush saturated palette
```

⚠️ В опубликованном образце рядом стоит `subsurface-scattered fur and skin` —
это магнит фотореализма. Держать его можно только если мир заявлен как
фотореалистичный CG; в маскот-проекте вырезать.

Слот движения: `springy bouncy friendly motion (hops, wobbles, blinks), smooth
gentle camera moves`; с комедией — `lively springy motion with comedic accents
(sweat drops, surprise marks, whoosh effects)`.

### Chibi / low-poly игрушка

```
chibi low-poly 3D aesthetic: small rounded chunky bodies with oversized expressive
heads, smooth soft polygon surfaces, cinematic warm lighting, soft depth of field,
2.35:1 widescreen, 24fps
```

### Стоп-моушн, клэй, кукла

```
3D claymation cinematic — soft moldable clay texture on every surface, visible
fingerprint and tool marks on clay forms, deep crimson atmosphere with orange fire
glow from below, cool pale moonlight from above, 2.35:1 widescreen, 24fps
```

Киберпанк-вариант того же семейства:
```
3D claymation cinematic — soft clay texture on all surfaces, cyberpunk night
environment with neon magenta/cyan/purple lighting, deep slow-motion physics
throughout except teleportation detonation
```

Слот движения: `smooth simple handcrafted motion, subtle stop-motion feel`.
`3D render` из негатива здесь **убрать** — стиль объёмный.

### Бумага, papercut, рукодельное

```
paper cut-out animation, layered construction paper with visible fibre edges and
slight drop shadows between layers, flat matte surfaces, hand-made imperfection,
gentle hinge-joint motion
```

### Пиксель-арт / 8-bit

```
pixel art animation, strict low-resolution pixel grid, hard-edged pixels with no
anti-aliasing, limited indexed palette, chunky dithering for gradients, sprite-based
motion on a fixed frame rate, no smooth interpolation, no blur
```

Ключевое — `no anti-aliasing` и `no smooth interpolation`: без них модель мылит
пиксель обратно в градиент.

### Комикс / графический роман / ligne claire

```
2D French graphic novel style, ligne claire — uniform clean contour lines,
flat unshaded color fills, precise draughtsmanship, printed-page palette,
visible panel logic in the composition
```

### Моушн-графика и explainer

```
snappy motion-graphics collage, flat vector shapes, staggered spring entrances with
slight overshoot, clean geometric layout, solid brand-color fills, no photographic
texture, no depth of field
```

Три формулировки, окупающиеся сильнее прочих в этом семействе:
- **стаггеринг** — `elements enter staggered — A, then B, then C, never simultaneously`
  (перечисление через запятую даёт ввод одним кадром и читается как слайд);
- **глаголы прибытия** — `snaps into place · stamps down · drops with a bounce · settles`
  (наречия `smoothly`, `gracefully` гарантируют невесомость);
- **moving hold** — `a moving hold — nearly still, only breathing and one slow blink,
  not frozen dead` + `motion starts on frame 1, no opening freeze`.

### Игровой рендер (AAA cinematic + HUD)

```
AAA video-game cinematic — Unreal Engine 5 real-time in-engine render, open-world
cutscene aesthetic with LIVE GAMEPLAY HUD. Lumen GI, Nanite micro-geometry,
screen-space reflections. Hyperreal but unmistakably GAME-RENDERED.
NOT live-action, NOT film.
```

HUD задаётся отдельным слоем и должен быть объявлен закреплённым:
```
HUD LAYER — flat 2D screen-space UI in chartreuse #d1ef17, crisp vector icons,
semi-transparent panels. STAYS PINNED on every shot (numbers may tick, layout locked).
```

### Реалистичное кино

Задавать эпоху и плёнку, а не «cinematic»:
```
Arri Alexa 65, anamorphic 2.39:1, no lens flare. 40mm anamorphic, shallow depth,
creamy oval bokeh. Kodak 5219 35mm emulation, fine grain, halation.
Natural light only, low golden hour from camera left, contre-jour, golden rim.
Operator-led handheld, breath in frame, never gimbal smooth. Dirty foreground.
```

Три слова, несущие всю доктрину «дорогого» кино: **dirty · breath in frame ·
never gimbal smooth.** Идеально гладкое движение камеры — тэлл ИИ, потому что
в реальности за камерой стоит дышащий человек.

Грейд задавать именами образов, а не палитрой:
`teal shadow grade with warm skin tones, high contrast` ·
`bleach bypass: heavily desaturated, high contrast, silvery highlights` ·
`warm 35mm film look with soft halation`.

Правило 60:30:10 переносится дословно и работает:
`muted palette: 60% cold grey, 30% bleached white, 10% single olive accent`.

### Документалка

```
observational documentary look, available light only, long lens from a distance,
imperfect framing with reframing mid-shot, subject unaware of camera,
natural colour balance, no grade
```

### VHS / аналог / found footage

```
degraded VHS transfer, heavy tape noise and dropouts, chroma bleed on saturated
edges, tracking distortion bands, soft low-resolution focus, interlaced comb
artifacts on motion, blown highlights, timestamp burn-in
```

Приём, который стоит красть: **грейд под убитую телетрансляцию прячет артефакты
генерации.** Ошибка модели становится стилем, а не браком.

### Продуктовый гиперреализм / packshot

```
8K photorealistic editorial product commercial, cinematic and moody, deep black
crush, extreme macro on material transitions, single motivated key with hard rim,
true-to-label colour, hero packshot with clean negative space for the logo
```

Композиционное правило рекламного финала: **правая треть кадра намеренно пустая
под логотип**, камера статична.

### ASMR / food

```
extreme macro tactile food photography in motion, single hard key raking across the
surface, visible micro-texture — crumb, condensation, fibre, syrup thread,
slow deliberate motion, one product sound in absolute foreground, no music
```

Один продуктовый звук на ролик — хруст, щелчок, шипение. Это и есть тактильная
реклама: слабую картинку зритель простит быстрее, чем плохой звук.

### UGC / iPhone

```
handheld smartphone footage, front-facing camera, slightly overexposed window light,
imperfect framing, natural unpolished skin, ambient room noise, no colour grade,
no cinematic lighting
```

Вылизанное проигрывает UGC по hook rate примерно на треть — не «портить нарочно»,
а честно снимать в этой грамматике.

### Нуар

```
film noir, hard single-source key with deep unlifted shadows, venetian-blind
slat shadows across the face, wet asphalt with specular reflections, high-contrast
black and white, low camera height, cigarette haze in the beam
```

### Вестерн

```
sun-bleached anamorphic western, wide vistas with the horizon low in frame,
dust haze and heat shimmer, amber and dust-blue palette, long lens compression on
approaching figures, hard midday shadows
```

### Киберпанк

```
neon-drenched cyberpunk night, wet streets doubling every light source, magenta and
cyan practicals as the only key, volumetric haze, heavy atmospheric depth,
signage as the dominant light, deep blacks with no fill
```

### Хоррор

```
horror, underexposed frame where most of the image is unreadable, single weak
practical off-screen, negative space held too long, camera slightly too low and
too close, no score, only room tone
```

У Seedance 2.0 есть отдельная **жанровая подсказка** `genre: horror` — для этого
стиля её стоит включать (2.5 её не имеет).

---

## Консистентность стиля между шотами

Пять механизмов, по возрастанию силы:

1. **Стилевой лок текстом** — одна и та же формулировка в каждом промпте,
   подставляется скриптом, а не копируется руками.
2. **Стилевой ключ картинкой.** Сначала генерится ОДИН эталонный кадр стиля,
   и он подаётся якорем во все ассеты. Донорские референсы при этом объявляются
   донорами: `use image 2 as a style reference ONLY — do NOT use the character
   from it. Create a NEW original character.`
3. **Hero shot anchoring.** В каждой локации лочится один эталонный кадр по свету
   и тону, переходные кадры экстраполируются между эталонами. Решает дрейф света
   внутри локации.
4. **Пре-грейдинг в картинках.** ~90 % финального грейда запекается в кейфреймы
   ДО анимации; в монтаже дожимаются оставшиеся 10 %. Это наш метод по умолчанию.
5. **Лист персонажа + повтор описания дословно.** Идентичность и гардероб
   пишутся один раз и повторяются **тем же текстом** в промпте сториборда и
   в промпте видео.

Дополнительно: **лок ассетов шире героев** — карточками регистрируются массовка,
реквизит и локации, иначе они дрейфуют между сценами.

---

## Четыре характерных отказа в плоской 2D-анимации

Названы отдельно, потому что в фотореалистичной генерации их не бывает:

| Отказ | Симптом |
|---|---|
| **line boil** | контуры дрожат и ползут от кадра к кадру |
| **color crawl** | плоские заливки мерцают и плывут по тону |
| **identity drift** | пропорции лица и волос меняются между шотами |
| **hand / limb melt** | плоские кисти сворачиваются в комок на движении |

Лечится не промптом, а референс-дисциплиной: лист персонажа под ровным светом,
приложенный ко всем шотам, плюс имя персонажа в каждом промпте.

---

## Отдельно: у маскота плывёт КАТЕГОРИЯ, а не черта

У фотореалистичного лица дрейфует разрез глаз внутри известного класса «лицо».
У маскота **нет сильного среднего** в обучающих данных, поэтому модель тянет
объект к ближайшему знакомому классу целиком: соломинки → бамбук, серый город →
руины, безликий комок → череп.

Лечится сборкой с числом, а не прилагательным:
> He is made of MANY THIN drinking straws, never of a few thick tubes. Twenty or
> thirty gathered into each limb and LASHED with cord at every joint.
> Not bamboo, not cane, not reeds, not wood, not rope, not garden hose.

**Правило 20 % кадра.** Лицу нужно занимать примерно пятую часть кадра и больше,
иначе дрейф черт накапливается. Следствие жёсткое: фоновое лицо не «плохо
получится», а **не может получиться** — значит, его нельзя рендерить как лицо.

---

## Что честно не проверено

- Полный список слов-магнитов выведен обратной логикой и практикой, а не замером;
  авторитетного источника не существует.
- Официальной документации по анимационному тайминингу у видеомоделей нет:
  три независимые проверки гайдов Seedance дали ноль упоминаний squash & stretch,
  мультипликационного тайминга и стилизованных эффектов. Формула шести слотов
  написана под фотореализм.
- Масштаб персонажа относительно мира: подтверждено, что проблема реальна;
  решения промптом нет.
