# ChatGPT: 25 промптов-команд для генерации изображений (бонус к Модулю 3)
Источник: `ChatGPT_25ImagePrompts_` (страницы `src/add/Prompts/p-01…p-15`) · 15 страниц
Связанный конспект: `out/m3/m3-ai-creative-generation.md` (Модуль 3 / Видео 5: лайфхак `/packshot` и представление этого гайда).

## Коротко
- Гайд из 25 коротких «slash-команд» для генерации изображений в ChatGPT. Каждая команда записана как `/название` плюс одно предложение, что она делает. Формулировка с обложки: «Copy and paste these slash commands to unlock new visual styles fast».
- Состав: команды 1–20 взяты из вирусной подборки «20 VIRAL ChatGPT Image Prompts» (водяной знак @sifuyik), команды 21–25 добавлены отдельно с пометкой «NEW CHATGPT IMAGE PROMPT». Это команды для рекламы: testimonial-объявление, UGC-фото товара, студийная фотосессия товара, упаковка, билборд.
- В курсе Андрей говорит, что гайд подготовил его штатный дизайнер. Заголовок «20 viral prompts» ошибочен, команд 25. Это стандартные команды ChatGPT без доработок. **Для рекламы лучше всего подходит `/packshot`**. `/popup` «в теории может сработать», зависит от ЦА. `/ugcProductPhoto` имитирует коллаборацию с реальным человеком, который рекламирует товар. (Модуль 3 / Видео 5, ~00:04:02–00:05:15)
- В PDF нет страницы 8/12. Команды 13 (`/claymodel`) и 14 (`/neonsign`) известны только по обзорной странице 1, без отдельных примеров.

## Как пользоваться (по уроку)
Показано на `/packshot` (Модуль 3 / Видео 5, ~00:00:11–00:04:02):
1. В ChatGPT ввести команду, например `/packshot`. ChatGPT попросит фото товара и вариант результата: **рекламная сцена**, **студийная карточка товара** или **прозрачный фон**. Можно указать формат.
2. Загрузить фото товара. В демо было намеренно плохое любительское фото сока: низкое качество, плохой свет, фон с обоями.
3. Выбрать вариант («рекламная сцена») и формат (**4:5**).
4. В том же чате дорабатывать: добавить текст, плашку с оффером или скидкой, CTA-кнопку.

Работает в «голом» ChatGPT в вебе, без плагинов и коннекторов. Подписка за $20 для этого не обязательна. (Модуль 3 / Видео 5, ~00:00:11–00:04:02)

Примечание составителя (в PDF этого нет): если какая-то команда не распознаётся как команда, описание из таблицы ниже можно вставить как обычный текстовый промпт вместе с фото.

## Все 25 команд дословно (для копирования)
```
/exploded — Break an object apart into separated floating pieces showing how it fits together.
/blueprint — Turn any object into a clean architectural or engineering blueprint style drawing.
/isometric — Convert a scene or object into a clean isometric 3D illustration.
/lowpoly — Recreate an image using simplified low poly geometric shapes.
/sketch — Turn a photo into a hand drawn pencil sketch with visible line work.
/blueprint3d — Show an object as a glowing 3D wireframe rotating in space.
/packshot — Turn a product into a clean studio packaging shot with soft shadows.
/flatlay — Arrange related objects into a neatly organized top down flat lay.
/timelapse — Show the same subject across multiple stages of change in one frame.
/sizecompare — Show two or more objects side by side to compare their real scale.
/materialswap — Recreate an object using a different material like glass, metal, or wood.
/popup — Turn a flat image into a paper pop up book style illustration.
/claymodel — Recreate a subject as a soft clay or plasticine sculpture.
/neonsign — Turn text or an object into a glowing neon sign illustration.
/mapview — Create a stylized map showing a location, route, or layout.
/toyversion — Turn a real subject into a collectible toy or figurine version.
/crackedopen — Show an object cracked open to reveal what is hidden inside.
/assemblyguide — Turn an object into a step by step assembly instruction illustration.
/weatherchange — Show the same scene under a different weather condition.
/agingeffect — Show how an object or subject would look aged over time.
/testimonialAd — Turn a product photo into a polished testimonial ad with a customer quote, rating, and clear CTA.
/ugcProductPhoto — Place a product into a natural handheld lifestyle scene that feels like authentic UGC.
/productphotoshoot — Transform a simple product reference into a premium studio product photoshoot.
/productpackaging — Turn a loose product into polished, branded retail packaging ready for the shelf.
/billboardAd — Create a dramatic outdoor billboard campaign with the product and a bold headline.
```

