# AIO alerts → Telegram

Скрипти алертингу дейтинг-команди: читають статистику з трекера AIO (тільки читання) і надсилають алерти в Telegram (@AlertFB4_bot).

- `run.py` — щогодинна перевірка (`python3 run.py config_public.json secrets.json`), щоденне зведення (`--daily`).
- `creos_run.py` — щоденний аналіз креативів за перезапусками.
- `config_public.json` — баєри, новачки, виключені, довідники офферів і рекламодавців.

Токени AIO і бота в репозиторії **не зберігаються** — їх передає задача за розкладом у `secrets.json`.
Опис логіки: документ проєкту `claude/aio-alerts-handoff.md`.

## v7 — питання до бота
Баєри питають бота кнопками меню, командами (/stat /minus /offers /geo /creos /now /launch /be /vs /scale /place /pack /accs /menu; /rank — лише хед) або своїми словами.
Відповіді надсилає щогодинна перевірка (до години). Баєр бачить лише свої дані; хед і СЕО — команду, по баєру: `/minus імʼя`.
Розсилка меню баєрам вмикається в config: `"qa_announce": true`. Тест без відправки: `QA_TEST='young:/minus,HEAD:/rank' python3 run.py config_public.json secrets.json --dry`.
