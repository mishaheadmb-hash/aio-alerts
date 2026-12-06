# D. Примеры: объявления, страницы рекламодателей, квизы, дашборд, фид

Как открывали: Meta Ads Library через WebFetch не отдаётся (robots_disallowed), поэтому все объявления и страницы рекламодателей открыты в браузере Playwright на компьютере пользователя (30.10.2026): текст объявления, ссылки, кадры видео (раскадровка 8 кадров по таймлайну) и картинки сняты с самой карточки. Если Ads Library отвечает «Реклама відсутня в Бібліотеці реклами» (объявление удалено/скрыто), объявление описано по слайду и помечено «по описанию слайда»; страница рекламодателя при этом определяется по редиректу (`view_all_page_id`), и для иллюстрации разобрано текущее объявление той же страницы. Квизы пройдены по шагам до экрана email (email не вводили, оплату не открывали). Статусы и даты — на момент проверки.

---

## Часть 1. Модуль 5, слайд 34 — «Основные типы воронок» (6 объявлений)

Слайд 34 (М5): три типа воронок, которые используются как инструмент для policy в «сложных» нишах:
| Тип | Описание со слайда | Примеры на слайде |
|---|---|---|
| Квиз-воронка | опросник на 5–20 шагов, формально используемый для «персонализации» основного продукта | MindRituals (alco addiction), SpoiledChild (liquid collagen) |
| Блог-воронка | «экспертный» блог или новостной портал, где среди текста статьи вставлены ссылки на основной продукт | Bioma (weight loss), Cureend (dental) |
| Мессенджер-воронка | WhatsApp / Telegram чат-бот, в диалоге с которым получаешь ссылку на основной продукт | БериПозику (finance), Autocapital (leasing) |

Контекст (слайд 33, «Лайфхак 5»): если вертикаль в целом не допускается правилами Meta, нужен прелендинг без «триггерных» слов, иногда на другом домене: объявление → короткий прелендинг → основной продукт.

> ⚠️ **Правовой риск:** использование прелендинга/воронки, чтобы скрыть от проверки Meta вертикаль или продукт, не допускаемые правилами, нарушает Advertising Standards Meta (запрет на обход системы проверки — «Circumventing systems», маскировка посадочной); медицинские и финансовые обещания в рекламе дополнительно регулируются законодательством страны показа (защита прав потребителей, реклама медицинских и финансовых услуг). Решение и ответственность — на рекламодателе.

## Квиз-воронка: MindRituals (алкогольная зависимость) — объявление 1974247903248387
URL: https://www.facebook.com/ads/library/?id=1974247903248387 · Где в курсе: М5 стр.34 · Статус: открыто (Playwright)

### Зачем это в курсе
Пример **квиз-воронки** в чувствительной нише (отказ от алкоголя): реклама ведёт не на продукт, а на «2-минутный квиз», который «персонализирует» план и собирает email.

### Конспект
- **Рекламодатель (страница):** «Dr. Olivia Higgins - Hypnotherapist» — страница-персона «гипнотерапевта», а не бренд MindRituals. Статус: активна, начало показа 28.09.2026.
- **Формат:** вертикальное видео 9:16, 2:38 (360×640 в библиотеке).
- **Креатив:** AI-анимация в стиле 3D-мультфильма (персонажи «как у Pixar»): мужчина за столом с бокалом вина на летней вечеринке → он же закрывает лицо руками в кровати (похмелье/вина) → разговор с другом на вечерней улице → герой в наушниках слушает сессию → финал: рука держит смартфон с экраном приложения **MindRituals** («Small rituals, big clarity. Every day»). Крупные субтитры по словам, ключевое слово выделено жёлтым («JUST BEING **HONEST**», «I **WILL** NEVER», «**MAN** IT'S ME», «BUT THEN **AFTER**», «BEST **PART** IF»).
- **Основной текст:** «Quit Drinking effortlessly with hypnotherapy 💆‍♂️ / 🧘‍♂️ Get comfortable; 🎧 Put on your headphones; ✨ Tune into the hypnotherapy session / Get Your Personalized Plan Today 👇»
- **Заголовок под креативом:** «No willpower. No group meetings. Just Listening.» · домен QUIZ.MINDRITUALS.COM
- **CTA:** Learn more («Докладніше»).
- **Посадка:** `quiz.mindrituals.com/quitdr123wk` — квиз.
- **Квиз по шагам** (пройден до email; хэш в URL = шаг):
  1. `#genderA` — «Breaking the 'nightly glass' habit starts in the brain. Take the 2-minute quiz to reveal the root cause of why you reach for the glass» → «SELECT YOUR GENDER TO BEGIN»: Male / Female + отзыв-цитата («I quit without even noticing…»).
  2. `#drink` — любимый напиток: Wine / Beer / Spirits or cocktails / Hard seltzer or cider / Depends on the night.
  3. `#age` — 25–35 / 36–45 / 46–55 / 56–65 / 65+.
  4. `#tried` — пробовали ли сократить: «Yes, but crept back» / «Kind of, never seriously committed» / «First real attempt».
  5. `#frequency` — как часто пьёте: Daily … Rarely.
  6. `#usually` — как выглядит употребление (бокал вечером / выходные / социально / «ничего, потом много»).
  7. `#change` — как давно хотите изменить: 0–6 мес. … 5+ лет.
  8. `#grab` — триггер: привычка / стресс / давление / эмоциональная боль / скука.
  9. `#feel` — самочувствие утром.
  10. `#feeling` — ключевое чувство при выпивке (облегчение, счастье, уверенность, вина).
  11. `#screen_13` — интерстишл соцдоказательства: «4.7/5 – 2,511 reviews», «Over 84% of our members… have reduced or quit drinking using hypnotherapy», отзыв, «HYPNOTHERAPY TECHNIQUES MENTIONED IN:» (логотипы СМИ) → Continue.
  12. `#referred` — направил ли врач (Yes/No). 13. `#heard` — слышали ли про гипнотерапию. 14. `#confident` — уверенность. 15. `#important` — важность. 16. `#excites` — что радует в жизни без алкоголя (мультивыбор: вес, сон, энергия, деньги, здоровье, ясность).
  17. `#time` — сколько времени готовы уделять (< 5 мин … > 30 мин/день).
  18. `#name` — имя (поле ввода).
  19. `#screen_23` — лоадер «Hang tight… building your personalized plan» с 4 прогресс-барами (Analysing your drinking pattern / Spotting your blind spots / Matching your triggers / Fine-tuning your protocol) + отзывы.
  20. `#email` — «Your personalized plan is ready. Enter your email to unlock… and see your results» → кнопка **Get Access**. Email — после ~19 экранов; оплата — после email (не открывали).
- **Приёмы:** персона-эксперт вместо бренда в названии страницы; «no willpower» как снятие возражения; микро-обязательства (много лёгких вопросов), соцдоказательство посередине, «построение плана» с прогрессом, email-гейт перед результатом.

## Квиз-воронка: SpoiledChild (жидкий коллаген) — объявление 2210421726434956
URL: https://www.facebook.com/ads/library/?id=2210421726434956 · Где в курсе: М5 стр.34 · Статус: открыто (Playwright)

### Зачем это в курсе
Второй пример **квиз-воронки** (БАД/бьюти): объявление продаёт «попробуй до покупки», а ведёт в квиз «SpoiledBrain».

### Конспект
- **Рекламодатель:** SpoiledChild (facebook.com/spoiledchildworld). Активна с 28.05.2026, «Ця реклама має кілька версій» (несколько версий креатива/текста).
- **Формат:** статичная картинка, вертикальная (338×600 в библиотеке, т.е. 9:16).
- **Креатив:** светлый фон, оранжевый заголовок **«NEW TO COLLAGEN?»** и три ступени с бутылками продукта: 1 бутылка — «1 MONTH TO FEEL BETTER» (утренняя рутина вкуснее, кожа увлажнённая и сияющая); 2 бутылки — «2 MONTHS TO LOOK BETTER» (живот выглядит площе, улучшается здоровье ЖКТ); 3 бутылки — «3 MONTHS TO NEVER GO BACK» (кожа и тело как никогда, «все хотят узнать ваш секрет»). Кнопка-плашка **«TRY BEFORE YOU BUY!»**, внизу мелкий FDA-дисклеймер («not evaluated by the FDA… Based on a consumer study. Results may vary»).
- **Основной текст:** «Thinking about trying E27 Liquid Collagen? 👀 There's no better time than now… 👉Improve skin elasticity, texture, and hydration 👉Combat bloating and promote a healthy gut 👉Try a full size bottle before you buy… what do you have to lose??»
- **Заголовок/описание:** SPOILEDCHILD.COM · «Try it BEFORE you buy it!» · «Take the Quiz».
- **CTA:** Order Now.
- **Посадка:** `spoiledchild.com/spoiled-brain?type=sc-supplements…` — квиз «SpoiledBrain» («Hi there :) This should take less than 90 seconds»), 3-шаговый прогресс-бар сверху.
- **Квиз по шагам** (пройдено 11 экранов): 1) «How does your skin feel most days?» (Dry & Flaky / Oily & shiny / Combination / Perfectly Balanced); 2) «Have you noticed fine lines or wrinkles?»; 3) интерстишл «I've got you covered! 5 of 6 users saw fewer wrinkles and firmer, smoother skin» → GOT IT; 4) «What bothers you most about your skin? Select up to 3» (морщины, акне, дряблость, пигментация, тусклость, обезвоженность, жирный блеск, поры); 5) «Have you ever taken a collagen supplement?»; 6) что хотите улучшить (кожа, волосы, ногти, тело, суставы); 7) возраст (18–24 … 65+); 8) описание волос; 9) состояние волос (выпадение, не растут, шире пробор); 10) интерстишл «I can help! 4 of 5 SpoiledChild users saw visibly thicker… hair» → GOT IT; 11) шкала «Do you have any hair loss issues/concerns?» (1 – Nope … 5 – Help! It's serious). Дальше не проходили (слайдер-шкала), до email/оплаты не дошли.
- **Приёмы:** оффер «try before you buy» снижает барьер; визуализация результата по месяцам (продаёт сразу 3-месячный запас); квиз чередует вопросы с «обещаниями-статистикой» после каждого блока.

