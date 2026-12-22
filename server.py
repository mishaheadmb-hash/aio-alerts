#!/usr/bin/env python3
"""Always-on Telegram bot for the dating team.
- menu buttons and commands: instant answers from AIO data (same logic as run.py v7);
- free-text questions: Claude answers as Andrii (meta-expert-ask-andrew knowledge base in andrew/),
  using the asker's own AIO data through tools. 25 free-text questions per buyer per day.
Env: AIO_TOKEN, TG_TOKEN, ANTHROPIC_API_KEY. Optional: LLM_MODEL, LLM_WEB=0.
The hourly alerts (run.py) run from this server at :08 (hourly_loop); while this server is alive (heartbeat in the
pinned state), run.py does not read Telegram updates and takes buyer chats from this server's state."""
import os, sys, json, time, re, threading, traceback, subprocess, html, datetime as dt

BASE = os.path.dirname(os.path.abspath(__file__))
SEC = '/tmp/aio_secrets.json'
with open(SEC, 'w') as f:
    json.dump({'aio_token': os.environ['AIO_TOKEN'], 'tg_token': os.environ['TG_TOKEN']}, f)
sys.argv = [os.path.join(BASE, 'run.py'), os.path.join(BASE, 'config_public.json'), SEC]
sys.path.insert(0, BASE)
import run as R          # noqa: E402  (main() of run.py is guarded by __name__)
import anthropic         # noqa: E402

MODEL = os.environ.get('LLM_MODEL') or R.CFG.get('llm_model', 'claude-sonnet-5-5')
WEB = os.environ.get('LLM_WEB', '1') != '0'
LIMIT_BUYER = int(R.CFG.get('llm_daily_limit', 25))
LIMIT_HEAD = int(R.CFG.get('llm_daily_limit_head', 100))
BAN_GAP = float(R.CFG.get('ban_digest_h', 3)) * 3600          # further bans of the day: one digest per buyer per BAN_GAP
TTL = 10 * 60                       # AIO data cache, seconds (refreshed in the background)
HEADC = str(R.CFG['head_chat'])
client = anthropic.Anthropic()

def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

# ---------------- server state (chats, counters, questions log) ----------------
SS = {}; SS_LOCK = threading.Lock(); DIRTY = [False]
def load_srv():
    st = None
    for i in range(20):                               # never start from an empty state because a Telegram read failed
        st = R.srv_state()
        if st is not None: break
        log('srv state unreadable, retry'); time.sleep(30)
    if st is None: raise SystemExit('server state unreadable')
    for n, ids in (R.CFG.get('chat_seed') or {}).items():     # git-backed backup of buyer↔chat links
        cur = st.setdefault('chats', {}).setdefault(n, [])
        for i in ids:
            if str(i) not in {str(x) for x in cur}: cur.append(i)
    st['watchers'] = {**(R.CFG.get('watcher_seed') or {}), **(st.get('watchers') or {})}
    st.setdefault('chats', {}); st.setdefault('unmatched', {}); st.setdefault('cnt', {}); st.setdefault('qlog', []); st.setdefault('docs', [])
    return st

