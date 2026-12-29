# Камера

Три слоя, в порядке убывания надёжности: **официальный белый список ByteDance →
формула однозначности → словарь приёмов**. Пиши из верхнего слоя, спускайся ниже
только когда нужного там нет.

> ⚠️ **Уровень доверия файла.** Подтверждён первоисточником только слой 1 —
> белый список терминов и правило `[term + descriptive explanation]`.
> Слой 2 держится на нашей практике и банке движений Higgsfield Academy.
> Слой 3 — сторонние гайды по камере для ИИ-видео, **ни один из которых не называет
> модель и не приводит методику проверки**. Специальный ресёрч по вопросу «что из
> камерного словаря Seedance реально исполняет, а что игнорирует» источников не
> нашёл вообще. Любая формулировка ниже слоя 1 — непроверенный кандидат: прогоняй
> на черновике и записывай результат находкой.

## Слой 1 — что модель исполняет по названию

Официальный prompt guide (BytePlus, обновление 13.08.2026) даёт прямой белый
список: эти термины пишутся как есть и исполняются.

> Basic camera and shot terms can be written directly, such as shot size
> (extreme wide shot/wide shot/medium shot/medium close-up/close-up), camera
> movement (push in/pull out/pan/track/follow/orbit/dive/pull back/tilt up/handheld
> shake), and camera angle (low angle/overhead shot/first-person perspective).
>
> Common camera techniques can also be written directly, such as one-shot/long take,
> Hitchcock zoom/dolly zoom, aerial perspective, FPV, bullet time, handheld shot,
> and speed ramp.

| Категория | Термины из белого списка |
|---|---|
| Крупность | `extreme wide shot` · `wide shot` · `medium shot` · `medium close-up` · `close-up` |
| Движение | `push in` · `pull out` · `pan` · `track` · `follow` · `orbit` · `dive` · `pull back` · `tilt up` · `handheld shake` |
| Ракурс | `low angle` · `overhead shot` · `first-person perspective` |
| Приёмы | `one-shot / long take` · `Hitchcock zoom / dolly zoom` · `aerial perspective` · `FPV` · `bullet time` · `handheld shot` · `speed ramp` |

**Правило для всего, чего в списке нет** — тоже официальное:

> For overly niche or technical terms, convert them into [term + descriptive
> explanation].
> Example: *"Rack focus: the focus shifts smoothly; the trees that were originally
> clear in the foreground become blurred, while the character in the background
> gradually becomes clear."*

То есть формат: **название приёма + двоеточие + описание механики обычными словами.**
Не «rack focus» голым термином и не описание без термина — оба сразу.

**Переходы задаются двумя вещами сразу:** точкой запуска (таймкод) и способом
перехода. «Then it cuts to» — не задание.

## Слой 2 — формула однозначности

Для всего, что должно лечь точно. Источник — банк движений Higgsfield Academy,
разобранный на принцип.

```
НАЗВАННОЕ ДВИЖЕНИЕ  +  ЖЁСТКИЕ ЧИСЛА  +  ЗАПРЕТ СОСЕДНИХ ДВИЖЕНИЙ
```

Третья часть — несущая, не украшение. Пример из банка (pan right):

> Rotate the camera horizontally from left to right from one fixed point… **no
> sideways travel, no dolly, no truck, no arc, no slide, no zoom, no tilt.**

Причина: движения камеры лежат в тесном соседстве, и модель их смешивает.
Панорама уползает в проводку, наезд — в зум, дуга — в орбиту. **Пока не
перечислено, чем движение НЕ является, оно расплывается в среднее по соседям.**
Это тот же приём, что предложение-исключение у референса.

⚠️ Оговорка: официальный док говорит «пиши позитивно, негатив поддержан только для
субтитров и звука». Запрет соседних движений формально противоречит этому — но он
проверен на прогонах и работает. Держи его **коротким списком из 3–5 соседей**,
а не стеной.

### Три вещи, которые делают числа рабочими

**Поле зрения в ГРАДУСАХ, не в миллиметрах.** `84°` широкий, `29°` нормальный,
`18°` длинный. Миллиметры зависят от матрицы и читаются моделью хуже.
(Для слота Style миллиметры наоборот полезны — там они несут «дорогой вид»,
а не геометрию. См. `stili.md`.)

**Высота объектива и дистанции в метрах.**
`at a locked constant lens height of 1.5 meters`, `from 6 meters to 2.5 meters`.
Не «низкий ракурс», а сколько именно.

**Резкому движению — длительность в секундах.** Whip pan и crash zoom заданы как
`about 0.4 seconds`. Без длительности резкое движение растягивается на весь клип
и перестаёт быть ударом.

### Скелет под подстановку

```
[MOVE NAME]: [геометрия движения с числами — откуда, куда, с какой высоты,
на сколько градусов, за сколько секунд], at one constant smooth speed;
no [сосед 1], no [сосед 2], no [сосед 3].
```

### Группы и соседи — что запрещать

