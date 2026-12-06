# Дизайн-код креатива: разбор референса на стиль и содержание (методика скилла ad-design-code)
Источник: Скилл ad-design-code (`/home/claude/work/src/skills/ad-design-code/SKILL.md`) · Тип: рабочий Claude-скилл Андрея

## Коротко
- Референс (фото, рекламный баннер, скриншот креатива) превращается в переиспользуемый **JSON дизайн-код**, по которому делаются новые креативы в том же стиле без копирования персоны, позы или продукта. (Скилл ad-design-code, вступление)
- Главный принцип: **стиль отделяется от содержания.** Дизайн-код описывает *как* выглядит креатив (свет, цвет, композиция, типографика, кнопки, плашки); *что* изображено (кто, продукт, текст) — переменные из нового исходника. (вступление)
- Из нового исходника берутся только содержательные переменные; **свет, цвета, грейдинг, шрифты, стиль кнопок и бейджей, фильтры, фоновый мусор с исходника не берутся**. (Шаг 2, auto_variables)
- Текст баннера в промпт генерации картинки не вставляется (если не попросили) — он идёт в **overlay-спеку** для дизайнера. («Чего не делать»)
- Та же методика используется в ТЗ на креатив при разборе референса (см. `tools-creative-briefs.md`). (Скилл ad-creative-brief, Шаг 1 «Референс»)

## Шаг 1. Анализ референса
1. Если изображений несколько — вывести **общий** стиль, различия — в `variations`.
2. Определить тип: photo / banner (креатив с текстом и UI) / illustration / 3d_render / ui_screenshot / mixed.
3. Инвентарь элементов — что реально есть: персоны; продукты/предметы; заголовок, подзаголовок, оффер, цена, скидка; кнопка CTA; бейджи, стикеры, плашки; логотип; иконки и графика; фон.
4. Описать стиль **каждого** найденного элемента; для отсутствующих — `present: false`, ничего не выдумывать.
(Скилл ad-design-code, Шаг 1)

### Правила анализа
| Что | Как описывать |
|---|---|
| Персоны | По **типажу**, а не по личности: возраст, пол, телосложение, причёска, одежда, эмоция. Реальных людей (даже знаменитостей) не называть и не узнавать; черты лица 1-в-1 не копировать |
| Цвета | HEX **с ролью**: фон, акцент, текст, кнопка, продукт, кожа |
| Текст баннера | Дословно в `copy` + отдельно стиль: шрифт, кегль относительно ширины кадра, регистр, цвет, выравнивание, позиция |
| Шрифт | По классу и ближайшему аналогу («geometric sans, bold, похоже на Montserrat ExtraBold»); точное имя не выдавать за факт |
| Кнопка | Форма (радиус скругления в % от высоты), заливка или обводка, градиент, тень, иконка, цвет текста, размер относительно ширины кадра, позиция |
| Позиции и размеры | Через зоны кадра или сетку 3×3 (`top-left`, `center`, `bottom-center`); размеры — в % от ширины/высоты |
| Неуверенность | Писать `"uncertain": "..."` |
(Скилл ad-design-code, Шаг 1)

## Шаг 2. Структура дизайн-кода
Значения — на английском, чтобы сразу вставлять в генераторы (Midjourney, Flux, GPT Image, Nano Banana, SDXL); пояснения — на языке пользователя. Блоки схемы:

| Блок | Параметры |
|---|---|
| Общие | name, source_type, format (social media ad banner / editorial portrait), aspect_ratio (1:1, 4:5, 9:16, 2:3), style — одна строка для начала промпта |
| mood | keywords, emotional_tone, brand_positioning (premium / mass-market / playful / tech) |
| layout | grid (3x3, text left / product right, centered stack), visual_hierarchy (1-й, 2-й, 3-й элемент, куда падает взгляд), safe_margins (% ширины), negative_space, zones (headline, product, person, cta, logo, badge) |
| composition | framing, angle, subject_position, pose, gaze, cropping, depth_layers (foreground / midground / background) |
| lighting | type, direction, contrast, shadows, highlights, background |
| color | mode (full color / muted / monochrome / duotone), palette (HEX + name + role), saturation (−100…100 относительно нейтрали), contrast, temperature, gradients |
| color_grading | look, blacks, shadows, midtones, highlights |
| texture_and_detail | grain, sharpness, retouch, surface_finish (matte / glossy / 3D / flat) |
| camera_and_lens | focal_length, aperture, depth_of_field, focus_point |
| background | type (photo / solid / gradient / pattern / 3D scene / blurred environment), description, colors, blur |
| persons | present, count, archetype (generic type, never identity), styling, expression, treatment (photo / cutout with shadow / illustrated) |
| products | present, category, presentation (hero shot / in hand / floating / flat lay / on phone screen), angle, scale (% кадра), lighting, effects (reflections, drop shadow, glow, splash) |
| typography | headline / subheadline (font_class, closest_font, weight, case, size % ширины, color, alignment, effects, position); offer (price / discount / bonus styling, container: none / badge / ribbon / burst); body; hierarchy_rule (напр. «headline 3x larger than body, max 2 text blocks») |
| cta_button | shape (pill / rounded rectangle / sharp rectangle), corner_radius (% высоты), fill, border, shadow, icon, text_style, size (% ширины), position |
| badges_and_graphics | items: type (badge / sticker / icon / shape / line), style, colors, position |
| logo | position, size (% ширины), treatment (full color / white / mono) |
| copy | headline, subheadline, offer, cta (дословно), other, tone_of_voice, language |
| variations | различия между несколькими референсами |
(Скилл ad-design-code, Шаг 2)

### Авто-переменные (содержание из нового исходника)
| Переменная | Что извлекать |
|---|---|
| SUBJECT | Типаж персоны: возраст, пол, телосложение, волосы — никогда личность |
| POSE | Поза, жест, взгляд — адаптировать под composition.pose |
| PRODUCT | Рекламируемый продукт, **сохранить узнаваемость**, рестайлить по блоку products |
| PROPS | Ключевые предметы, «апгрейд» под настроение дизайн-кода |
| WARDROBE | Тип одежды, перекрашенный по палитре |
| ENVIRONMENT | Тип локации, рестайл по блоку background |
| ASPECT_RATIO | Соотношение исходника — сохранить тот же плейсмент |
| COPY | Весь текст дословно — в промпт картинки не зашивать, если не просили |
Не брать с исходника: свет, цвета, грейдинг, шрифты, стиль кнопок, стиль бейджей, фильтры, фоновый мусор. У каждой переменной — fallback из референса. (Шаг 2)

### Шаблон промпта
`{style}, {SUBJECT}, {POSE}, {PRODUCT_CLAUSE}{PROPS}, wearing {WARDROBE}, {ENVIRONMENT}, [lighting], [color + grading], [camera], [texture]`, где PRODUCT_CLAUSE = «with {PRODUCT} clearly visible,», если продукт есть. В итоговом дизайн-коде квадратные скобки заполняются **конкретными формулировками стиля** референса; переменными остаются только поля содержания. Плюс negative prompt (что ломает стиль) и overlay-спека (как положить заголовок, оффер, CTA, бейджи и логотип поверх сгенерированного изображения по блокам typography / cta_button / badges / logo). (Шаг 2)

## Шаг 3–4. Переделка изображения пользователя под дизайн-код
1. Извлечь из нового изображения все авто-переменные (персоны — типажом, текст — дословно).
2. Адаптировать каждую переменную к дизайн-коду: позу, объекты и одежду подогнать под стиль, продукт оставить узнаваемым; свет, цвета, шрифты, кнопки с исходника не брать.
3. На выходе: таблица переменных (значение + источник: исходник или fallback); готовый промпт для генерации с нуля; **edit-промпт** для image-to-image редакторов (Nano Banana, GPT Image, Flux Kontext) в формате «Keep [продукт, композиция, текст]. Restyle to: [стиль]»; негативный промпт; overlay-спека для текста, оффера, кнопки, бейджей, логотипа (дословный текст исходника + шрифт/цвет/размер/позиция из дизайн-кода — так дизайнер соберёт финальный баннер с читаемым текстом); коротко — что изменено и почему.
(Скилл ad-design-code, Шаги 3–4)

## Чего не делать
- Называть и опознавать реальных людей на референсах.
- Копировать 1-в-1 чужие логотипы, фирменных персонажей и защищённые дизайны — переносится общий стиль, а не чужой бренд.
- Выдумывать элементы, которых нет на референсе.
- Вставлять текст баннера в промпт генерации картинки без просьбы — текст идёт в overlay-спеку.
(Скилл ad-design-code, «Чего не делать»)

## Связанные темы
- `tools-creative-briefs.md` — компоненты AI-промпта в ТЗ строятся по параметрам этой схемы.