## Команды с переводом и примерами

### Блок 1. Визуальные стили (1–20, подборка «20 VIRAL ChatGPT Image Prompts»)
| № | Команда | Что делает (перевод) | Пример на странице | Стр. |
|---|---|---|---|---|
| 1 | `/exploded` | Разбирает объект на отдельные парящие детали, показывая, как он собран | Беззеркальная камера: объектив, кольца, байонет, матрица, корпус, плата, задняя панель «в разлёте» | 2 |
| 2 | `/blueprint` | Превращает любой объект в чистый архитектурный или инженерный чертёж (blueprint) | Синий чертёж фасада двухэтажного дома с размерами (8'-0", 12'-0"… 50'-0") и выносками ASPHALT SHINGLES, LAP SIDING, WINDOW TYP., STONE VENEER, GARAGE DOOR | 2 |
| 3 | `/isometric` | Превращает сцену или объект в чистую изометрическую 3D-иллюстрацию | Изометрическая гостиная: зелёный диван, журнальный столик, стеллаж с книгами, торшер, растения | 3 |
| 4 | `/lowpoly` | Воссоздаёт изображение упрощёнными low poly геометрическими формами | Горный пейзаж с рекой, ёлками и облаками в стиле low poly | 3 |
| 5 | `/sketch` | Превращает фото в нарисованный от руки карандашный скетч с видимыми линиями | Карандашный рисунок спорткара (Lamborghini) | 4 |
| 6 | `/blueprint3d` | Показывает объект как светящийся 3D-каркас (wireframe), вращающийся в пространстве | Тот же спорткар как синий неоновый wireframe на круглой платформе | 4 |
| 7 | `/packshot` | Превращает товар в чистый студийный packshot упаковки с мягкими тенями | Сыворотка «Vita Radiance Vitamin C Serum»: коробка, флакон-пипетка 30 ml и половинка апельсина на сером фоне | 5 |
| 8 | `/flatlay` | Раскладывает связанные предметы в аккуратную раскладку сверху (flat lay) | Камера Fujifilm X-T30, блокнот, ручка, солнцезащитные очки, часы, чашка кофе на белом фоне | 5 |
| 9 | `/timelapse` | Показывает один и тот же объект на нескольких стадиях изменения в одном кадре | 4 горшка: росток растёт от двух листиков до большого растения | 6 |
| 10 | `/sizecompare` | Ставит два и более объекта рядом, чтобы сравнить их реальный масштаб | Слон рядом с седаном | 6 |
| 11 | `/materialswap` | Воссоздаёт объект из другого материала: стекло, металл или дерево | Один и тот же стул в стекле, металле и дереве | 7 |
| 12 | `/popup` | Превращает плоское изображение в иллюстрацию в стиле бумажной pop-up книжки | Раскрытая книга, из которой «вырастают» замок, деревья и горы из бумаги и фетра | 7 |
| 13 | `/claymodel` | Воссоздаёт объект как мягкую скульптуру из глины или пластилина | Пластилиновый щенок (только миниатюра на обзорной стр. 1) | 1 |
| 14 | `/neonsign` | Превращает текст или объект в светящуюся неоновую вывеску | Неоновая надпись «Good Vibes» на кирпичной стене (только миниатюра на стр. 1) | 1 |
| 15 | `/mapview` | Создаёт стилизованную карту с локацией, маршрутом или планировкой | Карта города: пунктирный маршрут START → DESTINATION через реку, районы Riverside Park, Old Town, Westview District, Central Park, Downtown, роза ветров | 8 |
| 16 | `/toyversion` | Превращает реального человека или объект в коллекционную игрушку или фигурку | Фигурка парня в стиле Funko Pop в зелёной куртке на подставке «LIMITED EDITION 001/500» | 8 |
| 17 | `/crackedopen` | Показывает объект расколотым, чтобы раскрыть то, что спрятано внутри | Расколотое яйцо, внутри сказочный домик со светящимися окнами, дерево и сад | 9 |
| 18 | `/assemblyguide` | Превращает объект в пошаговую иллюстрацию-инструкцию по сборке | 3 шага сборки стула в стиле инструкции IKEA (контурный рисунок, винты, ножки) | 9 |
| 19 | `/weatherchange` | Показывает ту же сцену при другой погоде | Деревянный дом у горного озера: летом в солнце и зимой в снегопад | 10 |
| 20 | `/agingeffect` | Показывает, как объект или человек будет выглядеть с течением времени | Плёночная камера: NEW → 5 YEARS → 15 YEARS → 30 YEARS (потёртости, ржавчина) | 10 |

