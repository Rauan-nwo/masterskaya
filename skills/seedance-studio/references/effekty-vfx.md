# Эффекты и VFX

Читать, как только в шоте появляется эффект, переход или разрушение.

## Главный закон: эффект проектируется, а не симулируется

Эффект в кино исторически делает отдельный департамент, и он **проектируется как
элемент с собственным языком формы**. Отсюда главная ошибка промпта: описывать
эффект физическими параметрами (плотность, скорость, турбулентность) — это прямая
дорога в фотореалистичный симулятор.

**Огонь, взрыв, кровь, стекло, дым модель по умолчанию рендерит фотореалистично**,
потому что физические параметры уходят в симулятор. Запрет `no photoreal fire`
проваливается: запрет без замены не держится ([[F06]]).

## Формула: «X в этом мире — это не A, а B»

Эффект не запрещается, а **заменяется каноническим внутримировым эквивалентом
с одной фиксированной картинкой**:

```
Explosions are not fire — they are a white mint flash of icy vapour and mint
crystals. No fire, no blood, no smoke, no ash.
```

```
Death in this world is one single image: the body collapses into clean WHITE POWDER.
```

Эквивалент пишется **один раз в канон** и оттуда подставляется во все промпты.
Два разных описания одного эффекта в разных шотах = два разных эффекта на экране.

## Шесть поддерживающих формулировок

Работают поверх канонического эквивалента, в любом стилизованном мире:

| Приём | Формулировка |
|---|---|
| Эффект как элемент, не симуляция | `designed as a separate animated element with its own shape language, not a physical simulation` |
| Силуэт вперёд деталей | `reads as one clean recognizable silhouette from a distance, not a cloud of scattered particles` |
| Число вместо «много» | `5–8 hero shapes, not a dense particle field` |
| Дискретные ступени тона | `2–3 discrete colour bands, hard-edged highlight, no smooth photographic gradient` |
| Смаз вместо моушн-блюра | `stretched cartoon smear frame instead of photographic motion blur` |
| Фазы с явным весом | `phase 1: cracks spread instantly; phase 2: shards separate slowly, held in the air a beat longer than real gravity; phase 3: pieces settle with a soft bounce` |

**Про число.** Без указания ЧИСЛА ступеней модель даёт continuous tone, то есть
фотографию. `2–3 discrete colour bands` — это и есть переключатель «рисовано».

## Разметка эффекта внутри промпта

**Seedance 2.0** — inline в квадратных скобках прямо внутри описания действия.
Приём назван в официальном гайде:

```
[VFX: branching electric circuits pulsing with white-blue current, sparks jumping
between fingers]
```

**Seedance 2.5** — эффект живёт в слоте `Action` (что происходит) и `Style`
(как выглядит). Отдельного синтаксиса нет; квадратные скобки читаются как обычный
текст и вреда не приносят, но и парсинга не дают.

## Рампа скорости — готовая грамматика

Маркеры из официальной библиотеки 2.0, работают и как описание фазы в 2.5:

```
RAMPS TO SLOW MOTION as [the peak of the action], every detail suspended —
SNAPS BACK to full speed on [the release]
```

`speed ramp` есть в официальном белом списке камерных приёмов 2.5 — то есть термин
исполняется по названию.

**Два применения одного средства:**
1. **Лекарство от морфинга** ([[F02]]) — на резком движении модель разваливается;
   замедление на падении ~30 %, на ударе ~40 % чинит это. Проверено на прогоне.
2. **Комедийный инструмент** — замах, пауза, панч. Мы пользуемся только первым.

⚠️ Рампу на всю длину клипа надёжнее делать в посте, чем просить у модели.

## Переходы

Официальное требование 2.5: переход задаётся **двумя вещами сразу** — точкой
запуска (таймкод) и способом. Одного «then it cuts to» недостаточно.

| Переход | Как писать |
|---|---|
| **Whip pan** | `holds composition A perfectly static, then executes ONE violent horizontal whip pan to the left — a 0.4-second full-blur smear` |
| **Match cut** | склейка по совпадению формы или движения; описывается формой, которая совпадает: `the round lid fills the frame and becomes the full moon in the next shot` |
| **Film burn** | `an amber-orange chemical burn ignites from the edges and crawls inward, emulsion bubbling, sprocket holes flashing, charring to embers, then burning through` — 10–14 кадров, hard in and out |
| **Белая вспышка как склейка** | приём из 8-стилевого фильма: телепорт = вспышка, и следующая генерация начинается `Extend @video1. Continue exactly from the white flash of the last frame.` |
| **Light wipe / object wipe** | объект или блик проходит через кадр и закрывает его целиком — задаётся как действие, а не как эффект |
| **Rack focus вместо склейки** | перенос смысла без монтажного стыка, см. `kamera.md` |
| **Hard match-cut на действии** | `All internal cuts are hard match-cuts on action, sharp and instant.` |

**L-cut** (звук предыдущего шота тянется в следующий) делается в монтаже, не в
промпте.

## Video-to-video VFX поверх реального футажа

Только Seedance 2.0. Цикл: **снять движение → разобрать клип → залочить →
подменить мир.** Полный набор блоков — `grammatika-2-0.md`.

Три формулировки, которые несут всю работу:

```
⚡ HARD COLOR / LIGHT MATCH TO THE LOCATION (top priority)
The added elements must sit perfectly in the location light, as if filmed there:
the same flat overcast daylight, the same cool desaturated grade, the same mist
wrapping them, aerial perspective (farther = hazier and softer, not crisp), real
contact shadow on the wet ground, matching exposure, color temperature and film grain.
Never pasted, never crisper or a different color temp than the fog.
```