| Группа | Движения | Во что уплывает |
|---|---|---|
| Статика | static, locked-off | микро-дрейф, «дыхание», плавающая стабилизация |
| Панорама/наклон | pan L/R, tilt up/down, pedestal up/down, whip pan | travel, dolly, truck, arc, slide |
| Зум/фокус | zoom in/out, crash zoom, dolly zoom, rack focus | физическое движение камеры |
| Тележка/проводка | dolly in/out, push in, tracking, truck L/R, arc L/R, follow, push past | pan-подкрутка, зум вместо проезда |
| Кран/воздух | crane up/down, jib, drone orbit, aerial pullback | наклон вместо подъёма, зум вместо пролёта |
| Спец | handheld, POV, 360 orbit, bullet time, snorricam, timelapse | сглаживание там, где нужна тряска |

## Слой 3 — словарь с готовыми формулировками

### Самое частое в рекламе

**Push in** — медленное нарастание внимания:
> A slow continuous creeping forward drift from [7] meters to [2] meters over the full
> shot — gimbal-smooth floating advance at [1.5]-meter height with barely perceptible
> organic sway, no rails feel, no speed changes, no zoom, no pan, no tilt.

**Static** — для врезок и макро:
> The camera stays planted in one immovable position from the first frame to the last.
> Zero motion — no drift, no shake, no breathing, no stabilization float, no micro-drift;
> absolute rock-solid stillness throughout.

**Rack focus** — перенос смысла без монтажной склейки:
> The camera hard-locked on a tripod with no pan, no tilt, no push, no drift; the only
> optical change is FOCUS. Hold sharp on [plane A — the far anchor]; then rack once to
> [plane B — the near subject].

**Whip pan** — склейка внутри одного шота:
> holds composition A perfectly static, then executes ONE violent horizontal whip pan
> to the left — a 0.4-second full-blur smear.

**Snorricam** — герой прибит к центру кадра, мир качается:
> A rigid chest-mounted rig facing back at the subject — their face and torso locked to
> the frame center for the entire shot; the subject's walk transfers to the WORLD as a
> slow gentle bob and sway.

**Bullet time** — заморозка на кульминации:
> time inside the scene slams to a near-freeze — the subject hangs suspended mid-action,
> with droplets, debris and particles locked motionless in mid-air, every suspended
> object holding its exact position and angle with zero drift.

### Различения, на которых чаще всего горят

**Zoom ≠ Dolly.** Зум даёт плоское цифровое увеличение, наезд заставляет модель
считать параллакс. Формулировка из гайда по камере для ИИ-видео:

> Dolly In: "Camera physically moves forward toward the subject at a smooth, steady
> pace, gradually decreasing the distance. Perspective shifts naturally with parallax,
> creating depth and immersion — not a zoom."

Практический вывод: **если нужна глубина — пиши `dolly in` / `push in` и добавляй
слово `parallax`.** `zoom in` оставляй тогда, когда нужна именно плоскость.

**Pedestal ≠ Crane.** Pedestal — вертикальный подъём всей камеры на небольшую
высоту, crane — вылет вверх.
> Pedestal Up: "Pedestal up, camera rises vertically straight up from waist to eye level."
> Crane Up: "Crane up, camera lifts high into the air."

**Truck ≠ Pan.** Truck — боковой проезд по рельсе, pan — поворот с точки.
> Truck Left: "Truck left, camera moves sideways on a track to the left."

**«Drone» — слишком общее слово.** Для низко-средней высоты — `Crane Shot`,
для агрессивного экшена — `FPV Drone Dive`. Слово «drone» само по себе часто даёт
слишком мелкого героя в кадре.

**Dolly zoom.** Официальный док 2.5 держит `Hitchcock zoom / dolly zoom` в белом
списке. Сторонние гайды советуют вместо термина описывать механику:
> The camera physically dollies back while the lens zooms in simultaneously.

⚠️ Источники расходятся. Под 2.5 писать **и термин, и механику** — это ровно
официальный формат `[term + descriptive explanation]`.

### Что модели выполняют надёжно, а что разваливается

Из нашей практики (не из документации):

**Надёжно:** `static / locked-off`, `slow pan`, `tilt up from … to …`,
`dolly in slowly`, `tracking shot from the side`, `crane up`, `slow push-in`.

**Разваливается:** быстрые движения, полный орбит за 5 с, имитация ручной камеры,
проезд сквозь проём, любое сложное движение дольше ~10 с.

**Страховка:** всегда давать конечную точку — `slow, steady move, then settles and holds`.

**Одно основное движение на шот.** «Камера делает слишком много — тут и ручная,
и подъём, и наезд. Момент эмоциональный, но зрителя нельзя перегружать. Оставляем
только наезд.» Отдельно замечено, что связка `whip pan` + `macro zoom` даёт кашу,
а `orbit` + `zoom` работает.

## Движение камеры привязывается к СОБЫТИЮ

Самое недооценённое правило. Не «медленный наезд», а «наезд начинается тогда-то»:

> the camera does not begin the push-in until the pellet leaves the belt; then it
> pushes in slowly to a close-up and settles

Проверка мотивированности: движение обязано отвечать на один из вопросов — что
заметить, что изменилось, что чувствует герой, где мы, почему этот момент важен.
Движение «чтобы было динамично» — брак.

