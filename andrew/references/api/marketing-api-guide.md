# Meta Marketing API — шпаргалка со ссылками на официальную документацию

Для ответов ученикам (маркетологам, не разработчикам) на вопросы вида «как через API сделать X». Даёт короткое объяснение по-человечески, суть запроса и ссылку на нужную страницу документации Meta.

- Актуальная версия на момент сборки: **v26.0** (вышла 29.07.2026). Во всех примерах ниже `v26.0`. Перед ответом стоит проверить версию — см. раздел «Как проверить актуальную версию» в конце.
- Документация переехала на новые адреса `developers.facebook.com/documentation/ads-commerce/marketing-api/…`. Старые `…/docs/marketing-api/…` в основном редиректят туда же. Все ссылки ниже проверены 30.10.2026: страница открывается и тема совпадает.
- Все запросы идут на `https://graph.facebook.com/v26.0/…`, в каждом нужен `access_token`. `act_<AD_ACCOUNT_ID>` — это ID рекламного аккаунта с префиксом `act_`.
- **Ловушка с названиями в справочнике (reference) Meta:** campaign там называется `ad-campaign-group`, ad set — `ad-campaign`, ad (объявление) — `adgroup`. Это не опечатка, так исторически сложилось.
- Как подавать ответ: Андрей сам «технарь, но не разработчик». Ученику обычно хватает 2–4 шагов, названия эндпоинта и ссылки. Если вопрос про «подключить Claude к рекламному кабинету», сначала стоит вспомнить про официальный Meta Ads MCP (§14), он не требует писать код.

---

## Оглавление «вопрос → раздел»

| Вопрос ученика | Раздел |
|---|---|
| С чего начать работу с API, нужно ли приложение, где взять токен | §1 |
| Что такое System User и вечный токен | §1 |
| Какие разрешения нужны (ads_management, ads_read, business_management) | §1 |
| Standard / Advanced access, Limited / Full access, App Review | §1 |
| Какую версию API указывать, что будет со старой версией | §2 |
| Ошибка «User request limit reached», коды 17 / 613 / 80004, лимиты запросов | §2 |
| Что значит код ошибки N | §2 |
| Как создать кампанию / группу объявлений / объявление через API | §3 |
| Какие objective, optimization_goal, promoted_object выбрать | §3 |
| Как залить креатив (картинку) через API, что такое image_hash | §4 |
| Как загрузить видео, в том числе большой файл | §4 |
| Как собрать креатив (object_story_spec, link_data, video_data) | §4 |
| Как сделать карусель через API | §4 |
| Advantage+ creative, dynamic creative, asset_feed_spec | §4 |
| Мультиязычные объявления / автоперевод | §4 |
| Как посмотреть превью объявления через API | §4 |
| Как импортировать аудиторию (список клиентов) | §5 |
| Как хешировать email / телефон (SHA-256) | §5 |
| Как загрузить большой список (сессии), как заменить аудиторию целиком | §5 |
| Аудитория посетителей сайта / вовлечённых | §5 |
| Как создать Lookalike (1%, страна) | §5 |
| Advantage+ audience в API, targeting spec | §5 |
| Как найти ID интересов для таргетинга | §5 |
| Как узнать размер аудитории (Reach Estimate) | §5 |
| Как выгрузить статистику, разбивки по полу/возрасту/плейсментам | §6 |
| Окна атрибуции в API (7d_click, 1d_view) | §6 |
| Большой отчёт таймаутится — асинхронные отчёты | §6 |
| Как отправить много запросов разом (batch), асинхронное создание объявлений | §7 |
| Стратегии ставок, cost cap, bid cap, min ROAS | §8 |
| CBO / Advantage campaign budget, budget sharing | §8 |
| Value rules через API | §8 |
| Автоправила через API (выключить объявление по CPA и т.п.) | §9 |
| Как забирать лиды из лид-форм в CRM, вебхуки лидов | §10 |
| Click to Messenger / WhatsApp через API | §11 |
| Advantage+ sales / shopping кампании через API | §12 |
| Каталог товаров, фид, быстрое обновление цен/остатков | §12 |
| Уведомления о выгорании креатива, вебхуки по аккаунту | §13 |
| Opportunity score и рекомендации Meta через API | §13 |
| Conversions API (CAPI) | §14 |
| Ad Library API (библиотека рекламы конкурентов) | §14 |
| Meta Ads MCP / подключить Claude к Meta Ads | §14 |

---

## §1. Доступ: приложение, System User, токен, разрешения, уровни доступа

