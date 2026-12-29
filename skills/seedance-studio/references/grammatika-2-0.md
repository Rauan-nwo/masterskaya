# Грамматика Seedance 2.0 + мост 2.5 ⇄ 2.0

Источники — гайды Higgsfield (снимок блога 2026-07-02), сверка линейки через
`models_explore` 11.08.2026. Всё, что помечено ⚠️, расходится с 2.5.

**2.0 — не «устаревшая версия», а другой инструмент.** Она жива ровно потому, что
умеет то, чего 2.5 не умеет: нативный 4K, жанровая подсказка, высокий битрейт,
безлимит на Higgsfield и video-to-video поверх реального футажа.

## Параметры

| Параметр | Seedance 2.0 | 2.0 Fast / Mini |
|---|---|---|
| id | `seedance_2_0` | `seedance_2_0_mini` |
| Разрешение | 480p / 720p / 1080p / **4K нативно** | 480p / 720p |
| Длительность | `[4, 15]` с, дефолт **5** | `[4, 15]` |
| Первый / последний кадр | да / да | да / да |
| **Референсы** | **9 изображений / 3 видео / 3 аудио** (видео+аудио суммарно ≤15 с) | те же |
| Аспекты | **шесть фиксированных** | те же |
| `genre` | `auto · action · horror · comedy · noir · drama · epic` | тот же |
| `bitrate` | `standard` / `high` → **10-bit цвет** | `standard` / `high` |
| `priority` | `[0,9]` | `[0,9]` |
| Правка и продление готового видео | **нет** | нет |
| Unlimited на Higgsfield | **да** (только веб) | да |

Липсинк заявлен на 8+ языках. Артефакты обычно вылезают на 5–8 секунде.

**Контринтуитивное:** у полного 2.0 потолок разрешения **выше**, чем у 2.5
(4K против 720p). Это не опечатка — это и есть главная причина держать 2.0 в
работе.

### ⚠️ Официальная поправка: 2.0 не реагирует на таймкоды

Прямая цитата официального prompt guide (BytePlus, 13.08.2026):

> Seedance 2.0 **does not respond to timestamps** and only responds to **shot
> numbers**, while Seedance 2.5 supports integer-second timestamps.

Это расходится с опубликованными промптами самого Higgsfield, где под 2.0 щедро
расставлены `0–3s`, `SHOT 0:00–0:05` и три разных нотации времени.

**Как это совместить.** Таймкоды в промпте 2.0 — не команда, а комментарий: вреда
не приносят, но модель ведёт **нумерация шотов**. Значит:
- структура задаётся `Shot 1: … Shot 2: …`, и это несущая часть;
- секунды в скобках писать можно для читаемости монтажёром, но **опираться на них
  нельзя**;
- если нужно управлять временем внутри клипа — это 2.5, а не 2.0.

Ещё две официальные разницы: **2.0 не рекомендует мульти-вью изображения как
субъектные референсы** (2.5 поддерживает), и **у 2.0 шесть фиксированных аспектов**
против свободного диапазона `[0.4, 2.5]` у 2.5.

**Цены из гайда (8 с / 720p, для калибровки, дата — июнь 2026):** Higgsfield $1.55
(36 кредитов), Dreamina CapCut $1.29, Magnific $1.86, fal.ai $2.43, Runway $2.88.
1080p ≈ $2.00 на плане Plus. **Нативное аудио удорожает на 50–100 %; переход
720p → 1080p удваивает стоимость.**

**Seedance Unlimited** — платный 30-дневный add-on: 0 кредитов, только 480p/720p,
**только веб** (MCP, CLI, Canvas и Supercomputer не поддерживаются), очередь на
одну задачу, автоматизация и шаринг доступа запрещены правилами. Практический
вывод: черновики и вариации гнать руками в вебе, скиллом готовить промпты.

## Правило структуры — оно же главное отличие от 2.5

Дословно из гайда:

> One rule applies to every format below: always specify your shot structure
> upfront. When using Seedance 2.0 in the Higgsfield AI Video Generator, state the
> number of shots, the total duration, and the aspect ratio at the top of the prompt.

И хвост каждого промпта:

```
Total: 15s / 6 shots / 16:9
```

⚠️ **Это ровно то, что 2.5 ломает.** 2.0 монтирует внутри одной генерации охотно и
хорошо; 2.5 сопротивляется нарезке и предпочитает дышащую сцену. Не тащить
`SHOT 1 / SHOT 2 / Hard cut` в промпт 2.5 и не тащить `[Stage N]` в 2.0.