## Блог-воронка: Bioma (снижение веса) — объявление 1474401888025144
URL: https://www.facebook.com/ads/library/?id=1474401888025144 · Где в курсе: М5 стр.34 · Статус: не открылось — Ads Library: «Реклама відсутня в Бібліотеці реклами» (объявление удалено/не отображается). Страница определена по редиректу: **Health Insider** (healthinsider.news).

### Зачем это в курсе
Пример **блог-воронки**: «независимое» медиа о здоровье рекламирует статью-сравнение, а статья ведёт на продукт Bioma.

### Конспект
- **По описанию слайда:** пример блог-воронки, Bioma, ниша weight loss.
- **Страница Health Insider** (по данным Ads Library на 30.10.2026): ~50 000 объявлений за всё время (все статусы, все страны), тексты на английском и испанском; темы — тревожность/overthinking («dopamine imbalance»), прокрастинация, детокс кортизола для женщин в менопаузе («перевела 23 кг…»), PCOS-добавки («Endocrinologist Ranks the Top 5 PCOS Supplements»), «Bioma vs Happy Mammoth».
- **Иллюстрация — текущее объявление той же страницы 1657296205991799** (активно с 29.10.2026, «Низька кількість показів», показы <100):
  - Формат: квадратная картинка 1080×1080. Креатив: женщина за столом, перед ней две открытые шкатулки — капсула и шприц-ручка GLP-1; на картинке домен HEALTHINSIDER.NEWS и заголовок «5 Reasons an Endocrinologist Recommends This $26.14 GLP-1 Supplement Over $1,029/Month Weight Loss Drugs», подзаголовок «No injections. No four-figure monthly price tag…», «Read Dr. Theresa Bell's full 3-minute article →», мелко «Results may vary due to personal features».
  - Текст: «Losing weight in your 40s and 50s feels completely different — especially around the belly. We tested two popular supplements women keep talking about: Bioma vs Happy Mammoth. One helped a bit with mood. The other actually changed cravings, bloating, sleep, and belly fat. Here's what happened when we tried both.»
  - Заголовок: «Bioma vs Happy Mammoth: Which One Actually Works?» · описание «An honest side-by-side test of two popular menopause supplements» · CTA Learn more.
  - Посадка: статья healthinsider.news «Bioma Probiotics or Happy Mammoth Hormone Harmony? We Tried Both…».
- **Как устроена статья (прелендинг):** автор-персона «MD», рубрика Gastro; структура — хук про вес после 40 → «одна проблема, два решения» → «наука» (эстроген, кортизол) → состав обоих продуктов → сходства/различия → «3-недельный личный тест» → «момент истины» → итог в пользу Bioma → блок «IMPORTANT UPDATE»: компания «связалась с редакцией» и даёт читателям **скидку 60%**, бесплатная доставка, 3 подарка, гарантия возврата → 9 «источников» → комментарии. Все кнопки («Check Availability», баннер сверху) ведут на **bioma.health** (`/weight-loss-short`); ссылок на конкурента нет. Пометки «advertorial/sponsored» нет — только «Commissions may be earned…» и «Results may vary»; страница закрыта от индексации (noindex, nofollow).
- **Приёмы:** формат «честного сравнения двух продуктов», экспертная персона, «апдейт со скидкой от производителя», продуктовый домен появляется только на последнем шаге.

