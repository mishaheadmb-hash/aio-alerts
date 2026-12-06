# Версии и изменения Marketing API / Graph API (Meta)

Источник: официальная документация Meta for Developers, раздел Marketing API → Version Changelogs, а также Graph API Changelog и блог разработчиков Meta. Все страницы открыты и проверены **30.10.2026**. Даты взяты из таблиц и текстов Meta без пересчёта.
Статус на 30.10.2026: **текущая версия Marketing API и Graph API — v26.0** (вышла 29.07.2026). Страницы v27.0 нет: адреса `.../marketing-api-changelog/version27.0` и `/docs/graph-api/changelog/version27.0` возвращают «не найдено».

Сокращение в ссылках: `MAPI` = `https://developers.facebook.com/documentation/ads-commerce/marketing-api`.

## Коротко
- Версии Marketing API выходят **«примерно раз в четыре месяца»**. После выхода новой версии предыдущая поддерживается **минимум 90 дней** ([Versioning](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning)). На практике каждая версия Marketing API живёт около года. У Graph API (Platform API) срок другой: **не меньше 2 лет** ([Graph API Versioning](https://developers.facebook.com/docs/graph-api/guides/versioning)).
- **Запросы без указания версии** к Marketing API считаются невалидными и не выполняются. URL запроса: `https://graph.facebook.com/v26.0/...`.
- С мая 2024 работает **auto-upgrade**: если эндпоинт не менялся в следующей версии, вызов устаревшей версии автоматически поднимается до следующей, а не падает. Такой ответ приходит с заголовком `X-Ad-Api-Version-Warning`.
- Главное за последний год: **Advantage+ Shopping/App campaigns больше нельзя создавать** (v24 → для всех версий 19.05.2026); **окна атрибуции 7d_view и 28d_view убраны из Insights** (12.01.2026); **детальный таргетинг объединён**, и устаревшие интересы дают ошибку (06.01/15.01.2026); **Lookalike без страны**, гео задаётся на уровне ad set (01.09.2026); **удалены плейсменты Instagram Explore Feed и Messenger Stories, удалены Poll ads** (v26, для всех версий 27.10.2026).

---

## Как проверить актуальную версию

### Точные URL (проверены 30.10.2026)
| Что | URL |
|---|---|
| Корень документации Marketing API | https://developers.facebook.com/documentation/ads-commerce/marketing-api/ |
| **Changelog Marketing API** (сверху строка «The latest Graph API version is: vXX.0» и таблица доступных версий) | https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog |
| **Versions List** (полная таблица: версия, Release Date, Expiration Date) | https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/versions |
| Changelog конкретной версии (меняйте номер) | https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0 |
| **Out-of-Cycle Changes**: индекс по датам | https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes |
| Out-of-Cycle 2026 / 2025 | https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026 · https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025 |
| Политика версий Marketing API (90 дней, auto-upgrade) | https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning |
| **Graph API Changelog** (таблицы Graph API и Marketing API) | https://developers.facebook.com/docs/graph-api/changelog/ |
| Graph API Versions (полная таблица) | https://developers.facebook.com/docs/graph-api/changelog/versions/ |
| Graph API v26.0 (раздел Marketing API внизу) | https://developers.facebook.com/docs/graph-api/changelog/version26.0 (перенаправляет на `/documentation/development/graph-api/changelog/version26.0`) |
| Graph API Out-of-Cycle Changes | https://developers.facebook.com/docs/graph-api/changelog/out-of-cycle-changes/ |
| Политика версий Graph API (2 года) | https://developers.facebook.com/docs/apps/versions/ (перенаправляет на `/docs/graph-api/guides/versioning`) |
| Блог-анонс v26.0 | https://developers.facebook.com/blog/post/2026/07/29/introducing-graph-api-v26-and-marketing-api-v26/ |

Подсказка: у каждой страницы новой документации есть Markdown-версия, достаточно добавить `.md` в конец URL. Например, https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0.md. Такую версию удобно читать машине.

### Как понять, какая версия последняя
1. Откройте [Changelog Marketing API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog). Вверху написано «The latest Graph API version is: v26.0», ниже идёт таблица «Available Marketing API versions» с колонками Date Introduced и Available Until.
2. Сверьтесь с [Versions List](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/versions). У самой новой версии в колонке Expiration Date стоит **TBD**: дата окончания появляется только после выхода следующей версии.
3. Страница [Versioning](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning) тоже прямо называет текущую версию («The current version of the Marketing API is v26.0»).

### Политика поддержки: только то, что написано у Meta
- **Marketing API.** Цитата: «When a new version of the Marketing API releases, Meta continues to support the previous version of the Marketing API for at least 90 days». После 90-дневного grace period устаревшая версия перестаёт работать, и вызовы к ней «may fail or be upgraded to the next available version». Версии выходят «approximately every four months» ([Versioning](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning)).
- **Отличие от Graph API** (FAQ той же страницы): «Marketing API is versioned on a 90-day deprecation schedule, whereas Platform API has core and extended APIs with a 2 year guarantee for core APIs».
- **Graph API.** Цитаты: «Each version is guaranteed to operate for at least two years», «A version will no longer be usable two years after the date that the subsequent version is released» ([Graph API Versioning](https://developers.facebook.com/docs/graph-api/guides/versioning)).
- **Auto-upgrade** (с 14.05.2024). Вызов устаревшей версии поднимается до следующей доступной, если эндпоинта нет в списке изменённых в changelog следующей версии. Изменённые эндпоинты не поднимаются, а падают. Признак апгрейда — заголовок `X-Ad-Api-Version-Warning`. Отключить можно в App Dashboard: Marketing API → Settings → «Marketing API Version» ([Versioning → Version auto-upgrade](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning)).
- **Доступ приложения к версиям.** Приложение может вызывать ту версию, которая была последней на момент его создания, и все более новые, пока они не устарели ([Versioning → FAQ](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/versioning)).
- **Что значат пометки в changelog.** «Applies to v26.0+» — изменение сразу работает в новой версии. «Will apply to all versions <дата>» — с этой даты изменение работает во всех версиях, и старая версия от него уже не спасёт. Out-of-cycle изменения обычно применяются сразу ко всем версиям ([Changelog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog)).

---

## Список версий

Основная таблица — [Marketing API Versions List](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/versions) (страница обновлена 21.05.2026). Для сравнения приведены даты Graph API с [Graph API Changelog](https://developers.facebook.com/docs/graph-api/changelog/) и [Graph API Versions](https://developers.facebook.com/docs/graph-api/changelog/versions/).

| Версия | Дата выхода | Marketing API: поддерживается до | Graph API: поддерживается до | Changelog Marketing API | Блог-анонс |
|---|---|---|---|---|---|
| **v26.0** | 29.07.2026 | TBD (текущая) | TBD | [version26.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0) | [блог](https://developers.facebook.com/blog/post/2026/07/29/introducing-graph-api-v26-and-marketing-api-v26/) |
| v25.0 | 18.02.2026 | 23.02.2027 | 29.07.2028 | [version25.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version25.0) | [блог](https://developers.facebook.com/blog/post/2026/02/18/introducing-graph-api-v25-and-marketing-api-v25/) |
| v24.0 | 08.10.2025 | 10.11.2026 (*) | 18.02.2028 | [version24.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0) | [блог](https://developers.facebook.com/blog/post/2025/10/08/introducing-graph-api-v24-and-marketing-api-v24/) |
| v23.0 | 29.05.2025 | 09.06.2026 (истекла) | 08.10.2027 | [version23.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version23.0) | [блог](https://developers.facebook.com/blog/post/2025/05/29/introducing-graph-api-v23-and-marketing-api-v23) |
| v22.0 | 21.01.2025 | 19.02.2026 (истекла) | 20.05.2027 | [version22.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version22.0) | — |
| v21.0 | 02.10.2024 | 09.09.2025 (истекла) | 21.01.2027 | [version21.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version21.0) | — |
| v20.0 | 21.05.2024 | 06.05.2025 (истекла) | 24.09.2026 (истекла) | [version20.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version20.0) | — |

(*) **Источники расходятся.** Marketing API Versions List и Changelog Marketing API указывают для v24.0 дату **10.11.2026**. Таблица «Available Marketing API Versions» в [Graph API Changelog](https://developers.facebook.com/docs/graph-api/changelog/) указывает **06.10.2026**, а для v25.0 — «TBD» вместо 23.02.2027. Вывод: на 30.10.2026 на v24.0 полагаться нельзя, переходите на v26.0.

Что видно из таблицы:
- Marketing API реально поддерживает **2–3 версии одновременно**. На 30.10.2026 это v26.0, v25.0 и v24.0 (последняя доживает срок).
- Ритм выхода за последние два года: окт 2024 → янв 2025 → май 2025 → окт 2025 → фев 2026 → июл 2026. Следующая версия (v27.0) по этому ритму ожидается осенью–зимой 2026. **Проверяйте Versions List.**
- Graph API по графику удаляет v20.0 24.09.2026 и v21.0 21.01.2027 ([Graph API v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0), раздел «API Version Deprecations»).

---

## Ключевые изменения по версиям

Отобрано то, что важно маркетологу и тем, кто автоматизирует рекламу. Формат: **что** → когда применяется → источник.

### v26.0 — 29.07.2026 (текущая)
Источники: [Marketing API v26.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0) · [Graph API v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0) · [блог v26](https://developers.facebook.com/blog/post/2026/07/29/introducing-graph-api-v26-and-marketing-api-v26/)

**Удалено или задепрекейчено**
- **Плейсмент Instagram Explore Feed удалён.** Работает с v26.0. Показы переходят на другие плейсменты, а явное указание Explore в запросе вызывает ошибку. Затронуты `POST /act_{id}/adsets` и `POST /{adset-id}` ([MAPI v26.0 → Placements](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0)).
- **Плейсмент Messenger Stories удалён** (`story` в `messenger_positions`). В v26.0 значение молча убирается из запроса. Для всех версий, включая вызовы без версии, это действует с **27.10.2026** (по Graph-changelog и блогу; в MAPI-changelog сказано «late August 2026»). С Advantage+ Placements ничего делать не нужно ([MAPI v26.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0), [Graph v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0)).
- **Poll ads (опросы в креативе) удалены.** Поле `poll_spec` и тип `poll` в `interactive_components_spec` больше недоступны при создании и изменении креатива. Работает с v26.0, для всех версий — с **27.10.2026**. Обновлять существующие объявления можно, если креатив не меняется ([MAPI v26.0 → Ad Creative](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0)).
- **`applink_treatment=web_only` запрещён в кампаниях Web+App** (Website and App conversion locations). Вместо него используйте `automatic` или `deeplink_with_web_fallback`. Для всех версий — с **27.10.2026** ([MAPI v26.0 → Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0)).
- **Lookalike: поля `country` и `location_spec` в `lookalike_spec` задепрекейчены.** Теперь они молча игнорируются, и создаётся «родительский» Lookalike без страны. География показа берётся из ad set, как в Audience Manager. Для всех версий — с **01.09.2026** ([MAPI v26.0 → Audiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0)).
- **Delivery Estimate:** удалены поля `daily_outcomes_curve`, `budget_guardrail` и `estimate_dau`. Бэкенд Outcome Prediction отключён, а поля и раньше возвращали нули. Замены нет. Для всех версий — с **27.10.2026** ([MAPI v26.0 → Insights](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0)).
- **Commerce Order Management API (47 эндпоинтов) удалён.** Причина: checkout прямо в Facebook и Instagram Shops закрыт. Замены нет. Для всех версий Graph API — с **27.10.2026** ([Graph v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0)).

**Поменялось**
- **Advantage+ Audience в кампаниях HEF** (Housing, Employment, Financial products — особые категории). Если в ad set есть ограничивающий таргетинг (включённые Custom Audiences, детальный таргетинг и т.п.), флаг `targeting_automation.advantage_audience` теперь нужно явно ставить в `1` или `0`. Без него API вернёт ошибку `ADS_TARGETING__REQUIRE_EXPLICIT_ADVANTAGE_AUDIENCE_FLAG`. Широкие и дефолтные настройки это не затрагивает. Сроки для всех версий указаны по-разному: MAPI-changelog называет **27.10.2026**, Graph-changelog — «после депрекейта v25.0, дата TBD» ([MAPI v26.0 → Advantage+ Campaigns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0), [Graph v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0)).
- **Shops Ads по умолчанию получают `destination_type = WEBSITE_AND_SHOP`**, если у рекламодателя есть shop с офсайт-чекаутом. Отказаться можно через `WEBSITE_AND_SHOP_OPT_OUT` ([MAPI v26.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0)).

**Добавлено**
- **Реклама в статусах WhatsApp (WhatsApp Status).** В креативе появилось поле `wamo_whatsapp_identity_spec`; сторонним API-клиентам его нужно указывать явно. При выбранном плейсменте `user_age_unknown` по умолчанию равен `true`. Поддерживаются оптимизация на офсайт-конверсии (цели Sales, Leads, Engagement) и на Landing Page Views, а также карусель до 10 карточек ([MAPI v26.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version26.0), [блог v26](https://developers.facebook.com/blog/post/2026/07/29/introducing-graph-api-v26-and-marketing-api-v26/), [Ads in WhatsApp Status](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-in-whatsapp-status)).
- **Conversions API:** Meta Business SDK v26 интегрирован с open-source **Conversions API Parameter Builder**. Он генерирует и обогащает `fbc`, `fbp`, `event_source_url`, `referrer_url`, `client_ip_address`, а также нормализует и хеширует PII ([Graph v26.0 → Meta Business SDKs v26](https://developers.facebook.com/docs/graph-api/changelog/version26.0), [Business SDK features](https://developers.facebook.com/documentation/ads-commerce/conversions-api/guides/business-sdk-features)).
- **Graph API protocol:** параметры `pretty` и `debug` теперь игнорируются, `date_format` и `GET /?ids=` возвращают ошибку, поддержка ETag/304 убрана. Для всех версий — с 27.10.2026 ([Graph v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0)). Это важно для собственных скриптов.
- **Page/Post Insights (органика).** Ещё в changelog v25 было объявлено: с выходом v26.0 метрики `page_impressions_unique`, `post_impressions_unique`, `total_video_impressions*` и другие reach/impressions удаляются для всех версий. Замены: `page_total_media_view_unique`, `post_total_media_view_unique`, `*_media_view` ([Graph API v25.0 → Insights](https://developers.facebook.com/docs/graph-api/changelog/version25.0)).

### v25.0 — 18.02.2026 (поддерживается до 23.02.2027)
Источники: [Marketing API v25.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version25.0) · [блог v25](https://developers.facebook.com/blog/post/2026/02/18/introducing-graph-api-v25-and-marketing-api-v25/)
- **Advantage+ Shopping Campaigns (ASC) и Advantage+ App Campaigns (AAC) окончательно закрыты.** Создавать, дублировать и обновлять их нельзя. Для всех версий — с **19.05.2026**. Миграция: единая структура [Advantage+ campaigns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-campaigns). Ещё в v23 объявляли, что с v25 поле `smart_promotion_type` больше не используется при создании кампаний ([MAPI v23.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version23.0)). Затронуты `POST /{ad-account-id}/campaigns` и `POST /{campaign-id}/copies`.
- **Insights, асинхронные отчёты.** Если async-отчёт падает, по умолчанию возвращаются `error_code`, `error_message`, `error_subcode`, `error_user_title` и `error_user_msg`. Тип `error_code` меняется с `uint` на `int` ([MAPI v25.0 → Insights](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version25.0)).
- Graph API: параметр `metadata=1` задепрекейчен, для всех версий — с 19.05.2026. Webhooks mTLS переходит на новый корневой сертификат Meta до 31.03.2026 ([Graph v25.0](https://developers.facebook.com/docs/graph-api/changelog/version25.0), [блог v25](https://developers.facebook.com/blog/post/2026/02/18/introducing-graph-api-v25-and-marketing-api-v25/)).

### v24.0 — 08.10.2025 (поддерживается до 10.11.2026 или 06.10.2026, см. таблицу)
Источники: [Marketing API v24.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0) · [блог v24](https://developers.facebook.com/blog/post/2025/10/08/introducing-graph-api-v24-and-marketing-api-v24/)
- **Детальный таргетинг: интересы объединены в группы.** Часть интересов больше не поддерживается для новых кампаний: при создании или изменении кампании с ними API выдаёт ошибку. Кампании, созданные до 08.10.2025, перестают откручиваться с **15.01.2026**, если не заменить интересы. При дублировании в v24 интересы заменяются предложенными объединёнными. Для всех версий — с **06.01.2026** ([MAPI v24.0 → Targeting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Создание ASC и AAC запрещено**, начиная с v24.0. Для всех версий запрет действует с 19.05.2026 (см. v25) ([MAPI v24.0 → Advantage+ Campaigns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Flagged Custom Audiences и Custom Conversions** (помеченные Meta как нарушающие правила). Обновить flagged customer-file аудиторию нельзя. Создать или обновить Lookalike на flagged seed нельзя. Создать или обновить кампанию с flagged аудиторией или конверсией нельзя. Для всех версий — с **06.01.2026** ([MAPI v24.0 → Audiences / Conversions / Campaigns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Lookalike:** `lookalike_spec` проходит строгую проверку типов, и невалидные подполя приводят к ошибке. Для всех версий — с 06.01.2026 ([MAPI v24.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Бюджеты:** при бюджете на уровне ad set поле `is_adset_budget_sharing_enabled` стало обязательным. Это **ad set budget sharing**: до 20% бюджета можно перетекать между ad set'ами одной кампании. **Гибкость дневного бюджета выросла с 25% до 75%**: в отдельный день можно потратить до +75%, но за неделю (вс–сб) не больше 7× дневного бюджета ([MAPI v24.0 → Budgeting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Плейсменты:** появился **limited spend** для исключённых плейсментов. Параметр `placement_soft_opt_out` позволяет тратить до 5% на плейсменты, которые вы исключили; работает для целей Sales и Leads. **Плейсмент Facebook video feeds удалён**, замена — Facebook Reels ([MAPI v24.0 → Placements](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Креатив:** Optimize website destination — Meta сама выбирает посадочную страницу сайта (`destination_spec`). Лид-объявления, собирающие лиды в Messenger, через API больше не создаются, только в Ads Manager ([MAPI v24.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).
- **Каталог:** у `items_batch` появился лимит размера запроса **30 МБ**; лимит в 5000 товаров за запрос не изменился. `POST /{catalog-id}/products` поддерживает `allow_upsert` ([MAPI v24.0 → Catalog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version24.0)).

### v23.0 — 29.05.2025 (истекла 09.06.2026). Для контекста: эти правила сейчас действуют везде
Источник: [Marketing API v23.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version23.0)
- **Advantage+ Audience включается по умолчанию** для новых ad set'ов с дефолтной или «расслабленной» настройкой; отключить можно в настройках аудитории. На обновление существующих ad set'ов это не влияет.
- **Возраст и пол стали «подсказками»** (`individual_setting` → `age`/`gender` внутри `targeting_automation`). Реклама может выходить за эти рамки, если это улучшит результат.
- Reach & Frequency: `instagram_actor_id` заменён на `ig_user_id`. Каталог: в product item добавлено поле `videos`.

### Важное из более ранних версий (уже действует для всех)
- **v22.0 (21.01.2025):** **исключения в детальном таргетинге убраны.** Новые исключения выдают ошибку; исключение — audience control exclusions на уровне аккаунта, например исключение работодателей через `account_controls`. При дублировании исключения удаляются. Custom Audiences в поле `exclusions` больше не работают, вместо них нужно `excluded_custom_audiences`. Для всех версий — с **21.04.2025**. Также удалены: `instagram_actor_id` (заменён на `instagram_user_id`, для всех — с 09.09.2025), бандл `STANDARD_ENHANCEMENTS` в Advantage+ creative, Segment Asset Customization, Instagram-эндпоинты в Marketing API. Добавлен таргетинг «Reach people interested in selected cities and regions» ([MAPI v22.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version22.0)).
- **v21.0 (02.10.2024):** **новые ad sets и ads можно создавать только в кампаниях с целями ODAX** (Outcome-Driven Ad Experiences, `OUTCOME_*`); старые кампании «пока» продолжают работать. Image Expansion вошёл в Standard Enhancements ([MAPI v21.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version21.0)).

---

## Out-of-cycle изменения

Это изменения вне версий: обычно они **сразу применяются ко всем версиям**. Источники: [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) (обновлена 22.10.2026), [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025), [Changelog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog).

| Дата | Изменение | Почему важно | Источник |
|---|---|---|---|
| **22.10.2026** | Поле `is_pca_unified` у кампании: «PCA Unified» объединяет каталог, цель и креатив в одной иерархии. Только для `OUTCOME_SALES`, после создания не меняется | Новая структура каталожных Sales-кампаний | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| **19.10.2026** | **Creative audience pairing**: возраст и пол задаются на креативе, а не на ad set. В ad set: `targeting_automation.creative_audience_pairing=1`; в объявлении или конкретном медиа: `creative_audience_pairing_persona` | Новый способ «таргетинга через креатив» | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026), [гайд](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/reference/targeting-expansion/creative-audience-pairing) |
| 06.10.2026 | Видеореклама в результатах поиска Instagram (`ig_search`), постепенный rollout | Новый плейсмент | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 13.08.2026 | Маркетинговые сообщения WhatsApp доступны через Marketing API | Новый канал | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026), [Marketing messages](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-messages) |
| 20.07.2026 | **Оптимизация на визиты в профиль**: `optimization_goal=PROFILE_VISIT` / `PROFILE_AND_PAGE_ENGAGEMENT`, `destination_type=INSTAGRAM_PROFILE` / `FACEBOOK_PAGE` / оба | Новая цель для Engagement | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026), [Profile Visit Ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/profile-visit-ads) |
| 28.06.2026 | Новые улучшения Advantage+ creative: **Image Animation** (`image_animation`), **Video Filter** (`video_filtering`), **Video Uncrop** (`video_uncrop`) в `degrees_of_freedom_spec.creative_features_spec` | Включаются и выключаются для каждого креатива отдельно | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026), [Advantage+ creative](https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative/advantage-creative/get-started) |
| **22.06.2026** | **Nielsen DMA заменены на Comscore Markets**: `breakdowns=dma` больше не поддерживается, вместо него `breakdowns=comscore_market` | Ломает отчёты с DMA (США) | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 11.06.2026 | Creator Marketplace API: фильтры, рекомендации, поиск креаторов по аудитории из Custom или Lookalike | Partnership/creator ads | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 01.06.2026 | IG Audio Swap: замена защищённой авторским правом музыки в Reels на royalty-free при создании рекламного видео | Продвижение Reels | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| **08.05.2026 (с 06.08.2026)** | **Breakdowns `impression_device`, `hourly_stats_aggregated_by_audience_time_zone` и `frequency_value` требуют включения в Ads Manager.** Без этого запросы могут вернуть пустой результат | Пустые отчёты по устройствам, часам и частоте | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026), [Breakdowns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/breakdowns) |
| 04.05.2026 | **Marketing API Access Tier** (бывший Ads Management Standard Access): уровни теперь называются Limited и Full access. Порог авто-апгрейда снижен с 1500 до 500 вызовов за 15 дней, ошибок должно быть меньше 15% в окне из 500 запросов, запись экрана больше не нужна | Доступ приложений к API и лимиты | [Changelog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog) |
| 04.05.2026 | `lift_estimate` в Performance Recommendations учитывает новый источник данных | — | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 30.04.2026 | `audience_labels` для Custom Audiences (customer file, website, app): метки вроде `HIGH_VALUE_CUSTOMERS`, `QUALIFIED_LEADS` | Разметка аудиторий для системы | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 17.02–21.04.2026 | Threads Ads: App ads, модерация ответов, Page-backed Threads-аккаунты, продвижение постов FB/IG в Threads | Плейсмент Threads | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 30.03.2026 | Partnership ads: фильтр по `creator_username`, генерация ad codes через API | Partnership ads | [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026) |
| 08.12.2025 | `regional_regulated_categories: BRAZIL_REGULATION` и beneficiary/payer для аудиторий Бразилии | Ошибки «No beneficiary/payer provided» | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 29.10.2025 | Новая метрика Insights `instagram_profile_visits` | — | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| **13.10.2025 (с 12.01.2026)** | **Окна атрибуции `7d_view` и `28d_view` в Insights убраны и возвращают пустоту.** Хранение данных ограничено: unique-метрики с breakdowns и hourly breakdowns — 13 месяцев, `frequency_value` — 6 месяцев. `breakdowns=mmm` доступен только в async | Самое заметное изменение отчётности | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 09.10.2025 (с 11.11.2025) | Плейсмент Messenger Inbox (`messenger_home`) удалён | — | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 18.09.2025 (с 06.10.2025) | Политическая и социальная реклама в ЕС запрещена (регламент TTPA) | — | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 19.08.2025 | `COMSCORE_MARKET` стал источником гео-таргетинга | Предвестник замены DMA | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 18.08.2025 | Ad set budget sharing (`is_adset_budget_sharing`), до 20% бюджета | — | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 10.03.2025 (с 10.06.2025) | Insights **игнорирует `use_unified_attribution_setting` и `action_report_time`**: API отдаёт данные как Ads Manager. `reach` с breakdowns старше 13 месяцев доступен только в async | Расхождения API и Ads Manager | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |
| 14.01.2025 | Категория `CREDIT` заменена на `FINANCIAL_PRODUCTS_SERVICES` с ограничениями, как у HEC | Особые категории | [OCC 2025](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2025) |

Примечание. По словам Meta, содержимое out-of-cycle изменений собирается раз в две недели и генерируется автоматически по API spec ([Changelog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog)). Поэтому новые записи появляются с задержкой. Последнее обновление OCC 2026 на момент проверки — 22.10.2026.

---

## Что стоит перепроверять при ответе

Перед ответом о том, «как это сделать через API» или «есть ли такая функция», скилл проверяет:

1. **Текущую версию.** Откройте [Versions List](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/versions). Если появилась версия новее v26.0, прочитайте её changelog, прежде чем ссылаться на этот файл.
2. **Новые OCC за последний месяц.** Индекс: [Out-of-Cycle Changes](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes), детали: [OCC 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/out-of-cycle-changes/occ-2026).
3. **Темы, которые меняются чаще всего:**
   - **Плейсменты.** За год удалены Facebook video feeds, Messenger Inbox, Instagram Explore Feed, Messenger Stories; добавлены Threads, WhatsApp Status, IG search. Смотрите разделы «Placements» в changelog версий.
   - **Insights.** Окна атрибуции, breakdowns, сроки хранения данных, DMA → Comscore. Смотрите OCC и [Breakdowns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/breakdowns).
   - **Таргетинг.** Объединение интересов, удаление исключений, Advantage+ Audience по умолчанию, возраст и пол как подсказки, creative audience pairing. Смотрите разделы «Targeting» и «Audiences».
   - **Типы кампаний Advantage+.** ASC и AAC закрыты, вместо них единая структура [Advantage+ campaigns](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-campaigns); появился PCA Unified.
   - **Advantage+ creative.** Улучшения появляются и пропадают (Standard Enhancements удалён, добавлены Image Animation, Video Uncrop, Video Filter). Смотрите [Advantage+ creative](https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative/advantage-creative/get-started).
   - **Lookalike и Custom Audiences.** Lookalike без страны, flagged-аудитории, `audience_labels`. Смотрите [Lookalike Audiences](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/lookalike-audiences).
   - **Особые категории (HEF/SAC), политическая реклама, региональные регуляции** (EU TTPA, Бразилия).
   - **Доступ и лимиты API.** Marketing API Access Tier, лимиты throttling. Смотрите [Changelog](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog) и [Rate limiting](https://developers.facebook.com/documentation/ads-commerce/marketing-api/overview/rate-limiting).
   - **Бюджеты.** Гибкость дневного бюджета 75%, ad set budget sharing 20%, limited spend 5%.
4. **Пометку «Will apply to all versions <дата>».** Если дата прошла, изменение действует и на старых версиях. Не говорите ученику «на старой версии ещё работает».
5. **Расхождения между страницами Meta.** Пример: срок v24.0 указан как 10.11.2026 и как 06.10.2026, а дата удаления Messenger Stories — как «late August» и как 27.10.2026. В таких случаях называйте обе даты и советуйте ориентироваться на более раннюю.
6. **Не путайте сроки Marketing API (~1 год, минимум 90 дней после выхода следующей версии) и Graph API (≥2 года).** Для рекламы важен срок Marketing API.