Подтверждение со стороны: разбор, где 12-шотовая сцена без раскадровки провалилась
(«chaotic crowd movements, illogical camera transitions»), а с раскадровкой и
таймлайном прошла с первого раза; названная причина — **у каждого движения камеры
должна быть внутрисценная мотивация**.

## Камеру якорить к архитектуре, а не к предмету

На «поставь камеру ближе к холодильнику» модель **придвинула холодильник к камере**
и сломала непрерывность. Дважды.

Якорить надо к архитектуре и к панелям референса: «камера смотрит в коридор»,
«коридор в правом верхнем углу верхней панели». Отдельный **spatial layout block**
с планировкой и позицией камеры лечит «не тот коридор».

**Seedance плохо понимает вход снаружи внутрь** — герой телепортируется, комната
обрастает дверьми. Фикс: ставить камеру внутри комнаты и начинать оттуда.

## Композиция 9:16

- **Вертикаль строится по ГЛУБИНЕ, а не по ширине.** Двух героев не ставят рядом —
  их штабелируют:
  > his shoulder large in the foreground at the bottom edge, she stands sharp in the
  > background depth, stacked in depth not side by side
- **Хедрум плотнее нормы, глаза в верхней трети.**
- **Передний план — инструмент глубины,** но не ярче героя.
- **Lead room** — пустое место в направлении взгляда или движения.
- **Движение к камере и от камеры читается лучше бокового** — ширины на боковой
  трекинг просто нет.

## Оптика — язык, а не техпаспорт

- 24–28 мм растягивает и искажает лицо вблизи — хаос, тревога;
- 50 мм нейтраль;
- 85–135 мм компрессирует черты — premium, «beauty lens».

> `85mm, tight over-the-shoulder, compressed background`
> `24mm close to his face, edges stretching`

Ошибка: `85mm` и `wide establishing shot` в одном промпте.

**Малая ГРИП — быстрейший сигнал «настоящая оптика»:**
> shallow depth of field, background dissolved into soft round bokeh, only the eyes
> in critical focus

Ошибка: `everything in sharp focus, 8K, ultra detailed`.

**Моушн-блюр.** ИИ-видео грешит избыточной резкостью движения — отсюда «эффект
мыльной оперы»:
> 24 fps look with natural 180-degree shutter motion blur on movement

Баг частоты кадров: картинка идёт рывками, кадры «залипают». Фикс в промпте —
`the video must be 24 fps`.

## О пресетах Higgsfield — каталог названий, не промпт-язык

Галерея `higgsfield.ai/camera-controls`, снято 14.08.2026. Полный список
подтверждён, поэтому приводится целиком — как **таксономия названий**:

> Bullet Time · Aerial Pullback · Arc Left · Arc Right · Crane Up · Crane Down ·
> Crane Over The Head · Crash Zoom In · Crash Zoom Out · Dolly In · Dolly Out ·
> Dolly Left · Dolly Right · Dolly Zoom In · Dolly Zoom Out · Double Dolly ·
> Dutch Angle · Fisheye · Focus Change · FPV Drone · Handheld · Head Tracking ·
> Hero Cam · Hyperlapse · Jib Up · Jib Down · Lazy Susan · Low Shutter ·
> Object POV · Overhead · Pan Left · Pan Right · Rapid Zoom In · Rapid Zoom Out ·
> Robo Arm · Snorricam · Static · Super Dolly In · Super Dolly Out ·
> Through Object In · Through Object Out · Tilt Up · Tilt Down · Whip Pan ·
> Wiggle · YoYo Zoom · 360 Orbit · 3D Rotation · Zoom In · Zoom Out

Плюс не вошедшие в основной перечень: General · Eyes In · BTS · Buckle Up ·
Car Chasing · Car Grip · Eating Zoom · Flying Cam Transition · Glam · Incline ·
Mouth In · Road Rush · Timelapse Glam · Timelapse Human · Timelapse Landscape.

⚠️ **Это названия кнопок продукта, а не доказанные промпт-ключи Seedance.**
Страница **не привязывает пресеты ни к одной модели** — там нет ни подтверждения,
что они работают с Seedance, ни опровержения. Проверялись и **провалились** обе
крайние гипотезы: и «это фиксированное меню вместо свободного текста» (0 из 3),
и «они привязаны к Kling/Hailuo/Wan, Seedance там нет» (1 из 3).

Значит честная формулировка одна: **неизвестно.** Нажать пресет и написать его имя
в текстовый промпт — заведомо разные действия.

Пользоваться как **каталогом идей** можно и нужно: половина этих названий —
готовый список того, что вообще бывает. Писать в промпт — только переведя в формулу
слоя 2. Проверить, исполняет ли Seedance хоть один ярлык как текст, — отдельный
пункт списка на прогон.

## Стадия, которой у нас не было названия

В курсах это отдельный шаг конвейера — **«Read your failed takes»**. Не
«перегенерировать», а разбирать: что именно в промпте дало этот результат.
Держать как обязательный шаг: **после каждой пачки — чтение провалов, до решения
о пересъёмке.**