## Блог-воронка: Cureend (стоматология) — объявление 1956027895074831
URL: https://www.facebook.com/ads/library/?id=1956027895074831 · Где в курсе: М5 стр.34 · Статус: открыто (Playwright)

### Зачем это в курсе
Второй пример **блог-воронки** (dental): «журнал о здоровье дёсен» → статья «7 причин» → продукт Cureend.

### Конспект
- **Рекламодатель:** страница **Gumhealthmagazine**. Неактивна, показ 16.09.2026 – 22.10.2026, есть пометка «Прозорість у ЄС» (показ в ЕС).
- **Формат:** вертикальное видео 9:16, 1:17.
- **Креатив (раскадровка):** 3D-рендер дёсен и зубов «receding gums» (оголённые корни) → срез зуба с «бактериями» в дёснах → живое фото: женщина оттягивает губу, показывая раздражённую десну → рендер «сияющей» ткани десны → гель, нанесённый вдоль линии дёсен → женщина полощет рот над раковиной → в конце скролл статьи: перечёркнутые красными крестами пасты/ополаскиватели, пункт «7. It Sells Out Everywhere (Even in Japan)», кнопка «60% OFF + FREE GIFTS →», домен gumhealthmagazine.com. Субтитры белые, по словам («receding gums», «the gum tissue», «area irritated»).
- **Основной текст** (от первого лица, сторителлинг): «I didn't notice my gums changing at first. I just noticed my teeth looked… longer. Then came the sensitivity. A little bleeding when brushing… So I started looking into what actually causes gums to pull back… I wrote about it on GumHealthMagazine, including why a Japanese pharmacy gel is now getting attention for receding gums. If your smile has started changing too, this is worth reading. 👉 Read the full article here»
- **Заголовок:** «My Gums Kept Pulling Back» · описание «What I discovered after my gums started pulling back.» · CTA Learn more.
- **Посадка:** `gumhealthmagazine.com/pages/periodontists-shocked-this-japanese-pharmacy-gel-stops-receding-gums` — статья «Periodontists Shocked: This Japanese Pharmacy Gel Stops Receding Gums When Nothing Else Does. Here are 7 Reasons Why». Автор-персона без регалий; 7 пронумерованных «причин» (успокаивает дёсны, «чинит» рецессию, восстанавливает защиту, убирает чувствительность, без жёсткой химии, дешевле чистки у стоматолога, «раскупают везде, даже в Японии») → баннер распродажи и рейтинг → срочность («Only 66 … left in stock», «offer ends at midnight today», «(Only today)») → 3 отзыва → блок статистики (94% / 91% / 89%) → таблица сравнения «cureend. vs Others» → финальный CTA. Все кнопки «SHOP NOW — 60% OFF» ведут на **cureend.com** (Cureend™ Teeth Repair Gel, utm_source=7reasons); оффер: до 60% скидки, бесплатная доставка, 60-дневная гарантия возврата, подписка «закрепляет» скидку. Пометки «реклама/advertorial» нет.
- **Приёмы:** личная история в тексте объявления, «японская аптека» как источник доверия, листикл «N причин», искусственный дефицит и таймер.

## Мессенджер-воронка: БериПозику (микрозаймы, Telegram-бот) — объявление 2916719575363449
URL: https://www.facebook.com/ads/library/?id=2916719575363449 · Где в курсе: М5 стр.34 · Статус: не открылось — «Реклама відсутня в Бібліотеці реклами». Страница по редиректу: **БериПозикуБот** (категория Financial Service, ~1 284 лайка).

### Зачем это в курсе
Пример **мессенджер-воронки** в финансовой нише: объявление ведёт не на сайт, а в Telegram-бот, где пользователь получает ссылку/заявку на займ.

### Конспект
- **По описанию слайда:** БериПозику, ниша finance, мессенджер-воронка (WhatsApp/Telegram чат-бот).
- **Страница на 30.10.2026:** ~20 объявлений (все статусы, все страны), почти все активны, старты 8 окт. – 27 окт. 2026; многие с пометкой «Ця реклама має кілька версій». Два типа:
  - карточки с текстом «Apply Now» и ссылкой на бота через **tg.pulse.is** (SendPulse) `…/pershiycredobot?start=…&com={{ad.id}}` — в стартовый параметр бота передаётся ID объявления (трекинг до объявления);
  - объявления с прямой ссылкой TELEGRAM.ME «Telegram: Contact @pershiycredobot», CTA «Подати заявку» (Apply now).
- **Иллюстрация — текущее объявление страницы 2182043259064512** (активно с 08.10.2026): квадратная картинка 600×600 — **скриншот переписки в мессенджере** (UGC-стиль «чат»): «Привіт, потрібна позика» → «Вітаю! Скільки вам потрібно?» → «Мені 4 тисячі треба» → «Заповніть заявку на 4 000 грн. Результат надійде в цей чат» → «Уже подав, чекаю» → «Заявку схвалено. Перегляньте умови договору та підпишіть його…» → «Умови ок, підписав» → «4 000 грн відправлено на вашу картку ✅» (время сообщений 12:30–12:34 — «всё за 4 минуты»). Текст объявления — только «Apply Now».
- **Приёмы:** креатив повторяет будущий пользовательский опыт (переписка с ботом), скорость получения денег показана таймстемпами; бот вместо сайта — меньше триггерных слов на посадке, лиды сразу в мессенджере.

## Мессенджер-воронка: Autocapital (лизинг, Telegram-бот) — объявление 1725158305330581
URL: https://www.facebook.com/ads/library/?id=1725158305330581 · Где в курсе: М5 стр.34 · Статус: открыто (Playwright)

### Зачем это в курсе
Второй пример **мессенджер-воронки** (лизинг, Беларусь): видео ведёт в Telegram-бот-подборщик лизинговых программ.