```
⚡ PROPORTION LOCK
Neck, torso, limbs and tail all in natural, consistent scale to each other, and they
HOLD that exact ratio in every single frame and across the cut — no growing, shrinking,
ballooning or morphing of any body part.
```

```
Audio: completely remove and discard all original audio from the source <<<video_1>>>
— none of the source sound should remain.
```

Один и тот же футаж превращается в киберруку, невидимость или лаву заменой
**только описания эффекта** — остальной промпт не трогается. Три опубликованных
варианта одного и того же исходника:

- **кибер-конечность:** `the skin opens in sequence — fine seams split one section
  at a time along the wrist and peel back like panels, revealing dark carbon-fibre
  and brushed-metal structure, servo joints and routed cabling. Components seat one
  at a time — a servo pivots, a cable plugs in, an actuator line lights cyan.`
- **невидимость:** `the skin turns glassy and refractive. The transparency spreads
  from the wrist up the forearm — the limb bending the office behind it like warped
  glass... only a faint shimmering ripple outline marks its edge.`
- **магма:** `fine glowing-orange cracks open along the inked lines and spread through
  the skin like cooling lava... the surface darkens to charred crust between veins of
  bright magma that pulse and flow.`

Общий каркас у всех трёх: **эффект строится по частям, с явным порядком** —
«starts at X → spreads to Y → by the end Z». Это же лечит и обычные трансформации
без футажа.

## Словарь по типам эффекта

Все — с оговоркой: **сначала спроси, нужен ли канонический эквивалент** (стилизованный
мир) или честная физика (фотореалистичный мир).

**Электричество**
`crackling violet lightning sphere suspended between broken metal beams, electricity
arcing violently between surfaces` · `fractal lightning veins explode across both
forearms` · `a radial lightning surge that chains between multiple enemies`

**Огонь и взрыв**
`a wall of water and spray` / для стилизации — канонический эквивалент.
Опубликованный приём: взрыв описывается **последствием**, а не пламенем —
`chunks of rocky hide exploding outward against the cloudy sky`.

**Стекло и разрушение**
`cracks spread instantly; shards separate slowly, held in the air a beat longer than
real gravity; pieces settle with a soft bounce` · `glass curtain walls explode, with
shards floating in zero gravity`

**Вода**
`the breach displaces a wall of water and spray; the dive-back collapses water inward
with foam, droplets hitting and streaking on the lens` · `water-on-lens on the dive`

**Дым, пыль, туман**
`dust kicked up` · `heavy haze` · `volumetric dust storm` · `drifting spores`.
`add light atmospheric haze` — отдельно: это сильнейшая строка против «глянцевой
пластиковой текстуры», дописывается в КОНЕЦ промпта.

**Партиклы**
`glowing spores drift like ash` · `confetti bursting` · `gold dust drifting`.
Всегда с числом hero shapes, если мир стилизован.

**Магия / энергия**
`green energy ribbons spiral up her body, armor plates snapping onto her limbs and
torso piece by piece, visor locking over her eyes, cannon assembling on her arm`

**Трансформация персонажа**
`her body violently expands and twists upward into the massive creature, spine
cracking, limbs stretching, jaws splitting open wide` — камера подхватывает:
`Camera jolts with each bone-snap of the transformation.`

**Заморозка времени**
`time inside the scene slams to a near-freeze — the subject hangs suspended
mid-action, with droplets, debris and particles locked motionless in mid-air`

**Glitch / datamosh / light leaks**
⚠️ В проверенных источниках дословных рабочих формулировок под Seedance нет.
Ближайшее подтверждённое — `FILM BURN` и VHS-словарь (`chroma bleed`, `tracking
distortion bands`, `interlaced comb artifacts on motion`). Всё остальное в этой
группе — **непроверенная гипотеза**, ставить только в черновой прогон и записывать
результат находкой.

## Squash & stretch — это СОБЫТИЕ, а не свойство

Работает пришитым к конкретному удару, не стилевой пометкой в начале:

```
lands hard — squash on impact, then a quick stretch on the rebound, cape billows a
beat behind him
```

**Замах модель не делает сама** — в непрерывном движении она стартует сразу в
действие. Лечится разрывом на фазы с явным конечным состоянием: «Фаза 1: вес
уходит на заднюю ногу, руки уводятся назад, взгляд заперт на цели. Конечное
состояние: взведён и держит».

Держак надёжнее всего ставится **конечным кадром**, а не прозой.

## Звук эффекта — половина эффекта

```
<a sharp whoosh on the wind-up>, then silence for a beat, <a single hard impact thud>
```

Правило: звук следует хореографии один к одному — **ничего не звучит, что не
двигалось**. Тишина перед событием делает событие громче любого микса.

Для 2.0 звук эффекта идёт списком в конце промпта:
```
SFX: electric crackle, sphere hum surge, energy burst, deep metallic rise, sharp
discharge pop, slow-motion electric hum stretch, snap impact, metal tearing,
core overload rumble, explosive collapse, upward blast whoosh, distant thunder roll
```

## Эффекты, заявленные в раскадровке, проверяются отдельным пунктом приёмки

Самый частый пропуск: эффект есть в шотлисте, но его забыли положить в промпт —
и никто этого не заметил, потому что кадр «в целом нормальный». Приёмка кадра
идёт сверху вниз, и **«эффекты, заявленные в раскадровке» — обязательный пункт**
(`grabli.md`).