### Блок 2. Рекламные команды (21–25, «NEW CHATGPT IMAGE PROMPT»)
Эти пять команд прямо про рекламные креативы для e-commerce. Примеры на страницах показывают готовые форматы объявлений.

#### 21. `/testimonialAd` (стр. 11)
**Промпт:** Turn a product photo into a polished testimonial ad with a customer quote, rating, and clear CTA.
**Перевод:** превращает фото товара в отполированное testimonial-объявление с цитатой клиента, рейтингом и чётким CTA.
**Пример:** тинт для губ rhode (Peptide Lip Tint) на бордовом фоне. Слева светлая карточка отзыва со структурой:
- рейтинг ★★★★★;
- крупный заголовок-цитата «MY NEW EVERYDAY LIP.»;
- текст отзыва «Hydrating, glossy and never sticky. The tint lasts beautifully and makes my lips look instantly polished.»;
- подпись «— MAYA K. VERIFIED BUYER».

#### 22. `/ugcProductPhoto` (стр. 12)
**Промпт:** Place a product into a natural handheld lifestyle scene that feels like authentic UGC.
**Перевод:** помещает товар в естественную lifestyle-сцену «в руке», которая выглядит как настоящий UGC.
**Пример:** женская рука держит тюбик солнцезащитного лосьона DermAce SPF 50+ в ванной: окно, растение в горшке, полотенце, кран. Типичный кадр «сфоткал на телефон». В уроке: имитация коллаборации с реальным человеком, который рекламирует товар (Модуль 3 / Видео 5, ~00:04:02).

#### 23. `/productphotoshoot` (стр. 13)
**Промпт:** Transform a simple product reference into a premium studio product photoshoot.
**Перевод:** превращает простой референс товара в премиальную студийную фотосессию.
**Пример:** бордовое платье на бретелях с корсетным лифом, снятое как студийный предметный кадр: светлый фон, мягкий свет, драпировка ткани.

#### 24. `/productpackaging` (стр. 14)
**Промпт:** Turn a loose product into polished, branded retail packaging ready for the shelf.
**Перевод:** превращает развесной товар в отполированную брендированную упаковку, готовую для полки магазина.
**Пример:** дой-пак с окошком «MAKHANA — ROASTED FOX NUTS — LIGHT • CRUNCHY • WHOLESOME», NET WT. 100 g, рядом миска с орешками.

#### 25. `/billboardAd` (стр. 15)
**Промпт:** Create a dramatic outdoor billboard campaign with the product and a bold headline.
**Перевод:** создаёт драматичную наружную рекламу на билборде с товаром и жирным заголовком.
**Пример:** ночной подсвеченный билборд: банка Diet Coke в брызгах и заголовок «TASTE THE ATTITUDE.»

## Что применять в рекламе Meta (по оценкам из урока)
| Команда | Оценка в курсе |
|---|---|
| `/packshot` | Лучше всего подходит для рекламы. Превращает плохое любительское фото товара в рекламную сцену, студийную карточку или фото на прозрачном фоне (Модуль 3 / Видео 5, ~00:00:11–00:05:15) |
| `/popup` | «В теории может сработать» (товар выглядывает из детской книжки), зависит от ЦА (~00:04:02) |
| `/ugcProductPhoto` | Имитация коллаборации с реальным человеком, рекламирующим товар (~00:04:02) |
| `/lowpoly`, `/sketch` | Упомянуты как примеры стандартных стилевых команд, без оценки для рекламы (~00:04:02) |

Остальные команды в уроке отдельно не разбирались. Команды 21–25 (`/testimonialAd`, `/ugcProductPhoto`, `/productphotoshoot`, `/productpackaging`, `/billboardAd`) по описанию сразу дают рекламный формат.

## Служебные детали источника
- Стр. 1 — обложка-обзор: «20 VIRAL ChatGPT Image Prompts», подзаголовок «Copy and paste these slash commands to unlock new visual styles fast.», сетка 4×5 с миниатюрами всех 20 команд, внизу «COMMENT "LINK" TO GET THE FULL LIST», автор @sifuyik.
- Стр. 2–10 пронумерованы 2/12 … 11/12, по две команды на странице. Страница **8/12** (команды 13–14) в PDF отсутствует, а **12/12** не включена.
- Стр. 11–15 пронумерованы 11/15 … 15/15, другая иконка (звёздочка вместо логотипа ChatGPT), подпись «NEW CHATGPT IMAGE PROMPT». Это дополнение до 25 команд.
- Текстового слоя в PDF нет. Текст команд сверен по изображениям и OCR.