### Конспект
- **Рекламодатель:** AUTOCAPITAL.by (facebook.com/autocapital.by), на странице ~49 объявлений. Это объявление активно с 22.06.2026.
- **Формат:** вертикальное видео 9:16, 0:29.
- **Креатив:** talking head — мужчина в белой рубашке в светлом офисе с телефоном в руке («а вы видели?», «самые выгодные», «бот анализирует») → вставки скринкаста Telegram-бота **leasgram** на экране iPhone: приветствие бота («leasgram — лизинг в Беларуси за 30 секунд»), выбор аванса/суммы/срока («желаемый срок»), карточки предложений от лизинговых компаний с суммами в BYN («выбираете лучшее») → финал: спикер с чашкой кофе («переходите», «чашечку кофе»). Субтитры по словам (белые, ключевые — жёлтые).
- **Основной текст:** «Лизинг за 30 секунд? Легко! Больше не нужно обзванивать десятки компаний и сравнивать условия вручную. LeasgramBot мгновенно анализирует сотни программ лизинга и подбирает только то, что подходит именно вам — с готовым расчётом платежей! Переходите, тестируйте — это бесплатно и без обязательств!»
- **Заголовок:** AUTOCAPITAL.by · домен T.ME · **CTA:** Learn more.
- **Посадка:** `t.me/leasgramBot` (Telegram-бот, без сайта).
- **Приёмы:** демонстрация интерфейса бота прямо в креативе; оффер «бесплатно и без обязательств» снижает порог входа в диалог.

---

## Часть 2. Модуль 3, слайды 11–12 — креативные форматы в Meta (6 объявлений)

Контекст слайдов: сл. 11 «Креативные форматы в Meta» — два базовых формата (Image и Video); сл. 12 «Реальное разнообразие форматов» — Talking head, Animated drama, Chat/Interface, Motion video. 5 из 6 примеров — от **BetterMe: Mental Health** (один и тот же оффер «attachment style»/«Am I the problem…» в разных форматах) и **USAA**.

## Image: BetterMe — «Am I the problem in our relationship?» — объявление 1388967015898103
URL: https://www.facebook.com/ads/library/?id=1388967015898103 · Где в курсе: М3 стр.11 · Статус: открыто (Playwright)

### Зачем это в курсе
Пример базового формата **Image** (вертикальная статика).

### Конспект
- **Рекламодатель:** BetterMe: Mental Health (facebook.com/betterme.mental.health). Активна с 26.08.2026.
- **Формат:** статика 1080×1920 (9:16).
- **Креатив:** фон — стена из цветов (тёмная зелень с розами), две руки (мужская в пиджаке и женская в кружевном рукаве) тянутся друг к другу; по центру белым шрифтом с засечками «Am I the problem in our relationship?», ниже подчёркнутая текстовая «кнопка» **Take Test**.
- **Основной текст:** «Don't let your non-secure attachment style block you from getting the most out of your relationships. If… 🔷 You need constant reassurance that your partner likes you 🔷 You have a hard time trusting them when they're away 🔷 You're afraid of depending on your partner 🔷 Your thoughts are filled with "what if" and "if onlys" Then it's time to get an attachment style plan and be in control of your love life. Take the quiz and start today.»
- **Заголовок:** «Start Your 28-Day Reset» · описание «Start taking care of mental health now!» · домен MIND-QUIZ.BETTERME.WORLD · **CTA:** Learn more.
- **Посадка:** квиз `mind-quiz.betterme.world/first-page-generated?flow=4201` с UTM-разметкой из макросов Meta (`utm_campaign={{campaign.name}}`, `utm_content={{ad.name}}`, `utm_content_id={{ad.id}}`).
- **Приём:** вопрос-«самодиагноз» на креативе + призыв пройти тест; текст — список болей «если вы…».

## Video: BetterMe — «You look so different» — объявление 963869995991807
URL: https://www.facebook.com/ads/library/?id=963869995991807 · Где в курсе: М3 стр.11 · Статус: открыто (Playwright)

### Зачем это в курсе
Пример базового формата **Video** (на слайде — мужчина в спортзале, к нему подходят девушка и парень, субтитр «HI»).