## Синтаксис референсов

⚠️ Полностью иной, чем в 2.5. Сосуществуют три формы, все три встречаются в
официальных гайдах:

| Форма | Где применяется |
|---|---|
| `@image_1` … `@image_4`, `@video_1` | обычный t2v/i2v промпт, «ACTIVE REFERENCES» |
| `@character` · `@style` · `@motion` · `@audio` | именованные роли референса |
| `<<<video_1>>>`, `<<<image_1>>>`, `<<<image_2>>>` | video-to-video и VFX поверх футажа |

Правило ограничения области — дословно из гайда: `use image 1 only for character,
image 2 for environment`. В edit-промптах: `keep image 1 unchanged / use image 2
as reference`.

**Теги обязаны точно совпадать с именем Element в интерфейсе.** Приложить картинку
ПОСЛЕ вставки промпта — тег не подхватится; убрать один референс — теги ломаются.
Фикс в обоих случаях: вставить промпт заново.

## Пять форматов промптинга

Из полной библиотеки промптов Higgsfield (Rus Syzdykov, 13.04.2026). Стандарт всех
примеров — 15 секунд, 16:9.

### 1. Transformations — назван «самым результативным форматом»

6 нумерованных кадров, дуга **calm → threat → transformation → aftermath**,
3–4 входных изображения. Открывается стилевой шапкой:

```
Montage, multi-shot action Hollywood movie, don't use one camera angle or single cut,
cinematic lighting, photorealistic, 35mm film quality, professional color grading,
sharp focus, high detail texture, film grain, depth of field mastery, ARRI ALEXA aesthetic
```

Дальше — абзац сцены целиком, потом `Shot 1:` … `Shot 6:` с крупностью и поведением
камеры в каждом, и хвост `Total: 15s / 6 shots / 16:9`.

### 2. Orbs — один непрерывный POV

Ключ — стена операторских свойств, объявленная до действия:

```
Single continuous shot, first-person POV perspective, the camera IS her eyes,
hyper-chaotic handheld motion, completely unstabilized, violent raw human movement,
constant micro-jitters, aggressive head swings, abrupt jerks, frequent over-rotation
and harsh correction, moments of near motion blur loss, no smoothness at all,
no stabilization, wide-angle lens (strong distortion), subtle chromatic aberration
near frame edges, 15 seconds, her hands always visible in frame, no music only raw SFX
```

VFX пишется **inline в квадратных скобках прямо внутри действия**:
`[VFX: branching electric circuits pulsing with white-blue current, sparks jumping between fingers]`

Список SFX — отдельным блоком в самом конце, через запятую.

### 3. POVs — писать, чего камера НЕ делает

Дословный pro-tip гайда:

> Be explicit about what the camera is NOT doing. "No cuts, no zoom, natural head
> movement" — that instruction alone is what keeps the perspective locked.

Без этой строки Seedance по умолчанию начинает резать между углами и ломает
иллюзию перспективы.

### 4. Fights — три обязательных элемента

Чёткая локация + явный **power mismatch** + дуга эскалации с хореографией beat by
beat. Модель исполняет написанное буквально. Рампы скорости задаются маркерами:

```
RAMPS TO SLOW MOTION as [the peak of the action], every detail suspended —
SNAPS BACK to full speed on [the release]
```

Аудио-директивы этого формата: `NO MUSIC / NO SFX` либо `no music only raw SFX`.

### 5. Animation — от кейфрейма

Первая строка объявляет роль картинки, дальше эстетика, дальше 15 секунд,
разбитые на сегменты по 3 секунды:

```
@image is the first keyframe and style reference.
...
0–3s: ...   3–6s: ...   6–9s: ...   9–12s: ...   12–15s: ...
```

Физику частиц описывать с той же точностью, что и действия персонажа.

### Pro-tips формата (дословно)

- ультрареализм: `add "no 3D, no cartoon, no VFX" to the prompt. This forces Seedance into ultra-realism.`
- комедия: `write "add a visual gag in the background" and Seedance will invent one without you describing it.`
- иногда лучший эксперимент — минимальный промпт: `Fight of a 3D person with 2D`

## Структура «Master Seedance 4K» — порядок блоков

Порядок из разбора 16 боевых промптов. Это и есть скелет тяжёлого промпта 2.0:

```
STYLE → LIGHTING → COLOR (60:30:10) → CAMERA (оптика, шаттер, движение) →
MATERIAL / PHYSICS → CHARACTER DESIGN (оригинальный, не IP) → CONTINUITY →
FORMAT MODE (длительность, число катов, aspect) → ACTION по таймкодам
(SHOT 0:00–0:05 …) → CONSTRAINTS → AUDIO (diegetic / SFX only) → POSITIVE LOCKS
```

Технические рычаги оттуда же:
- `Bitrate = High` → 10-bit цвет, без бандинга в дыме и градиентах;
- speed-ramping пишется прямо в текст: `Speed-ramping (24fps to 240fps and back)`;
- multi-shot: модель сама ставит каты, ракурсы и диалоги — не нужно прописывать
  каждый кат вручную;
- fps: 24 (кино) / 30 / 60 (гонки, аркадный рендер).

## Блоки-локи — язык дисциплины 2.0

Каждый лок — заголовок капсом и абзац под ним. Встречаются в официальных промптах:

| Лок | Что держит |
|---|---|
| `SOURCE LOCK` | исходный футаж 1:1 — лицо, перформанс, камера, монтаж |
| `INPUT LOCK` | «The entire source clip is preserved UNCHANGED» |
| `EDIT/CUT LOCK` | точки склейки, длины и порядок катов исходника |
| `COMPOSITION LOCK` | композиция каждого шота, без push-in/zoom/re-crop |
| `PROPORTION LOCK` | анатомия существа держится в каждом кадре |
| `HARD COLOR / LIGHT MATCH` | «never pasted, never crisper or a different color temp» |
| `ANTI-SLOP` | документальный вид вместо «clean CGI» |
| `THREAT BEAT` | момент угрозы с привязкой к секунде |
| `SITUATIONAL SFX` | диегетический звук, синхронный действию |
| `POSITIVE LOCKS` | что обязано остаться тем же во всех катах |
| `KEY LOCKS` | масштаб мира |
| `FORBIDDEN` | список запретов хвостом |
| `FILM BURN` | плёночный переход между секциями |
| `HUD LAYER` | игровой интерфейс, пришпиленный к экрану |

Дословные образцы формулировок:

```
⚠️ SOURCE LOCK — READ FIRST ⚠️
Build on <<<video_1>>>. KEEP 1:1: the man — identity, FACE, his EXACT performance
and timing; the exact CAMERA — handheld follow, low angle, framing, shot scale,
lens, whips/turns, speed; and the source EDIT/cuts. Do NOT re-frame/re-time/re-angle.
```

```
⚡ HARD COLOR / LIGHT MATCH TO THE LOCATION (top priority)
The creatures must sit perfectly in the location light, as if filmed there: the same
flat overcast daylight, the same cool desaturated grade, the same mist wrapping them,
aerial perspective (farther = hazier and softer, not crisp), real contact shadow on
the wet ground, matching exposure, color temperature and film grain.
Never pasted, never crisper or a different color temp than the fog.
```

```
⚡ ANTI-SLOP — REAL WILDLIFE LOOK
Look like real living animals in a documentary, NOT clean CGI: hide like a wet
elephant/rhino — deeply wrinkled, cracked, sagging, asymmetric, mud-caked, matte
(never smooth/glossy/inflated); eyes alive and wet with catchlights, blinking;
veiled by mist and partly behind tree trunks so we never see a whole crisp creature;
slow heavy minimal motion — real mass. No fast/floaty/rubbery/looping motion.
```

```
FACE: real human skin — pores, stubble, wet rain sheen, catchlights, blinking.
No waxy/plastic/smoothed AI face.
```

⚠️ **Осторожно со стеной pore-level-реализма в стилизованных проектах** — она
работает против мультипликационного мира. См. `stili.md`, §«Магниты фотореализма».

## Video-to-video: свой футаж → кинематографический VFX

Единственная модель линейки, которая перезасвечивает снятого человека под
сгенерированное окружение и трекает эффект к handheld-параллаксу.

Цикл: **снять движение → дать LLM разобрать клип → залочить → подменить мир.**

1. Снять чистый стабильный футаж. Движение камеры — главное: снимать ровно так,
   как хочешь видеть финал; модель сохраняет камеру 1:1. Хромакей и трекинг-маркеры
   не нужны.
2. Разобрать клип по пунктам: субъект и идентичность, точное движение и перформанс,
   движение камеры и кадрирование, объектив, свет, тайминг, aspect ratio + fps.
   Этот разбор — скелет промпта.