**Документация:** [Get started with the Marketing API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started) · [Authorization (разрешения и уровни доступа)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/authorization) · [Authentication (токены)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/authentication) · [System Users (Business Management APIs)](https://developers.facebook.com/docs/business-management-apis/system-users)
Дополнительно: [Install Apps, Generate, Refresh, and Revoke Tokens](https://developers.facebook.com/docs/business-management-apis/system-users/install-apps-and-generate-tokens) · [System User (reference)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/system-user) · [Permissions Reference](https://developers.facebook.com/documentation/development/permissions) · [Features Reference (Marketing API Access Tier)](https://developers.facebook.com/documentation/development/features-reference) · [Access Levels](https://developers.facebook.com/docs/graph-api/overview/access-levels) · [Create an App](https://developers.facebook.com/documentation/development/create-an-app)

**Что это и когда нужно.** Чтобы обращаться к API, нужны три вещи: приложение разработчика (Developer App), токен доступа с нужными разрешениями и доступ к рекламному аккаунту. Для скриптов и автоматизаций лучше брать токен системного пользователя (System User): он не привязан к живому человеку и не слетает при смене пароля.

**Как сделать (суть):**
1. Нужен активный рекламный аккаунт и аккаунт разработчика Meta. Создать приложение: App Dashboard → Create App, затем добавить продукт/use case Marketing API.
2. **Быстрый токен для теста:** Graph API Explorer → выбрать приложение → User Token → добавить `ads_read` / `ads_management` → Generate Access Token. Короткий токен живёт 1–2 часа. Его можно продлить в Access Token Debugger (кнопка Extend Access Token), получится long-lived токен примерно на 60 дней.
3. **Токен для продакшна — System User.** Создаётся в Business Manager (Настройки компании → Системные пользователи). Есть два типа: admin system user и обычный system user. Дальше:
   - назначить системному пользователю рекламные аккаунты, страницы и т.д.;
   - «установить» приложение: `POST /<SYSTEM_USER_ID>/applications` с `business_app=<APP_ID>`;
   - сгенерировать токен: `POST /<SYSTEM_USER_ID>/access_tokens` с `business_app`, `scope` (через запятую), `appsecret_proof`. Если передать `set_token_expires_in_60_days=true`, токен будет истекать через 60 дней, Meta рекомендует такой вариант как более безопасный. Без этого параметра токен бессрочный.
   - Системному пользователю доступны scopes `ads_management`, `ads_read`, `business_management`, `catalog_management`, `leads_retrieval`, `pages_*`, `instagram_*`, `whatsapp_business_*` и др.
4. **Разрешения:**
   - `ads_read` — читать статистику (Insights API);
   - `ads_management` — читать и управлять кампаниями (зависимости: `pages_read_engagement`, `pages_show_list`);
   - `business_management` — Business Manager API: ассеты, пользователи, системные пользователи.
5. **Уровни доступа.** Здесь два разных понятия, и их легко перепутать:
   - **Access levels для permissions (Standard / Advanced).** Standard выдаётся автоматически, но работает только для людей с ролью в приложении. Этого хватает, если управляешь *своими* аккаунтами. Advanced нужен, чтобы управлять *чужими* аккаунтами. Его получают через App Review (App Review → Permissions and Features → Request advanced access) и, как правило, после Business Verification.
   - **Marketing API Access Tier (фича).** Бывшие «Standard Access» и «Advanced Access» к Ads Management теперь называются **Limited access** и **Full access**. Limited выдаётся по умолчанию: жёсткие лимиты, подходит только для разработки, можно создать 1 system user и 1 admin system user. Full access: мягкие лимиты, полный Business Manager API, 10 system users. Условия для Full access: не менее **500 успешных вызовов Marketing API за последние 15 дней** и доля ошибок ниже 15% в последних 500 вызовах. Подаётся кнопкой **+Upgrade** в App Dashboard.
6. Чтобы управлять чужими аккаунтами, нужен OAuth: ссылка `https://www.facebook.com/v26.0/dialog/oauth?client_id=…&redirect_uri=…&scope=ads_management`, затем обмен `code` на токен через `/oauth/access_token`.

**Типовые ошибки:** `190` — невалидный или протухший токен. `200` / `10` — не хватает разрешения. `294` — нужен `ads_management` и доступ к Marketing API. Токен пользователя инвалидируется при смене пароля или отзыве разрешений. Токены храните на сервере и передавайте только по HTTPS.

---

## §2. Версии, лимиты запросов (rate limiting) и коды ошибок

**Документация:** [Marketing API versioning](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning) · [Marketing API Rate Limiting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/rate-limiting) · [Marketing API error codes](https://developers.facebook.com/documentation/ads-commerce/marketing-api/error-reference)
Дополнительно: [Ads Insights API Error Codes](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/error-codes) · [Graph API Rate Limits (заголовки, BUC)](https://developers.facebook.com/docs/graph-api/overview/rate-limiting) · [Marketing API best practices](https://developers.facebook.com/documentation/ads-commerce/marketing-api/best-practices)

**Что это и когда нужно.** Версию нужно указывать в каждом запросе. Каждая версия живёт ограниченный срок, примерно год. У Marketing API свои лимиты на рекламный аккаунт: если скрипт или AI-агент делает слишком много вызовов, Meta временно блокирует запросы.

**Как сделать (суть):**
- **Версия в запросе:** `https://graph.facebook.com/v26.0/me/adaccounts`. Общий вид: `https://graph.facebook.com/v{n}/{path}`. Запрос без версии для Marketing API невалиден и падает.
- Новые версии выходят примерно раз в 4 месяца. Предыдущая поддерживается минимум 90 дней после выхода новой. С мая 2024 работает auto-upgrade: если эндпоинт между версиями не менялся, запрос к устаревшей версии автоматически поднимается до следующей. Если менялся, запрос падает.
- **Лимиты (главное):**
  - Очки на рекламный аккаунт: чтение = 1 очко, запись = 3. Limited tier: максимум 60 очков, распад 300 с, блок на 300 с. Full access: максимум 9000 очков, блок на 60 с. Ошибки: `17` / subcode `2446079`, `613` / subcode `1487742`.
  - Не больше 100 запросов в секунду на создание и правку кампаний, групп и объявлений на пару «приложение + аккаунт» (`613` / `5044001`).
  - Один и тот же объект можно править не чаще раза в 30 секунд (`613` / `4841018`).
  - Бюджет группы объявлений можно менять не больше **4 раз в час** (`613` / `1487632`). Лимит расходов аккаунта (spend_cap) — не больше 10 изменений в сутки (`17` / `1885172`).
  - Business Use Case лимиты на аккаунт в час. Пример для `ads_management`: 100000 (Full) или 300 (Dev) + 40 × число активных объявлений. Отдельные формулы есть для custom_audience, ads_insights и каталога. Ошибки `80000`, `80003`, `80004`, `80014`.
  - Insights-лимиты на уровне приложения: `4` / `1504022` или `1504039`.
- **Заголовки ответа, по которым видно, сколько осталось:** `X-Ad-Account-Usage` (`acc_id_util_pct`, `reset_time_duration`, `ads_api_access_tier`), `X-Business-Use-Case` (`call_count`, `total_cputime`, `estimated_time_to_regain_access`), `X-FB-Ads-Insights-Throttle` (`app_id_util_pct`, `acc_id_util_pct`).
- **Что делать при ошибке лимита:** не слать запросы пачками, а распределять их во времени. Повторять с экспоненциальной паузой (exponential backoff). Объединять запросы в batch или async (§7). Для отчётов использовать асинхронные Insights (§6). Тянуть сразу список ID. Если лимиты постоянно упираются, подавать на Full access (§1).
- **Частые коды ошибок:** `1` — неизвестная ошибка (иногда помогает уменьшить объём запроса); `4` — лимит приложения; `10` / `200` — нет разрешения; `17` — лимит пользователя; `100` — неверный параметр; `190` — плохой токен; `613` — превышен rate limit; коды вида `1487xxx` / `1885xxx` — бизнес-валидации (например, `1885272` — слишком маленький бюджет, `1885621` — бюджет нельзя задать одновременно на кампании и на группе); `200` / `1870034` — не приняты условия Custom Audiences. Обрабатывать ошибки нужно по коду, текст сообщения Meta может поменять. В `error_data.blame_field_specs` указано, какое поле виновато.

---

## §3. Создание кампании → группы объявлений → объявления

**Документация:** [Basic Ad Creation](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/basic-ad-creation) · [Create an ad campaign](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/basic-ad-creation/create-an-ad-campaign) · [Create an ad set](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/basic-ad-creation/create-an-ad-set) · [Create an ad](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/basic-ad-creation/create-an-ad)
Справочники полей: [Ad Account → Campaigns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/campaigns) · [Ad Account → Adsets](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/adsets) · [Ad Account → Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/ads) · [Campaign (Ad Campaign Group)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-campaign-group) · [Ad Set (Ad Campaign)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-campaign) · [Ad (Adgroup)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/adgroup) · [Promoted Object](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-promoted-object) · [Marketing API overview (иерархия)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview)

**Что это и когда нужно.** Структура такая же, как в Ads Manager. На кампании задаётся цель (objective). На группе объявлений — бюджет, расписание, ставка, аудитория и цель оптимизации. Объявление связывает группу и креатив. Создавать всё лучше в статусе `PAUSED`, а включать после проверки.

**Как сделать (суть):**
1. **Кампания:** `POST /act_<AD_ACCOUNT_ID>/campaigns`
   - `name`, `objective` (современные ODAX-цели: `OUTCOME_SALES`, `OUTCOME_LEADS`, `OUTCOME_TRAFFIC`, `OUTCOME_ENGAGEMENT`, `OUTCOME_AWARENESS`, `OUTCOME_APP_PROMOTION`), `status` (`PAUSED` / `ACTIVE`);
   - `special_ad_categories` — **обязательное** поле: `NONE` или `EMPLOYMENT`, `HOUSING`, `CREDIT`, `ISSUES_ELECTIONS_POLITICS`, `ONLINE_GAMBLING_AND_GAMING`, `FINANCIAL_PRODUCTS_SERVICES`;
   - опционально `daily_budget` / `lifetime_budget` и `bid_strategy`, если бюджет на уровне кампании, то есть Advantage campaign budget (§8).
2. **Группа объявлений:** `POST /act_<AD_ACCOUNT_ID>/adsets`
   - `name`, `campaign_id`, `daily_budget` или `lifetime_budget` (в минимальных единицах валюты, например в центах; для `lifetime_budget` обязателен `end_time`);
   - `billing_event` (обычно `IMPRESSIONS`), `optimization_goal` (`OFFSITE_CONVERSIONS`, `VALUE`, `LINK_CLICKS`, `LANDING_PAGE_VIEWS`, `LEAD_GENERATION`, `CONVERSATIONS`, `REACH`, `THRUPLAY` и др.);
   - `bid_strategy` и `bid_amount` (`bid_amount` обязателен для `LOWEST_COST_WITH_BID_CAP` и `COST_CAP`);
   - `promoted_object` — что продвигаем. Для конверсий это `pixel_id` + `custom_event_type` (например `PURCHASE`), для лидов `page_id`, для приложений `application_id` + `object_store_url`;
   - `targeting` (минимум `geo_locations`, подробнее в §5), `destination_type` (`WEBSITE`, `MESSENGER`, `WHATSAPP`, `ON_AD` и др.), `start_time`, `end_time`, `status`.
3. **Объявление:** `POST /act_<AD_ACCOUNT_ID>/ads` с `name`, `adset_id`, `creative={"creative_id":"<CREATIVE_ID>"}`, `status`. Креатив создаётся заранее (§4).

```bash
curl -X POST https://graph.facebook.com/v26.0/act_<AD_ACCOUNT_ID>/campaigns \
  -F 'name=My Campaign' -F 'objective=OUTCOME_SALES' \
  -F 'special_ad_categories=NONE' -F 'status=PAUSED' \
  -F 'access_token=<ACCESS_TOKEN>'
```

**Ограничения и ошибки:** бюджет задаётся либо на кампании, либо на группе, но не там и там (`1885621`). Статус `PAUSED` на кампании ставит на паузу всё, что внутри (`CAMPAIGN_PAUSED`). Создание кампаний, групп, объявлений и креативов поддерживает идемпотентный повтор через заголовок `X-Client-Idempotent-Key`: если запрос упал по таймауту, его можно повторить без дублей ([Idempotent requests](https://developers.facebook.com/documentation/ads-commerce/marketing-api/idempotent-requests)). Удалённую или архивную кампанию можно только переименовать.

---

## §4. Креативы: изображения, видео, ad creative, карусель, Advantage+ creative, мультиязычность, превью

**Документация:** [Ad creative (обзор)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative) · [Ad Image](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-image) · [Ad Account → Ad Images](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/adimages) · [FB Video Ads (загрузка видео)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/videoads/fbvideoads) · [Ad Videos (advideos)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/advideos)
Дальше: [Create an ad creative](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/basic-ad-creation/create-an-ad-creative) · [Ad Account → Ad Creatives](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/adcreatives) · [Video and Carousel Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/videoads) · [Get Started with Advantage+ Creative](https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative/advantage-creative/get-started) · [Asset Feed Spec](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/asset-feed-spec) · [Dynamic Creative](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/asset-feed-spec/dynamic-creative) · [Flexible ad format](https://developers.facebook.com/documentation/ads-commerce/marketing-api/flexible-ad-format) · [Multi-Language Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/multi-language-ads) · [Ad Previews](https://developers.facebook.com/documentation/ads-commerce/marketing-api/generatepreview) · [Ad Account → Generatepreviews](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/generatepreviews)

**Что это и когда нужно.** Креатив (ad creative) — это отдельный объект с визуалом и текстом. Медиа сначала загружают в библиотеку аккаунта (картинка → `image_hash`, видео → `video_id`), потом собирают креатив, потом создают объявление. Креатив после создания менять нельзя, можно только сделать новый.

**Как сделать (суть):**

*Изображения.* `POST /act_<AD_ACCOUNT_ID>/adimages`: файл multipart (имя обязательно с расширением, например `sample.jpg`, можно zip) или `bytes` (base64). В ответе `hash`, это и есть `image_hash`. Чтобы скопировать картинку между аккаунтами: `copy_from={"source_account_id":"…","hash":"…"}`. Удаление: `DELETE /act_<ID>/adimages` с `hash`. Ошибка `100` / `3858258` означает, что Meta не смогла скачать картинку по URL (закрыта robots.txt или недоступна).

*Видео (в т.ч. большие файлы).* Актуальный способ — Resumable upload через `video_ads`:
1. `POST /act_<AD_ACCOUNT_ID>/video_ads` с `upload_phase=start` → в ответе `video_id` и `upload_url` (`rupload.facebook.com/video-ads-upload/v26.0/<VIDEO_ID>`).
2. `POST` на `upload_url` с заголовками `Authorization: OAuth <TOKEN>`, `offset: 0`, `file_size: <байты>` и телом-файлом. Либо заголовок `file_url: <публичный URL>`, если видео лежит на CDN.
3. (опц.) `GET /<VIDEO_ID>?fields=status` — статус загрузки и обработки. Если загрузка прервалась, повторить шаг 2 с `offset = bytes_transferred`.
4. `POST /act_<AD_ACCOUNT_ID>/video_ads` с `upload_phase=finish` и `video_id`.
- Рекомендации: MP4, до 10 ГБ, от 16:9 до 9:16, H.264/H.265, 24–60 fps. Нужны `ads_management` + `ads_read` и задача `CREATE_CONTENT` на аккаунте. Загрузка в бизнес-аккаунт, а не в рекламный, не поддерживается.
- Классический эндпоинт `POST /act_<ID>/advideos` (параметры `source` / `file_url`, а для чанков `upload_phase=start|transfer|finish`, `upload_session_id`, `start_offset`, `video_file_chunk`) тоже описан в справочнике.

*Креатив.* `POST /act_<AD_ACCOUNT_ID>/adcreatives`, обязательны `name` и `object_story_spec`:
- `page_id` (+ `instagram_user_id` для Instagram);
- `link_data` — картинка/ссылка: `message` (основной текст), `link`, `name` (заголовок), `description`, `image_hash` или `picture`, `call_to_action: {"type":"SHOP_NOW"}`;
- `video_data` — видео: `video_id`, `image_url` (обложка), `message`, `title`, `call_to_action`;
- продвинуть существующий пост можно через `object_story_id="<PAGE_ID>_<POST_ID>"` вместо `object_story_spec`.

*Карусель.* `link_data.child_attachments`: массив из **2–10** карточек (Meta рекомендует от 3), в каждой `link`, `image_hash` или `video_id`, `name`, `description`, `call_to_action`. Флаг `multi_share_optimized: true` (по умолчанию) позволяет Meta самой выбирать порядок карточек. В Facebook Stories карусель не поддерживается. Для карусели приложений нужно минимум 3 карточки. Статистика по карточкам: `action_breakdowns=action_carousel_card_id,action_carousel_card_name`.

*Advantage+ creative.* В креатив или объявление добавляется `degrees_of_freedom_spec.creative_features_spec`, и для каждой функции указывается `{"enroll_status":"OPT_IN"|"OPT_OUT"}`. Функции: `image_touchups`, `image_uncrop`, `image_templates`, `text_optimizations`, `inline_comment`, `image_brightness_and_contrast`, `image_background_gen`, `enhance_cta`, `adapt_to_placement`, `text_translation`, `translate_voiceover`, `video_auto_crop` и др. Бандл `standard_enhancements` устарел (deprecated с v22.0), функции теперь включаются по одной. Музыка включается отдельно, через `asset_feed_spec.audios`. Неподходящие функции Meta убирает сама. Итог проверяется через `GET` поля `creative_features_spec`.

*Asset feed spec / Dynamic creative.* `asset_feed_spec` — набор вариантов ассетов: `images`, `videos`, `bodies`, `titles`, `descriptions`, `link_urls`, `call_to_action_types`, `ad_formats`. Для Dynamic Creative у группы объявлений ставится `is_dynamic_creative=true`, правила кастомизации не задаются, в группе **может быть только одно объявление**. Для `OUTCOME_SALES`, `OUTCOME_LEADS`, `OUTCOME_TRAFFIC`, `OUTCOME_ENGAGEMENT` нужен `optimization_goal=OFFSITE_CONVERSIONS`. Если нужен ручной контроль сочетаний, используются asset customization rules.

*Мультиязычные объявления.* Тоже `asset_feed_spec`: каждому ассету даётся метка `adlabels`, а в `asset_customization_rules` для каждого языка задаётся `customization_spec.locales` и метки ассетов. Ровно одно правило должно быть с `is_default: true`. ID локалей можно найти через `GET /search?type=adlocale&q=en`. Лимиты: один `ad_format` на фид, до 49 ассетов каждого типа, ровно один CTA, заголовок до 255 символов, текст до 4096. Есть автоперевод: `asset_feed_spec.autotranslate: ["fr_XX", …]`.

*Превью.* `GET /<AD_ID>/previews` или `GET /<CREATIVE_ID>/previews` с `ad_format` (например `MOBILE_FEED_STANDARD`, `DESKTOP_FEED_STANDARD`). Для ещё не созданного креатива: `GET /act_<ID>/generatepreviews?creative=<CREATIVE_SPEC>&ad_format=…`. Нужен user access token, Page token не подходит. Превью из рекламного аккаунта видят только люди с ролью в аккаунте. Ошибка `2606` — превью сгенерировать не удалось.

---

## §5. Аудитории: списки клиентов, сайт/вовлечённость, Lookalike, Advantage+ audience, интересы, оценка охвата

**Документация:** [Customer File Custom Audiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/custom-audiences) · [Custom Audience Users (/users)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/custom-audience/users) · [Lookalike Audiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/lookalike-audiences) · [Targeting Search](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/reference/targeting-search)
Дальше: [Audiences Overview](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/overview) · [Custom Audience (reference)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/custom-audience) · [Custom Audience Usersreplace](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/custom-audience/usersreplace) · [Ad Account → Customaudiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/customaudiences) · [Website Custom Audiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/website-custom-audiences) · [Engagement Custom Audiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/engagement-custom-audiences) · [Audience Rules](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/audience-rules) · [Advantage+ audience](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/reference/targeting-expansion/advantage-audience) · [Advantage Targeting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/reference/advantage-targeting) · [Basic Targeting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/reference/basic-targeting) · [Detailed Targeting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/reference/detailed-targeting) · [Reach Estimate API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/reach-estimate) · [Ad Account → Reachestimate](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/reachestimate) · [Ad Account → Delivery Estimate](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/delivery_estimate)

**Что это и когда нужно.** Через API можно автоматически загружать список клиентов из CRM, собирать ретаргетинг по пикселю и вовлечённости, делать лукалайки, искать интересы и оценивать размер аудитории. Перед первой загрузкой аккаунт должен принять условия Custom Audiences, иначе будет ошибка `200` / `1870034` или `1870090`.

**Как сделать (суть):**

*Список клиентов (Customer File):*
1. Создать пустую аудиторию: `POST /act_<AD_ACCOUNT_ID>/customaudiences` с `name`, `subtype=CUSTOM`, `customer_file_source` (`USER_PROVIDED_ONLY` / `PARTNER_PROVIDED_ONLY` / `BOTH_USER_AND_PARTNER_PROVIDED`), опционально `description`, `audience_labels`.
2. Добавить людей: `POST /<AUDIENCE_ID>/users` с `payload={"schema":[...], "data":[[...],...]}`. Схема — один ключ (`EMAIL_SHA256`, `PHONE_SHA256`, `MOBILE_ADVERTISER_ID`) или мультиключ: `EMAIL`, `PHONE`, `FN`, `LN`, `FI`, `GEN`, `DOBY`, `DOBM`, `DOBD`, `CT`, `ST`, `ZIP`, `COUNTRY`, `MADID`, `EXTERN_ID`. Чем больше ключей, тем выше совпадение (match rate).
3. **Нормализация и хеширование.** Хешировать нужно SHA-256 в hex нижним регистром, всё, кроме `EXTERN_ID`, `MADID` и ID пользователей. Перед хешированием данные нормализуют:
   - email: обрезать пробелы, привести к нижнему регистру;
   - телефон: только цифры, без ведущих нулей, с кодом страны;
   - имя и фамилия: нижний регистр, без пунктуации;
   - пол: `m` / `f`; город: a-z без пробелов; страна: ISO-2 в нижнем регистре;
   - пример из документации: `sha256("mary@example.com")` = `f1904cf1…bb79`.
4. **Большие списки — сессии.** В одном запросе максимум **10 000 записей**, всего записей может быть сколько угодно. Для больших списков передаётся `session={"session_id":<свой уникальный int>,"batch_seq":1,2,3…,"last_batch_flag":true на последнем,"estimated_num_total":…}`. Без `last_batch_flag` сессия закрывается через 90 минут после первого батча. В ответе есть `num_received`, `num_invalid_entries`, `invalid_entry_samples`.
5. Удалить людей: `DELETE /<AUDIENCE_ID>/users` с тем же `payload`. Полностью заменить список: `POST /<AUDIENCE_ID>/usersreplace`. Это не сбрасывает фазу обучения, работает для аудиторий меньше 100 млн и только при `operation_status` = Normal.
- Лимиты: до 500 custom audiences на аккаунт. Изменения применяются до 24 часов. Неиспользуемые больше 2 лет аудитории помечаются к удалению. С 02.09.2025 аудитории, которые намекают на здоровье или финансы, блокируются (`operation_status` = `471`).

*Сайт и вовлечённость:* `POST /act_<ID>/customaudiences` с `name` и `rule` (JSON-правило с `event_sources` и фильтрами). Для сайта это `{"id":"<PIXEL_ID>","type":"pixel"}` + фильтр по `url`, `retention_days` 1–180, `prefill`. Для вовлечённости в правиле указывается `{"id":"<PAGE_ID>","type":"page"}`, событие, например `page_engaged`. Лимит — 500 engagement-аудиторий на аккаунт. Аудитории по событиям CAPI собираются так же, как по пикселю.

*Lookalike:* `POST /act_<ID>/customaudiences` с `subtype=LOOKALIKE`, `origin_audience_id=<SEED_ID>`, `lookalike_spec={"ratio":0.01}`:
- `ratio` от 0.01 до 0.20 (1–20%), можно добавить `starting_ratio` для диапазона, например 1–2%;
- вместо `ratio` можно указать `type`: `similarity` (топ-1%) или `reach` (топ-5%);
- **страна в lookalike больше не задаётся:** с v26.0 поля `country` и `location_spec` в `lookalike_spec` устарели, а с 01.09.2026 во всех версиях API молча игнорируются — география берётся из таргетинга группы объявлений (ad set). Гайд Meta по lookalike местами ещё называет страну обязательной — ориентируйся на changelog v26.0;
- в источнике должно быть минимум 100 человек из одной страны (или `allow_international_seeds=true`);
- лукалайк наполняется 1–6 часов и обновляется раз в 3 дня. Можно строить и по конверсиям кампаний: `conversion_type=campaign_conversions`, `origin_ids`, нужно от 100 конверсий.

*Advantage+ audience / targeting spec:* в `targeting` группы объявлений: `"targeting_automation":{"advantage_audience":1}` включает, `0` выключает. С v23.0 при создании новой группы значение по умолчанию `1`, либо его нужно задать явно. При включённом Advantage+ audience `age_min` можно задать только от 18 до 25, `age_max` зафиксирован на 65, предпочтительный возраст передаётся как подсказка в `age_range`. Жёсткие ограничения (гео, минимальный возраст, язык, исключения custom audiences) не расширяются. Базовые поля таргетинга: `geo_locations`, `age_min`, `age_max`, `genders`, `custom_audiences`, `excluded_custom_audiences`, `flexible_spec` (интересы и поведения), `publisher_platforms` (площадки).

*Поиск интересов:* `GET /search?type=adinterest&q=baseball` возвращает `id`, `name`, `path`. Есть варианты:
- `type=adinterestsuggestion&interest_list=[...]` — похожие интересы;
- `type=adinterestvalid` — проверить, существует ли интерес;
- `type=adTargetingCategory&class=behaviors` — поведения;
- гео: `type=adgeolocation`;
- `GET /act_<ID>/targetingsearch?q=…` — поиск сразу по всем типам, с `audience_size_lower_bound` / `upper_bound`.
Проверять интересы лучше по ID, а не по названию: названия меняются. Устаревшие категории дают ошибку `100` / `1487694`.

*Reach Estimate:* `GET /act_<ID>/reachestimate?targeting_spec={...}` возвращает `users_lower_bound` и `users_upper_bound`. В `targeting_spec` обязательна страна. Прогноз с учётом цели оптимизации: `GET /act_<ID>/delivery_estimate` с `optimization_goal`, `targeting_spec`, `promoted_object`.

---

## §6. Статистика: Insights API

**Документация:** [Ads Insights API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights) · [Insights API Breakdowns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/breakdowns) · [Limits and Best Practices (вкл. асинхронные отчёты)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/best-practices) · [Ad Account → Insights (все параметры и поля)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/insights)
Дополнительно: [Ads Insights API Error Codes](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/error-codes)

**Что это и когда нужно.** Insights API выгружает практически любую метрику из Ads Manager с разбивками. Нужен `ads_read`. На этом строятся дашборды, выгрузки в BigQuery и Google Sheets, AI-отчёты.

**Как сделать (суть):**
- Эндпоинт — ребро `/insights` у любого объекта: `/act_<ID>/insights`, `/<CAMPAIGN_ID>/insights`, `/<ADSET_ID>/insights`, `/<AD_ID>/insights`. Без параметров отдаёт `impressions` и `spend` за последние 30 дней.
- Основные параметры:
  - `level` (`account` / `campaign` / `adset` / `ad`);
  - `fields` (например `spend,impressions,clicks,ctr,cpm,actions,action_values,purchase_roas`);
  - `date_preset` (`last_7d`, `last_30d`, `yesterday`, `maximum` …) или `time_range={'since':'YYYY-MM-DD','until':'YYYY-MM-DD'}`;
  - `time_increment` (`1` — по дням, `monthly`, `all_days`);
  - `filtering=[{field:"ad.impressions",operator:"GREATER_THAN",value:0}]`.
- **Разбивки:** `breakdowns` (`age`, `gender`, `country`, `region`, `publisher_platform`, `platform_position`, `impression_device`, почасовые и др.) и `action_breakdowns` (`action_type`, `action_carousel_card_id`, `action_device` …). Сочетать можно не всё: например, `video_*` поля не работают с почасовыми разбивками. Некоторые разбивки сначала нужно включить через Insights Feature Settings.
- **Окна атрибуции:** `action_attribution_windows=['7d_click','1d_view']` (есть ещё `1d_click`, `28d_click`, `1d_ev`, `dda` и др.). `default` = `["7d_click","1d_view"]`. Чтобы цифры совпадали с Ads Manager, нужно `use_unified_attribution_setting=true`. `action_report_time` (`impression` / `conversion` / `mixed`) определяет, к какой дате относить конверсию.
- **Асинхронные отчёты** (для больших выгрузок):
  1. `POST /<OBJECT>/insights` с теми же параметрами → `report_run_id` (живёт 30 дней).
  2. Опрашивать `GET /<REPORT_RUN_ID>` до `async_status = "Job Completed"` и `async_percent_completion = 100`.
  3. Забрать результат: `GET /<REPORT_RUN_ID>/insights`. Статусы задачи: `Job Not Started` / `Started` / `Running` / `Completed` / `Failed` / `Skipped`.
- **Лимиты и советы:**
  - большие синхронные запросы падают по таймауту или с ошибкой `100` / subcode `1487534`. Выход: сузить даты, меньше объектов и полей, перейти на async;
  - уникальные метрики лучше запрашивать отдельно;
  - на уровне аккаунта не стоит брать разбивки с большим числом значений (high-cardinality);
  - данные обновляются примерно раз в 15 минут и не меняются после 28 дней;
  - `reach` с разбивками старше 13 месяцев отдаётся только через async, до 10 запросов на аккаунт в день;
  - следить за заголовком `X-FB-Ads-Insights-Throttle`. Ошибка `4` / `1504022` означает глобальную перегрузку, нужно подождать.

```bash
curl -G -d 'level=campaign' -d 'fields=campaign_name,spend,actions' \
  -d 'date_preset=last_7d' -d 'breakdowns=gender' \
  -d 'access_token=<ACCESS_TOKEN>' \
  https://graph.facebook.com/v26.0/act_<AD_ACCOUNT_ID>/insights
```

---

## §7. Batch и асинхронные запросы

**Документация:** [Asynchronous and Batch Requests](https://developers.facebook.com/documentation/ads-commerce/marketing-api/asyncrequests) · [Graph API Batch Requests](https://developers.facebook.com/docs/graph-api/batch-requests) · [Ad Account → Async Batch Requests](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/async_batch_requests)
Дополнительно: [Idempotent requests](https://developers.facebook.com/documentation/ads-commerce/marketing-api/idempotent-requests)

**Что это и когда нужно.** Когда нужно создать или обновить много объектов (десятки объявлений, массовая заливка креативов), выгоднее отправить один HTTP-запрос с пачкой операций. Это экономит время и снижает риск упереться в лимиты.

**Как сделать (суть):**
- **Обычный batch (синхронный):** `POST https://graph.facebook.com` с параметром `batch=[{"method":"POST","relative_url":"v26.0/act_<ID>/ads","body":"..."}, ...]`.
  - Максимум **50 операций** в одном batch. При создании объявлений Marketing API рекомендует не больше 10 штук в batch.
  - Каждая операция считается отдельным вызовом для лимитов.
  - На результат предыдущей операции можно сослаться через JSONPath, например `{result=create_creative:$.id}`. Так одним запросом можно залить картинку, создать креатив и объявления. Файлы прикрепляются через `attached_files`.
  - Нельзя создавать в одном batch несколько групп объявлений одной кампании.
- **Batch API (асинхронный):** `POST /act_<AD_ACCOUNT_ID>/async_batch_requests` с `name` и `adbatch=[{name, relative_url, body}, ...]`. Принимает до 1000 запросов, независимые операции выполняются параллельно, зависимые по очереди. Возвращает ID, по которому проверяется прогресс.
- **Async request sets** (асинхронное создание объявлений): статус проверяется через `GET /<REQUEST_SET_ID>?fields=name,success_count,error_count,is_completed`, детали по каждому запросу — через `GET /<REQUEST_SET_ID>/requests`. Есть `notification_uri` и `notification_mode=ON_COMPLETE`.
- Идемпотентные ключи (`X-Client-Idempotent-Key`) в batch и async **не поддерживаются**.
- Асинхронные отчёты Insights описаны в §6.

---

## §8. Бюджеты и ставки: bid strategies, Advantage campaign budget, budget sharing, value rules

**Документация:** [Bid Strategy](https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding/overview/bid-strategy) · [Advantage Campaign Budget](https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding/guides/advantage-campaign-budget) · [Value Rules](https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding/value-rules)
Дополнительно: [Bidding (обзор раздела)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding) · [Budgets](https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding/overview/budgets) · [Ad Set Budget Sharing](https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding/guides/adset-budget-sharing)

**Что это и когда нужно.** Здесь описано, как через API задать стратегию ставок, перенести бюджет на уровень кампании (CBO, теперь Advantage campaign budget) и настроить корректировки ставок по сегментам (value rules).

**Как сделать (суть):**
- **Бюджеты:** `daily_budget` / `lifetime_budget` в минимальных единицах валюты (2000 = $20). В удачный день дневной бюджет может быть превышен до 25%. Бюджет группы можно менять не больше 4 раз в час (§2).
- **Стратегии (`bid_strategy`):**
  - `LOWEST_COST_WITHOUT_CAP` — автоставка, максимум результатов за бюджет;
  - `COST_CAP` — целевая цена за действие, нужен `bid_amount`. Требования: `billing_event=IMPRESSIONS`, стандартный пейсинг. Соблюдение капа не гарантируется;
  - `LOWEST_COST_WITH_BID_CAP` — потолок ставки в аукционе, нужен `bid_amount`;
  - `LOWEST_COST_WITH_MIN_ROAS` — только для `optimization_goal=VALUE`. Задаётся через `bid_constraints={"roas_average_floor":15000}`: значение умножено на 10000, то есть 15000 = ROAS 1.5. `bid_amount` с этой стратегией не передавать.
  - Старый `target_cost` отключён. Для iOS 14.5 кампаний с `COST_CAP` / min ROAS длительность должна быть не меньше 3 дней.
- **Advantage campaign budget (бывший CBO):** бюджет (`daily_budget` / `lifetime_budget`) и `bid_strategy` указываются **на кампании**, у групп бюджета нет. Ограничения для групп внутри: `daily_min_spend_target`, `daily_spend_cap`, `lifetime_min_spend_target`, `lifetime_spend_cap`. Для bid cap / cost cap — `bid_amount` у групп или `adset_bid_amounts` на кампании. Чтобы выключить и вернуться к бюджетам на группах, используется `adset_budgets`.
- **Ad set budget sharing:** группы с собственными бюджетами могут делиться до 20% дневного бюджета. Флаг кампании `is_adset_budget_sharing_enabled`. Работает только с дневными бюджетами, стратегия ставок у всех групп должна быть одна.
- **Value rules:**
  1. `POST /act_<ID>/value_rule_set` с `name` и `rules` (до 10 правил в наборе, до 6 наборов на аккаунт). Каждое правило: `adjust_sign` (`INCREASE` 1–1000% / `DECREASE` 1–90%), `adjust_value`, `criteria` (`AGE`, `GENDER`, `LOCATION`, `OS_TYPE`, `DEVICE_PLATFORM`, `PLACEMENT`, `AUDIENCE_LABEL`).
  2. Подключить к группе объявлений: `value_rule_set_id` + `value_rules_applied=true`.
  3. При пересечении сегментов срабатывает первое подходящее правило.
  4. Нужны `ads_management` + `ads_read`.

---

## §9. Ad Rules Engine — автоправила через API

**Документация:** [Ad Rules Engine](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules) · [Schedule-based rules](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules/guides/scheduled-based-rules) · [Trigger based ad rules](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules/guides/trigger-based-rules)
Дальше: [Evaluation Spec](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules/overview/evaluation-spec) · [Execution Spec](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules/overview/execution-spec) · [Change Spec](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules/overview/change-spec) · [API Calls (чтение, изменение, удаление правил)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-rules/guides/api-calls)

**Что это и когда нужно.** Это те же автоматические правила, что в Ads Manager («выключить объявление, если CPA > X», «поднять бюджет на 20%, если ROAS > Y»), только создаются через API. Проверку условий делает сама Meta, свой сервер для этого не нужен.

**Как сделать (суть):**
- Создать правило: `POST /act_<AD_ACCOUNT_ID>/adrules_library` с `name`, `evaluation_spec` (на какие объекты и при каких условиях срабатывать), `execution_spec` (что делать) и, для правил по расписанию, `schedule_spec`.
- **Два типа:**
  - **Schedule-based** (`evaluation_type: SCHEDULE`) — проверка по расписанию. `schedule_spec.schedule_type`: `DAILY` (полночь по времени аккаунта), `HOURLY`, `SEMI_HOURLY`, `CUSTOM`;
  - **Trigger-based** (`evaluation_type: TRIGGER`) — срабатывает сразу при изменении данных. Триггеры: `METADATA_CREATION`, `METADATA_UPDATE`, `STATS_CHANGE`, `STATS_MILESTONE`. Поддерживает только периоды, включающие `TODAY`.
- **Фильтры** в `evaluation_spec.filters`: `entity_type` (AD / ADSET / CAMPAIGN), `time_preset` (например `LAST_7_DAYS`, обязателен при метриках), `effective_status`, `id`, метрики (`impressions`, `spend`, `cpa` …) с операторами `GREATER_THAN` / `LESS_THAN` / `IN` / `EQUAL`.
- **Действия** (`execution_type`): `PAUSE`, `UNPAUSE`, `NOTIFICATION`, `CHANGE_BUDGET` и `CHANGE_BID` (с `change_spec`: `amount`, `unit` = `PERCENTAGE` / `ACCOUNT_CURRENCY`, `limit`), `ROTATE`, `REBALANCE_BUDGET`. Опции: `execution_count_limit` (сколько раз максимум менять один объект), `action_frequency` (пауза между повторами в минутах), `user_ids` (кому слать уведомления).
- Управление: `GET /act_<ID>/adrules_library` — список. Обновление `POST /<RULE_ID>`: спеку нужно передавать **целиком**, включая неизменённые поля. `status` `ENABLED` / `DISABLED` включает и выключает правило. `DELETE /<RULE_ID>` удаляет.

---

## §10. Lead Ads: получение лидов, вебхуки, CRM-интеграция

**Документация:** [Lead Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads) · [Retrieving Leads (Webhooks и Bulk Read)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads/retrieving) · [Meta Webhooks for Lead Ads for CRM](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads/quickstart/webhooks-integration)
Дальше: [Lead Forms for Ads (создание формы и объявления)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads/create) · [Testing and Troubleshooting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads/testing-troubleshooting) · [Conversions API for CRM integration](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration)

**Что это и когда нужно.** Лиды из мгновенных форм можно забирать в CRM в реальном времени, без ручных выгрузок CSV. Обратная связь о качестве лидов из CRM в Meta (через CAPI) позволяет оптимизироваться на «качественный лид».

**Как сделать (суть):**
1. **Доступ.** Приложение должно пройти App Review с `leads_retrieval` и `pages_manage_ads`, затем Business Verification. Приложение в Development mode видит только тестовые лиды людей с ролью в приложении. Рекомендуется Page access token: у пользовательского токена лимиты считаются по числу активных пользователей приложения, а это обычно один человек.
2. **Создание лид-кампании.**
   - кампания: `objective=OUTCOME_LEADS`;
   - группа: `optimization_goal=LEAD_GENERATION` или `QUALITY_LEAD`, `destination_type=ON_AD`, `promoted_object={"page_id":…}`, `billing_event=IMPRESSIONS`;
   - форма: `POST /<PAGE_ID>/leadgen_forms` с `name` и `questions` (`FULL_NAME`, `EMAIL`, `PHONE`, `CUSTOM` …);
   - креатив: в `call_to_action.value` указать `lead_gen_form_id`.
3. **Вебхуки (реальное время).**
   - настроить endpoint и в продукте Webhooks подписаться на объект **Page**, поле **`leadgen`**;
   - установить приложение на страницу: `POST /<PAGE_ID>/subscribed_apps?subscribed_fields=leadgen` с Page token. Нужны `leads_retrieval`, `pages_manage_metadata`, `pages_show_list`, `pages_read_engagement`, `ads_management`;
   - в уведомлении приходит `leadgen_id`, `form_id`, `ad_id`. Сами данные забираются через `GET /<LEADGEN_ID>`. Уведомления приходят с задержкой до нескольких минут.
4. **Массовое чтение (Bulk Read):** `GET /<FORM_ID>/leads?fields=created_time,id,ad_id,form_id,field_data` или `GET /<AD_ID>/leads`. Выгрузка CSV за период: `https://www.facebook.com/ads/lead_gen/export_csv/?id=<FORM_ID>&type=form&from_date=…&to_date=…`.
5. **Лимит чтения:** 200 × 24 × (число лидов страницы за последние 90 дней) вызовов в сутки.
6. **Тест:** инструмент Lead Ads Testing Tool (ссылка на него есть на странице [Testing and Troubleshooting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads/testing-troubleshooting), сам инструмент открывается только после входа в аккаунт) создаёт тестовый лид, по одному на форму. Чтобы создать новый, старый нужно удалить. В developer mode инструмент не работает.
7. **CRM → Meta:** этапы воронки из CRM отправляются через Conversions API for CRM. Это открывает оптимизацию `QUALITY_LEAD`.

---

## §11. Click to Messenger / WhatsApp (messaging ads)

**Документация:** [Messaging Ads (обзор)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads) · [Ads that click to Messenger](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-messenger) · [Ads that Click to WhatsApp](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-whatsapp)
Дополнительно: [Ads that click to Instagram](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-instagram)

**Что это и когда нужно.** Объявления, которые открывают диалог с бизнесом в Messenger, WhatsApp или Instagram Direct. Через API можно задать приветствие, айсбрейкеры, лид-форму внутри чата (Messenger) и подписку на маркетинговые сообщения (Click to Subscribe).

**Как сделать (суть):**
- Общие требования: Page access token от человека с задачей ADVERTISE на странице. Разрешения `ads_management`, `pages_manage_ads`, `pages_read_engagement`, `pages_show_list`.
- **Click to WhatsApp:**
  - к странице должен быть привязан номер WhatsApp;
  - кампания: `objective` = `OUTCOME_ENGAGEMENT` / `OUTCOME_LEADS` / `OUTCOME_SALES` / `OUTCOME_TRAFFIC` (с call prompt — только `OUTCOME_ENGAGEMENT`);
  - группа: `destination_type=WHATSAPP`, `promoted_object={"page_id":…}` (опционально `whatsapp_phone_number`), `optimization_goal`, например `CONVERSATIONS`;
  - креатив: `call_to_action.type = WHATSAPP_MESSAGE`, приветствие задаётся в `page_welcome_message`;
  - если номер WhatsApp отвязали, объявление остановится с ошибкой `2446880`.
- **Click to Messenger:**
  - кампания: `OUTCOME_TRAFFIC` (или `OUTCOME_LEADS` для лидов);
  - группа: `destination_type=MESSENGER`, `billing_event=IMPRESSIONS`, `optimization_goal` = `CONVERSATIONS` / `IMPRESSIONS` / `LEAD_GENERATION` / `QUALITY_LEAD`, `promoted_object` = страница;
  - креатив: `call_to_action.type = MESSAGE_PAGE`;
  - в `page_welcome_message` настраиваются приветствие, айсбрейкеры и автозаполнение. Для лидов в чате: `ctm_lead_gen_template_id`. Для Click to Subscribe: шаблон `notification_messages`.
- Мультиназначение (Messenger + Instagram + WhatsApp сразу): `destination_type` вида `MESSAGING_MESSENGER_WHATSAPP`, `MESSAGING_INSTAGRAM_DIRECT_MESSENGER_WHATSAPP` и т.п. (см. обзор Messaging Ads).

---

## §12. Advantage+ sales / shopping кампании и каталог товаров

**Документация:** [Advantage+ Campaign Experience for Sales, App, and Leads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-campaigns) · [Catalog](https://developers.facebook.com/documentation/ads-commerce/catalog) · [Catalog Batch API](https://developers.facebook.com/documentation/ads-commerce/catalog/guides/manage-catalog-items/catalog-batch-api) · [Product Catalog Items Batch (reference)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/product-catalog/items_batch)
Дальше: [Advantage+ Shopping Campaigns (legacy)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-shopping-campaigns) · [Get Started with Advantage+ Catalog Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-catalog-ads/get-started) · [Catalog overview](https://developers.facebook.com/documentation/ads-commerce/catalog/overview) · [Get started with Catalog](https://developers.facebook.com/documentation/ads-commerce/catalog/get-started) · [Feed API](https://developers.facebook.com/documentation/ads-commerce/catalog/guides/feed-api) · [Product Catalog (reference)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/product-catalog) · [Check Batch Request Status](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/product-catalog/check_batch_request_status)

**Что это и когда нужно.** Advantage+ sales — это обычная кампания на продажи, у которой включены три рычага автоматизации. Отдельного «ASC API» больше нет. Каталог нужен для Advantage+ catalog ads (бывшие динамические объявления). Товары в каталог загружаются фидом или обновляются через Batch API почти в реальном времени.

**Как сделать (суть):**
- **Advantage+ sales/app/leads:**
  - создаётся обычная кампания с `objective` = `OUTCOME_SALES` (для приложений `APP_INSTALLS`, для лидов `OUTCOME_LEADS`) и тремя условиями:
    1) бюджет на уровне кампании (Advantage campaign budget, §8);
    2) Advantage+ audience: `"targeting_automation":{"advantage_audience":1}` хотя бы в одной группе (или таргетинг только по гео);
    3) никаких ограничений плейсментов. Advantage+ placements включены по умолчанию.
  - проверка: `GET /<CAMPAIGN_ID>?fields=advantage_state_info`. Ожидается `advantage_state: ADVANTAGE_PLUS_SALES` (или `_APP` / `_LEADS`), все три `*_state: ENABLED`. Если хоть один рычаг `DISABLED`, итог тоже `DISABLED`.
  - **С v25.0 старый ASC API (`smart_promotion_type=AUTOMATED_SHOPPING_ADS`) для создания кампаний недоступен.** Старые ASC-кампании с `existing_customer_budget_percentage` в v26.0 ставятся на паузу, мигрировать их можно только через Duplicate в Ads Manager.
- **Каталог:**
  - создать каталог: `POST /<BUSINESS_ID>/owned_product_catalogs` (или в Commerce Manager). Нужны разрешения `catalog_management` / `business_management` и принятые условия каталога;
  - фид: `POST /<CATALOG_ID>/product_feeds` с `schedule`. Форматы CSV, TSV, RSS/ATOM XML, Google Sheets. Расписание replace — полная замена, update — изменения. Фид по расписанию обновляется не чаще раза в час.
- **Быстрое обновление цен и остатков — Catalog Batch API:**
  - `POST /<CATALOG_ID>/items_batch` с `item_type=PRODUCT_ITEM` и `requests=[{"method":"CREATE"|"UPDATE"|"DELETE","data":{…}}]`;
  - до **5000** записей в запросе, рекомендуется до 3000;
  - статус обработки: `GET /<CATALOG_ID>/check_batch_request_status?handle=…`;
  - старый `POST /<CATALOG_ID>/batch` устарел и пропадёт в v27, нужно переходить на `items_batch`;
  - лимит — Catalog Batch business use case (ошибка `80014`).
- Ошибки фида и загрузки проверяются в Diagnostics каталога или через API загрузок фида (Feed API, раздел про ошибки).

---

## §13. Ads webhooks (выгорание креатива, рекомендации, статусы) и Performance Recommendations API

**Документация:** [Ads Webhooks (обзор)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/ads-webhooks-overview) · [Ads Webhooks: Get started](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/setup/get-started) · [Opportunity Score and Recommendations](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/performance-recommendations)
Дальше: [Creative fatigue](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/creative-fatigue) · [Ad recommendations (webhook)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/ad-recommendations) · [Effective status (webhook)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/effective-status) · [Subscriptions (webhook)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/subscriptions) · [Performance Recommendations History API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/performance-recommendations-history-api)

**Что это и когда нужно.** Вместо постоянного опроса API («не отклонили ли объявление? не выгорел ли креатив?») Meta сама шлёт уведомление на ваш сервер. Это экономит лимиты и ускоряет реакцию. Recommendations API отдаёт те же рекомендации и opportunity score, что видны в Ads Manager.

**Как сделать (суть):**
- **Доступные вебхуки** (объект `ad_account`):
  - `effective_status` — сменился статус: отклонение, блок, возврат в показ;
  - `creative_fatigue` — уровень выгорания креатива: `creative_fatigue_level`, например `HIGH`, и текст-подсказка;
  - `ad_recommendations` — появилась новая рекомендация;
  - `subscriptions` — объект создан или изменён, либо метрика пересекла ваш порог;
  - `in_process_ad_objects`, `with_issues_ad_objects`.
- **Подключение в 2 вызова:**
  1. `POST /<APP_ID>/subscriptions` с app access token: `object=ad_account`, `callback_url`, `fields=effective_status,creative_fatigue`, `verify_token`. Endpoint должен ответить на проверочный GET, вернув `hub.challenge`.
  2. `POST /act_<AD_ACCOUNT_ID>/subscribed_apps` с токеном админа аккаунта (подходит и system user). Повторить для каждого аккаунта.
- Подпись каждого POST проверяется через заголовок `X-Hub-Signature-256`: HMAC-SHA256 тела, ключ — app secret. Уведомление только сообщает, что что-то изменилось. Подробности после него нужно дочитывать через API.
- Требования: `ads_management`, чтобы подключить аккаунт. `ads_read` или `ads_management`, чтобы получать события.
- **Рекомендации:** `GET /act_<AD_ACCOUNT_ID>/recommendations` (или `/<BUSINESS_ID>/recommendations` по всем аккаунтам бизнеса, до 100 аккаунтов в `ad_account_ids`). В ответе `type`, `object_ids`, `recommendation_content` (`lift_estimate`, `body`, `opportunity_score_lift`) и `url` для применения в Ads Manager.
- **Как применить рекомендацию:** по ссылке `url`, через `POST /act_<ID>/recommendations` (если тип это поддерживает) или своим кодом. Устаревшие рекомендации применить нельзя. Сам opportunity score (0–100) — это поле рекламного аккаунта. История изменений score: `GET /act_<ID>/opportunity_score_history?from_date=…&to_date=…&get_reason=true`.

---

## §14. Связанное: Conversions API, Ad Library API, Meta Ads MCP

**Документация:** [Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api) · [Ad Library API — Graph API reference `ads_archive`](https://developers.facebook.com/docs/graph-api/reference/ads_archive) · [Ads MCP Server](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview)
Дополнительно: [Get started with the Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api/get-started) · [Using the API](https://developers.facebook.com/documentation/ads-commerce/conversions-api/using-the-api) · [Deduplicate Pixel and Server Events](https://developers.facebook.com/documentation/ads-commerce/conversions-api/deduplicate-pixel-and-server-events) · [Archived Ad (поля ответа Ad Library API)](https://developers.facebook.com/docs/graph-api/reference/archived-ad) · [Ads MCP Server: Get started](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started)

**Что это и когда нужно.**
- **Conversions API (CAPI)** передаёт события (покупки, лиды, офлайн, события в приложении и мессенджерах) с вашего сервера или из CRM в Meta, параллельно с пикселем. Андрей около 4 лет работает только на CAPI.
- **Ad Library API** — программный поиск по Библиотеке рекламы, для анализа конкурентов.
- **Meta Ads MCP** — официальный сервер Meta, через который AI-агент (Claude и др.) управляет рекламой без написания кода.

**Как сделать (суть):**
- **CAPI.** Самый простой путь — настройка в один клик в Events Manager, если пиксель уже стоит. Ручная интеграция: `POST /<PIXEL_ID>/events` (ID пикселя или датасета) с событиями и `user_data` (захешированные email и телефон, `fbp`, `fbc`, `external_id`). Чтобы события пикселя и сервера не считались дважды, нужна дедупликация через `event_id`. Порядок по документации: Get Started → Using the API → Verifying setup. Параметры и Payload Helper описаны на странице CAPI.
- **Ad Library API.**
  - запрос: `GET /ads_archive` с `search_terms` или `search_page_ids` (до 10 страниц), `ad_reached_countries` (обязателен), `ad_type` (`ALL`, `POLITICAL_AND_ISSUE_ADS`, `HOUSING_ADS`, `EMPLOYMENT_ADS`, `FINANCIAL_PRODUCTS_AND_SERVICES_ADS`), `ad_active_status`, `ad_delivery_date_min/max`, `languages`, `media_type`, `publisher_platforms`;
  - **ограничение:** обычная (не политическая) реклама возвращается только если она показывалась в ЕС;
  - поисковые запросы не переводятся, писать их нужно на языке объявлений;
  - доступ оформляется на странице Ad Library API на facebook.com: подтверждение личности и принятие условий. Сама страница закрыта для автоматической проверки, поэтому ссылки на неё здесь нет. Ищите в Google «Meta Ad Library API».
- **Meta Ads MCP.** Удалённый сервер `https://mcp.facebook.com/ads`. Инструменты: отчётность, создание и редактирование кампаний, групп и объявлений, каталоги, сигналы и датасеты, справка, A/B-тесты и lift-исследования, журнал изменений.
  - собственное приложение не обязательно, есть путь через Meta ads AI connectors;
  - авторизация через OAuth (Facebook Login for Business), user token или system user token. System user — только с ролью **Employee**, admin system user не подходит;
  - минимальные разрешения: `ads_mcp_management` + `ads_read` или `ads_management`. Дополнительно можно выдать `catalog_management`, `business_management`, `pages_show_list`, `instagram_basic`;
  - Claude Code: `claude mcp add --transport http --client-id <META_APP_ID> meta-ads https://mcp.facebook.com/ads`.

---

## Как проверить актуальную версию

- [Marketing API version history (список версий с датами выхода и отключения)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/versions). Это главный источник: верхняя строка таблицы — текущая версия.
- [Marketing API changelog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog) — что ломается и меняется в каждой версии. Пример: [Version 26.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0).
- [Out-of-cycle changes](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes) — изменения вне релизов. Они действуют на все версии сразу.
- [Marketing API versioning](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning) — правила: 90-дневное окно, auto-upgrade, запросы без версии.

Состояние на 30.10.2026:

| Версия | Вышла | Отключается |
|---|---|---|
| v26.0 | 29.07.2026 | TBD |
| v25.0 | 18.02.2026 | 23.02.2027 |
| v24.0 | 08.10.2025 | 10.11.2026 |
| v23.0 | 29.05.2025 | 09.06.2026 (уже отключена) |

Что важно в v26.0:
- poll-объявления (`poll_spec`) удалены, для всех версий с 27.10.2026;
- `applink_treatment=web_only` устарел;
- Shops Ads по умолчанию получают `WEBSITE_AND_SHOP`;
- старые ASC-кампании с `existing_customer_budget_percentage` ставятся на паузу.

Если ученик ссылается на старую версию из статьи или видео, напомните: v23 уже отключена, а v24 отключается 10.11.2026.