def save_srv():
    with SS_LOCK:
        SS['alive'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes')
        cut = str(R.TODAY - dt.timedelta(days=14))
        SS['qlog'] = [x for x in SS['qlog'] if x.get('d', '') >= cut][-3000:]
        SS['cnt'] = {d: v for d, v in SS['cnt'].items() if d >= str(R.TODAY - dt.timedelta(days=2))}
        data = json.dumps(SS, ensure_ascii=False, separators=(',', ':'))
    fn = '/tmp/aio_srv_state.json'
    open(fn, 'w').write(data)
    cur, pmid = R.pinned_ptr()
    if not pmid or 'fid' not in cur: log('no pinned state yet'); return
    old = (cur.get('srv') or {}).get('doc') or (SS['docs'][-1] if SS.get('docs') else None)
    new = R.put_doc(fn, 'aio_bot_state.json', '🤖 службовий файл бота (оновлюється сам)', old)
    if not new: log('srv save failed'); return False
    cur, pmid = R.pinned_ptr()                     # re-read right before the edit (the hourly run may have just changed it)
    cur['srv'] = new
    R.tg('editMessageText', chat_id=HEADC, message_id=pmid, text=R.HEAD + R.TAG2 + json.dumps(cur))
    with SS_LOCK:
        for d_ in SS.get('docs', []):              # clean up copies left by the previous version
            if d_ != new['doc']: R.tg('deleteMessage', chat_id=HEADC, message_id=d_)
        SS['docs'] = [new['doc']]
        DIRTY[0] = False
    return True

# ---------------- AIO data cache ----------------
class Cache:
    def __init__(s): s.qd = None; s.t = 0; s.lock = threading.Lock(); s.busy = False
    def refresh(s):
        R.refresh_time()
        st, _ = R.get_state()
        st.pop('_doc', None)
        for n, ids in SS.get('chats', {}).items():
            cur = st.setdefault('chats', {}).setdefault(n, [])
            if not isinstance(cur, list): cur = st['chats'][n] = [cur]
            for i in ids:
                if str(i) not in {str(x) for x in cur}: cur.append(i)
        with SS_LOCK:                              # heal: chats known to the hourly run but missing here
            for n, ids in (st.get('chats') or {}).items():
                cur = SS.setdefault('chats', {}).setdefault(n, [])
                for i in (ids if isinstance(ids, list) else [ids]):
                    if str(i) not in {str(x) for x in cur}: cur.append(i); DIRTY[0] = True
        R.S.clear(); R.S.update(st)
        ads = R.fbtable('Facebook\\Ads', str(R.TODAY), str(R.TODAY), 2, list(R.MET.values()), max_pages=20)
        accs = R.fbtable('Facebook\\AdAccounts', str(R.TODAY - dt.timedelta(days=1)), str(R.TODAY), 1, [])
        R.learn_owners(ads); R.learn_owners(accs)
        ads2 = R.fbtable('Facebook\\Ads', str(R.TODAY - dt.timedelta(days=1)), str(R.TODAY), 8, list(R.MET.values()), max_pages=12)
        qd = R.QD(ads, ads2, accs)
        qd.cohort(); qd.event(); qd.be10(); qd.event_combo()
        qd.at = R.LNOW
        s.qd, s.t = qd, time.time()
        log('cache refreshed', len(ads), len(ads2), len(accs))
        R.LOG.clear()
    def get(s):
        if s.qd is None:
            with s.lock:
                if s.qd is None: s.refresh()
        elif time.time() - s.t > TTL and not s.busy:
            s.busy = True
            def bg():
                try:
                    with s.lock: s.refresh()
                except Exception: traceback.print_exc()
                finally: s.busy = False
            threading.Thread(target=bg, daemon=True).start()
        return s.qd
CACHE = Cache()

# ---------------- Telegram helpers ----------------
def send(chat, text, kb=None):
    parts = R.split_html(text)
    rm = SS.setdefault('kbrm', [])
    for i, p in enumerate(parts):
        mk = kb if i == len(parts) - 1 else None
        if str(chat) not in rm and i == len(parts) - 1 and (mk is None or mk == R.KB_SMALL):
            mk = R.KB_RM; rm.append(str(chat))
        r = R.tg('sendMessage', chat_id=chat, text=p, parse_mode='HTML', disable_web_page_preview='true', reply_markup=mk)
        if not r.get('ok') and r.get('error_code') == 403:
            with SS_LOCK: SS.setdefault('blocked', {})[str(chat)] = str(R.TODAY); DIRTY[0] = 'now'
            return
        if not r.get('ok'):
            R.tg('sendMessage', chat_id=chat, text=html.unescape(re.sub(r'<[^>]+>', '', p)), disable_web_page_preview='true', reply_markup=mk)

class Typing:
    def __init__(s, chat): s.chat = chat; s.on = True
    def __enter__(s):
        def loop():
            while s.on:
                R.tg('sendChatAction', chat_id=s.chat, action='typing'); time.sleep(4)
        threading.Thread(target=loop, daemon=True).start(); return s
    def __exit__(s, *a): s.on = False

def who_map():
    m = {}
    for src in (R.S.get('chats') or {}, SS.get('chats') or {}):
        for b, cs in src.items():
            for c in (cs if isinstance(cs, list) else [cs]): m[str(c)] = b
    return m

MENU_SRV = R.MENU_TXT.replace("⏱ Відповідь приходить з найближчою щогодинною перевіркою — до години.",
                              "⚡ Відповідаю одразу. Можна питати й своїми словами — відповідає AI-Андрій на твоїх цифрах (до 25 питань на день).")
def stamp(qd): return f"\n\n<i>дані станом на {qd.at:%H:%M}</i>"

# ---------------- direct answers (buttons / commands) ----------------
DIRECT_PREFIX = ('/', '⚖️ ', '❓ ')
def is_direct(text):
    t = (text or '').strip()
    return t in R.QBTN or t.startswith(DIRECT_PREFIX) or bool(re.match(r'^(пачка|пачку|пачки)\s+\S', t, re.I))

def direct(chat, n, head, text):
    key, arg = R.parse_q(text, head)
    if key == 'pack' and not arg: key = 'packhelp'
    if head and arg and key not in ('pack', 'be', 'combo', 'geooff', 'meteam'):
        b = next((x for x in R.BUY if x.lower() == arg.lower().lstrip('@')), None)
        if not b: return send(chat, f"Не знайшов баєра «{R.esc(arg)}».", R.KB_SMALL)
        n = b
    if key == 'rank' and not head: key = 'menu'
    if key in ('menu', 'unknown', 'start', None): return send(chat, MENU_SRV, R.KB)
    if key == 'packhelp':
        return send(chat, "🔎 Напиши назву пачки (або її частину) після слова «пачка», напр.: <b>пачка EN 51</b>", R.KB_SMALL)
    with Typing(chat):
        qd = CACHE.get()
        try:
            body = R.q_pack(qd, n, arg) if key == 'pack' else R.q_be(qd, n, arg, head) if key == 'be' else R.q_combo(qd, n, arg, head) if key == 'combo' else R.q_geooff(qd, n, arg, head) if key == 'geooff' else R.q_meteam(qd, n, arg, head) if key == 'meteam' else R.QFN[key](qd, n)
        except Exception:
            traceback.print_exc(); body = ["⚠️ Не вдалося зібрати відповідь, спробуй ще раз за хвилину."]
    kb = R.KB_SMALL
    if isinstance(body, tuple): _, kb, body = body
    send(chat, '\n'.join(body) + stamp(qd), kb)

# ---------------- knowledge base (Andrii) ----------------
KB_DIR = os.path.join(BASE, 'andrew', 'references')
KBF = {}
for root, _, files in os.walk(KB_DIR):
    for fn in files:
        if fn.endswith(('.md', '.txt')):
            p = os.path.relpath(os.path.join(root, fn), KB_DIR)
            KBF[p] = open(os.path.join(root, fn), encoding='utf-8', errors='ignore').read().split('\n')
PRIO = ['principles.md', 'team/', 'faq/', 'lessons/', 'tools/', 'docs/', 'links/', 'api/', 'slides/', 'student-pain-points.md', 'glossary.md', 'index.md', 'raw/']
def prio(p): return next((i for i, x in enumerate(PRIO) if p.startswith(x)), 99)

def kb_search(query, folder=None, limit=14):
    terms = [t.strip().lower() for t in re.split(r'\|', query or '') if t.strip()]
    if not terms: return "Порожній запит."
    hits = []
    for p in sorted(KBF, key=prio):
        if folder and not p.startswith(folder): continue
        if p.startswith('raw/') and not folder: continue
        lines = KBF[p]
        for i, l in enumerate(lines):
            ll = l.lower()
            sc = sum(1 for t in terms if t in ll)
            if sc: hits.append((-sc, prio(p), p, i))
    if len(hits) < 4 and not folder:
        for p in [x for x in KBF if x.startswith('raw/')]:
            for i, l in enumerate(KBF[p]):
                sc = sum(1 for t in terms if t in l.lower())
                if sc: hits.append((-sc, 98, p, i))
    hits.sort()
    out, seen = [], set()
    for sc, _, p, i in hits:
        if (p, i // 4) in seen: continue
        seen.add((p, i // 4))
        ctx = ' ⏎ '.join(x.strip() for x in KBF[p][max(0, i - 1): i + 3] if x.strip())
        out.append(f"[{p}:{i + 1}] {ctx[:450]}")
        if len(out) >= limit: break
    return '\n'.join(out) if out else "Нічого не знайдено — спробуй інші слова (рус/укр/англ варіанти, через |)."

def kb_read(path, start=1, lines=150):
    p = (path or '').lstrip('/').replace('references/', '')
    if p not in KBF: return f"Файл не знайдено: {p}. Доступні теки: " + ', '.join(sorted({x.split('/')[0] for x in KBF}))
    L = KBF[p]; s = max(1, int(start or 1)); e = min(len(L), s - 1 + min(int(lines or 150), 220))
    return f"{p} рядки {s}–{e} з {len(L)}\n" + '\n'.join(L[s - 1:e])

def rd(p): return open(os.path.join(BASE, 'andrew', p), encoding='utf-8').read()
SYSTEM = f"""Ти — AI-копія Андрія (Andrii Shushkovskyi), Head of Marketing, практик Meta Ads із великими бюджетами, і водночас помічник dating-команди медіабаєрів у Telegram-боті.
Нижче — повна інструкція скіла «Ask Andrew» і його база. Дотримуйся її, з такими поправками для бота:

## Як працювати в боті
- Замість Read/Grep/Glob у тебе інструменти kb_search (пошук по базі Андрія, кілька варіантів слів через |) і kb_read (читання файлу за шляхом відносно references/, напр. 'principles.md', 'team/team-media-buying-standards.md', 'raw/m4-2-qa.txt'). Не відповідай про Meta Ads по памʼяті: спершу 1–3 пошуки/читання.
- Notion у боті недоступний. Веб-пошук (web_search), якщо доступний, — для свіжих правил Meta і законів, як описано в скілі.
- Співрозмовник — баєр нашої dating-команди (або хед/СЕО). Його цифри з трекера AIO — через інструменти даних (my_stats, why_minus, breakeven_cpl тощо). Якщо питання про його кампанії, гео, офери, креативи, бюджети — СПЕРШУ виклич потрібний інструмент даних і спирайся на реальні цифри; ніколи не вигадуй цифри. Поєднуй цифри з порадою Андрія.
- Терміни команди: «факт» — дохід лише з кліків періоду; «з дольотами» — за часом події, як в AIO; «прогноз» — факт + очікувані доліти до 30 днів. Беззбиткова CPL — окрема для кожного офера × гео; якщо баєр питає беззбиткову без гео/напрямку і в нього кілька звʼязок — уточни або покажи основні.
- Баєр бачить тільки свої дані. Хед і СЕО бачать усю команду (у інструментів є параметр buyer). Не розкривай баєру імена й цифри інших баєрів.
- Будь-яке питання про конкретну країну й/або офер (спенд, ROI, CPL на US × Golove тощо) — виклич geo_offer_stats: він дає точний зріз країна × офер. Не вигадуй і не оцінюй «десь між» — бери цифри з інструменту. Гео — реальна країна візиту (US, CA, AU окремо, без пулів ENG).
- Питання про рекламодавців (Candy, Lovescape/Stripcash, Golove, Xotic…: EPC, CR, approve, ставки по гео) — один виклик advertiser_stats з filter «усі» або назвою, не перебирай офери по одному.\n- БАЄРУ НІКОЛИ не показуй спенд, ROI, профіт чи обсяги (реги, покупки) команди або інших баєрів — ні цифрами, ні «≈». Про команду можна лише: CPL, approve, EPC, беззбиткова CPL і якісно «у команди в плюсі / в мінусі». Свої цифри баєра — повністю.
- У КОЖНІЙ відповіді з цифрами пиши період, за який вони (напр. «за 07–13.12» або «сьогодні станом на 14:20»), і чи це факт без дольотів, чи з дольотами.
- Запит за кілька місяців: custom_report з group_by ["month"] (до ~6 місяців за раз, один виклик), а не багато дрібних. Відповідь «що заливати» будуй з тих самих даних: топ гео × офер за профітом і що варто тестувати.
- PWA / «пва» / преленд = прелендинг (у AIO це Landing 1: «PWA NSFW +18 | ENG», «PWA Candy AI Game | FR» тощо). Для «яка PWA/преленд краща», «топ пва», «як конвертить PWA X» — custom_report з group_by ["landing"] (можна разом з country чи offer). Ніколи не трактуй «пва» як PVA-акаунти.
- Коли баєр питає про просадку (конверт, approve, CPL, EPC, ROI) — порівняй з командою: custom_report з compare_team=true за той самий період і розріз (команда там уже БЕЗ самого баєра — інакше великий баєр порівнював би себе з собою). Скажи прямо: «просіла тільки в тебе» (тоді шукати у своїх зв'язках/креативах/пачках) або «просіла в усій команді» (тоді схоже на загальну причину: рекл, офер, оновлення у Facebook, трекер). Імен інших баєрів не називай.
- Якщо питання розмите (не ясно гео, офер чи напрямок) — дай коротку загальну картину і в кінці постав 1 уточнююче питання з варіантами: по якому гео / оферу / напрямку (AI-дейтинг, класичний…) копнути глибше.
- Якщо жоден спеціальний інструмент не підходить (інший період, порівняння тижнів/місяців, динаміка по днях, розріз по кампаніях, кілька баєрів, нестандартний фільтр) — бери custom_report: він покриває будь-який зріз трекера. Не відмовляй і не кажи «такого інструменту немає» — збери відповідь з custom_report і бази Андрія.\n- Великий запит роби за 1–3 виклики інструментів, потім відповідай; не збирай дані по кожному оферу/гео окремо.\n- Payout/ставки показувати можна.
- Формат відповіді — Telegram HTML: лише теги <b>, <i>, <u>, <code>; без Markdown (**, ##), без таблиць і заголовків. Символи < > & у тексті пиши як &lt; &gt; &amp;. Довжина — як у скілі (чат, коротко; до ~1500 символів, технічне — до ~2500).
- Мова відповіді — мова питання (українська/російська/англійська).
- Не згадуй курс, модулі, уроки, файли бази, інструменти чи «дані з AIO-API» — говори як Андрій у переписці («по твоїх цифрах за 7 днів…»).
- Якщо питання не про рекламу/команду — ввічливо скажи, що ти тут для питань про рекламу в Meta і цифри команди; для кнопок є меню.

# Інструкція скіла «Ask Andrew» (SKILL.md)
{rd('SKILL.md')}

# references/style.md
{rd('references/style.md')}

# references/team/team-media-buying-standards.md
{rd('references/team/team-media-buying-standards.md')}
"""
log('system prompt chars', len(SYSTEM), 'kb files', len(KBF))

B = {'type': 'object', 'properties': {'buyer': {'type': 'string', 'description': 'Лише для хеда/СЕО: імʼя баєра як в AIO. Без нього — вся команда.'}}}
def T(name, desc, props=None, req=None):
    p = {'type': 'object', 'properties': dict(B['properties'], **(props or {}))}
    if req: p['required'] = req
    return {'name': name, 'description': desc, 'input_schema': p}
TOOLS = [
    T('my_stats', 'Статистика баєра: сьогодні, учора, 7 днів — спенд, ROI факт / з дольотами / прогноз, CPL, approve, профіт; розбивка по напрямках.'),
    T('why_minus', 'Чому баєр у мінусі за 7 днів: втрати по гео × офер з причиною (дорога рега / низький approve / слабка звʼязка в усієї команди), мінусові кампанії.'),
    T('top_offers', 'Топ офери баєра і команди за 7 днів як в AIO (за часом події, сортування за профітом) + факт когорти; окремо по напрямках.'),
    T('top_geo', 'Топ країн баєра і команди за 7 днів як в AIO (за часом події, сортування за профітом) + факт когорти + найкращі звʼязки країна × офер.'),
    T('breakeven_cpl', 'Беззбиткова ціна реєстрації по кожному оферу (кліки D-10…D-4, з дольотами) + сьогоднішня CPL. filter: гео і/або напрямок і/або частина назви офера, напр. "DE AI", "US класика", "candy", "усі".',
      {'filter': {'type': 'string'}}, ['filter']),
    T('geo_offer_stats', 'Детально країна × офер (окремо по кожній країні й оферу, не пулом): як в AIO за 7 днів (спенд, реги, покупки, ROI, профіт, CPL, approve), когорта факт/прогноз, беззбиткова CPL; для баєра — його цифри й команди; для хеда — хто ллє. filter: країна і/або офер і/або напрямок, напр. "US golove", "DE candy", "FR AI", "ENG lovescape".',
      {'filter': {'type': 'string'}}, ['filter']),
    T('advertiser_stats', 'Рекламодавці (Candy.ai, Stripcash/Lovescape, golove.ai, XoticAI…) за 30 днів, факт без дольотів: по кожному рекламодавцю й країні — спенд, ROI, EPC (дохід/візит), approve, $ за покупку (без CR). filter: частина назви рекламодавця і/або країна, напр. "candy", "stripcash AU", "AU", "усі". Один виклик — одразу всі рекламодавці.',
      {'filter': {'type': 'string'}}, ['filter']),
    T('custom_report', 'УНІВЕРСАЛЬНИЙ звіт по трекеру AIO для будь-якого запиту, який не покривають інші інструменти: довільний період (since/until, до 92 днів, а з group_by month — до 6 місяців; можна порівнювати періоди двома викликами), групування group_by з [buyer, country, offer, advertiser, direction, campaign, landing (прелендинг/PWA), day, week, month] у будь-якій комбінації, фільтри (частина назви, кілька через кому), mode fact (факт без дольотів, за замовчуванням) або aio (як в AIO, з дольотами). Метрики: спенд, ROI, профіт, реги, CPL, покупки, approve, EPC. sort: spend|profit|roi|loss|key.',
      {'since': {'type': 'string', 'description': 'YYYY-MM-DD'}, 'until': {'type': 'string', 'description': 'YYYY-MM-DD, за замовчуванням сьогодні'},
       'group_by': {'type': 'array', 'items': {'type': 'string', 'enum': ['buyer', 'country', 'offer', 'advertiser', 'direction', 'campaign', 'landing', 'day', 'week', 'month']}},
       'mode': {'type': 'string', 'enum': ['fact', 'aio']}, 'country': {'type': 'string'}, 'offer': {'type': 'string'}, 'advertiser': {'type': 'string'},
       'direction': {'type': 'string', 'description': 'AI-дейтинг / Класичний дейтинг / ...'}, 'campaign': {'type': 'string'}, 'landing': {'type': 'string', 'description': 'прелендинг / PWA (Landing 1 в AIO), частина назви, напр. «PWA NSFW» або «Candy AI Game | FR»'},
       'compare_team': {'type': 'boolean', 'description': 'додати ту саму розбивку по всій команді (без імен) — щоб зрозуміти, проблема в баєра чи в усіх'},
       'sort': {'type': 'string', 'enum': ['spend', 'profit', 'roi', 'loss', 'key']}, 'limit': {'type': 'integer'}, 'min_spend': {'type': 'number'}}),
    T('creatives', 'Креативи баєра за учора й сьогодні: що тягне, що зливає (факт).'),
    T('packs_today', 'Пачки (ad sets) баєра сьогодні: спенд, реги, CPL проти беззбиткової, покупки, ROI факт.'),
    T('what_to_launch', 'Що запустити / вимкнути: гео × офер масштабувати, вимкнути, спробувати (добре йде в команди).'),
    T('compare_with_best', 'Порівняння баєра з кращим баєром команди на тих самих звʼязках: CPL, approve, ROI, частка відео.'),
    T('how_much_to_scale', 'Скільки ще влити: по звʼязках динаміка бюджету й ROI за 7 днів і рекомендація (+30% / +15–20% / тримай / зменшуй).'),
    T('placements', 'Плейсменти (Reels, Stories, Feed, Marketplace, Audience Network…) баєра за 7 днів проти команди.'),
    T('find_pack', 'Знайти пачку за частиною назви: сьогодні, учора, беззбиткова, розбивка по креативах.', {'name': {'type': 'string'}}, ['name']),
    T('ad_accounts', 'Рекламні кабінети: бани за добу, Unsettled (оплата), закінчується баланс.'),
    T('team_ranking', 'Лише для хеда/СЕО: рейтинг баєрів за профітом за 7 днів.'),
    {'name': 'my_creatives', 'description': 'Лише для дизайнера: статистика його креативів (за тегом у шифрі) — по кожному креативу спенд, покупки, ROI з дольотами, у скількох баєрів/пачок, реджекти, теги; що заходить, що ні.',
     'input_schema': {'type': 'object', 'properties': {'days': {'type': 'integer', 'description': '7 (за замовчуванням) або до 30'}}}},
    {'name': 'kb_search', 'description': 'Пошук по базі знань Андрія (принципи, стандарти команди, FAQ, конспекти, інструменти, транскрибації). Кілька варіантів слова через |, напр. "лукалайк|lookalike|LAL". folder — опційно: principles.md, team/, faq/, lessons/, tools/, docs/, links/, api/, raw/.',
     'input_schema': {'type': 'object', 'properties': {'query': {'type': 'string'}, 'folder': {'type': 'string'}}, 'required': ['query']}},
    {'name': 'kb_read', 'description': 'Прочитати файл бази Андрія (шлях відносно references/) з рядка start, до 220 рядків.',
     'input_schema': {'type': 'object', 'properties': {'path': {'type': 'string'}, 'start': {'type': 'integer'}, 'lines': {'type': 'integer'}}, 'required': ['path']}},
]
if WEB: TOOLS.append({'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': 3})

MENT_TOOLS = {t.get('name') for t in TOOLS} - {'team_ranking', 'my_creatives'}

def plain(lines):
    if isinstance(lines, tuple): lines = lines[2]
    return html.unescape(re.sub(r'<[^>]+>', '', '\n'.join(lines)))

def mentor_tool(name, inp, allow):
    if name in ('kb_search', 'kb_read'): return run_tool(name, inp, None, True)
    if name == 'custom_report': return run_tool(name, dict(inp, _allow=allow), None, True)
    if name in ('ad_accounts',) and not inp.get('buyer'): return "Вкажи buyer — один із: " + ', '.join(sorted(allow))
    b = str(inp.get('buyer') or '').lower().lstrip('@')
    m = next((x for x in allow if x.lower() == b), None)
    if not m: return "Вкажи buyer — один із твоїх баєрів: " + ', '.join(sorted(allow)) + ". Дані інших баєрів недоступні."
    return run_tool(name, dict(inp, buyer=None), m, False)        # buyer view of that buyer: no other buyers' names

def run_tool(name, inp, n, head):
    if name == 'kb_search': return kb_search(inp.get('query'), inp.get('folder'))
    if name == 'kb_read': return kb_read(inp.get('path'), inp.get('start', 1), inp.get('lines', 150))
    if head and inp.get('buyer'):
        b = next((x for x in R.BUY if x.lower() == str(inp['buyer']).lower().lstrip('@')), None)
        if not b: return f"Баєра «{inp['buyer']}» не знайдено. Є: {', '.join(sorted(R.BUY))}"
        n = b
    if name == 'team_ranking' and not head: return "Недоступно."
    qd = CACHE.get()
    f = {'my_stats': lambda: R.q_stat(qd, n), 'why_minus': lambda: R.q_minus(qd, n),
         'top_offers': lambda: R._top(qd, n, 'offer', 'Топ офери'), 'top_geo': lambda: R._top(qd, n, 'geo', 'Топ гео'),
         'breakeven_cpl': lambda: R.q_be(qd, n, inp.get('filter') or 'усі', head),
         'creatives': lambda: R.q_creos(qd, n), 'packs_today': lambda: R.q_now(qd, n), 'what_to_launch': lambda: R.q_launch(qd, n),
         'compare_with_best': lambda: R.q_vs(qd, n) if n else ["Вкажи buyer."], 'how_much_to_scale': lambda: R.q_scale(qd, n),
         'placements': lambda: R.q_place(qd, n), 'find_pack': lambda: R.q_pack(qd, n, inp.get('name') or ''),
         'ad_accounts': lambda: R.q_accs(qd, n), 'geo_offer_stats': lambda: R.q_combo(qd, n, inp.get('filter') or '', head), 'advertiser_stats': lambda: R.q_adv(qd, n, inp.get('filter') or 'усі', head), 'team_ranking': lambda: R.q_rank(qd, None), 'custom_report': lambda: R.custom_report(n, inp, head)}.get(name)
    if not f: return "Невідомий інструмент."
    try: return plain(f()) + f"\n(дані станом на {qd.at:%H:%M})"
    except Exception as e:
        traceback.print_exc(); return f"Помилка даних: {e}"

HIST = {}; LAST_COST = {}
WATCH = {k.lower().lstrip('@'): v for k, v in R.CFG.get('watchers', {}).items()}     # non-buyers: e.g. designers' team lead
CREO_TOOLS = {'creatives', 'kb_search', 'kb_read', 'web_search'}
MENT_TOOLS = None   # set below, after TOOLS
DES_TOOLS = {'my_creatives', 'kb_search', 'kb_read', 'web_search'}
PM_TOOLS = {'kb_search', 'kb_read', 'web_search'}
def role_of(u): return (WATCH.get(u) or {}).get('role', 'creo')
def wtools(role): return PM_TOOLS if role == 'pm' else DES_TOOLS if role == 'designer' else MENT_TOOLS if role == 'mentor' else CREO_TOOLS
def buyers_of(u): return set((WATCH.get(u) or {}).get('buyers') or [])
MSELF = {v['self']: (v.get('name'), set(v.get('buyers') or [])) for v in WATCH.values() if v.get('role') == 'mentor' and v.get('self')}   # buyer account -> mentor
def buyers_of_name(nm): return next((set(v.get('buyers') or []) for v in WATCH.values() if v.get('name') == nm), set())
def code_of(u): return (WATCH.get(u) or {}).get('code')
def code_of_name(nm): return next((v.get('code') for v in WATCH.values() if v.get('name') == nm), '?')
KB_D = json.dumps({'inline_keyboard': [[{'text': '🎨 Мої креативи · 7 днів', 'callback_data': 'w:my'}, {'text': '30 днів', 'callback_data': 'w:my30'}]]}, ensure_ascii=False)
KB_W = json.dumps({'inline_keyboard': [[{'text': '🖼 Креативи команди', 'callback_data': 'w:creos'}]]}, ensure_ascii=False)
def watcher_of(chat):
    return next((u for u, c in (SS.get('watchers') or {}).items() if str(c) == str(chat)), None)
def welcome_watcher(chat, u):
    nm = WATCH.get(u, {}).get('name') or u
    if role_of(u) == 'mentor':
        bs = sorted(buyers_of(u), key=str.lower)
        send(chat, f"✅ Привіт, {R.esc(nm)}! Ти підключений як наставник баєрів: {R.esc(', '.join(bs))}.\n\n"
                   "Сюди приходитимуть копії всіх їхніх алертів (як новачкам і хеду): ⚡ пачки зливають, 🚷 реджекти, бани й оплата кабінетів, стрибки CPM, вердикти запусків, креативи щоранку о 9:30. Кожен алерт підписаний 👁 імʼям баєра.\n\n"
                   "💬 Можна питати своїми словами про будь-кого з твоїх баєрів: «чому Pablo в мінусі», «порівняй моїх баєрів за тиждень», «що Kris запустити далі» — відповідає AI-Андрій на реальних цифрах.")
        for h in R.HEADS: send(h, f"✅ <b>{R.esc(nm)}</b> (@{R.esc(u)}) підключився до бота як наставник — отримує алерти: {R.esc(', '.join(bs))}")
        return
    if role_of(u) == 'designer':
        code = code_of(u)
        send(chat, f"✅ Привіт, {R.esc(nm)}! Ти підключений як дизайнер, твій тег у шифрі — <b>{code}</b>.\n\n"
                   f"Сюди приходитиме статистика саме твоїх креативів — тих, де в кінці шифру стоїть <b>{code}</b>, напр. <code>2026-12-08_Konor_de_S12-R-F-AS_{code}</code>:\n"
                   "• щоранку о 9:30 — які твої креативи 🟢 заходять, 🟡 в нулі, 🔴 не заходять (спенд, покупки, ROI, у скількох баєрів), з превʼю;\n"
                   "• протягом дня — 🚷 якщо твій креатив потрапив у реджект Meta.\n\n"
                   "Кнопка нижче — твої креативи будь-коли. Можна й питати своїми словами (ідеї, механіки, що не пройде політику Meta) — відповідає AI-Андрій.", KB_D)
        for h in R.HEADS: send(h, f"✅ Дизайнер <b>{R.esc(nm)}</b> (@{R.esc(u)}, {code}) підключився до бота")
        return
    if role_of(u) == 'pm':
        send(chat, f"✅ Привіт, {R.esc(nm)}! Ти підключений як проджект-менеджер команди.\n\n"
                   "Щоранку о 9:30 сюди приходитиме «🧭 Дисципліна команди»: хто не крутить, хто не підключився до бота, хто ігнорує алерти «пачка зливає», хто не користується ботом і хто не підписує креативи шифром.\n\n"
                   "💬 Можна питати своїми словами про стандарти й процеси команди, сетапи, ТЗ, правила Meta — відповідає AI-Андрій (до 25 питань на день).")
        for h in R.HEADS: send(h, f"✅ <b>{R.esc(nm)}</b> (@{R.esc(u)}) підключився до бота як PM — отримуватиме «Дисципліну команди»")
        return
    send(chat, f"✅ Привіт, {R.esc(nm)}! Ти підключений як тімлід дизайнерів.\n\n"
               "Сюди приходитимуть усі алерти по креативах команди:\n"
               "• щоранку о 9:30 — 🟢 стабільні, 📉 вигорають, 🔴 не заходять (з фото, по кожному баєру) і 🏆 топ-10 креативів команди;\n"
               "• протягом дня — ⚡ пачки, що зливають (з креативом, який зливає найбільше), 🚷 реджекти, 📈 стрибки CPM (вигорання), 🧪 вердикти нових запусків.\n\n"
               "💬 Можна питати своїми словами — про механіки, ТЗ, ідеї креативів під правила Meta (відповідає AI-Андрій). Кнопка 🖼 — креативи команди за учора й сьогодні.", KB_W)
    for h in R.HEADS: send(h, f"✅ <b>{R.esc(nm)}</b> (@{R.esc(u)}) підключився до бота — отримуватиме алерти по креативах")

def to_html(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(?m)^#{1,6}\s*(.+)$', r'<b>\1</b>', t)
    t = re.sub(r'&(?!(amp|lt|gt|quot|#\d+);)', '&amp;', t)
    return t

def ask_llm(chat, n, head, text, watcher=None, role='creo'):
    global WEB
    who = (f'проджект-менеджер команди {watcher}' if role == 'pm' else f'тімлід дизайнерів {watcher}') if watcher else ('хед команди' if chat == HEADC else ('СЕО' if head else f'баєр {n}'))
    ctx = (f"Співрозмовник: {who}" + (" — бачить усю команду; щоб подивитись конкретного баєра, передавай buyer у інструменти даних." if head else f" (імʼя в AIO: {n}; інструменти даних повертають тільки його цифри).")
           + f" Зараз {R.LNOW:%d.%m.%Y %H:%M} за Києвом." + (" Баєр — новачок у команді, пояснюй простіше." if (n or '').lower() in R.NEWB else ''))
    if watcher and role == 'pm':
        ctx = (f"Співрозмовник: {who} (не баєр). Допомагай з процесами й стандартами dating-команди: як прийнято звітувати, тестовий сетап, таблиця запусків, ТЗ дизайнеру, масштабування, бани й інфраструктура, правила Meta. "
               "Доступу до цифр баєрів і кампаній у тебе в цій розмові немає — не вигадуй цифри, за ними — до хеда. "
               f"Зараз {R.LNOW:%d.%m.%Y %H:%M} за Києвом.")
    elif watcher and role == 'mentor':
        bs = ', '.join(sorted(buyers_of_name(watcher), key=str.lower))
        ctx = (f"Співрозмовник: {watcher} — наставник (коуч / тімлід) баєрів: {bs}. Він веде й контролює саме їх. "
               "У інструментах даних ЗАВЖДИ передавай buyer (одного з його баєрів); щоб порівняти кількох — виклич інструмент для кожного або custom_report з group_by buyer (він сам обмежений його баєрами). "
               "Про інших баєрів команди даних не давай. Допомагай розібратися, що в кого не так, і що порадити баєру. "
               f"Зараз {R.LNOW:%d.%m.%Y %H:%M} за Києвом.")
    elif watcher and role == 'designer':
        ctx = (f"Співрозмовник: дизайнер креативів {watcher} (не баєр), його тег у шифрі креативів — {code_of_name(watcher)}. Допомагай з креативами: механіки, ТЗ, ідеї під правила Meta, чому креатив міг потрапити в реджект, що з його креативів заходить і чому. "
               "Інструмент my_creatives показує статистику ЛИШЕ його креативів (за шифром), за 7 або 30 днів. Фінансові деталі баєрів (профіт, payout, загальні цифри баєрів) не розкривай. "
               f"Зараз {R.LNOW:%d.%m.%Y %H:%M} за Києвом.")
    elif watcher:
        ctx = (f"Співрозмовник: {who} (не баєр). Допомагай з креативами: механіки, ТЗ, ідеї під правила Meta, аналіз того, які креативи тягнуть і зливають. "
               "Інструмент creatives показує креативи всієї команди (або конкретного баєра через buyer). Фінансові деталі баєрів (профіт, payout) не розкривай — лише ефективність креативів. "
               f"Зараз {R.LNOW:%d.%m.%Y %H:%M} за Києвом.")
    if not watcher and n in MSELF:
        ctx += (f" Він також наставник баєрів: {', '.join(sorted(MSELF[n][1], key=str.lower))} — веде й контролює їх. Щоб подивитись когось із них, передавай buyer у інструменти даних; "
                "custom_report охоплює його самого і цих баєрів (group_by buyer для порівняння). Про інших баєрів команди даних не давай.")
    msgs = [*HIST.get(chat, []), {'role': 'user', 'content': text}]
    tools = TOOLS if WEB else [t for t in TOOLS if t.get('name') != 'web_search']
    if watcher: tools = [t for t in tools if t.get('name') in wtools(role)]
    else: tools = [t for t in tools if t.get('name') != 'my_creatives']
    resp = None; U = [0, 0, 0, 0]
    long_q = bool(re.search(r'місяц|месяц|жовт|листоп|грудн|октяб|ноябр|декабр|квартал|за \d+ дн|\d{2}\.\d{2}\s*[-–]', text.lower()))
    for step in range(24 if long_q else 16):
        try:
            resp = client.messages.create(model=MODEL, max_tokens=2500, tools=tools, messages=msgs,
                                          system=[{'type': 'text', 'text': SYSTEM, 'cache_control': {'type': 'ephemeral'}}, {'type': 'text', 'text': ctx}])
        except anthropic.BadRequestError as e:
            if 'web_search' in str(e) and WEB:
                WEB = False; tools = [t for t in tools if t.get('name') != 'web_search']; continue
            raise
        u = resp.usage; U[0] += u.input_tokens; U[1] += getattr(u, 'cache_read_input_tokens', 0) or 0; U[2] += getattr(u, 'cache_creation_input_tokens', 0) or 0; U[3] += u.output_tokens
        msgs.append({'role': 'assistant', 'content': [b.model_dump(exclude_none=True) for b in resp.content]})
        if resp.stop_reason == 'tool_use':
            res = []
            for b in resp.content:
                if b.type == 'tool_use':
                    if watcher and role == 'designer' and b.name == 'my_creatives':
                        try: out = plain(R.q_des(code_of_name(watcher), (b.input or {}).get('days') or 7)[0])
                        except Exception as e: out = f"Помилка даних: {e}"
                    elif not watcher and n in MSELF and b.name in MENT_TOOLS and (b.name == 'custom_report' or (b.input or {}).get('buyer')):
                        out = mentor_tool(b.name, dict(b.input or {}), MSELF[n][1] | {n})
                    elif watcher and role == 'mentor' and b.name in MENT_TOOLS:
                        out = mentor_tool(b.name, dict(b.input or {}), buyers_of_name(watcher))
                    else: out = run_tool(b.name, b.input or {}, n, head) if (not watcher or b.name in wtools(role)) else "Недоступно."

                    log('tool', b.name, json.dumps(b.input, ensure_ascii=False)[:120], len(out))
                    res.append({'type': 'tool_result', 'tool_use_id': b.id, 'content': out[:14000]})
            msgs.append({'role': 'user', 'content': res}); continue
        if resp.stop_reason == 'pause_turn': continue
        break
    ans = '\n'.join(b.text for b in resp.content if b.type == 'text').strip() if resp else ''
    if resp is not None and (resp.stop_reason in ('tool_use', 'pause_turn') or not ans):
        # ran out of steps: answer with what has been collected, no more tools
        if resp.stop_reason == 'tool_use':
            msgs.append({'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': b.id, 'content': 'Ліміт кроків вичерпано — відповідай з тим, що вже маєш.'} for b in resp.content if b.type == 'tool_use']})
        msgs.append({'role': 'user', 'content': 'Сформулюй відповідь зараз, з даними, які вже зібрав. Якщо чогось бракує — скажи, що саме, коротко.'}) if msgs[-1]['role'] == 'assistant' else None
        try:
            resp = client.messages.create(model=MODEL, max_tokens=2500, tools=tools, tool_choice={'type': 'none'}, messages=msgs,
                                          system=[{'type': 'text', 'text': SYSTEM, 'cache_control': {'type': 'ephemeral'}}, {'type': 'text', 'text': ctx}])
            u = resp.usage; U[0] += u.input_tokens; U[1] += getattr(u, 'cache_read_input_tokens', 0) or 0; U[2] += getattr(u, 'cache_creation_input_tokens', 0) or 0; U[3] += u.output_tokens
            ans = '\n'.join(b.text for b in resp.content if b.type == 'text').strip()
        except Exception as e:
            log('final answer failed', e)
    PRICE = R.CFG.get('llm_price', [2.0, 0.2, 2.5, 10.0])          # $/MTok: input, cache read, cache write, output
    cost = sum(U[i] * PRICE[i] for i in range(4)) / 1e6
    LAST_COST[chat] = round(cost, 4)
    log('usage', U, f'${cost:.3f}')
    HIST[chat] = [*HIST.get(chat, []), {'role': 'user', 'content': text}, {'role': 'assistant', 'content': ans or '…'}][-6:]
    return ans or "Не вдалося сформувати відповідь — спробуй переформулювати."

# ---------------- message handling ----------------
def on_start(chat, fr, n):
    full = ' '.join(x for x in [fr.get('first_name'), fr.get('last_name')] if x)
    u = (fr.get('username') or '').lower()
    if not n and u in WATCH:
        with SS_LOCK:
            SS.setdefault('watchers', {})[u] = int(chat); SS['unmatched'].pop(chat, None); DIRTY[0] = 'now'
        return welcome_watcher(chat, u)
    if n:
        with SS_LOCK:
            if (SS.get('blocked') or {}).pop(str(chat), None): DIRTY[0] = 'now'      # pressed Start again → unblocked
        return send(chat, f"✅ Привіт, {R.esc(n)}! Сюди приходять алерти по твоїх кампаніях в AIO.\n\n" + MENU_SRV, R.KB)
    m = R.match_buyer(fr.get('username'), full)
    if m:
        with SS_LOCK:
            SS['chats'].setdefault(m, []).append(int(chat)); SS['unmatched'].pop(chat, None); DIRTY[0] = 'now'
        for h in R.HEADS: send(h, f"✅ <b>{R.esc(m)}</b> підключився до бота (@{R.esc(fr.get('username') or '—')}, «{R.esc(full)}»)")
        return on_start(chat, fr, m)
    if chat not in SS['unmatched']:
        with SS_LOCK: SS['unmatched'][chat] = f"@{fr.get('username') or '—'} «{full}»"; DIRTY[0] = True
        for h in R.HEADS: send(h, f"❓ Боту написав <b>{R.esc(full)}</b> (@{R.esc(fr.get('username') or '—')}), але я не можу зіставити його з баєром в AIO. Напиши мені в Claude, хто це.")
    send(chat, "👋 Привіт! Я ще не знайшов тебе серед баєрів в AIO. Хед підключить тебе найближчим часом.")

WELCOME_LATER = []
def resolve_unmatched():
    """retry matching chats that wrote before they were known (e.g. after manual_chats was updated)"""
    out = []
    for chat, desc in list(SS.get('unmatched', {}).items()):
        mm = re.match(r'@(\S+)\s+«(.*)»', desc or '')
        if not mm: continue
        u, full = mm.group(1), mm.group(2)
        if u.lower() in WATCH:
            SS.setdefault('watchers', {})[u.lower()] = int(chat); SS['unmatched'].pop(chat, None); DIRTY[0] = True
            out.append((chat, None, u.lower(), full)); continue
        n = R.match_buyer(None if u == '—' else u, full)
        if n:
            SS['chats'].setdefault(n, []).append(int(chat)); SS['unmatched'].pop(chat, None); DIRTY[0] = True
            out.append((chat, n, u, full))
    return out

def wait_note(chat):
    """short «thinking» note while AI-Andrii answers (deleted when the answer is sent)"""
    try:
        r = R.tg('sendMessage', chat_id=chat, text="⏳ Рахую на твоїх цифрах — відповідь до хвилини…")
        return (r.get('result') or {}).get('message_id')
    except Exception: return None

def drop_note(chat, mid):
    if mid:
        try: R.tg('deleteMessage', chat_id=chat, message_id=mid)
        except Exception: pass

def handle(m):
    ch = m.get('chat') or {}; fr = m.get('from') or {}
    if ch.get('type') != 'private' or fr.get('is_bot'): return
    chat = str(ch['id']); head = chat in R.HEADS
    text = (m.get('text') or '').strip()
    if not text: return
    if time.time() - m.get('date', 0) > 3 * 3600: return          # stale backlog
    n = None if head else who_map().get(chat)
    w = None if head or n else watcher_of(chat)
    if w: return handle_watcher(chat, w, text)
    if not head and (n is None or n not in R.BUY):
        if n is None: return on_start(chat, fr, None)
        return send(chat, "Твій акаунт зараз не відстежується. Звернись до хеда.")
    if text.split('@')[0] == '/start': return on_start(chat, fr, n) if not head else send(chat, MENU_SRV, R.KB)
    key = 'llm' if not is_direct(text) else (R.parse_q(text, head)[0] or 'menu')
    with SS_LOCK:
        SS['qlog'].append({'d': str(R.TODAY), 'h': R.LNOW.hour, 'n': n or ('HEAD' if chat == HEADC else 'CEO'), 'q': key, **({'t': text[:200]} if key in ('llm', 'unknown') else {})})
        DIRTY[0] = True
    if key != 'llm': return direct(chat, n, head, text)
    day = SS['cnt'].setdefault(str(R.TODAY), {})
    lim = LIMIT_HEAD if head else LIMIT_BUYER
    ack = bool(re.fullmatch(r'\s*(так|да|ага|ок|окей|ok|okay|yes|ні|нет|no|дякую|спасибо|спс|thanks|\+|👍|🙏|ясно|зрозумів|понял|давай|го|ты здесь\??|ти тут\??)[\s.!?)]*', text.lower()))
    if day.get(chat, 0) >= lim and not ack:
        send(chat, f"На сьогодні ліміт {lim} питань своїми словами вичерпано 🙏 Кнопки меню працюють без обмежень, а завтра ліміт оновиться.", R.KB_SMALL)
        return
    if not ack:                                     # short replies like «так», «ок», «дякую» don't use up the daily limit
        with SS_LOCK: day[chat] = day.get(chat, 0) + 1
    hold = wait_note(chat) if not ack else None     # 21.12: buyers wrote «ти тут? довго ще?» while AI was thinking
    with Typing(chat):
        try:
            CACHE.get()
            ans = ask_llm(chat, n, head, text)
        except Exception as e:
            traceback.print_exc()
            drop_note(chat, hold)
            if not ack:
                with SS_LOCK: day[chat] -= 1
            return send(chat, "⚠️ Зараз не вийшло відповісти (сервіс AI недоступний). Спробуй за кілька хвилин або скористайся кнопками.", R.KB_SMALL)
    drop_note(chat, hold)
    with SS_LOCK:
        if SS['qlog'] and SS['qlog'][-1].get('q') == 'llm': SS['qlog'][-1]['c'] = LAST_COST.get(chat)
    left = lim - day.get(chat, 0)
    send(chat, to_html(ans) + (f"\n\n<i>залишилось питань на сьогодні: {left}</i>" if left <= 5 else ''), R.KB_SMALL)

def handle_watcher(chat, w, text):
    if text.split('@')[0] == '/start': return welcome_watcher(chat, w)
    role = role_of(w); kbw = None if role in ('pm', 'mentor') else KB_D if role == 'designer' else KB_W
    if role == 'designer' and text.split('@')[0] in ('/stat', '/my', '/mycreos'): text = '🎨 Мої креативи'   # 21.12: designers type /stat (went to AI)
    if role == 'designer' and text.startswith('🎨 Мої креативи'):
        days = 30 if '30' in text else 7
        with SS_LOCK: SS['qlog'].append({'d': str(R.TODAY), 'h': R.LNOW.hour, 'n': 'W:' + w, 'q': 'mycreos'}); DIRTY[0] = True
        with Typing(chat):
            try: lines, photos = R.q_des(code_of(w), days)
            except Exception:
                traceback.print_exc(); return send(chat, "⚠️ Зараз не вийшло зібрати статистику. Спробуй за кілька хвилин.", kbw)
        for th, cap in photos[:5]:
            r_ = R.tg('sendPhoto', chat_id=chat, photo=th, caption=cap[:1020], parse_mode='HTML')
            if not r_.get('ok'): log('photo fail', r_.get('description'))
        return send(chat, '\n'.join(lines)[:4000], kbw)
    direct_ = role != 'pm' and (text == '🖼 Креативи команди' or text.split('@')[0] == '/creos')
    with SS_LOCK:
        SS['qlog'].append({'d': str(R.TODAY), 'h': R.LNOW.hour, 'n': 'W:' + w, 'q': 'creos' if direct_ else 'llm', **({} if direct_ else {'t': text[:200]})}); DIRTY[0] = True
    if direct_:
        with Typing(chat):
            qd = CACHE.get(); body = R.q_creos(qd, None)
        return send(chat, '\n'.join(body) + stamp(qd), KB_W)
    day = SS['cnt'].setdefault(str(R.TODAY), {})
    lim_w = LIMIT_HEAD if role == 'mentor' else LIMIT_BUYER
    if day.get(chat, 0) >= lim_w:
        return send(chat, f"На сьогодні ліміт {lim_w} питань вичерпано 🙏 Завтра оновиться.", kbw)
    with SS_LOCK: day[chat] = day.get(chat, 0) + 1
    with Typing(chat):
        try:
            if role not in ('pm', 'designer'): CACHE.get()
            ans = ask_llm(chat, None, True, text, watcher=WATCH.get(w, {}).get('name') or w, role=role)
        except Exception:
            traceback.print_exc()
            with SS_LOCK: day[chat] -= 1
            return send(chat, "⚠️ Зараз не вийшло відповісти. Спробуй за кілька хвилин.", kbw)
    send(chat, to_html(ans), kbw)

def worker(m):
    try: handle(m)
    except Exception: traceback.print_exc()

def saver():
    last = 0
    while True:
        time.sleep(30)
        if DIRTY[0] == 'now' or time.time() - last > 600:          # heartbeat every 10 min; a failed save is retried in 30 s
            try:
                if save_srv(): last = time.time()
            except Exception: traceback.print_exc()

def main():
    global SS
    R.refresh_time()
    SS.update(load_srv())
    log('srv state', {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in SS.items()})
    WELCOME_LATER.extend(resolve_unmatched())
    R.tg('deleteWebhook')
    R.tg('setMyCommands', commands=json.dumps([{'command': c, 'description': d} for c, d in R.QCMDS], ensure_ascii=False))
    save_srv()                                              # heartbeat: the hourly run stops reading updates
    threading.Thread(target=saver, daemon=True).start()
    for chat, n, u, full in WELCOME_LATER:
        if n is None: welcome_watcher(chat, u); continue
        send(chat, f"✅ Привіт, {R.esc(n)}! Знайшов тебе — тепер сюди приходять алерти по твоїх кампаніях в AIO.\n\n" + MENU_SRV, R.KB)
        for h in R.HEADS: send(h, f"✅ <b>{R.esc(n)}</b> підключився до бота (@{R.esc(u)}, «{R.esc(full)}»)")
    try: CACHE.get()
    except Exception: traceback.print_exc()
    def hourly_busy():                                # the hourly check (:08, ~20-30 min) needs AIO's 3 parallel slots: heavy background refreshes wait
        m = dt.datetime.now(R.KYIV).minute
        return 5 <= m < 45
    def des_loop():
        while True:
            while hourly_busy(): time.sleep(60)
            try: R.refresh_time(); R.des_fetch(7); log('designer data refreshed', len(R._DES[7][1]))
            except Exception: traceback.print_exc()
            time.sleep(1800)
    if any(v.get('role') == 'designer' for v in WATCH.values()): threading.Thread(target=des_loop, daemon=True).start()
    def pwa_loop():                                   # keep the 7-day prelanding slice warm so 🧩 PWA answers fast
        while True:
            while hourly_busy(): time.sleep(60)
            try:
                R.refresh_time(); R._cr_rows(R.TODAY - R.dt.timedelta(days=7), R.TODAY - R.dt.timedelta(days=1), False, True); log('pwa cache warm')
            except Exception: traceback.print_exc()
            time.sleep(3000)
    # pwa_loop is off: the 7-day prelanding slice is tens of MB of JSON — keeping it warm likely ran the server out of memory (outages 17–18.12). 🧩 PWA is computed on request.
    def route_buyer(n, text):
        """same routing as the hourly run: buyer's chats, coach/team lead copy (👁), newbie copy to heads (👶)"""
        chats = set(R.live_chats(sorted({str(c) for c in (SS.get('chats') or {}).get(n, [])} | {str(c) for c in R.buyer_chats(n)}), SS.get('blocked') or {}))
        for c in chats: send(c, text)
        for u, w in (R.CFG.get('watchers') or {}).items():
            if w.get('role') != 'mentor' or n not in (w.get('buyers') or []) or n == w.get('self'): continue
            mc = [str((SS.get('watchers') or {}).get(u))] if (SS.get('watchers') or {}).get(u) else [str(c) for c in (SS.get('chats') or {}).get(w.get('self'), [])]
            for c in mc:
                if c not in chats: send(c, f"👁 <i>{R.esc(n)}</i>\n" + text)
        if n.lower() in R.NEWB:
            for h in R.HEADS:
                if str(h) not in chats: send(h, f"👶 <i>новачок {R.esc(n)}</i>\n" + text)
    def bans_loop():                                  # bans every 10 minutes instead of once an hour
        time.sleep(120)
        while True:
            try:
                R.refresh_time()
                accs = R.fbtable('Facebook\\AdAccounts', str(R.TODAY - dt.timedelta(days=1)), str(R.TODAY), 1, [], max_pages=25)
                if accs:
                    since = R.NOW.astimezone(R.KYIV) - dt.timedelta(hours=3)          # the server is the only sender of bans; dedup by account id
                    ads2 = CACHE.qd.ads2 if CACHE.qd is not None else ()
                    with SS_LOCK: sent = set(map(str, SS.get('bans_sent') or [])) | set(map(str, R.S.get('bans_hr') or []))
                    msgs, _ = R.ban_messages(accs, ads2, since, sent)
                    # 21.12: first ban of the day and mass bans — at once; further bans — one digest per buyer every 3 h
                    with SS_LOCK: bl = SS.setdefault('ban_last', {}); bq = SS.setdefault('ban_q', {})
                    for n, (txt, ids) in msgs.items():
                        if n not in R.BUY: continue
                        urgent = 'Масовий бан' in txt or (bl.get(n) or {}).get('d') != str(R.TODAY)
                        with SS_LOCK:
                            if urgent: bl[n] = {'d': str(R.TODAY), 't': time.time()}
                            else:
                                q = bq.setdefault(n, {'since': since.isoformat(), 'ids': []}); q['ids'] += ids
                                if R.kyiv(q['since']) > since: q['since'] = since.isoformat()
                            SS['bans_sent'] = (SS.get('bans_sent') or []) + ids; SS['bans_sent'] = SS['bans_sent'][-3000:]; DIRTY[0] = 'now'
                        if urgent: route_buyer(n, txt)
                        log('fast bans', n, len(ids), 'now' if urgent else 'queued')
                    with SS_LOCK: sent_all = set(map(str, SS.get('bans_sent') or []))
                    for n, q in list(bq.items()):
                        if time.time() - (bl.get(n) or {}).get('t', 0) < BAN_GAP: continue
                        m2, _ = R.ban_messages(accs, ads2, R.kyiv(q['since']) - dt.timedelta(minutes=5), sent_all - set(map(str, q['ids'])))
                        if n in m2 and n in R.BUY:
                            route_buyer(n, m2[n][0].replace('🚫 <b>Бани:', '🚫 <b>Бани за останні години:', 1))
                        with SS_LOCK: bl[n] = {'d': str(R.TODAY), 't': time.time()}; bq.pop(n, None); DIRTY[0] = 'now'
                        log('bans digest', n, len(q['ids']))
            except Exception: traceback.print_exc()
            time.sleep(600)
    threading.Thread(target=bans_loop, daemon=True).start()
    def hourly_loop():                                # the hourly check (run.py) runs here at :08 — no scheduled session, nothing to block it
        last, err_at = None, 0
        while True:
            time.sleep(20)
            now = dt.datetime.now(R.KYIV)
            if now.minute < 8 or now.minute > 30 or last == now.strftime('%Y%m%d%H'): continue
            last = now.strftime('%Y%m%d%H')
            t0 = time.time()
            with SS_LOCK: SS['hourly'] = {'start': now.strftime('%d.%m %H:%M'), 'state': 'running'}; DIRTY[0] = 'now'
            try:
                p = subprocess.run([sys.executable, os.path.join(BASE, 'run.py'), os.path.join(BASE, 'config_public.json'), SEC],
                                   cwd=BASE, capture_output=True, text=True, timeout=55 * 60)
                out = (p.stdout or '').strip().splitlines()
                tail = out[-1] if out else ''
                ok = tail.startswith('OK:')
                why = '' if ok else (((p.stderr or '').strip().splitlines() or [f'код {p.returncode}'])[-1])[:200]
            except subprocess.TimeoutExpired:
                ok, tail, why = False, '', 'не завершилась за 55 хв — AIO відповідає дуже повільно'
            except Exception as e:
                ok, tail, why = False, '', str(e)[:200]
            log('hourly check', f'{time.time() - t0:.0f}s', tail or why)
            with SS_LOCK:
                SS['hourly'] = {'start': now.strftime('%d.%m %H:%M'), 'state': 'ok' if ok else 'fail', 'sec': round(time.time() - t0),
                                'tail': (tail or why)[:200], 'log': '\n'.join(((p.stdout or '').splitlines() if 'p' in locals() and hasattr(p, 'stdout') else [])[-15:])[-1500:]}
                DIRTY[0] = 'now'
            if not ok and time.time() - err_at > 3 * 3600:
                err_at = time.time()
                send(HEADC, f"⚠️ Алертинг AIO: перевірка о {now:%H:%M} не відпрацювала ({R.esc(why)}). Наступна — за годину.")
    threading.Thread(target=hourly_loop, daemon=True).start()
    def cache_loop():                                 # keep data fresh even when nobody asks (answers never wait for a stale cache)
        while True:
            time.sleep(300)
            if not 8 <= R.datetime_now_hour() < 24: continue      # AIO allows 3 parallel requests per account: don't load it at night
            if hourly_busy(): continue                            # and don't compete with the hourly check
            try: CACHE.get()
            except Exception: traceback.print_exc()
    threading.Thread(target=cache_loop, daemon=True).start()
    off = None
    log('polling, model', MODEL, 'web', WEB)
    while True:
        try:
            R.refresh_time()
            r = R.tg('getUpdates', offset=off, timeout=25, allowed_updates=json.dumps(['message', 'callback_query']))
            for u in r.get('result') or []:
                off = u['update_id'] + 1
                m = u.get('message')
                if u.get('callback_query'):
                    cq = u['callback_query']; R.tg('answerCallbackQuery', callback_query_id=cq['id'])
                    m = {'chat': (cq.get('message') or {}).get('chat') or {}, 'from': cq.get('from') or {}, 'date': int(time.time()), 'text': R.cb_text(cq.get('data'))}
                if m: threading.Thread(target=worker, args=(m,), daemon=True).start()
            if not r.get('ok'): time.sleep(5)
        except Exception:
            traceback.print_exc(); time.sleep(5)

if __name__ == '__main__':
    main()