3. Собрать промпт с `SOURCE LOCK`, таймингом событий по секундам
   (`0.0–1.0s / 1.0–3.0s / 3.0–5.0s`), `HARD LIGHT-MATCH`, `ANTI-SLOP` и `FORBIDDEN`.
4. Звук исходника **удаляется целиком** и генерируется заново:
   `Audio: completely remove and discard all original audio from the source
   <<<video_1>>> — none of the source sound should remain.`

Один и тот же футаж превращается в киберруку, невидимость или лаву заменой только
описания эффекта — остальной промпт не трогается.

## Мост 2.5 ⇄ 2.0

Как из шота собрать оба промпта. Слева — как записано в шотлисте, справа — во что
превращается.

| Элемент шота | В промпте 2.5 | В промпте 2.0 |
|---|---|---|
| Референс персонажа | `@Image 1 defines the face and wardrobe. Do not use the image background.` | `@character` или `@image_1`, плюс `use image 1 only for character` |
| Первый / последний кадр | `@Image 1 is the first frame. @Image 2 is the last frame.` | те же роли, но без предложения-исключения |
| Фазы внутри шота | `[Stage 1] Initial state / Primary event / End state` **без секунд** | `Shot 1: … Shot 2: … Hard cut.` — **несёт нумерация, не секунды** |
| Непрерывность | `THIS IS ONE CONTINUOUS SHOT. Do not split it, do not cut, do not change angle.` | `single continuous shot, one take no cuts, cinematic oner` |
| Стиль | слот `Style:` в 2–3 предложения | стена STYLE / LIGHTING / COLOR / CAMERA сверху |
| Камера | `Camera:` — одно движение на стадию, привязанное к событию | внутри каждого `Shot N:` своя крупность и движение |
| Эффект | канонический эквивалент в слоте Style/Action | inline `[VFX: ...]` внутри действия |
| Рампа скорости | описание фазы + пост | `RAMPS TO SLOW MOTION … SNAPS BACK` |
| Звук | скобки `( )` `< >` `{ }` `【 】` | проза + `SFX:` списком в конце + `No music` |
| Формат | параметры генерации | хвост `Total: 15s / N shots / 16:9` |
| Запреты | короткий позитив + точечный негатив | секция `FORBIDDEN` списком |

**Что не конвертируется и требует решения, а не перевода:**

- **Правка куска готового клипа** — только 2.5. В 2.0 это пересъёмка шота.
- **Сцена длиннее 15 секунд** — только 2.5. В 2.0 режется на две генерации со
  стыком по граничному кадру.
- **Нативный 4K и жанровая подсказка** — только 2.0. В 2.5 это 720p + апскейл.
- **Аудио-скобки 2.5** в 2.0 не работают: там звук описывается прозой.

## Лимит длины промпта — ❌ не подтверждён

**«3 000 символов» не подтверждено ни одним первоисточником.** Ни API-референс
BytePlus, ни схемы fal не декларируют лимита символов или токенов на поле `prompt`.
Конкурирующая версия («≤500 иероглифов / ≤1000 английских слов») проверку тоже
не прошла.

Считать цифру рабочей легендой, а не константой, и закрыть своим прогоном
(бинарный поиск до деградации). Что при этом остаётся верным независимо от лимита:
однорамочные промпты были длиннее, двухрамочная редакция укладывается примерно
вдвое — это аргумент за первый+последний кадр по существу, а не по лимиту.

Замеренное на нашем пакете: Ш5 — 3224 → 1408 знаков, Ш6 — 4764 → 1524 при переходе
на две рамки. Измерена длина, не качество.

Отдельная деталь из того же источника: промпты писали **по-китайски**, потому что
лимит считается в символах, а китайское слово занимает 1–2 символа против 5–10
английских — влезает в 3–5 раз больше информации. Приём известен, нами не проверялся.

## Грабли, специфичные для 2.0

- **Артефакты на 5–8 секунде** — если шот длиннее, планировать склейку туда.
- **Стена pore-level-реализма** тянет любой проект в фотографию. В стилизованном
  мире её надо резать, а не наследовать из дефолтного Style Prefix.
- **Хардкаты внутри генерации — сила 2.0 и слабость 2.5.** Не переносить схему
  между версиями «для единообразия».
- **Unlimited не работает через MCP/CLI.** Если план генерации построен на
  безлимите — генерация будет руками в вебе, и пачка промптов должна быть удобной
  для копирования по одному. Это прямое требование к HTML-документу.