### Конспект
- **Рекламодатель:** BetterMe: Mental Health. Неактивна: 18.09.2026 – 19.09.2026, «Загалом активне 18 год» (крутилось 18 часов), «Прозорість у ЄС».
- **Формат:** вертикальное видео 9:16, **3:14** (длинное сериальное видео).
- **Креатив:** реалистичная (сгенерированная) мини-драма: герой в спортзале, к нему подходят девушка и парень («YOU LOOK SO DIFFERENT») → девушка («OH, THAT'S SWEET») → сцены в баре с друзьями («AND ME?», «PERSPECTIVE ON SOME…») → офис/собеседование («THE SENIOR ASSOCIATE ROLE») → «ANSWERS IN THE WRONG PLACE» → «I'M STARTING RIGHT NOW». Субтитры по словам, ключевые слова жёлтым; полупрозрачные водяные знаки «PROTECTED».
- **Текст, заголовок, домен, посадка** — те же, что у Image-версии (attachment style, «Start Your 28-Day Reset», mind-quiz.betterme.world, flow=4201), **CTA:** Learn more.
- **Приём:** один и тот же оффер/текст тестируется в разных форматах; видео — история трансформации героя.

## Talking head: BetterMe — «It took me 3 breakups…» — объявление 2061318315267524
URL: https://www.facebook.com/ads/library/?id=2061318315267524 · Где в курсе: М3 стр.12 · Статус: открыто (Playwright)

### Зачем это в курсе
Пример формата **Talking head** (на слайде — женщина с микрофоном на сцене и плашка «Generative AI used»).

### Конспект
- **Рекламодатель:** BetterMe: Mental Health. Неактивна: 07.05.2026 – 25.05.2026, «Прозорість у ЄС».
- **Формат:** вертикальное видео, 1:15.
- **Креатив:** AI-сгенерированная сцена «группы поддержки/ток-шоу»: женщина в тёмном костюме с микрофоном на стуле, рядом слушатели. Субтитры с засечками: «It took me 3 breakups to realize I was the red flag every time.» → «I love you, but you make me feel like I'm never enough.» → «Different person. Same ending» → «I picked fights when I felt ignored» → «But I kept turning good relationships into exhausting ones.» → «I took it at midnight. Three minutes, and it showed me exactly where it all started.» → «"If you see yourself in this story — take the 3-minute BetterMe quiz» → финальный экран «TAKE TEST!» со стрелкой вниз. На кадрах мелкая метка **«Generative AI used»** (маркировка AI-контента Meta).
- **Текст/заголовок/посадка:** те же (attachment style; «Start Your 28-Day Reset»; `mind-quiz.betterme.world/first-page?flow=4201`), **CTA:** Learn more.
- **Приём:** исповедь от первого лица (узнавание себя) + «3-минутный тест» как мягкий следующий шаг.

## Motion video: USAA Perks — объявление 2022633021725944
URL: https://www.facebook.com/ads/library/?id=2022633021725944 · Где в курсе: М3 стр.12 · Статус: открыто (Playwright)

### Зачем это в курсе
Пример формата **Motion video** (графика без говорящих людей; на слайде — «USAA PERKS / SCORE DEALS EVERY DAY»).

### Конспект
- **Рекламодатель:** USAA (страховая/финансовая компания для военных, США). Активна с 07.07.2026, есть отметка «Категорії» (спецкатегория объявления) и «кілька версій».
- **Формат:** вертикальное видео, 0:11.
- **Креатив:** тёмно-синий фон, жёлтый треугольник снизу, логотип USAA; «THE PERKS OF MEMBERSHIP» с каруселью фото-карточек (отель, семья, круиз, кабриолет) → фото подруг в кабриолете с текстом «SAVE UP TO 35% ON RENTAL CARS» → финальная плашка «USAA PERKS® — SCORE DEALS EVERY DAY».
- **Текст:** «USAA members take savings for a spin with USAA Perks®.» · заголовок «Save With USAA Perks Today» · домен USAA.COM/RENTALCAR · **CTA:** Book Now.
- **Посадка:** `usaa.com/rentalcar`.
- **Приём:** короткий (11 сек) анимированный оффер с одной цифрой выгоды («до 35%»), брендовые цвета.

## Animated drama: BetterMe — коты в офисе — объявление 2129762494622899
URL: https://www.facebook.com/ads/library/?id=2129762494622899 · Где в курсе: М3 стр.12 · Статус: открыто (Playwright)

### Зачем это в курсе
Пример формата **Animated drama** (на слайде — два кота в человеческой одежде на диване, «Are we okay?», «Generative AI used»).

### Конспект
- **Рекламодатель:** BetterMe: Mental Health. Неактивна: 26.06.2026 – 02.07.2026, «Прозорість у ЄС».
- **Формат:** вертикальное видео, 3:04.
- **Креатив:** AI-анимация в 3D-стиле: антропоморфные кошки в одежде, мини-сериал об отношениях и тревожности — пара на диване («You said that yesterday too»), офис («Did you see Emma today?»), героиня-кошка в худи («Then I explode because I stayed quiet too long»), разговор с подругой в парке («What kind of pattern?», «So I wasn't reacting to what was real»), героиня уверенно идёт по офису, кухня («I don't turn one late reply into proof that I'm not enough»), финал «Thank me in one month». Метка «Generative AI used», водяные знаки «PROTECTED».
- **Текст/заголовок/посадка:** те же (attachment style; «Start Your 28-Day Reset»; mind-quiz.betterme.world flow=4201), **CTA:** Learn more.
- **Приём:** сериализованная анимация с персонажами-животными для «тяжёлой» темы; арка «проблема → инсайт → изменение за месяц».

## Chat / Interface: USAA — объявление 1278196877808846
URL: https://www.facebook.com/ads/library/?id=1278196877808846 · Где в курсе: М3 стр.12 · Статус: не открылось — Ads Library: «Реклама відсутня в Бібліотеці реклами» (страница по редиректу — USAA)

### Зачем это в курсе
Пример формата **Chat / Interface** — креатив, имитирующий интерфейс переписки.

### Конспект
- **По описанию слайда:** экран переписки с контактом «Dad»: сообщение «USAA CAR INSURANCE. SIGN UP. YOU'RE ELIGIBLE FOR MEMBERSHIP.», внизу экранная клавиатура. Рекламодатель — USAA (автострахование, США).
- На странице USAA сейчас идут объявления автострахования «Switch and save with USAA.» и «USAA Auto Insurance» (по поиску Ads Library через Meta MCP: 18 объявлений по запросу «car insurance»), но искомое объявление в библиотеке не найдено.
- **Приём (по слайду):** нативный креатив «как сообщение от близкого» — выглядит как контент, а не реклама; тот же приём — у мессенджер-воронки БериПозику (скрин чата).

---

## Часть 2б. Модуль 3, слайды 14–15 — связка «креатив + квиз» (PawChamp)

Контекст слайдов 14–15 («Arrows. Связка креатив + воронка»): под каждый креатив — своя посадочная того же домена (свой номер квиза), где совпадают порода собаки, проблема из креатива и оффер. Сл. 14: видео 2:07, девушка с овчаркой (малинуа) на парковке, «This is the fastest way to discipline your disobedient dog if he reacts aggressively around other dogs or people» → quiz74. Сл. 15: видео 1:29, щенок золотистого ретривера в гостиной, «POV: Your dog was just outside… and there's already a pile inside» → quiz68.

## Квиз PawChamp quiz74 — K9 Discipline Challenge
URL: https://paw-champ.com/questionary/quiz/quiz74 · Где в курсе: М3 стр.14 · Статус: открыто (Playwright, пройден до экрана email)

### Зачем это в курсе
Пример **квиз-воронки, собранной под конкретный креатив** (агрессия/непослушание овчарки → «K9 Discipline Challenge»).

### Конспект
Ответы при прохождении: Adult dog, Boy, Belgian Shepherd Dog; дальше первый вариант. Шаги:
1. **Оффер + первый вопрос (возраст):** «GET PERSONALIZED K9 DISCIPLINE CHALLENGE — BASED ON DOG'S AGE, BREED, BEHAVIOR TENDENCIES»; карточки с фото собаки: Puppy (<6 мес.) / Adolescent dog (6–18 мес.) / Adult dog (1,5–7 лет) / Senior dog (>7 лет). Под ними — согласие с Terms/Privacy/Cookie («By continuing, you agree…»).
2. Пол: Boy / Girl.
3. Порода: «Choose your dog's breed — K9 Discipline Challenge according to your dog's breed» — поиск + топ-список: German Shepherd, Mixed breed, Belgian Shepherd Dog (с подвидами Malinois, Groenendael, Laekenois, Tervueren), Labrador, American Pit Bull Terrier, Golden Retriever, Rottweiler, Cane Corso, Staffordshire Bull Terrier, Border Collie, Another breed.
4. Соцдоказательство: «Over 500,000 dog owners choose PawChamp K9 Discipline Challenge to replace outdated training methods! There are no bad dogs — only bad training», «Latest dog training discoveries were presented at Oxford, Harvard, and Cambridge Universities».
5. Мотивация (мультивыбор): Build leadership / Make dog's life longer and happier / Easier life with my dog. С этого шага в вопросы подставляется возраст и порода («…for Adult Belgian Shepherd Dog»).
6. Главная цель: Improve discipline / Learn useful commands / Build a strong bond.
7–9. Три утверждения со шкалой согласия (5 эмодзи от 👎 до 👍): «I have tried to train my dog before, but I failed», «It's hard to maintain consistency…», «I want dog training to be a fun experience, not a chore».
10. «Does your dog refuse to pay attention to you?» 11. «When was the last time your dog ignored your command?» (Today … This month). 12. «Does your dog beg for food or treats?»
13. Поведение для коррекции (мультивыбор): лишняя энергия, агрессия к людям/животным, тянет поводок, тревога разлуки, лай, порча вещей, туалет в доме.
14. Какие команды уже знает (Name, Sit, Down, Touch, Give a Paw, Leave it, Stop, Come, Go to your place, Stay, Heel, None).
15. Чему научить (auto sit, фокус на прогулке, подзыв, не выбегать на дорогу, контроль импульсов, социализация).
16. Промежуточный экран: «Your personalized K9 Discipline Challenge… is almost ready!»
17. Страх/тревога в новых местах. 18. Триггеры стресса (животные, незнакомцы, одиночество, шум, поездки, ветеринар). 19. Поощряете ли за хорошее поведение. 20. Что мотивирует собаку (лакомства, игрушки, похвала). 21. Что мотивирует вас продолжать. 22. Когда удобнее тренироваться.
23. Имя собаки (поле ввода).
24. **«Результат-диагноз»:** «Rex is all set…» — шкала «Discipline Level» (Rex — 3.9 при норме 10, зона LOW), пояснение рисков низкой дисциплины, карточки: Behavior Issues — Excessive energy, Disobedience; Responsiveness — Low; Trainability — Medium; Readiness to Start — Perfect; Breed.
25. «How much time are you ready to spend to make Rex's life better?» — 10 / 15 / 30 / 60 мин в день.
26. Лоадер «Creating Rex's K9 Discipline Challenge…» 18% → 100% «Challenge is ready!» + отзывы.
27. **Email:** «Enter your email to get Rex's K9 Discipline Challenge for Adult Belgian Shepherd Dog» + «We protect your privacy… never send spam» → Continue. Email запрашивается после ~26 экранов; оплата — после email (не открывали).

**Приёмы:** заголовок квиза повторяет обещание креатива; персонализация (порода/возраст/имя подставляются в вопросы); шкалы согласия с болями; «диагноз» с низким баллом перед продажей; лоадер с отзывами; email-гейт.

## Квиз PawChamp quiz68 — Dog Obedience & Potty Reset Challenge
URL: https://paw-champ.com/questionary/quiz/quiz68 · Где в курсе: М3 стр.15 · Статус: открыто (Playwright, пройден до экрана email)

### Зачем это в курсе
Второй пример: тот же домен и движок квиза, но **другой оффер и вопросы под другой креатив** (щенок ретривера и «куча в доме» → программа приучения к туалету).

### Конспект
Ответы: Adult dog, Boy, Golden Retriever; далее первый вариант. Шаги:
1. «GET DOG OBEDIENCE & POTTY RESET CHALLENGE — PERSONALIZED BY DOG'S AGE, BREED, POTTY HABITS»; возраст: Puppy (<6 мес.) / **Teen pup** (6–18 мес.) / Adult dog / Senior dog.
2. «Your adult dog is…» Boy / Girl.
3. Порода — другой топ-список: Mixed breed, Labrador, Yorkshire Terrier, Shih Tzu, American Pit Bull Terrier, Golden Retriever, Cocker Spaniel, French Bulldog, Chihuahua, Cockapoo, Another breed.
4. Соцдоказательство: «Over 500,000 dog owners… It's not just about training — it's a total behavior transformation».
5. Главная цель: Dog basics / **Potty training** / Improve obedience / Build a strong bond.
6–8. Шкалы согласия: «I'm constantly finding accidents in random spots», «I have to watch my dog "24/7" to prevent accidents», «I want a simple potty routine that actually works».
9. Подаёт ли собака сигнал. 10. Путается ли, где ходить в туалет. 11. Где обычно «аварии» (ковры, пол, у дверей, у пелёнки, мебель). 12. Ходит ли на улице в плохую погоду. 13. Какое поведение улучшить (без графика, сразу после прогулки, в укромных местах, когда один дома, мимо пелёнки, на коврах/мебели).
14. «Which of these "training tricks" have you tried?» (кричать «нет», тыкать носом, ругать, пелёнки/спреи, лакомства) → 15. **экран-разоблачение:** «These "training tricks" just confuse your dog! … We'll guide you from a messy Day 1 to zero accidents by Day 28».
16. Другое поведение (порча вещей, тревога разлуки, энергия, агрессия, поводок, лай). 17. Навыки (auto sit, фокус, подзыв…).
18. «Evidence-based dog training… based on decades of research» (логотипы университетов).
19. Знания о послушании. 20. «Did you hear about PawChamp from a dog trainer?» 21. Время в день: **7** / 15 / 30 / 60 мин.
22. Лоадер «Creating your dog's personalized challenge…» → «Challenge is ready!» + отзывы (переписанные под тему туалета: «No more potty messes!»).
23. **Email:** «Enter your email to get Dog Obedience & Potty Reset Challenge» → Continue. (В этом квизе нет шага с именем собаки и экрана «Discipline Level».)

**Вывод для практики:** один продукт — несколько квизов (quiz74, quiz68…) под разные боли/креативы; меняются оффер в заголовке, список пород, утверждения-боли, интерстишлы и отзывы, механика (возраст → пол → порода → боли → лоадер → email) остаётся.

---

## Часть 3. Модуль 1, слайд 23 — тестовые рекламодатели для сравнения spy-сервисов

Контекст (М1 сл. 20–24): сравнение AdSpy, BigSpy, Tyver, AdHeart. Критерий «Эффективность» — сколько креативов сервис находит у тестовых рекламодателей: **UA — Oniks jewelry**, **USA — Kodree**. Ссылки ведут на эти страницы в Ads Library — «эталон», с которым сверяли выдачу spy-сервисов. Итог слайда 23–24: BigSpy и Tyver ⭐⭐⭐, AdHeart ⭐⭐, AdSpy ⭐.

## Ads Library: Ювелирный магазин «Oniks» (UA)
URL: https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=UA&…&view_all_page_id=100268509384333 · Где в курсе: М1 стр.23 · Статус: открыто (Playwright)

### Зачем это в курсе
Тестовый **UA-рекламодатель** для проверки полноты spy-сервисов (сколько его объявлений находит каждый сервис).

### Конспект
- Страница «Ювелірний магазин «Oniks»», сайт **oniks.ua**. В Ads Library (UA, все статусы, сортировка по показам): **~18 результатов**, все видимые — активные.
- Что крутит (30.10.2026):
  - **Каталожные (динамические, DPA) объявления** с фидом: текст «Ювелірні прикраси Oniks • Власне виробництво • Гарантія якості 💍Переходь та обирай на сайті», заголовок — название товара и цена из фида («UAH7,590 Підвіска "Ікона" (позолота) 131649», «Срібне кольє з кулькою 18056», «UAH1,770 Каучуковий шнурок…»), описание «100% наявність! ✔Безкоштовна доставка по Україні!… ☎ 0800-750-775», CTA Learn More / See Details; «кілька версій» = товарные варианты.
  - **Короткие видео (7–12 сек) в директ/мессенджер** с CTA **Send Message**: каблучка «Моя Україна» («абсолютний бестселер… розміри від 15.5 до 20.5»), «Колоски пшениці», кольє с буквами, «сережки «Мінімум» та кафа»; текст заканчивается «Надсилайте повідомлення, щоб замовити».
  - **Акция Autumn Sale** (15.10–08.11.2026): «-30% на 1 прикрасу, -35% на 2+ прикраси», видео 10–33 сек, заказ «в Direct або Telegram/Viber», CTA «Відкрити профіль Instagram», плюс каталожные версии акции на сайт.
- Структура (визуально): ~13 загруженных карточек, 7 из них видео; в текстах указаны металл и артикул.

## Ads Library: Kodree (USA)
URL: https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL&…&view_all_page_id=446180561907498 · Где в курсе: М1 стр.23 · Статус: открыто (Playwright)

### Зачем это в курсе
Тестовый **USA-рекламодатель** для сравнения spy-сервисов.

### Конспект
- Страница **Kodree** (онлайн-обучение IT-профессиям), сайт kodree.com. Активных объявлений **~280** (все страны). Отметка «Прозорість у ЄС» — крутится и в ЕС; у объявлений по 5–6 иконок платформ (Facebook, Instagram, Messenger и др.).
- Тексты: англ. «Learn in-demand skills by doing. No endless tutorials, real practice from day one.»; исп. «Aprende Figma, UX, UI y herramientas de IA con un enfoque 80 % práctico y único.»
- Заголовки (направления): «👉 Start learning today / From Zero to Pro in Data Analytics», «From zero to Pro with real practice», «Go from zero to pro in design», «👉 From 0 to Pro in Python / Just real practice in a fun, gamified way», исп. «Lanza tu carrera como Analista de Datos / De cero a profesional en Análisis de Datos». CTA — Learn more.
- Форматы: статика (скриншоты интерфейса, сертификат «Obtén un certificado…») и видео 0:29–1:22; на первой странице выдачи 28 карточек, 10 видео.
- Пример для курса: EdTech-рекламодатель с сотнями активных объявлений на нескольких языках — много вариаций одного оффера.

---

## Часть 4. Дашборд конкурентов (ювелирка UA)

## Competitor Insights · Meta Ads — Jewelry · UA (дашборд на Netlify)
URL: https://ua-jewelry-creatives-ash.netlify.app/ · Где в курсе: М1 стр.12 · Статус: открыто (Playwright; данные графиков сняты из Chart.js)

### Зачем это в курсе
«Полный дашборд с исследованием конкурентов» — результат скиллов `meta-ads-competitor-research` + `meta-ads-creative-trends` для ювелирного интернет-магазина (рынок Украины); на слайде 12 — его блок Overview.

### Конспект
**Шапка:** Niche: Jewelry · Geo: UA · Snapshot: 2026-09-07.

**Overview:** Pages 129 · Players 72 · Active ads (90D) 1 914 · Total ads 2 515.

| График | Данные |
|---|---|
| Top Ad Formats | video 1 200 · carousel 1 144 · image 171 |
| Top Languages | uk 2 376 · ru 100 · без текста на креативе 30 · en 9 |
| Ad Destinations | Website 1 203 · Meta or IG Page 1 191 · Messenger 71 · Mobile App 50 |
| Call-to-Actions | Shop now 1 079 · Send message 629 · View Instagram profile 490 · Learn more 191 · Install now 48 · Order now 40 · Sign up 8 · Apply now 5 |
| Темы в текстах | Цена в тексте 622 · Подарок 461 · Кольца 443 · Скидка и распродажа 406 · Цепочки и колье 303 · Серьги 274 · Браслеты 263 · Помолвка и свадьба 248 · Кулоны и крестики 189 · Гарантия и обмен 188 · Рассрочка 142 · Наборы 137 · Своё производство 113 · Срочность 70 · Бесплатная доставка 13 |
| Сколько дней объявления активны | 0–30 дн. 1 296 · 31–90 дн. 618 · 91–180 дн. 407 · 180+ дн. 194 |

**Top Competitors (по активным объявлениям):** Silveria ua (silveria.shop) 179 · Pandora (e-pandora.ua) 173 · Family Gold Masters Company (Meta/IG Page) 133 · Zarmilkas of. 91 · Золотий Вік 91 · Love You jewels 84 · Діамант 78 · Omriyani (IG) 73 · Chuttyevo 72 · Mooneli 69 · Sil_925 (IG) 63 · Zolotavka 62 · SRIBNA LAVKA 62 · AURUM 59 · DIAME 52 · Столична Ювелірна Фабрика 44 · Укрзолото 41 · Art De Luxe Shop 41 · NEBO Diamonds 37 · Reytel 34 (всего 129).

**Rising Competitors (новые за 30 дн.):** Silveria 177 · Pandora 170 · Family Gold Masters 100 · Zarmilkas 65 · Chuttyevo 54 · Діамант 52 · DIAME 44 · Столична 35 · Omriyani 34 · Mooneli 34.

**Вкладка «Stats by legal entity»** — группировка страниц по юрлицу: например, AURUM + Столична Ювелірна Фабрика → ТОВ «ЗОЛОТО КИЄВА» (103 объявления); Укрзолото + Zlato.ua → ТОВ «Маркет Ін Груп» (44); Reytel + «Oniks» + MØNO → один ФОП (69); Love You jewels + SOVA → один ФОП (114); Sribna Kraina + Срібний Вік → один ФОП. Для многих страниц юрлицо n/a. (Имена ФОП в базу не переносим.)

**Top Ad Texts** (по числу копий): Pandora 49 копий («Замовляй сяючі прикраси Pandora зі знижками до -60% ✨ ⏰ тільки з 1 по 30 вересня… Кількість прикрас обмежена!»), Pandora 24 (медальйони Talisman), Золотий Вік 23 («знижки до -70%… Бронь до 48 годин, безкоштовна доставка від 3000 грн, обмін 14 днів»), Діамант 20 («Срібні прикраси ГУРТОМ»), AURUM 19, Silveria — серия по 15 копий с артикулами, Mooneli 15.

**Top Ads (по длительности):** emitime.jewellery — картинка 998 дней; «Перлина» — видео 713; Tkana — видео 691; Art De Luxe Shop — карусель 655; Alona Makukh Jewelry — видео 629; Shkatulka.org — карусель 591; Nastenko — видео 558; Zarmilkas — 519; Талісман — 518; HemsT — 515 и др. **Trending Ads** — 20 объявлений (Omriyani, Золота Країна, Imperial.boutique, Tuman lanom, Arhaika, MØNO, Zolotavka, SOVA, Mooneli…).

**Strategic Insights (дословно по смыслу, под клиента Oniks):**
1. **Видео — половина рынка, у Oniks четверть.** 1 200 видео против 1 144 каруселей; объём лидеров — на видео (Silveria 179 почти целиком видео, Family Gold Masters 133, Omriyani 73 из 73). У Oniks 8 видео на 32 объявления. Долгожители — тоже видео. Карусель закрывает каталог, но не даёт охвата. Первый тест — видео-линейка на 3–5 ходовых SKU.
2. **47% рынка не ведёт на сайт:** 1 191 из 2 515 — в профиль IG/страницу FB, ещё 71 — в мессенджер. Family Gold Masters построила на этом 133 объявления (конструктор обручек, цены по запросу в директ). Сценарий для высокого чека; у Oniks есть помолвочные/обручальные кольца — там мессенджер-воронка обгоняет сайт.
3. **Свадебная тема — 10% рынка** (кольца — 443 объявления, помолвка/свадьба — 248). Тему держат Arhaika, Family Gold Masters, Золотий Вік (-15% на обручки с бриллиантами). Осень-зима — сезон предложений, «самый дешёвый вход в недоконкурентный спрос».
4. **Скидка не выигрывает по длительности:** 406 объявлений (16%) на скидке (до -70% / -60%), но самые долгоживущие креативы — не скидочные (брошки-мотанки Zarmilkas 519 дн., производственный процесс Reytel 265 дн.). «Своё производство» упоминают лишь 113 объявлений — у Oniks это есть в тексте, но не вынесено в креатив.
5. **Pandora и Silveria задают темп перезаливки:** у Pandora 170 из 173 запущены за 30 дней — весь пул обновляется ежемесячно, на динамическом фиде без видео; Silveria — то же на видео (177 из 179). Укрзолото и Золотий Вік — единственные с промо приложения (48 объявлений «Установити зараз»).
6. **Длинный хвост:** 66 из 129 рекламодателей держат до 9 активных объявлений (мастерские, инста-магазины) — там самые долгоживущие креативы; по стоимости контакта могут обыгрывать сети.
7. **Рынок концентрированнее, чем кажется:** «восемь независимых конкурентов — четыре рекламных бюджета» (общие юрлица, адреса, общий конверсионный ID Google Ads).

**Методология (подвал):** Meta Ad Library GraphQL, гео UA, только активные, полная пагинация без лимита; включены все 129 рекламодателей без порога по объёму. Язык — по тексту (с вырезанием макросов фида `{{product.brand}}`, URL, хэштегов), затем по title/caption/описаниям карточек, при пустых полях — по надписям на креативе. Destination — цепочка link_url → ссылки карточек → домен из caption → тип CTA. Длительность — от даты запуска до сегодня. «Trending» — прокси-скор: длительность показа + collation_count за последние 120 дней (Meta не публикует охват и расход коммерческой рекламы). Превью креативов самохостятся — ссылки fbcdn живут ~1 час.

---

## Часть 5. Товарный фид

## XML-фид товаров WizardGifts (wizard.gifts)
URL: https://wizard.gifts/facebook_feed.xml · Где в курсе: М2 стр.30 · Статус: открыто (curl, 4,67 МБ)

### Зачем это в курсе
«Пример фида» в формате XML на слайде 30 «Гайд. Создание фида товаров для e-commerce» — фид собственного магазина автора (WizardGifts), который Андрей разбирает в уроке про каталог (М2 Видео 5, ~00:04:34–00:08:12): XML лежит на сайте и обновляется автоматически, в отличие от Excel/Google Sheets.

### Конспект
- **Формат:** RSS 2.0 с пространством имён Google (`xmlns:g="http://base.google.com/ns/1.0"`); два `<channel>`-блока по языкам: `Wizard_ru` (ссылки `/ru/…`) и `Wizard_ua`. Описание канала-заглушка — «Описание для кашалот на русском» (кашалот — пример бизнеса из курса).
- **Объём:** 2 642 `<item>` (1 321 RU + 1 321 UA — одни и те же товары в двух языковых версиях); in stock 2 588, out of stock 54; `sale_price` заполнен у 98 товаров.
- **Поля каждого товара:**
| Поле | Пример / значение |
|---|---|
| `g:id` | 57 |
| `g:title` | «Футболка «Битва с Карантиром» • Подарок в стиле игры Ведьмак» |
| `g:product_type` | «футболка унисекс, футболка с принтом, одежда, женские размеры…» (доп. характеристики) |
| `g:description` | есть у 2 619 из 2 642 |
| `g:dynx_itemid`, `g:dynx_totalvalue`, `g:dynx_pagetype` (offerdetail) | параметры для динамического ремаркетинга |
| `g:link`, `g:image_link` | страница товара, картинка 600×600 webp |
| `g:condition` | new |
| `g:availability` | in stock / out of stock |
| `g:price`, `g:sale_price` | «950.00 UAH»; скидка, напр. 450 → 210 UAH |
| `g:google_product_category` | 2559 (у всех) |
| `g:brand` | Wizard · `g:identifier_exists` = no (нет GTIN/MPN) |
| `g:shipping_weight` | «1 kg» (строгий формат «x kg») |
| `g:min/max_handling_time` | 0 |
| `g:gender` | unisex |
- **Custom labels — как их использует автор:**
| Label | Смысл | Значения и количество товаров |
|---|---|---|
| custom_label_0 | ценовая категория | <100 (158), ≥100 & <500 (596), ≥500 & <1000 (910), ≥1000 & <2000 (558), ≥2000 & <5000 (382), ≥5000 & <10000 (38) |
| custom_label_1 | язык карточки | ru / ua (по 1 321) |
| custom_label_2 | тип товара | attribute (1 038), merch (1 006), box (598) |
| custom_label_3 | — | thematic (у всех) |
| custom_label_4 | «вселенная»/тематика | garri-potter 462, vlastelin-kolec 260, stalker 238, minecraft 220, friends 176, anime 172, gravity-falls 144, marvel 140, star-wars 138, fallout 122, rick-and-morty 108, igra-v-kalmara 84, stranger-things 78, witcher 76, dota 50, game-thrones 50, k-pop 34, dc 26, doctor-who 26, simpsons 24, counterstrike 14 |
- **Применение (из урока):** по label_0 делать подборки дорогих/дешёвых товаров и исключать самые дешёвые из рекламы (заработок ниже стоимости привлечения); по label_1 — отдельные наборы/фиды под язык интерфейса; по label_2 и label_4 — подборки по типу (мерч, подарочный бокс) и тематике. Чем больше полей заполнено, тем лучше Meta находит паттерны (что покупают чаще, где выше средний чек).
