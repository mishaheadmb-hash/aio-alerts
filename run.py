#!/usr/bin/env python3
"""AIO alerts → Telegram. One run = one check.  python3 run.py config.json secrets.json [--dry] [--force-daily]
Data: AIO pivot (cohort/event), Facebook\\Ads (Meta tab, today), Facebook\\AdAccounts (bans).
State: pinned message in head chat (MAS2 -> aio_state.json). v7: buyer Q&A via bot menu, answered by the hourly run."""
import json, sys, time, math, re, urllib.request, urllib.parse, datetime as dt
from zoneinfo import ZoneInfo

CFG = json.load(open(sys.argv[1]))
for _a in sys.argv[2:]:
    if _a.endswith('.json'): CFG.update(json.load(open(_a)))
DRY = '--dry' in sys.argv
FORCE_DAILY = '--force-daily' in sys.argv
KYIV = ZoneInfo(CFG.get('tz', 'Europe/Kyiv'))
NOW = dt.datetime.now(dt.timezone.utc)
LNOW = NOW.astimezone(KYIV)
TODAY = LNOW.date()
def refresh_time():
    global NOW, LNOW, TODAY
    NOW = dt.datetime.now(dt.timezone.utc); LNOW = NOW.astimezone(KYIV); TODAY = LNOW.date()
TH = {'drain_ms': 150, 'drain_roi': -30, 'be_hi': 1.3, 'be_lo': 0.9, 'pois': 0.05,
      'scale_roi': 30, 'scale_ms': 300, 'scale_p': 5, 'nores_cpa': 3, 'stop_roi': 30, 'stop_ms': 200,
      'mass_ban': 3, 'stale_h': 3}
TH.update(CFG.get('th', {}))
OW = CFG['owners']                      # uuid -> name (all buyers)
EXCL = {x.lower() for x in CFG.get('exclude', [])}   # fired buyers: ignore completely
NEWB = {x.lower() for x in CFG.get('newbies', [])}     # newbies: alerts copied to head(s)
HEADS = [str(CFG['head_chat'])] + [str(x) for x in CFG.get('copy_head', [])]   # head + CEO
BUY = {n: {'tg': None, 'chat': None} for n in set(CFG['owners'].values()) if n.lower() not in EXCL}
for n, v in CFG.get('buyers', {}).items():
    if n.lower() not in EXCL: BUY.setdefault(n, {}).update(v)
def learn_owners(rows):
    """add new buyers / handles seen in AIO rows (newcomers are picked up automatically)"""
    for x in rows:
        o = x.get('owner') or {}
        n, u = o.get('name'), o.get('uuid')
        if not n or n.lower() in EXCL: continue
        b = BUY.setdefault(n, {'tg': None, 'chat': None})
        if o.get('telegram') and not b.get('tg'): b['tg'] = o['telegram']
        if u and u not in OW: OW[u] = n
DM = CFG['dest_map']                    # dest uuid -> [offer, factor_key]
FAC = {'g': [1.17, 1.17, 1.05, 1.0], 'c': [1.85, 1.6, 1.09, 1.0], 'l': [1.53, 1.23, 1.01, 1.0],
       's': [1.55, 1.45, 1.15, 1.0], 'x': [1.24, 1.24, 1.06, 1.0]}
MET = {'ms': '7778dae7-796e-4f0a-bba4-2af86cd72eba', 'rev': '2c813b55-36be-4117-8772-bd715a992fb2',
       'p': 'd01da5e5-3863-4017-98a9-524565500407', 'r': 'c00e48c8-abdd-48db-adff-b0bfde00ec79',
       'lp': '8606f176-75c4-46bb-ba0d-5c23ae3f413c'}
ADV = CFG.get('adv_map', {})
LOG = []
T0 = time.time()
def log(*a): LOG.append(' '.join(str(x) for x in a)); print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)

# ---------------- HTTP ----------------
def http(url, data=None, timeout=150, headers=None):
    h = {'User-Agent': 'curl/8.7.1'}; h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def aio(path, body):
    url = f"https://app.aio.tech/api/v1/{path}?token={CFG['aio_token']}"
    busy = 0
    for i in range(7 + 20):
        if i - busy >= 7: break
        try:
            raw = http(url, json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
            d = json.loads(raw)
        except urllib.error.HTTPError as e:
            try: d = json.loads(e.read())
            except Exception: d = {'error': f'http {e.code}'}
        except Exception as e:
            d = {'error': str(e)}
        s = json.dumps(d)[:300]
        if 'Too many concurrent' in s and busy < 20:                 # AIO's 3-slot limit: a slot frees in seconds, don't sit out 20–50 s
            busy += 1; time.sleep(3 + busy); continue
        if 'Heavy' in s or 'Too many concurrent' in s or ('error' in d and 'Wrong query' not in s):
            time.sleep(20 + 5 * (i - busy)); continue
        return d
    return d

def tg(method, **p):
    data = urllib.parse.urlencode({k: v for k, v in p.items() if v is not None}).encode()
    for i in range(3):
        try: return json.loads(http(f"https://api.telegram.org/bot{CFG['tg_token']}/{method}", data, timeout=30))
        except urllib.error.HTTPError as e:
            try: return json.loads(e.read())
            except Exception: pass
        except Exception: pass
        time.sleep(3)
    return {'ok': False}

# ---------------- AIO data ----------------
def pivot(since, until, ev, defs):
    b = {'dates': [f'{since} 00:00:00', f'{until} 23:59:59', 'Europe/Kiev'], 'back_fix_attribution': False,
         'event_time_attribution': ev, 'hide_bots': True, 'hide_empty_metrics': True, 'hide_trash': True,
         'conditions': [], 'definitions': [{'key': k} for k in defs]}
    d = aio('pivot-report/data', b)
    out = []
    def walk(x):
        if isinstance(x, dict):
            if f'group_{len(defs)-1}' in x: out.append(x)
            for v in x.values():
                if isinstance(v, dict): walk(v)
    walk(d)
    return out

def gm(v, k): return v.get(MET[k], 0) or 0

FBMD = {'Facebook\\Ads': {"clickhouse_key": "meta_ad_ad_id", "key": "meta_ad_ad_id", "model_key": "facebook_id", "clickhouse_model_key": None, "type": "column"},
        'Facebook\\AdAccounts': {"clickhouse_key": "meta_ad_account_id", "key": "meta_ad_account_id", "model_key": "facebook_id", "clickhouse_model_key": None, "type": "column"}}
FB_ERR = [0]
def fbtable(tb, since, until, min_spend, metrics, max_pages=40, ev=False, search=''):
    rows = []
    for page in range(1, max_pages + 1):
        b = {'request': {tb: {'table': tb, 'page': page, 'limit': 100, 'search': search, 'sort_key': 'spend', 'sort_direction': 'desc',
             'analytics_position': 1, 'filters': [], 'dates': [f'{since} 00:00:00', f'{until} 23:59:59', 'Europe/Kiev'],
             'hide_empty_metrics': True, 'show_empty_fields': False, 'hide_bots': True, 'unwrap_tree': False, 'hide_trash': True,
             'event_time_attribution': ev, 'back_fix_attribution': False, 'metric_filters': [], 'metric_definition': FBMD[tb],
             'metric_definitions': [], 'meta_spend_attribution_engine_level': 'campaign', 'metrics': metrics}}}
        _t = time.time(); d = aio('tables/data', b)
        if time.time() - _t > 30: log('slow page', tb, page, f'{time.time() - _t:.0f}s')
        if tb not in d: log('fbtable error', tb, json.dumps(d)[:200]); FB_ERR[0] += 1; break
        r = d[tb]['response']; rows += r['rows']
        if not r.get('next') or not r['rows'] or min((x.get('spend') or 0) for x in r['rows']) < min_spend: break
    return rows

def mv(x, k):
    v = x.get('metric_' + MET[k], 0)
    return (v.get('value') if isinstance(v, dict) else v) or 0

# ---------------- helpers ----------------
def factor(dest, age):
    fk = (DM.get(dest) or ['', ''])[1]
    if not fk: return 1.0
    b = 0 if age <= 2 else 1 if age <= 7 else 2 if age <= 14 else 3
    return FAC[fk][b]

def pois_le(k, e):
    if e <= 0: return 1.0
    return sum(math.exp(-e) * e ** i / math.factorial(i) for i in range(int(k) + 1))

def money(x):
    x = x or 0
    if x < 0: return '−' + money(-x)
    return f"${x/1000:.1f}k".replace('.', ',') if abs(x) >= 10000 else f"${x:,.0f}".replace(',', ' ')
def pct(x): return f"{x:+.0f}%"
def esc(s): return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def roi(rev, ms): return (rev - ms) / ms * 100 if ms else 0
def kyiv(ts):
    try: return dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone(KYIV)
    except Exception: return None

# ---------------- state ----------------
TAG = 'MAS1:'; TAG2 = 'MAS2:'
HEAD = '🧠 Памʼять алертингу AIO (службове — не видаляй і не відкріплюй)\n'
class StateUnreadable(Exception): pass

def get_state(tries=4):
    for i in range(tries):
        try: return _get_state()
        except StateUnreadable:
            if i == tries - 1: raise
            time.sleep(15 * (i + 1))

def _get_state():
    """pinned message holds MAS2:{"fid","doc"} -> state JSON file in chat (or legacy MAS1:<json>)"""
    r = tg('getChat', chat_id=CFG['head_chat'])
    pm = (r.get('result') or {}).get('pinned_message') or {}
    t = pm.get('text') or ''; mid = pm.get('message_id')
    try:
        if TAG2 in t:
            ptr = json.loads(t.split(TAG2, 1)[1])
            fp = tg('getFile', file_id=ptr['fid'])['result']['file_path']
            st = json.loads(http(f"https://api.telegram.org/file/bot{CFG['tg_token']}/{fp}", timeout=60))
            st['_doc'] = ptr.get('doc'); return st, mid
        if TAG in t: return json.loads(t.split(TAG, 1)[1]), mid
    except Exception as e:
        log('state read error', e)
        raise StateUnreadable(str(e))
    return {}, mid

def pinned_ptr():
    """pinned MAS2 pointer in head chat: {"fid","doc","srv":{"fid","doc"}}"""
    r = tg('getChat', chat_id=CFG['head_chat'])
    pm = (r.get('result') or {}).get('pinned_message') or {}
    t = pm.get('text') or ''
    try: return (json.loads(t.split(TAG2, 1)[1]) if TAG2 in t else {}), pm.get('message_id')
    except Exception: return {}, pm.get('message_id')

def read_doc(fid):
    fp = tg('getFile', file_id=fid)['result']['file_path']
    return json.loads(http(f"https://api.telegram.org/file/bot{CFG['tg_token']}/{fp}", timeout=60))

def srv_state():
    """state of the always-on bot server (chats, questions log, heartbeat); None = exists but could not be read"""
    for i in range(3):
        try:
            p, _ = pinned_ptr()
            return read_doc(p['srv']['fid']) if p.get('srv') else {}
        except Exception as e:
            log('srv state read error', e); time.sleep(10 * (i + 1))
    return None

def srv_alive(st2):
    try: return (NOW - dt.datetime.fromisoformat(st2['alive'])).total_seconds() < 1800     # heartbeat every 10 min
    except Exception: return False

def put_doc(fn, name, caption, old_doc=None):
    """upload a state file into the head chat: replace the old message's document in place (no new message, no
    notification); send a new message only when there is nothing to edit. Returns {'fid','doc'} or None."""
    import subprocess
    for _try in range(3):
        res = _put_doc(fn, name, caption, old_doc)
        if res: return res
        time.sleep(5)
    return None

def _put_doc(fn, name, caption, old_doc=None):
    import subprocess
    if old_doc:
        r = subprocess.run(['curl', '-sS', '-m', '60', f"https://api.telegram.org/bot{CFG['tg_token']}/editMessageMedia", '-F', f"chat_id={CFG['head_chat']}",
                            '-F', f"message_id={old_doc}", '--form-string', 'media=' + json.dumps({'type': 'document', 'media': 'attach://f', 'caption': caption}),
                            '-F', f'f=@{fn};filename={name}'], capture_output=True)
        try: d = json.loads(r.stdout or b'{}')
        except Exception: d = {}
        if d.get('ok'): return {'fid': d['result']['document']['file_id'], 'doc': old_doc}
        log('edit doc failed', (r.stdout or b'')[:160])
    r = subprocess.run(['curl', '-sS', '-m', '60', f"https://api.telegram.org/bot{CFG['tg_token']}/sendDocument", '-F', f"chat_id={CFG['head_chat']}",
                        '-F', f'document=@{fn};filename={name}', '--form-string', f'caption={caption}', '-F', 'disable_notification=true'], capture_output=True)
    try: d = json.loads(r.stdout or b'{}')
    except Exception: d = {}
    if not d.get('ok'): log('doc upload failed', (r.stdout or b'')[:160]); return None
    if old_doc: tg('deleteMessage', chat_id=CFG['head_chat'], message_id=old_doc)
    return {'fid': d['result']['document']['file_id'], 'doc': d['result']['message_id']}

def set_state(st, mid):
    import tempfile, os
    old_doc = st.pop('_doc', None)
    s = json.dumps(st, ensure_ascii=False, separators=(',', ':'))
    if DRY: log('STATE', len(s), s[:400]); return
    fn = os.path.join(tempfile.gettempdir(), 'aio_state.json'); open(fn, 'w').write(s)
    pd = put_doc(fn, 'aio_state.json', '🧠 службовий файл памʼяті алертингу (оновлюється сам)', old_doc)
    if not pd: log('STATE SAVE FAILED'); return
    cur, _m = pinned_ptr()
    if cur.get('srv'): pd['srv'] = cur['srv']          # keep the bot server's pointer
    ptr = json.dumps(pd)
    txt = HEAD + TAG2 + ptr
    ok = False
    if mid:
        e = tg('editMessageText', chat_id=CFG['head_chat'], message_id=mid, text=txt)
        ok = e.get('ok') or 'not modified' in json.dumps(e)
    if not ok:
        m = tg('sendMessage', chat_id=CFG['head_chat'], text=txt, disable_notification='true')
        if m.get('ok'): tg('pinChatMessage', chat_id=CFG['head_chat'], message_id=m['result']['message_id'], disable_notification='true')

OUT = []   # (chat, text)
PM_W = []     # chats of the project manager (discipline digest)
DES_W = {}    # designer code (D1…) -> chat
MENT_W = {}   # mentor chat -> set of buyer names (coach / team lead get copies of their buyers' alerts)
import creo_tags as CT
CT.DESIGNERS.update({v['code']: v.get('name') for v in CFG.get('watchers', {}).values() if v.get('role') == 'designer' and v.get('code')})
CREO_W = []   # chats of creative watchers (designers' team lead), from the bot server state
CREO_KINDS = ('⚡', '🚷', '📈', '🧪')
def copy_creo(name, text):
    """creative-related alerts for the design team lead: queued, sent as a digest at 13:00 and 19:00"""
    if not text.startswith(CREO_KINDS) or not CREO_W: return
    S.setdefault('creo_q', []).append({'t': f"{LNOW:%H:%M}", 'n': name, 'x': text[:1500]})

def creo_digest():
    q = S.get('creo_q') or []
    slot = 13 if 13 <= LNOW.hour < 19 else 19 if LNOW.hour >= 19 else None
    if not q or slot is None or not CREO_W or not once(f"creodig:{TODAY}:{slot}"): return
    kinds = {}
    for e in q:
        first = re.sub(r'<[^>]+>', '', e['x'].split('\n')[0]); first = re.sub(r'\s*(\(\d+\)|:\s*\d+)\s*$', '', first.split(' · ')[0].strip())
        kinds.setdefault(first, []).append(e)
    out = [f"🎨 <b>Креативи: зведення за {'ранок' if slot == 13 else 'день'}</b> · {len(q)} сигналів\n"]
    for kd, lst in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
        out.append(f"<b>{esc(kd)}</b> — {len(lst)}")
        det = []
        for e in lst[:12]:
            lines = [re.sub(r'<[^>]+>', '', l).strip() for l in e['x'].split('\n')[1:4] if l.strip()]
            det.append(f"• <b>{esc(e['n'])}</b> <i>{e['t']}</i>: " + esc(' · '.join(lines))[:220])
        if len(lst) > 12: det.append(f"…ще {len(lst) - 12}")
        out.append("<blockquote expandable>" + '\n'.join(det) + "</blockquote>")
        out.append('')
    txt = '\n'.join(out); chunks = []
    while txt:
        cut = txt.rfind('\n', 0, 3800) if len(txt) > 3800 else len(txt)
        chunks.append(txt[:cut]); txt = txt[cut:].lstrip('\n')
    for c in CREO_W:
        for ch in chunks: OUT.append((c, ch))
    S['creo_q'] = []

def weekly_tips():
    """Monday 11:00+: short reminder to buyers what they can ask the bot"""
    if LNOW.weekday() != 0 or LNOW.hour < 11 or not once(f"tips:{TODAY.isocalendar()[1]}"): return
    txt = ("💡 <b>Нагадування: що можна спитати в бота</b>\n\n"
           "Пиши своїми словами — відповідає AI-Андрій на твоїх цифрах:\n"
           "• «чому я в мінусі вчора?»\n• «як мій approve на US проти команди?»\n• «яка PWA краще конвертить на FR?»\n"
           "• «порівняй мої два останні тижні»\n• «що запустити далі на DE?»\n\nАбо тисни ☰ Меню — там готові кнопки.")
    for n in BUY:
        for c in buyer_chats(n): OUT.append((c, txt))
def buyer_chats(name):
    c = (S.get('chats') or {}).get(name) or BUY.get(name, {}).get('chat')
    if not c: return []
    return live_chats([str(x) for x in (c if isinstance(c, list) else [c])], (globals().get('SRV') or {}).get('blocked') or {})

def live_chats(chats, extra_blocked=None):
    """21.12: skip a chat that blocked the bot (in the last 7 days) when the buyer has another working chat; retried after 7 days"""
    cut = str(TODAY - dt.timedelta(days=7)); bl = set()
    for src in (S.get('blocked') or {}, extra_blocked or {}):
        for c, v in src.items():
            d = v.get('d') if isinstance(v, dict) else v
            if (d or '') >= cut: bl.add(str(c))
    ok = [c for c in chats if str(c) not in bl]
    return ok or chats

def send_to_buyer(name, text):
    copy_creo(name, text)
    chats = buyer_chats(name)
    for c in chats: OUT.append((c, text))
    for mc, bs in MENT_W.items():
        if name in bs and mc not in chats:
            OUT.append((mc, f"👁 <i>{esc(name)}</i>" + ('' if chats else ' <i>(ще не натиснув Start)</i>') + "\n" + text))
    if name.lower() in NEWB:
        NEWQ.append((name, bool(chats), text))           # copies to heads go as one digest per run
        return
    if chats: return
    if BUY.get(name, {}).get('fwd'):
        OUT.append((CFG['head_chat'], f"<i>для {esc(name)} (ще не натиснув Start у боті)</i>\n" + text)); return
    und = S.setdefault('und', {})
    if und.get('d') != str(TODAY):
        S['und_prev'] = {k: v for k, v in und.items() if k != 'd'}; und.clear(); und['d'] = str(TODAY)
    und[name] = und.get(name, 0) + 1

def datetime_now_hour(): return dt.datetime.now(KYIV).hour

def split_html(text, lim=3900):
    """split a Telegram HTML message on line breaks without cutting a <blockquote> in two"""
    parts, cur, open_tag = [], '', None
    for line in text.split('\n'):
        if len(cur) + len(line) > lim and cur:
            if open_tag: cur += '</blockquote>'
            parts.append(cur); cur = open_tag or ''
            if open_tag: cur += ''
        cur += ('\n' if cur and not cur.endswith('>') else ('\n' if cur and not (open_tag and cur == open_tag) else '')) + line
        m_ = re.findall(r'<blockquote[^>]*>|</blockquote>', line)
        for t in m_: open_tag = None if t == '</blockquote>' else t
    if cur: parts.append(cur)
    return parts or ['']

NEWQ = []
def newb_digest():
    if not NEWQ: return
    by = {}
    for n, ok, t in NEWQ: by.setdefault((n, ok), []).append(t)
    parts = [f"👶 <b>Новачки · алерти за перевірку {LNOW:%H:%M}</b> ({len(NEWQ)})"]
    for (n, ok), ts in by.items():
        parts.append(f"\n<b>{esc(n)}</b> · {len(ts)}" + ('' if ok else ' <i>(ще не натиснув Start)</i>'))
        parts.append("<blockquote expandable>" + '\n\n'.join(t.replace('<blockquote expandable>', '').replace('<blockquote>', '').replace('</blockquote>', '') for t in ts) + "</blockquote>")
    txt = '\n'.join(parts)
    for h in HEADS: OUT.append((h, txt))
    NEWQ.clear()

def send_head(text):
    for h in HEADS: OUT.append((h, text))

def alog(kind, n, k, **kw):
    """compact history of decisions for later quality analysis (14 days)"""
    L = S.setdefault('alog', [])
    L.append({'d': str(TODAY), 'h': LNOW.hour, 'kind': kind, 'n': n, 'k': (k or '')[:60], **{a: (round(b, 2) if isinstance(b, float) else b) for a, b in kw.items()}})
    cut = str(TODAY - dt.timedelta(days=14)); S['alog'] = [x for x in L if x['d'] >= cut][-1500:]

def note_blocked(chat, resp):
    """bot blocked / deleted by the user: remember and tell the head once a day"""
    desc = (resp.get('description') or '').lower()
    if resp.get('error_code') != 403 and 'chat not found' not in desc: return
    who = next((b for b, cs in (S.get('chats') or {}).items() for c in (cs if isinstance(cs, list) else [cs]) if str(c) == str(chat)), None)
    bl = S.setdefault('blocked', {})
    new = str(chat) not in bl
    bl[str(chat)] = {'n': who, 'd': str(TODAY), 'why': desc[:60]}
    if who and new and once(f"blocked:{chat}"):
        for h in HEADS:
            tg('sendMessage', chat_id=h, text=f"🚫 <b>{esc(who)}</b> заблокував або видалив бота — алерти йому не доходять. Попроси відкрити @AlertFB4_bot і натиснути Start.", parse_mode='HTML')

def flush():
    stats = S.setdefault('stats', {}).setdefault(str(TODAY), {})
    for chat, text in OUT:
        kind = re.sub(r'<[^>]+>', '', text.split('\n')[0])
        kind = re.sub(r'новачок \S+.*|·.*$', '', kind).strip()[:40] or '?'
        if str(chat) in HEADS and '👶' not in text[:3]: kind = 'HEAD ' + kind
        stats[kind] = stats.get(kind, 0) + 1
    cut = str(TODAY - dt.timedelta(days=14)); S['stats'] = {d: v for d, v in S['stats'].items() if d >= cut}
    for chat, text in OUT:
        if DRY: log('---- TO', chat, '\n' + text); continue
        parts = split_html(text)
        for p in parts:
            rm = S.setdefault('kbrm', [])
            mk = None
            if str(chat) not in rm: mk = KB_RM; rm.append(str(chat))
            r = tg('sendMessage', chat_id=chat, text=p, parse_mode='HTML', disable_web_page_preview='true', reply_markup=mk)
            if not r.get('ok') and r.get('error_code') == 403: note_blocked(chat, r); break
            if not r.get('ok'):
                tg('sendMessage', chat_id=chat, text=re.sub(r'<[^>]+>', '', p), disable_web_page_preview='true')
            time.sleep(0.4)

def once(key):
    sent = S.setdefault('sent', {})
    if key in sent: return False
    sent[key] = str(TODAY); return True

# ---------------- buyer chat discovery ----------------
def match_buyer(username, fullname):
    man = {k.lower().lstrip('@'): v for k, v in CFG.get('manual_chats', {}).items()}
    if username and username.lower() in man: return man[username.lower()]
    handles = {(v.get('tg') or '').lstrip('@').lower(): n for n, v in BUY.items() if v.get('tg')}
    if username and username.lower() in handles: return handles[username.lower()]
    segs = [p.strip().lower() for p in re.split(r'[|/]', fullname or '') if p.strip()]
    names = {n.lower(): n for n in BUY}
    for sgm in segs:
        if sgm in names: return names[sgm]
    words = set(re.split(r'[\s|/()\[\],.]+', (fullname or '').lower()))
    hits = [n for ln, n in names.items() if ' ' not in ln and len(ln) >= 3 and ln in words]
    return hits[0] if len(hits) == 1 else None

def discover_chats(upd):
    chats = S.setdefault('chats', {}); unm = S.setdefault('unmatched', {})
    for k, v in list(chats.items()):
        if not isinstance(v, list): chats[k] = [v]
    known = {str(x) for v in chats.values() for x in v} | set(HEADS)
    for u in upd:
        m = u.get('message') or {}
        fr = m.get('from') or {}; ch = m.get('chat') or {}
        if ch.get('type') != 'private' or fr.get('is_bot') or str(ch.get('id')) == str(CFG['head_chat']): continue
        if str(ch['id']) in known: continue
        full = ' '.join(x for x in [fr.get('first_name'), fr.get('last_name')] if x)
        n = match_buyer(fr.get('username'), full)
        if n:
            chats.setdefault(n, []).append(ch['id']); known.add(str(ch['id'])); unm.pop(str(ch['id']), None)
            send_head(f"✅ <b>{esc(n)}</b> підключився до бота (@{esc(fr.get('username') or '—')}, «{esc(full)}») — далі алерти йому йдуть напряму")
            OUT.append((ch['id'], f"✅ Привіт, {esc(n)}! Тепер сюди приходитимуть алерти по твоїх кампаніях в AIO."))
        elif str(ch['id']) not in unm:
            unm[str(ch['id'])] = f"@{fr.get('username') or '—'} «{full}»"
            send_head(f"❓ Боту написав <b>{esc(full)}</b> (@{esc(fr.get('username') or '—')}), але я не можу зіставити його з баєром в AIO. Напиши мені в Claude, хто це.")

# ---------------- break-even (daily) ----------------
def geo_of(name):
    for t in re.split(r'[|\s+·/_-]+', (name or '').upper()):
        t = re.sub(r'\d+', '', t.strip())
        if t in GEOS: return 'GB' if t == 'UK' else ('ENG' if t in ('EN', 'ENG') else t)
    return None

def compute_be():
    """per buyer (and buyer × geo): break-even CPL (EPL with late arrivals), CPA, approve; clicks D-10..D-4"""
    a, b = TODAY - dt.timedelta(days=10), TODAY - dt.timedelta(days=4)
    L = pivot(str(a), str(b), False, ['campaign_owner_uuid', 'campaign_uuid', 'destination_uuids[1]', 'created_at_day'])
    names = campaign_names()
    agg, aggg = {}, {}
    for v in L:
        n = OW.get(v['group_0'])
        if n not in BUY: continue
        age = (TODAY - dt.date.fromisoformat(v['group_3'])).days
        gg = geo_of(names.get(v['group_1'], ''))
        for x in [agg.setdefault(n, [0, 0, 0, 0])] + ([aggg.setdefault(n, {}).setdefault(gg, [0, 0, 0, 0])] if gg else []):
            x[0] += gm(v, 'ms'); x[1] += gm(v, 'r'); x[2] += gm(v, 'p'); x[3] += gm(v, 'rev') * factor(v['group_2'], age)
    be, beg = {}, {}
    for n, x in agg.items():
        if x[1] >= 50 and x[2] >= 5: be[n] = [round(x[3] / x[1], 2), round(x[0] / x[2], 1), round(x[2] / x[1], 4)]
    for n, gs in aggg.items():
        for gg, x in gs.items():
            if x[1] >= 50 and x[2] >= 8: beg.setdefault(n, {})[gg] = [round(x[3] / x[1], 2), round(x[0] / x[2], 1), round(x[2] / x[1], 4)]
    return be, beg

def compute_be_co():
    """team-wide break-even CPL (EPL with late arrivals) per country × offer, clicks D-10..D-4; fallback per offer"""
    a, b = TODAY - dt.timedelta(days=10), TODAY - dt.timedelta(days=4)
    L = pivot(str(a), str(b), False, ['location_country_code', 'destination_uuids[1]', 'created_at_day'])
    co, od = {}, {}
    for v in L:
        if v['group_1'] not in DM or DM[v['group_1']][0] == 'IGN': continue
        age = (TODAY - dt.date.fromisoformat(v['group_2'])).days
        rv = gm(v, 'rev') * factor(v['group_1'], age); rg = gm(v, 'r')
        for x in (co.setdefault(f"{cc_norm(v['group_0'])}|{v['group_1']}", [0, 0]), od.setdefault(v['group_1'], [0, 0])): x[0] += rv; x[1] += rg
    return ({k: round(x[0] / x[1], 2) for k, x in co.items() if x[1] >= 40}, {k: round(x[0] / x[1], 2) for k, x in od.items() if x[1] >= 40})

MIX = {}   # buyer -> [(country, dest, regs today)]
def load_mix():
    for v in pivot(str(TODAY), str(TODAY), False, ['campaign_owner_uuid', 'location_country_code', 'destination_uuids[1]']):
        n = OW.get(v['group_0'])
        if n in BUY and gm(v, 'r') and v['group_2'] in DM and DM[v['group_2']][0] != 'IGN':
            MIX.setdefault(n, []).append((cc_norm(v['group_1']), v['group_2'], gm(v, 'r')))

def be_for(n, camp_name):
    gg = geo_of(camp_name)
    co, od = S.get('beco') or {}, S.get('bed') or {}
    if MIX.get(n) and (co or od):
        rows = [x for x in MIX[n] if not gg or geo_match(x[0], gg)]
        w = sum(x[2] for x in rows if f"{x[0]}|{x[1]}" in co or x[1] in od)
        if w >= 15:
            epl = sum(x[2] * co.get(f"{x[0]}|{x[1]}", od.get(x[1], 0)) for x in rows if f"{x[0]}|{x[1]}" in co or x[1] in od) / w
            old = ((S.get('beg') or {}).get(n, {}).get(gg) if gg else None) or (S.get('be') or {}).get(n) or [0, 0, 0.06]
            return [round(epl, 2), old[1] or round(epl / max(old[2] or 0.06, 0.01), 1), old[2] or 0.06], gg
    g = (S.get('beg') or {}).get(n, {}).get(gg) if gg else None
    if g: return g, gg
    return (S.get('be') or {}).get(n), None

# ---------------- HOURLY: packs today ----------------
def hourly_packs(ads, ads2=()):
    S['drain_pend'] = {k: v for k, v in (S.get('drain_pend') or {}).items() if v.get('d') == str(TODAY)}
    Y = {}                                                # yesterday per pack (ads2 = yesterday+today minus today)
    for x in list(ads2) + [dict(x, _neg=1) for x in ads]:
        n = (x.get('owner') or {}).get('name'); k = ((x.get('facebook_adset') or {}).get('name') or '?').strip()
        s_ = -1 if x.get('_neg') else 1; y = Y.setdefault((n, k), [0, 0])
        y[0] += s_ * (x.get('spend') or 0); y[1] += s_ * mv(x, 'rev')
    by = {}
    for x in ads:
        n = (x.get('owner') or {}).get('name')
        if n not in BUY: continue
        k = ((x.get('facebook_adset') or {}).get('name') or '?').strip()
        camp = ((x.get('facebook_campaign') or {}).get('name') or '')
        d = by.setdefault(n, {}).setdefault(k, {'ms': 0, 'r': 0, 'p': 0, 'rev': 0, 'camp': camp, 'ads': {}})
        ms = x.get('spend') or 0
        d['ms'] += ms; d['r'] += mv(x, 'r'); d['p'] += mv(x, 'p'); d['rev'] += mv(x, 'rev')
        an = ((x.get('_identity') or {}).get('name') or '?')
        a = d['ads'].setdefault(an, [0, 0, 0, 0]); a[0] += ms; a[1] += mv(x, 'r'); a[2] += mv(x, 'p'); a[3] += mv(x, 'rev')
    for n, packs in by.items():
        T = [sum(d[k] for d in packs.values()) for k in ('ms', 'r', 'p', 'rev')]
        if not T[1]: continue
        for k, d in sorted(packs.items(), key=lambda kv: -kv[1]['ms']):
            if d['ms'] < TH['drain_ms'] or not d['r']: continue
            be, gg = be_for(n, d['camp'] + ' ' + k)
            r_now = roi(d['rev'], d['ms'])
            if r_now > TH['drain_roi']: continue
            cpl = d['ms'] / d['r']
            oth_r, oth_p = T[1] - d['r'], T[2] - d['p']
            appr_oth = oth_p / oth_r if oth_r else (be[2] if be else 0)
            exp_p = d['r'] * appr_oth; pv = pois_le(d['p'], exp_p)
            be_cpl = be[0] if be else None
            reg_roi = (d['r'] * be_cpl - d['ms']) / d['ms'] * 100 if be_cpl else None
            worst = max(d['ads'].items(), key=lambda kv: kv[1][0] - kv[1][3])
            ad_line = f"\n🎨 Найбільше зливає: креатив <b>№{esc(worst[0])}</b> — {money(worst[1][0])} · {worst[1][2]} пок." if len(d['ads']) > 1 else ''
            head = f"<i>станом на {LNOW:%H:%M}</i>\n\n📦 <code>{esc(k)}</code>\n<i>{esc(d['camp'][:60])}</i>\n\nСпенд <b>{money(d['ms'])}</b> · {d['r']} рег · CPL <b>${cpl:.2f}</b>" + (f"\n<i>беззбиткова{' ' + gg if gg else ''} ${be_cpl:.2f}</i>" if be_cpl else '') + \
                   f"\nПокупок <b>{d['p']}</b> при очікуваних ~{exp_p:.0f} <i>(approve {d['p']/d['r']*100:.1f}% проти {appr_oth*100:.1f}% у твоїх інших пачках)</i>"
            if be_cpl and cpl <= TH['be_lo'] * be_cpl and pv >= TH['pois']:
                if once(f"hold:{n}:{k}"):
                    alog('hold', n, k, ms=d['ms'], r=d['r'], p=d['p'], rev=d['rev'], cpl=cpl, be=be_cpl)
                    send_to_buyer(n, f"🟡 <b>Не вимикай — реги дешеві</b> · {esc(n)}\n{head}\n📊 ROI зараз {pct(r_now)}, але <b>за регами очікується {pct(reg_roi)}</b>\n👉 Покупки мають долетіти, перевірю ще")
            elif be_cpl and cpl >= TH['be_hi'] * be_cpl and d['ms'] >= TH['drain_ms'] and not (Y.get((n, k), [0])[0] >= 50 and Y[(n, k)][1] * CFG.get('creo_factor', 1.12) >= Y[(n, k)][0]):
                why = 'дорогі реги' if be_cpl and cpl >= TH['be_hi'] * be_cpl else 'реги не купують'
                if pv < TH['pois'] and be_cpl and cpl >= TH['be_hi'] * be_cpl: why = 'дорогі реги і мало покупок'
                # 21.12: ⚡ only when the pack is still draining at the next hourly check (2 checks in a row) — fewer cuts of packs that recover
                pend = S.setdefault('drain_pend', {}); pk = f"{n}|{k}"
                first = pend.get(pk)
                if not first or first.get('d') != str(TODAY) or (NOW - dt.datetime.fromisoformat(first['t'])).total_seconds() < 1800:
                    if not first or first.get('d') != str(TODAY): pend[pk] = {'d': str(TODAY), 't': NOW.isoformat(timespec='minutes'), 'ms': round(d['ms'])}
                    continue
                if once(f"drain:{n}:{k}"):
                    alog('drain', n, k, ms=d['ms'], r=d['r'], p=d['p'], rev=d['rev'], cpl=cpl, be=be_cpl, pv=pv)
                    S.setdefault('drains', {})[f"{n}|{k}"] = {'t': NOW.isoformat(timespec='minutes'), 'ms': round(d['ms']), 'd': str(TODAY)}
                    S.setdefault('react', []).append({'n': n, 'k': k[:60], 'd': str(TODAY), 't': NOW.isoformat(timespec='minutes'), 'ms': round(d['ms']),
                                                      'acc': d.get('acc'), 'sid': d.get('sid'), 'cid': d.get('cid')})
                    send_to_buyer(n, f"⚡ <b>Пачка зливає зараз — {why}</b> · {esc(n)}\n{head}\n📊 ROI зараз <b>{pct(r_now)}</b>" + (f" · за регами {pct(reg_roi)}" if reg_roi is not None else '') + ad_line + "\n\n👉 <b>Перевір / ріж</b>")

def hourly_stopped(ads):
    """profitable FB campaigns (last 3 days) with $0 today — once a day after 13:00"""
    if LNOW.hour < 3 or not S.get('top3'): return
    today_c = {}
    for x in ads:
        n = (x.get('owner') or {}).get('name')
        c = ((x.get('facebook_campaign') or {}).get('name') or '')
        today_c[(n, c)] = today_c.get((n, c), 0) + (x.get('spend') or 0)
    for n, lst in S['top3'].items():
        for c, ms, r in lst:
            if today_c.get((n, c), 0) < 1 and once(f"stop:{n}:{c}"):
                send_to_buyer(n, f"⏸ <b>Прибуткова кампанія не крутить сьогодні</b> · {esc(n)}\n📍 <b>{esc(c[:70])}</b>\n   останні 3 дні: {money(ms)} · ROI з дольотами <b>{pct(r)}</b>\n   сьогодні: $0 станом на {LNOW:%H:%M}\n👉 Вимкнена навмисно? Якщо ні — перевір бюджет, кабінет, оплату")

# ---------------- HOURLY: bans ----------------
def hourly_bans(accs, ads2=()):
    since = kyiv(S['lr']) if S.get('lr') else NOW.astimezone(KYIV) - dt.timedelta(hours=1, minutes=10)
    skip = set(map(str, (SRV.get('bans_sent') or [])))          # already sent by the bot server's 10-minute check
    msgs, pay = ban_messages(accs, ads2, since - dt.timedelta(minutes=5), skip, track_unsettled=True)
    if SERVER: msgs = {}                                         # the bot server sends bans every 10 min — sending here too made duplicates
    for n, (txt, ids) in msgs.items():
        S['bans_hr'] = ((S.get('bans_hr') or []) + list(ids))[-3000:]
        if n in pay: txt += f"\n\n💳 <b>Не пройшла оплата: {len(pay[n])}</b>\n" + '\n'.join(pay.pop(n)) + "\n👉 Перевір картку / погаси борг"
        send_to_buyer(n, txt)
    for n, lst in pay.items():
        send_to_buyer(n, f"💳 <b>Не пройшла оплата (Unsettled): {len(lst)}</b> · {esc(n)}\n" + '\n'.join(lst) + "\n👉 Перевір картку / погаси борг")

def ban_messages(accs, ads2, since, skip=(), track_unsettled=False):
    """{buyer: (text, [account ids])} for accounts disabled after `since` and not in `skip`; + unsettled lines (hourly only)"""
    CMP = {}                                                # ad account id -> campaign names seen (yesterday + today)
    for x in ads2:
        aid = str((x.get('facebook_ad_account') or {}).get('id') or x.get('facebook_ad_account_id') or '')
        cn = ((x.get('facebook_campaign') or {}).get('name') or '').strip()
        if aid and cn: CMP.setdefault(aid, {}); CMP[aid][cn] = CMP[aid].get(cn, 0) + (x.get('spend') or 0)
    def life(a):                                            # lifetime spend: Meta amount_spent (cents, updates with a lag) vs AIO's 2-day spend — the larger
        try: ms = float(a.get('facebook_amount_spent') or 0) / 100 if (a.get('facebook_currency') or 'USD') == 'USD' else 0
        except (TypeError, ValueError): ms = 0
        return max(ms, a.get('spend') or 0)
    byb, pay = {}, {}
    for a in accs:
        n = (a.get('owner') or {}).get('name')
        if n not in BUY: continue
        st = (a.get('status') or {}).get('status')
        t = kyiv(a.get('suspended_at') or '')
        ident = a.get('_identity') or {}
        prof = ((ident.get('social_profile') or {}).get('name')) or '?'
        if st == 'Disabled' and t and t >= since and str(ident.get('id') or a.get('facebook_id')) not in skip:
            cmp_ = sorted((CMP.get(str(ident.get('id') or a.get('facebook_id') or '')) or {}).items(), key=lambda kv: -kv[1])
            byb.setdefault(n, []).append((t, ident.get('name') or a.get('facebook_id'), (a.get('facebook_disable_reason') or {}).get('status'), life(a) or (a.get('spend') or 0), prof, [c for c, _ in cmp_], str(ident.get('id') or a.get('facebook_id'))))
        if st == 'Unsettled' and track_unsettled:
            new_buyer = n not in S.setdefault('uns', {})
            uns = S['uns'].setdefault(n, [])
            aid = str(a.get('facebook_id'))[-6:]
            if aid not in uns:
                uns.append(aid); S['uns'][n] = uns[-40:]
                if S.get('lr') and not new_buyer:
                    pay.setdefault(n, []).append(f"• <b>{esc(ident.get('name') or '')}</b> · ID <code>{esc(str(ident.get('id') or a.get('facebook_id') or ''))}</code> · профіль «{esc(prof)}» · всього витрачено {money(life(a) or a.get('spend'))}")
    msgs = {}
    for n, lst in byb.items():
        lst.sort(key=lambda z: z[0])
        profs = {}
        for x in lst: profs[x[4]] = profs.get(x[4], 0) + 1
        mass = [p for p, c in profs.items() if c >= TH['mass_ban']]
        def bl(t, nm, rs, sp, p, cm, _id=None):
            s_ = f"• <b>{esc(str(nm))}</b> · ID <code>{esc(str(_id or ''))}</code> · «{esc(p)}» · {t:%H:%M} · {esc(rs) if rs and rs != 'None' else 'причина не вказана'} · всього <b>{money(sp)}</b>"
            if cm: s_ += "\n   РК: " + ', '.join(f"<code>{esc(c[:80])}</code>" for c in cm[:3]) + (f" +{len(cm) - 3}" if len(cm) > 3 else '')
            return s_
        txt = f"🚫 <b>Бани: {len(lst)}</b> · {esc(n)} · <i>{lst[-1][0]:%H:%M}</i>"
        if mass: txt += '\n🔴 <b>Масовий бан профілю: ' + ', '.join(f"«{esc(p)}» ({profs[p]})" for p in mass) + '</b> — схоже на проблему профілю'
        txt += f"\nВсього витрачено на цих кабінетах: <b>{money(sum(x[3] for x in lst))}</b>"
        txt += "\n<blockquote expandable><b>Деталі</b>\n" + '\n'.join(bl(*x) for x in lst[:15]) + "</blockquote>"
        msgs[n] = (txt, [x[6] for x in lst])
    return msgs, pay

def hourly_nospend(ads):
    if LNOW.hour < 14 or not S.get('avg7'): return
    today = {}
    for x in ads:
        n = (x.get('owner') or {}).get('name'); today[n] = today.get(n, 0) + (x.get('spend') or 0)
    frac = LNOW.hour / 24
    act = [n for n, avg in S['avg7'].items() if n in BUY and avg >= 300]
    hit = [(n, S['avg7'][n]) for n in act if today.get(n, 0) < 0.1 * S['avg7'][n] * frac and once(f"nospend:{n}")]
    if not hit: return
    hit.sort(key=lambda x: -x[1])                    # one message for everyone instead of a push per buyer
    lines = '\n'.join(f"• {'👶 ' if n.lower() in NEWB else ''}<b>{esc(n)}</b> — {money(today.get(n, 0))} (звичайно ~{money(avg)}/день)" for n, avg in hit)
    warn = (f"\n\n⚠️ Це {len(hit)} з {len(act)} баєрів одночасно — схоже, AIO віддав неповні дані (синхронізація з Meta). Перевір в AIO, перш ніж писати баєрам."
            if len(hit) >= 5 and len(hit) >= 0.3 * len(act) else '')
    send_head(f"💤 <b>Майже не крутять сьогодні</b> ({len(hit)}), станом на {LNOW:%H:%M}\n<blockquote>{lines}</blockquote>\nБан, оплата чи вихідний?{warn}")

def stale_check(ads):
    ts = [kyiv(x.get('successfully_pulled_at') or '') for x in ads]
    ts = [t for t in ts if t]
    if not ts: return
    last = max(ts)
    if (LNOW - last).total_seconds() > TH['stale_h'] * 3600:
        k = f"stale:{LNOW:%Y%m%d}{LNOW.hour // 6}"
        if once(k): send_head(f"⚠️ <b>Дані з Meta-вкладки AIO застаріли</b>: останнє оновлення {last:%d.%m %H:%M}. Алерти по пачках можуть запізнюватися (Meta обмежує застосунок AIO).")

# ---------------- DAILY ----------------
def daily(ads_today):
    y = TODAY - dt.timedelta(days=1); w0 = TODAY - dt.timedelta(days=7); m0 = TODAY.replace(day=1)
    def chunks(a, b):                                  # pivots over long ranges fail: ≤10-day pieces
        out = []; s_ = a
        while s_ <= b:
            e_ = min(b, s_ + dt.timedelta(days=9)); out.append((s_, e_)); s_ = e_ + dt.timedelta(days=1)
        return out
    # event-time (з дольотами): today, yesterday, month-to-date
    ev = {}
    for lab, a, b in [('t', TODAY, TODAY), ('y', y, y), ('m', m0, TODAY)]:
        for a_, b_ in chunks(a, b):
            for v in pivot(str(a_), str(b_), True, ['campaign_owner_uuid']):
                x = ev.setdefault(v['group_0'], {}).setdefault(lab, [0, 0]); x[0] += gm(v, 'ms'); x[1] += gm(v, 'rev')
    # cohort (факт) by day — today / yesterday / month, plus 7 days for the attention list
    co = {}; pdays = {}
    for a_, b_ in chunks(min(w0, m0), TODAY):
        for v in pivot(str(a_), str(b_), False, ['campaign_owner_uuid', 'destination_uuids[1]', 'created_at_day']):
            d = dt.date.fromisoformat(v['group_2']); age = (TODAY - d).days; f = factor(v['group_1'], age)
            q = pdays.setdefault(v['group_0'], {}).setdefault(d, [0, 0]); q[0] += gm(v, 'ms'); q[1] += gm(v, 'rev') * f
            labs = (['t'] if d == TODAY else ['y'] if d == y else []) + (['m'] if d >= m0 else []) + (['w'] if w0 <= d <= y else [])
            for lab in labs:
                c = co.setdefault(v['group_0'], {}).setdefault(lab, [0, 0, 0, 0, 0])
                c[0] += gm(v, 'ms'); c[1] += gm(v, 'rev'); c[2] += gm(v, 'rev') * f; c[3] += gm(v, 'r'); c[4] += gm(v, 'p')
    # running ad accounts (spend > 0): yesterday from the accounts table, today from today's Meta table
    acc_y, acc_t = {}, {}
    try:
        for a in fbtable('Facebook\\AdAccounts', str(y), str(y), 1, [], max_pages=25):
            n = (a.get('owner') or {}).get('name')
            if (a.get('spend') or 0) > 0: acc_y[n] = acc_y.get(n, 0) + 1
    except Exception as e: log('acc_y', e)
    seen = set()
    for x in ads_today:
        aid = (x.get('facebook_ad_account') or {}).get('id') or x.get('facebook_ad_account_id'); n = (x.get('owner') or {}).get('name')
        if aid and (x.get('spend') or 0) > 0 and aid not in seen: seen.add(aid); acc_t[n] = acc_t.get(n, 0) + 1
    MN = ['січень', 'лютий', 'березень', 'квітень', 'травень', 'червень', 'липень', 'серпень', 'вересень', 'жовтень', 'листопад', 'грудень'][TODAY.month - 1]
    def fl(lab, c, e):                                 # "$spend · ROI fact / з дольотами"
        ms = c.get(lab, [0] * 5)[0] or e.get(lab, [0, 0])[0]
        if not ms: return None
        pr = e.get(lab, [0, 0])[1] - ms
        mark = '🟢' if pr > 0 else '🔴'
        return f"{mark} <b>{money(ms)}</b> · ROI {pct(roi(c.get(lab, [0] * 5)[1], ms))} / <b>{pct(roi(e.get(lab, [0, 0])[1], ms))}</b>"
    def report(names, title):
        U = [u for u in set(co) | set(ev) if OW.get(u, u) in names]
        te = {lab: [sum(ev.get(u, {}).get(lab, [0, 0])[i] for u in U) for i in range(2)] for lab in 'tym'}
        tc = {lab: [sum(co.get(u, {}).get(lab, [0] * 5)[i] for u in U) for i in range(5)] for lab in 'tym'}
        L = [f"📋 <b>{title}</b> · <i>{LNOW:%d.%m %H:%M}</i>", "<i>ROI: факт / з дольотами (як в AIO)</i>", "", "👥 <b>Команда</b>"]
        tl = []
        for lab, nm in [('t', 'сьогодні'), ('y', f'учора {y:%d.%m}'), ('m', f'{MN} (з {m0:%d.%m})')]:
            s_ = fl(lab, tc, te)
            if s_: tl.append(f"{nm}: {s_}")
        tl.append(f"<i>🗂 кабінетів у роботі: учора {sum(v for k, v in acc_y.items() if k in names)} · сьогодні {sum(v for k, v in acc_t.items() if k in names)}</i>")
        L.append("<blockquote>" + '\n'.join(tl) + "</blockquote>")
        rows = []
        for u in U:
            n = OW.get(u, u); c = co.get(u, {}); e = ev.get(u, {})
            mms = c.get('m', [0] * 5)[0] or e.get('m', [0, 0])[0]
            if mms < 100 and not c.get('y', [0])[0]: continue
            rows.append((mms, n, c, e))
        L += ["", "<b>Баєри</b>"]
        for _, n, c, e in sorted(rows, key=lambda x: -x[0]):
            tag = f"<b>{esc(n)}</b>"
            extra = []
            if acc_y.get(n): extra.append(f"🗂 {acc_y[n]}")
            nb = (S.get('bans24') or {}).get(n)
            if nb: extra.append(f"🚫 {nb}")
            if n in BUY and not buyer_chats(n): extra.append("⚪️ без бота")
            L.append(tag + (' · ' + ' · '.join(extra) if extra else ''))
            sy, sm = fl('y', c, e), fl('m', c, e)
            L.append("<blockquote>" + f"учора: {sy or 'витрат немає'}" + (f"\n{MN}: {sm}" if sm else '') + "</blockquote>")
        return L
    lines = report(set(OW.values()), 'Зведення')
    uuid_by_name = {v: k for k, v in OW.items()}
    und = dict(S.get('und_prev') or {})
    for k, v in (S.get('und') or {}).items():
        if k != 'd': und[k] = und.get(k, 0) + v
    if und: lines += ["", "⚪️ <b>Не підключені до бота</b> (недоставлені алерти за учора й сьогодні): " + ', '.join(f"{esc(k)} {v}" for k, v in sorted(und.items(), key=lambda x: -x[1]))]
    # 👀 attention list for head
    att = []; avg7 = {}
    for u, days in pdays.items():
        n = OW.get(u, u)
        if n not in BUY: continue
        hist = [days.get(y - dt.timedelta(days=i), [0, 0]) for i in range(0, 7)]   # y, y-1 ... y-6
        avg = sum(h[0] for h in hist) / 7; avg7[n] = round(avg)
        tag = ('👶 ' if n.lower() in NEWB else '') + f"<b>{esc(n)}</b>"
        last3 = hist[:3]
        if all(h[0] >= 150 and h[1] < h[0] for h in last3):
            att.append(f"📉 {tag}: 3 дні поспіль у мінусі (прогноз з дольотами {', '.join(pct(roi(h[1], h[0])) for h in reversed(last3))})")
        prev = [h[0] for h in hist[1:]]; pavg = sum(prev) / 6
        if pavg >= 200 and hist[0][0] < 0.2 * pavg:
            att.append(f"💤 {tag}: учора майже не крутив — {money(hist[0][0])} при звичайних ~{money(pavg)}/день")
        wk = co.get(u, {}).get('w', [0] * 5)
        if wk[0] >= 1000 and roi(wk[2], wk[0]) <= -20:
            att.append(f"🔴 {tag}: тиждень у мінусі — {money(wk[0])}, прогноз {pct(roi(wk[2], wk[0]))}")
        nb = (S.get('bans24') or {}).get(n, 0)
        if nb >= 10: att.append(f"🚫 {tag}: {nb} банів за добу")
    S['avg7'] = avg7
    if att: lines += ["", "👀 <b>На кого звернути увагу</b>"] + att
    try:
        act = activity_block(); lines += act
        if PM_W: pm_digest(pdays, uuid_by_name if 'uuid_by_name' in dir() else None, act)
    except Exception as e: log('activity', e)
    dh = data_health_line()
    if dh: lines += ["", dh]
    send_head('\n'.join(lines))
    for c in PM_W: OUT.append((c, '\n'.join(lines)))                          # PM gets the same summary
    for u, w in (CFG.get('watchers') or {}).items():                            # coach / team lead: same summary for their buyers
        if w.get('role') != 'mentor': continue
        bs = set(w.get('buyers') or []) | ({w['self']} if w.get('self') else set())
        cs = [str((SRV.get('watchers') or {}).get(u))] if (SRV.get('watchers') or {}).get(u) else buyer_chats(w.get('self'))
        try:
            ml = report(bs, f"Зведення по команді · {w.get('name') or u}")
            for c in cs: OUT.append((c, '\n'.join(ml)))
        except Exception as e: log('mentor summary', e)
    A, per = cpl_data()
    # per-buyer: FB campaigns last 3 full days
    d3a = TODAY - dt.timedelta(days=3)
    ads3 = fbtable('Facebook\\Ads', str(d3a), str(y), 20, list(MET.values()), max_pages=25)
    top3 = {}
    by_camp = {}
    for x in ads3:
        k = ((x.get('owner') or {}).get('name'), ((x.get('facebook_campaign') or {}).get('name') or '?'))
        d = by_camp.setdefault(k, {'ms': 0, 'rev': 0}); d['ms'] += x.get('spend') or 0; d['rev'] += mv(x, 'rev')
    try: CAPS = budget_capped(by_camp)
    except Exception as e: log('caps', e); CAPS = {}
    try: SEG = buyer_segments()
    except Exception as e: log('seg', e); SEG = {}
    for n in BUY:
        u = uuid_by_name.get(n); c = co.get(u, {})
        # buyer maturity factor for the last 3 days
        f3 = 1.15
        camps = {}
        for x in ads3:
            if (x.get('owner') or {}).get('name') != n: continue
            k = ((x.get('facebook_campaign') or {}).get('name') or '?')
            d = camps.setdefault(k, [0, 0, 0, 0]); d[0] += x.get('spend') or 0; d[1] += mv(x, 'r'); d[2] += mv(x, 'p'); d[3] += mv(x, 'rev')
        good, bad, hold = [], [], []
        for k, (ms, r, p, rev) in camps.items():
            ra = roi(rev * f3, ms)
            be, gg = be_for(n, k)
            if ms >= TH['scale_ms'] and p >= TH['scale_p'] and ra >= TH['scale_roi']: good.append((k, ms, r, p, ra))
            elif be and be[1] and ms >= TH['nores_cpa'] * be[1] and p <= 1: bad.append((k, ms, r, p, ra, be))
            elif be and ra < 0 and r >= 20 and ms / r <= TH['be_lo'] * be[0] and pois_le(p, r * be[2]) >= 0.1: hold.append((k, ms, r, p, ra, be))
        top3[n] = [[k, round(ms), round(ra)] for k, ms, r, p, ra in sorted(good, key=lambda g: -g[1])[:6]]
        msg = []
        if good:
            msg.append("🟢 <b>Можна масштабувати</b> (кліки за 3 дні, з дольотами)")
            msg += [f"📍 <b>{esc(k[:60])}</b>\n   {money(ms)} · {p} пок. · approve {p/max(r,1)*100:.1f}% · <b>ROI {pct(ra)}</b>" for k, ms, r, p, ra in sorted(good, key=lambda g: -g[4])[:5]]
        if hold:
            msg.append("\n🟡 <b>Не вимикай — реги дешеві, покупки доліт</b>")
            msg += [f"📍 {esc(k[:60])}\n   {money(ms)} · CPL ${ms/r:.2f} (беззбиткова ${be[0]:.2f}) · ROI зараз {pct(ra)} · за регами {pct((r*be[0]-ms)/ms*100)}" for k, ms, r, p, ra, be in sorted(hold, key=lambda g: -g[1])[:5]]
        if bad:
            msg.append("\n🔴 <b>Без результату</b>")
            msg += [f"📍 {esc(k[:60])}\n   {money(ms)} · {p} пок. (за твоїм CPA ${be[1]:.0f} очікувалось ~{ms/be[1]:.0f}) · CPL ${ms/max(r,1):.2f}" for k, ms, r, p, ra, be in sorted(bad, key=lambda g: -g[1])[:5]]
        msg += recommendations(n, A)
        if CAPS.get(n): msg += ["", "🎯 <b>Упирається в бюджет і в плюсі — можна піднімати</b>"] + CAPS[n][:5]
        msg += segment_recs(n, SEG)
        if msg: send_to_buyer(n, f"☀️ <b>Ранковий розбір · {esc(n)}</b>\n" + '\n'.join(msg))
    S['top3'] = top3
    cpl_table(A, per)
    for fn in (daily_payout_changes, lambda: weekly_reports(co)):
        try: fn()
        except Exception as e:
            import traceback; traceback.print_exc(); log('ERR daily extra', e)

def pm_digest(pdays, _u, act):
    """🧭 team discipline for the project manager: names and counts, no money"""
    y = TODAY - dt.timedelta(days=1)
    idle = []
    for u, days in pdays.items():
        n = OW.get(u, u)
        if n not in BUY or n == 'Mish': continue
        prev = [days.get(y - dt.timedelta(days=i), [0, 0])[0] for i in range(1, 7)]
        if sum(prev) / 6 >= 200 and days.get(y, [0, 0])[0] < 0.2 * sum(prev) / 6: idle.append(n)
    act7 = S.get('avg7') or {}
    notconn = [b for b in BUY if b != 'Mish' and not buyer_chats(b) and act7.get(b, 0) > 0]
    out = [f"🧭 <b>Дисципліна команди</b> · {LNOW:%d.%m}"]
    if idle: out.append("💤 Учора майже не крутили (проти звичного): " + ', '.join(esc(b) for b in idle))
    if notconn: out.append("⚪️ Не підключені до бота (алерти не доходять): " + ', '.join(esc(b) for b in sorted(notconn, key=lambda b: -act7.get(b, 0))))
    for l in act[2:]:                                   # bot activity block without money
        l = re.sub(r' \(~\$[^)]*\)', '', l); l = re.sub(r' · після ігнорованих злилося ще [^\n]*', '', l)
        out.append(l)
    out.append("\n<i>Підписані шифром креативи — у повідомленні «🏷 Креативи за тегами» о 9:30.</i>")
    for c in PM_W: OUT.append((c, '\n'.join(out)))

def activity_block():
    """bot usage, reaction to ⚡ and blocked bot — for the head (7 days)"""
    w0 = str(TODAY - dt.timedelta(days=7))
    ql = [x for x in (S.get('qlog') or []) + ((SRV.get('qlog') if 'SRV' in globals() else None) or []) if x.get('d', '') >= w0]
    last, cnt = {}, {}
    for x in ql:
        n = x.get('n')
        if n in BUY:
            cnt[n] = cnt.get(n, 0) + 1
            last[n] = max(last.get(n, ''), x['d'])
    connected = [b for b in BUY if buyer_chats(b) and b != 'Mish']
    out = ["", "📱 <b>Активність у боті</b> (7 днів)"]
    blocked = {v.get('n') for v in (S.get('blocked') or {}).values() if v.get('n')}
    if blocked: out.append("🚫 Заблокували бота: " + ', '.join(esc(b) for b in sorted(blocked)))
    top = sorted(cnt.items(), key=lambda kv: -kv[1])[:6]
    if top: out.append("💬 Найактивніші: " + ', '.join(f"{esc(b)} {c}" for b, c in top))
    sp = S.get('avg7') or {}
    fmt = lambda L: ', '.join(f"{esc(b)}" + (f" (~{money(sp[b])}/день)" if sp.get(b, 0) >= 300 else '') for b in sorted(L, key=lambda b: -sp.get(b, 0))[:15])
    never = [b for b in connected if b not in blocked and not last.get(b)]
    idle = [b for b in connected if b not in blocked and last.get(b) and last[b] <= str(TODAY - dt.timedelta(days=3))]
    if never: out.append("😶 Ще жодного разу не відкривали меню / не питали: " + fmt(never))
    if idle: out.append("😴 3+ дні нічого не відкривали: " + fmt(idle))
    R7 = [e for e in S.get('react', []) if e['d'] >= w0 and e.get('add') is not None]
    per = {}
    for e in R7:
        p = per.setdefault(e['n'], [0, 0, 0]); p[0] += 1
        if e.get('how') or e['add'] < 20: p[1] += 1          # paused / changed (Meta history) or cut spend
        else: p[2] += e['add']
    if per:
        out.append("⚡ Реакція на «пачка зливає» (спенд за 2 год після алерту &lt; $20 = відреагував):")
        for n, (a, ok, extra) in sorted(per.items(), key=lambda kv: -kv[1][2])[:10]:
            out.append(f"{'🔴' if ok / a < 0.5 else '🟢'} {esc(n)}: {a} алертів, відреагував на {ok}" + (f" · після ігнорованих злилося ще {money(extra)}" if extra >= 20 else ''))
    return out if len(out) > 2 else []

def cc_norm(cc):
    """real country of the visit (AIO location_country_code): stats per country, not per campaign pool like ENG / WW"""
    cc = (cc or '').strip().upper()
    return 'GB' if cc == 'UK' else (cc if re.fullmatch(r'[A-Z]{2}', cc) else '?')

GEO_POOLS = {'ENG': {'US', 'GB', 'CA', 'AU', 'NZ', 'IE', 'ZA'}, 'LATAM': {'MX', 'AR', 'CO', 'CL', 'BR', 'PE', 'EC', 'UY'},
             'BALKAN': {'RS', 'HR', 'BA', 'SI', 'ME', 'MK', 'AL', 'BG'}}
def geo_match(g, geo):
    if not geo or geo == 'WW': return True
    return g in GEO_POOLS[geo] if geo in GEO_POOLS else g == geo

def cpl_data():
    """buyer × geo × offer, clicks D-10..D-4, with late arrivals: {(buyer, geo, offer): [ms, regs, purch, rev_fc]}"""
    a, b = TODAY - dt.timedelta(days=10), TODAY - dt.timedelta(days=4)
    L = pivot(str(a), str(b), False, ['campaign_owner_uuid', 'campaign_uuid', 'location_country_code', 'destination_uuids[1]', 'created_at_day'])
    for v in L: v['group_2'], v['cc'] = v['group_3'], v['group_2']
    grp = {}
    for v in L: grp.setdefault((v['group_0'], v['group_1'], v['cc'], v['group_4']), []).append(v)
    A = {}
    for (o, c, cc, day), rows in grp.items():
        age = (TODAY - dt.date.fromisoformat(day)).days
        none_ms = sum(gm(v, 'ms') for v in rows if v['group_2'] not in DM)
        real = [v for v in rows if v['group_2'] in DM and DM[v['group_2']][0] != 'IGN']
        R = sum(gm(v, 'r') for v in real)
        gg = cc_norm(cc)
        if gg == '?' or not real: continue
        for v in real:
            k = (OW.get(o, o), gg, DM[v['group_2']][0]); x = A.setdefault(k, [0, 0, 0, 0])
            sh = gm(v, 'r') / R if R else 1 / len(real)
            x[0] += gm(v, 'ms') + none_ms * sh; x[1] += gm(v, 'r'); x[2] += gm(v, 'p'); x[3] += gm(v, 'rev') * factor(v['group_2'], age)
    return A, (a, b)

def team_combos(A):
    T = {}
    for (o, gg, of), x in A.items():
        t = T.setdefault((gg, of), [0, 0, 0, 0, 0])
        for i in range(4): t[i] += x[i]
        if x[0] >= 300: t[4] += 1
    return T

def recommendations(n, A):
    """morning advice for a buyer: geo × offer to scale / to try / to switch off / to watch (no payout figures)"""
    T = team_combos(A); out = []
    mine = {(gg, of): x for (o, gg, of), x in A.items() if o == n and x[0] >= 150}
    def bench(gg, of):
        t = T[(gg, of)]; return t[0] / max(t[1], 1), t[2] / max(t[1], 1)
    scale, off, watch, tryit = [], [], [], []
    for (gg, of), x in mine.items():
        r_ = roi(x[3], x[0]); cpl = x[0] / max(x[1], 1); ap = x[2] / max(x[1], 1); tc, ta = bench(gg, of)
        why = []
        if cpl > 1.2 * tc: why.append(f"реги дорожчі за команду (${cpl:.2f} проти ${tc:.2f})")
        if ap < 0.75 * ta: why.append(f"approve нижчий за команду ({ap*100:.1f}% проти {ta*100:.1f}%)")
        line = f"{gg} · {esc(of)} — {money(x[0])}, ROI {pct(r_)}, CPL ${cpl:.2f}, approve {ap*100:.1f}%"
        if r_ >= 30 and x[0] >= 300 and x[2] >= 5: scale.append((r_, line))
        elif r_ <= -25 and x[0] >= 300: off.append((r_, line + (f"\n      ↳ {'; '.join(why)}" if why else '')))
        elif r_ < 5 and x[0] >= 300 and why: watch.append((r_, line + f"\n      ↳ {'; '.join(why)}"))
    my_geos = {gg for (gg, of) in mine}
    ENGL = {'ENG', 'US', 'GB', 'CA', 'AU', 'NZ', 'IE', 'ZA', 'WW'}
    def overlap(g1, g2): return g1 == g2 or (g1 in ENGL and g2 in ENGL and ('ENG' in (g1, g2) or 'WW' in (g1, g2)))
    for (gg, of), t in T.items():
        if not mine or t[0] < 1500 or t[4] < 2: continue
        if any(o2 == of and overlap(g2, gg) for (g2, o2) in mine): continue
        r_ = roi(t[3], t[0])
        if r_ >= 20: tryit.append((r_ + (15 if gg in my_geos else 0), f"{gg} · {esc(of)} — у команди в плюсі, CPL ~${t[0]/max(t[1],1):.2f}, approve {t[2]/max(t[1],1)*100:.1f}%"))
    if scale: out += ["", "🚀 <b>Гео × офер: масштабуй</b> (7 днів дозрілих кліків)"] + ['• ' + l for _, l in sorted(scale, reverse=True)[:4]]
    if off: out += ["", "🔻 <b>Варто вимкнути або переробити</b>"] + ['• ' + l for _, l in sorted(off)[:4]]
    if watch: out += ["", "👀 <b>Зверни увагу</b>"] + ['• ' + l for _, l in sorted(watch)[:4]]
    if tryit: out += ["", "🌍 <b>Спробуй у роботу</b> (добре йде в команди, у тебе ще немає)"] + ['• ' + l for _, l in sorted(tryit, reverse=True)[:3]]
    return out

def cpl_table(A, per):
    """daily for head: CPL × approve × ROI by buyer for key geo × offer"""
    a, b = per
    combo = {}
    for (o, gg, of), x in A.items():
        if x[0] >= 300 and x[1] >= 30: combo.setdefault((gg, of), []).append((o, x))
    top = sorted([kv for kv in combo.items() if len(kv[1]) >= 2], key=lambda kv: -sum(x[0] for _, x in kv[1]))[:5]
    if not top: return
    out = [f"📊 <b>CPL × approve по баєрах</b> (кліки {a:%d.%m}–{b:%d.%m}, з дольотами до 30 днів)"]
    for (gg, of), lst in top:
        tm = sum(x[0] for _, x in lst); tr = sum(x[1] for _, x in lst); tf = sum(x[3] for _, x in lst)
        out.append(f"\n<b>{gg} · {esc(of)}</b> — команда: CPL ${tm/tr:.2f} · беззбиткова ${tf/tr:.2f} · ROI {pct(roi(tf, tm))}")
        for o, x in sorted(lst, key=lambda z: -roi(z[1][3], z[1][0]))[:7]:
            r_ = roi(x[3], x[0]); mark = ' 🏆' if r_ >= 50 else ' 🔴' if r_ <= -20 else ''
            out.append(f"{'👶 ' if o.lower() in NEWB else ''}{esc(o)} — CPL ${x[0]/x[1]:.2f} · approve {x[2]/x[1]*100:.1f}% · ROI {pct(r_)}{mark}")
    send_head('\n'.join(out))

GEOS = {'US', 'FR', 'DE', 'IT', 'JP', 'ES', 'GB', 'UK', 'CA', 'AU', 'AT', 'CH', 'MX', 'BR', 'PL', 'NL', 'BE', 'CZ', 'RO', 'IL', 'CHN', 'ENG', 'WW', 'LATAM', 'BALKAN', 'CO', 'AR', 'CL', 'PT', 'SE', 'NO', 'DK', 'FI', 'IE', 'NZ', 'ZA', 'KR', 'TR'}
def campaign_names():
    tb = 'Tracker\\Campaigns'; md = {'clickhouse_key': 'campaign_uuid', 'key': 'campaign_uuid', 'model_key': 'uuid', 'clickhouse_model_key': 'column', 'type': 'column'}
    out = {}
    for page in range(1, 25):
        b = {'request': {tb: {'table': tb, 'page': page, 'limit': 100, 'search': '', 'sort_key': '', 'sort_direction': 'asc', 'analytics_position': 1, 'filters': [],
             'dates': [f'{TODAY - dt.timedelta(days=10)} 00:00:00', f'{TODAY} 23:59:59', 'Europe/Kiev'], 'hide_empty_metrics': True, 'show_empty_fields': False,
             'hide_bots': True, 'unwrap_tree': False, 'hide_trash': True, 'event_time_attribution': False, 'back_fix_attribution': False, 'metric_filters': [],
             'metric_definition': md, 'metric_definitions': [], 'meta_spend_attribution_engine_level': 'campaign', 'metrics': [MET['ms']]}}}
        d = aio('tables/data', b)
        if tb not in d: break
        rows = d[tb]['response']['rows']
        for r in rows: out[r['uuid']] = ((r.get('_identity') or {}).get('name') or '')
        if not d[tb]['response'].get('next') or not rows: break
    return out


# ================= v6: extra alerts =================
def agg_rows(rows, keyf):
    out = {}
    for x in rows:
        n = (x.get('owner') or {}).get('name')
        if n not in BUY: continue
        k = keyf(x)
        d = out.setdefault((n, k), {'ms': 0, 'r': 0, 'p': 0, 'rev': 0, 'lp': 0, 'cl': 0, 'imp': 0, 'camp': ((x.get('facebook_campaign') or {}).get('name') or ''),
                                    'set': ((x.get('facebook_adset') or {}).get('name') or '?'), 't': x.get('facebook_created_time') or '',
                                    'acc': (x.get('facebook_ad_account') or {}).get('uuid'), 'sid': str((x.get('facebook_adset') or {}).get('id') or ''),
                                    'cid': str((x.get('facebook_campaign') or {}).get('id') or '')})
        d['ms'] += x.get('spend') or 0; d['r'] += mv(x, 'r'); d['p'] += mv(x, 'p'); d['rev'] += mv(x, 'rev'); d['lp'] += mv(x, 'lp')
        d['cl'] += x.get('inline_link_clicks') or 0; d['imp'] += x.get('impressions') or 0
        if x.get('facebook_created_time') and (not d['t'] or x['facebook_created_time'] < d['t']): d['t'] = x['facebook_created_time']
    return out

def hourly_click_novisit(ads):
    """🔗 Meta clicks are there, LP visits are not (domain / cloak / lander down)"""
    C = agg_rows(ads, lambda x: (x.get('facebook_campaign') or {}).get('name') or '?')
    byb = {}
    for (n, c), d in C.items(): byb.setdefault(n, []).append((c, d))
    for n, lst in byb.items():
        cl = sum(d['cl'] for _, d in lst if d['cl'] >= 50); lp = sum(d['lp'] for _, d in lst if d['cl'] >= 50)
        if cl < 200 or not lp: continue
        norm = lp / cl
        if norm < 0.3: continue
        for c, d in lst:
            if d['cl'] < 150: continue
            ratio = d['lp'] / d['cl']
            if ratio < 0.5 * norm and once(f"novisit:{n}:{c}"):
                send_to_buyer(n, f"🔗 <b>Клік є — візиту немає</b> · {esc(n)}\n📍 <b>{esc(c[:70])}</b>\n👆 кліків у Meta сьогодні: {d['cl']:,} · візитів на LP: {d['lp']:,} (<b>{ratio*100:.0f}%</b> проти звичних {norm*100:.0f}% у твоїх інших кампаніях)\n💸 витрачено {money(d['ms'])}\n👉 Перевір домен, клоаку, лендинг — гроші можуть іти в нікуди".replace(',', ' '))

def hourly_rejects(ads):
    """🚷 ads that got Disapproved / With Issues while spending today"""
    seen = S.setdefault('rej', {})
    seed = not S.get('rej_seeded')
    byb = {}
    for x in ads:
        n = (x.get('owner') or {}).get('name'); st = x.get('status') or ''
        if n not in BUY or not ('Disapproved' in st or 'With Issues' in st) or (x.get('spend') or 0) < 30: continue
        aid = str((x.get('_identity') or {}).get('id') or x.get('facebook_id'))[-8:]
        if aid in seen: continue
        seen[aid] = str(TODAY)
        if not seed: byb.setdefault(n, []).append(x)
    S['rej_seeded'] = True
    S['rej'] = {k: v for k, v in seen.items() if (TODAY - dt.date.fromisoformat(v)).days <= 7}
    # 21.12: ads spending ≥ rej_now ($150) today — at once; the rest — one digest at 11:00 and 18:00
    RQ = S.setdefault('rej_q', {})
    def rline(x): return f"• <code>{esc(((x.get('facebook_adset') or {}).get('name') or '?')[:40])}</code> · №{esc(((x.get('_identity') or {}).get('name') or '?')[:15])} — <i>{esc(x.get('status'))}</i> · сьогодні {money(x.get('spend'))} · {mv(x,'p')} пок."
    for n, lst in byb.items():
        big = [x for x in lst if (x.get('spend') or 0) >= TH.get('rej_now', 150)]
        RQ.setdefault(n, []).extend([[x.get('spend') or 0, rline(x)] for x in lst if x not in big])
        if big:
            lines = [rline(x) for x in sorted(big, key=lambda x: -(x.get('spend') or 0))[:12]]
            send_to_buyer(n, f"🚷 <b>Реджект / With Issues: {len(big)}</b> · {esc(n)}\n👉 <b>Якщо це топові пачки — перезалий або подай апеляцію</b>, поки не впали обсяги\n<blockquote expandable><b>Оголошення</b>\n" + '\n'.join(lines) + "</blockquote>")
    slot = max([h for h in TH.get('rej_slots', [11, 18]) if LNOW.hour >= h], default=None)
    sk = f"{TODAY}-{slot}" if slot is not None else None
    if sk and S.get('rej_slot') != sk:
        S['rej_slot'] = sk
        for n, q in list(RQ.items()):
            if not q: continue
            q.sort(key=lambda z: -z[0])
            send_to_buyer(n, f"🚷 <b>Реджект / With Issues: {len(q)}</b> · {esc(n)} · <i>зведення на {LNOW:%H:%M}</i>\n👉 Якщо серед них топові — перезалий або подай апеляцію\n<blockquote expandable><b>Оголошення</b>\n" + '\n'.join(l for _, l in q[:15]) + (f"\n… ще {len(q) - 15}" if len(q) > 15 else '') + "</blockquote>")
        S['rej_q'] = {}
    # designers: rejects of creatives signed with their code
    byd = {}
    for n, lst in byb.items():
        for x in lst:
            t = CT.parse((x.get('_identity') or {}).get('name')) or CT.parse((x.get('facebook_adset') or {}).get('name'))
            if t and t['maker'] in DES_W: byd.setdefault(t['maker'], []).append((n, x, t))
    for code, lst in byd.items():
        lines = [f"• {esc(t['code'])} · баєр {esc(n)} · №{esc(((x.get('_identity') or {}).get('name') or '?')[:15])} — <i>{esc(x.get('status'))}</i>\n   <i>{esc(CT.label(dict(t, maker=None)))}</i>" for n, x, t in lst[:12]]
        OUT.append((DES_W[code], f"🚷 <b>Твої креативи потрапили в реджект: {len(lst)}</b>\n<blockquote expandable>" + '\n'.join(lines) + "</blockquote>\n👉 Подивись, що могло не пройти політику Meta (текст, оголеність, «до/після», обіцянки), і підготуй чисту версію. Підказку можна спитати тут у AI-Андрія."))

def activities(acc_uuids, since, until=None):
    """Meta change history of ad accounts (AIO 'Show activity'): status, budget, targeting, creatives, billing; newest first"""
    tb = 'Facebook\\AdAccountActivities'; out = []; acc = [a for a in dict.fromkeys(acc_uuids) if a]
    for i in range(0, len(acc), 50):
        for page in range(1, 4):
            b = {'request': {tb: {'table': tb, 'page': page, 'limit': 1000, 'dates': [f'{since} 00:00:00', f'{until or TODAY} 23:59:59', 'Europe/Kiev'],
                 'filters': [{'key': 'facebook_ad_account_uuid', 'operator': 'in', 'value': acc[i:i + 50]}], 'analytics_position': 1,
                 'hide_empty_metrics': False, 'metric_filters': [], 'metric_definition': None, 'metric_definitions': [], 'sort_key': 'event_time',
                 'sort_direction': 'desc', 'search': ''}}}
            d = aio('tables/data', b)
            if tb not in d: log('activities error', json.dumps(d)[:200]); break
            rs = d[tb]['response']; out += rs['rows']
            if not rs.get('next') or not rs['rows']: break
    return out

STOP_EVENTS = {'update_ad_run_status', 'update_ad_set_run_status', 'update_campaign_run_status'}
def human_change(a):
    """(what, when) for a change made by a person/rule, not by Meta"""
    if (a.get('actor') or {}).get('kind') == 'meta': return None
    et = a.get('event_type') or ''; nv = (a.get('new_value') or {}).get('status') if isinstance(a.get('new_value'), dict) else None
    if et in STOP_EVENTS and nv and nv.lower() in ('inactive', 'paused', 'archived', 'deleted'): return 'вимкнув'
    if 'budget' in et: return 'змінив бюджет'
    if et in STOP_EVENTS: return 'змінив статус'
    return None

def hourly_react(ads):
    """did the buyer react to ⚡? spend added to the pack within 2–3 h after the alert (< $20 = cut / paused)"""
    P = agg_rows(ads, lambda x: ((x.get('facebook_adset') or {}).get('name') or '?').strip())
    pend = []
    for e in S.get('react', []):
        if 'add' in e: continue
        if e['d'] != str(TODAY): e['add'] = None; continue
        age = (NOW - dt.datetime.fromisoformat(e['t'])).total_seconds()
        if age < 7200: continue
        d = P.get((e['n'], e['k'])) or next((v for (n2, k2), v in P.items() if n2 == e['n'] and k2.startswith(e['k'])), None)
        e['add'] = round((d['ms'] if d else e['ms']) - e['ms'])
        pend.append(e)
    # exact reaction from the Meta change history: the buyer paused / changed the pack after the alert
    if pend:
        try:
            acts = activities([e.get('acc') for e in pend], str(TODAY))
            for e in pend:
                t0 = dt.datetime.fromisoformat(e['t'])
                for a in acts:
                    if str(a.get('adset_id') or '') != str(e.get('sid') or '-') and str(a.get('campaign_id') or '') != str(e.get('cid') or '-') \
                       and str((a.get('object') or {}).get('id') or '') not in (str(e.get('sid')), str(e.get('cid'))): continue
                    how = human_change(a)
                    if how and dt.datetime.fromisoformat(a['event_time'].replace('Z', '+00:00')) >= t0:
                        e['how'] = how; e['how_t'] = a['event_time']; break
        except Exception as ex: log('activities react', ex)
    cut = str(TODAY - dt.timedelta(days=14)); S['react'] = [e for e in S.get('react', []) if e['d'] >= cut][-1000:]

def hourly_drain_reminders(ads):
    P = agg_rows(ads, lambda x: ((x.get('facebook_adset') or {}).get('name') or '?').strip())
    dr = S.get('drains', {})
    esc_lines = []                                         # 21.12: ⚡ ignored (still spending after the alert) → one line to the head
    for key, info in list(dr.items()):
        if info.get('d') == str(TODAY) and info.get('rem') and not info.get('hd'):
            n, k = key.split('|', 1); d = P.get((n, k))
            if d and d['ms'] - info['ms'] >= TH.get('ignore_add', 50) and roi(d['rev'], d['ms']) <= TH['drain_roi'] \
               and (NOW - dt.datetime.fromisoformat(info['t'])).total_seconds() >= 3 * 3600:
                info['hd'] = 1
                esc_lines.append(f"• <b>{esc(n)}</b> · <code>{esc(k[:50])}</code> — ⚡ о {kyiv(info['t']):%H:%M}, після нього ще <b>{money(d['ms'] - info['ms'])}</b> · ROI {pct(roi(d['rev'], d['ms']))}")
        if info.get('d') != str(TODAY): dr.pop(key, None); continue
        n, k = key.split('|', 1)
        d = P.get((n, k))
        if not d or info.get('rem'): continue
        if (NOW - dt.datetime.fromisoformat(info['t'])).total_seconds() < 7200: continue
        if d['ms'] >= info['ms'] + 50 and roi(d['rev'], d['ms']) <= TH['drain_roi']:
            info['rem'] = 1
            send_to_buyer(n, f"🔁 <b>Нагадування: пачка все ще зливає</b> · {esc(n)}\n📦 <b>{esc(k)}</b>\n💸 з моменту алерту о {kyiv(info['t']):%H:%M} витрачено ще {money(d['ms'] - info['ms'])} (разом {money(d['ms'])}) · ROI {pct(roi(d['rev'], d['ms']))}\n👉 Ріж або перевір, що з нею")
    if esc_lines:
        OUT.append((str(CFG['head_chat']), f"🙈 <b>⚡ проігнорували: {len(esc_lines)}</b> <i>(після алерту й нагадування пачка далі зливає)</i>\n" + '\n'.join(esc_lines) + "\n👉 Напиши баєру або виріж сам"))

def hourly_launch_verdict(ads2):
    """🧪 verdict ~24 h after a new pack was created (packs created 24–48 h ago)"""
    P = agg_rows(ads2, lambda x: ((x.get('facebook_adset') or {}).get('name') or '?').strip())
    LV = {}
    for (n, k), d in P.items():
        t = kyiv(d['t']) if d['t'] else None
        if not t: continue
        age = (LNOW - t).total_seconds() / 3600
        if not (24 <= age < 48) or d['ms'] < 50 or not once(f"launch:{n}:{k}"): continue
        be, gg = be_for(n, d['camp'] + ' ' + k)
        cpl = d['ms'] / d['r'] if d['r'] else None
        exp_p = d['r'] * be[2] if be else 0
        pv = pois_le(d['p'], exp_p) if exp_p else 1
        r_now = roi(d['rev'], d['ms'])
        if cpl is None: v, tip = '🔴', 'жодної реги — ріж або міняй креативи'
        elif roi(d['rev'] * CFG.get('creo_factor', 1.12), d['ms']) >= 15 and d['p'] >= 3: v, tip = '🟢', 'в плюсі з урахуванням дольотів (3+ покупки) — тримай, можна масштабувати'
        elif be and cpl <= TH['be_lo'] * be[0] and pv >= 0.1: v, tip = '🟡', 'реги дешевші за беззбиткову, але покупок ще мало — рано, тримай ще день'
        elif be and cpl <= be[0]: v, tip = '🟡', 'реги не дорожчі за беззбиткову, покупок поки мало — дай ще день, дивись approve'   # 21.12: 🔴 on cheap regs were right 1 of 5
        elif (be and cpl >= 1.2 * be[0]) or pv < 0.05: v, tip = '🔴', 'дорогі реги або мало покупок — ріж або переробляй'
        else: v, tip = '🟡', 'на межі — дай ще день і дивись на CPL та approve'
        alog('launch', n, k, v=v, ms=d['ms'], r=d['r'], p=d['p'], rev=d['rev'], be=(be[0] if be else None))
        LV.setdefault(n, []).append((v, f"{v} <b>{esc(k)}</b> (створено {t:%d.%m %H:%M}) — {money(d['ms'])} · {d['r']} рег" + (f" · CPL ${cpl:.2f}" if cpl else '') + (f" (беззбиткова{' ' + gg if gg else ''} ${be[0]:.2f})" if be else '') +
                      f" · {d['p']} пок." + (f" (очік. ~{exp_p:.0f})" if exp_p else '') + f" · ROI {pct(r_now)}\n   👉 {tip}"))
    order = {'🔴': 0, '🟡': 1, '🟢': 2}
    for n, lst in LV.items():
        send_to_buyer(n, f"🧪 <b>Нові запуски: вердикт через добу ({len(lst)})</b> · {esc(n)}\n" + '\n'.join(l for _, l in sorted(lst, key=lambda z: order[z[0]])))

def hourly_cpm_spike(ads, ads2):
    T = agg_rows(ads, lambda x: ((x.get('facebook_adset') or {}).get('name') or '?').strip())
    B = agg_rows(ads2, lambda x: ((x.get('facebook_adset') or {}).get('name') or '?').strip())
    for key, t in T.items():
        b = B.get(key)
        if not b: continue
        y = {f: b[f] - t[f] for f in ('ms', 'r', 'imp', 'cl')}
        if t['imp'] < 3000 or y['imp'] < 3000 or t['r'] < 10 or y['r'] < 10: continue
        cpm_t, cpm_y = t['ms'] / t['imp'] * 1000, y['ms'] / y['imp'] * 1000
        cpl_t, cpl_y = t['ms'] / t['r'], y['ms'] / y['r']
        if cpm_t >= 1.5 * cpm_y and cpl_t >= 1.3 * cpl_y and once(f"cpm:{key[0]}:{key[1]}"):
            n, k = key
            cpc = f" · CPC ${t['ms']/t['cl']:.2f} проти ${y['ms']/y['cl']:.2f}" if t['cl'] and y['cl'] else ''
            send_to_buyer(n, f"📈 <b>Стрибок ціни показу</b> · {esc(n)}\n📦 <b>{esc(k)}</b>\nCPM ${cpm_t:.2f} сьогодні проти ${cpm_y:.2f} учора (+{(cpm_t/cpm_y-1)*100:.0f}%){cpc}\nCPL ${cpl_t:.2f} проти ${cpl_y:.2f} (+{(cpl_t/cpl_y-1)*100:.0f}%)\n👉 Аудиторія вигоріла або аукціон подорожчав: онови креативи / розшир таргет")

def hourly_balance(accs):
    for a in accs:
        n = (a.get('owner') or {}).get('name')
        if n not in BUY or (a.get('status') or {}).get('status') != 'Active' or not a.get('facebook_is_prepay_account'): continue
        try: bal = float(a.get('facebook_balance') or 0)
        except Exception: continue
        day = (a.get('spend') or 0) / 2
        if day >= 30 and bal < day and once(f"bal:{a.get('facebook_id')}"):
            send_to_buyer(n, f"💳 <b>На кабінеті закінчується баланс</b> · {esc(n)}\n📍 {esc((a.get('_identity') or {}).get('name') or '')} · ID <code>{esc(str((a.get('_identity') or {}).get('id') or a.get('facebook_id') or ''))}</code>\n💰 залишок ${bal:.2f} при витратах ~{money(day)}/день\n👉 Поповни, поки реклама не зупинилась")

def hourly_offer_stopped():
    """🛑 offer stopped converting team-wide (event time, today vs 7 days)"""
    if LNOW.hour < 10: return
    L = pivot(str(TODAY - dt.timedelta(days=7)), str(TODAY), True, ['destination_uuids[1]', 'created_at_day'])
    agg = {}
    for v in L:
        u = v['group_0']
        if u not in DM or DM[u][0] == 'IGN': continue
        a = agg.setdefault(u, [0, 0, 0, 0])
        if v['group_1'] == str(TODAY): a[2] += gm(v, 'r'); a[3] += gm(v, 'p')
        else: a[0] += gm(v, 'r'); a[1] += gm(v, 'p')
    for u, (r7, p7, rt, pt) in agg.items():
        if r7 < 200 or p7 < 20 or rt < 40: continue
        exp = rt * p7 / r7
        if (exp >= 6 and pt == 0) or (exp >= 15 and pt < 0.35 * exp):
            if once(f"offer:{u}"):
                send_head(f"🛑 <b>Офер перестав конвертити по команді</b>\n🎯 {esc(DM[u][0])}\n📝 сьогодні {rt} рег · <b>{pt} покупок</b> (за звичним співвідношенням очікувалось ~{exp:.0f})\n👉 Перевір постбек / напиши рекламодавцю — проблема не в баєрах")

def hourly_day_pace():
    """📊 15:00 — team spend pace and today's forecast vs usual"""
    if (LNOW.hour != 15 and '--pace' not in sys.argv) or not once('pace'): return
    L = pivot(str(TODAY - dt.timedelta(days=7)), str(TODAY), False, ['created_at_day', 'created_at_hour'])
    days = {}
    for v in L:
        try: h = int(str(v['group_1'])[-2:]) if not str(v['group_1']).isdigit() else int(v['group_1'])
        except Exception: continue
        if h >= 15: continue
        d = days.setdefault(v['group_0'], [0, 0]); d[0] += gm(v, 'ms'); d[1] += gm(v, 'rev')
    t = days.pop(str(TODAY), [0, 0])
    if not days or not t[0]: return
    avg = sum(d[0] for d in days.values()) / len(days); avg_rev = sum(d[1] for d in days.values()) / len(days)
    send_head(f"📊 <b>Темп дня на 15:00</b>\n💸 спенд {money(t[0])} — <b>{t[0]/avg*100:.0f}%</b> від звичного на цю годину ({money(avg)})\n💰 факт ROI сьогоднішніх кліків {pct(roi(t[1], t[0]))} (звичайно на 15:00: {pct(roi(avg_rev, avg))})")

# ---------------- daily / weekly extras ----------------
def daily_payout_changes():
    a = TODAY - dt.timedelta(days=8); y = TODAY - dt.timedelta(days=1)
    L = pivot(str(a), str(y), True, ['advertiser_uuids[1]', 'location_country_code', 'created_at_day'])
    agg = {}
    for v in L:
        k = (v['group_0'], v['group_1']); x = agg.setdefault(k, [0, 0, 0, 0])
        if v['group_2'] == str(y): x[2] += gm(v, 'rev'); x[3] += gm(v, 'p')
        else: x[0] += gm(v, 'rev'); x[1] += gm(v, 'p')
    out = []
    for (adv, cc), (r7, p7, ry, py) in agg.items():
        if p7 < 30 or py < 8 or not r7 or not ry: continue
        a7, ay = r7 / p7, ry / py
        if a7 >= 15 and ay <= 0.85 * a7: out.append((ay / a7 - 1, f"• {esc(ADV.get(adv, adv[:8]))} · {cc}: ${ay:.0f} за покупку вчора проти ${a7:.0f} за попередні 7 днів (<b>{(ay/a7-1)*100:.0f}%</b>, {py} пок.)"))
    if out: send_head("💰 <b>Схоже, змінилась ставка</b> (дохід з покупки, за часом події)\n" + '\n'.join(l for _, l in sorted(out)[:10]) + "\n👉 Уточни в рекламодавця — це б'є по ROI всієї команди")

def data_health_line():
    try:
        d = json.loads(http(f"https://app.aio.tech/api/v1/facebook/data-health?token={CFG['aio_token']}", headers={'Accept': 'application/json'}, timeout=60))
        c = d.get('cohorts', {})
        na = c.get('needs_action', {}); act = c.get('active', {})
        br = na.get('breakdown') or {}
        return f"⏱ <b>Дані Meta:</b> активних кабінетів {act.get('count')}, свіжих {round((act.get('fresh_share') or 0)*100)}% · потребують дії {na.get('count')}" + (f" ({', '.join(f'{k}: {v}' for k, v in br.items() if isinstance(v, (int, float)))})" if br else '')
    except Exception as e:
        log('data-health', e); return None

def buyer_segments(n_by_uuid=None):
    """OS and hours per buyer, clicks D-10..D-4 (cohort, buyer-level maturity 1.12)"""
    a, b = TODAY - dt.timedelta(days=10), TODAY - dt.timedelta(days=4)
    res = {}
    for dim, key in [('os', 'os_combined'), ('hour', 'created_at_hour')]:
        for v in pivot(str(a), str(b), False, ['campaign_owner_uuid', key, 'created_at_day']):
            n = OW.get(v['group_0'])
            if n not in BUY: continue
            x = res.setdefault(n, {}).setdefault(dim, {}).setdefault(str(v['group_1']), [0, 0, 0, 0])
            x[0] += gm(v, 'ms'); x[1] += gm(v, 'rev') * 1.12; x[2] += gm(v, 'r'); x[3] += gm(v, 'p')
    return res

def segment_recs(n, SEG):
    out = []; seg = SEG.get(n) or {}
    os_ = seg.get('os') or {}
    tot = [sum(x[i] for x in os_.values()) for i in range(4)]
    if tot[0] >= 500:
        r_all = roi(tot[1], tot[0])
        for k, x in sorted(os_.items(), key=lambda kv: -kv[1][0]):
            if x[0] >= 200 and x[0] / tot[0] >= 0.08 and roi(x[1], x[0]) <= -30 and roi(x[1], x[0]) < r_all - 30:
                out.append(f"📱 <b>{esc(k or 'невідомо')}</b> зливає: {money(x[0])} ({x[0]/tot[0]*100:.0f}% бюджету), ROI {pct(roi(x[1], x[0]))} при твоєму середньому {pct(r_all)} — виключи або винеси окремо")
    hrs = seg.get('hour') or {}
    def hnum(k):
        try: return int(str(k)[-2:])
        except Exception: return None
    H = {hnum(k): v for k, v in hrs.items() if hnum(k) is not None}
    th = [sum(x[i] for x in H.values()) for i in range(4)]
    if th[0] >= 700:
        best = None
        for start in range(24):
            blk = [H.get((start + i) % 24, [0, 0, 0, 0]) for i in range(4)]
            ms = sum(x[0] for x in blk); rv = sum(x[1] for x in blk)
            if ms >= 0.12 * th[0] and roi(rv, ms) <= -30 and (best is None or roi(rv, ms) < best[1]): best = (start, roi(rv, ms), ms)
        if best: out.append(f"⏰ Години <b>{best[0]:02d}:00–{(best[0]+4)%24:02d}:00</b> стабільно в мінусі: {money(best[2])} за 7 днів, ROI {pct(best[1])} — поріж бюджет у ці години")
    return (["", "🔎 <b>Сегменти</b> (7 днів дозрілих кліків)"] + out) if out else []

def budget_capped(ads3_by_camp):
    """🎯 profitable FB campaigns that hit their daily budget yesterday"""
    y = TODAY - dt.timedelta(days=1)
    out = {}
    for tb in ('Facebook\\Campaigns', 'Facebook\\AdSets'):
        if tb not in FBMD: FBMD[tb] = {"clickhouse_key": "meta_ad_campaign_id" if 'Camp' in tb else "meta_ad_adset_id", "key": "meta_ad_campaign_id" if 'Camp' in tb else "meta_ad_adset_id", "model_key": "facebook_id", "clickhouse_model_key": None, "type": "column"}
        for x in fbtable(tb, str(y), str(y), 50, [], max_pages=10):
            n = (x.get('owner') or {}).get('name')
            bud = (x.get('facebook_daily_budget') or {}).get('value')
            if n not in BUY or not bud: continue
            try: bud = float(bud)
            except Exception: continue
            sp = x.get('spend') or 0
            camp = ((x.get('_identity') or {}).get('name') or '') if 'Camp' in tb else ((x.get('facebook_campaign') or {}).get('name') or '')
            if bud > 0 and sp >= 0.95 * bud:
                r3 = ads3_by_camp.get((n, camp))
                if r3 and r3['ms'] >= 200 and roi(r3['rev'] * 1.15, r3['ms']) >= 50:
                    out.setdefault(n, []).append(f"• {esc(camp[:55])}" + ('' if 'Camp' in tb else f" / {esc(((x.get('_identity') or {}).get('name') or '')[:25])}") + f" — бюджет ${bud:.0f}, учора витрачено {money(sp)}, ROI за 3 дні {pct(roi(r3['rev']*1.15, r3['ms']))}")
    return out

def weekly_reports(co_all):
    """Monday: ranking, newbies, budget reallocation, farms"""
    if (TODAY.weekday() != 0 and '--weekly' not in sys.argv) or not once('weekly'): return
    a, y = TODAY - dt.timedelta(days=14), TODAY - dt.timedelta(days=1); mid = TODAY - dt.timedelta(days=7)
    W = {}
    for v in pivot(str(a), str(y), False, ['campaign_owner_uuid', 'destination_uuids[1]', 'created_at_day']):
        n = OW.get(v['group_0'])
        if n not in BUY: continue
        d = dt.date.fromisoformat(v['group_2']); wk = 'cur' if d >= mid else 'prev'
        x = W.setdefault(n, {}).setdefault(wk, [0, 0, 0, 0]); f = factor(v['group_1'], (TODAY - d).days)
        x[0] += gm(v, 'ms'); x[1] += gm(v, 'rev') * f; x[2] += gm(v, 'r'); x[3] += gm(v, 'p')
    rows = []
    for n, w in W.items():
        c, p = w.get('cur', [0] * 4), w.get('prev', [0] * 4)
        if c[0] < 500: continue
        rows.append((c[1] - c[0], n, c, p))
    rows.sort(reverse=True)
    lines = [f"🏆 <b>Тижневий рейтинг баєрів</b> ({mid:%d.%m}–{y:%d.%m}, прогноз з дольотами)"]
    for i, (pf, n, c, p) in enumerate(rows[:25], 1):
        gr = f" · спенд {pct((c[0]/p[0]-1)*100)} до мин. тижня" if p[0] >= 300 else ''
        lines.append(f"{i}. {'👶 ' if n.lower() in NEWB else ''}<b>{esc(n)}</b> — профіт {money(pf)} · ROI {pct(roi(c[1], c[0]))} · {money(c[0])}{gr}")
    send_head('\n'.join(lines))
    # newbies
    nb = [f"<b>{esc(n)}</b>: {money(c[0])} · ROI {pct(roi(c[1], c[0]))} (мин. тиждень {pct(roi(p[1], p[0])) if p[0] else '—'}) · CPL ${c[0]/max(c[2],1):.2f} · approve {c[3]/max(c[2],1)*100:.1f}%"
          for pf, n, c, p in rows if n.lower() in NEWB]
    tc = [sum(r[2][i] for r in rows) for i in range(4)]
    if nb: send_head(f"👶 <b>Новачки за тиждень</b> (команда: CPL ${tc[0]/max(tc[2],1):.2f} · approve {tc[3]/max(tc[2],1)*100:.1f}% · ROI {pct(roi(tc[1], tc[0]))})\n" + '\n'.join(nb))
    # budget reallocation
    A, _ = cpl_data(); T = team_combos(A); tot = sum(t[0] for t in T.values()) or 1
    under = sorted([(roi(t[3], t[0]), g, o, t) for (g, o), t in T.items() if t[0] >= 800 and roi(t[3], t[0]) >= 30 and t[0] / tot < 0.05], reverse=True)[:5]
    over = sorted([(roi(t[3], t[0]), g, o, t) for (g, o), t in T.items() if t[0] >= 3000 and roi(t[3], t[0]) <= -15])[:5]
    if under or over:
        msg = ["⚖️ <b>Куди перекинути бюджет</b> (кліки D-10…D-4)"]
        if under: msg += ["🔼 <b>Недовкладаємо</b> (високий ROI, мала частка бюджету):"] + [f"• {g} · {esc(o)} — ROI {pct(r)}, {money(t[0])} ({t[0]/tot*100:.1f}% бюджету)" for r, g, o, t in under]
        if over: msg += ["🔽 <b>Перевкладаємо</b> (великий бюджет у мінусі):"] + [f"• {g} · {esc(o)} — ROI {pct(r)}, {money(t[0])}" for r, g, o, t in over]
        send_head('\n'.join(msg))
    # farms / profiles
    accs7 = fbtable('Facebook\\AdAccounts', str(mid), str(y), 1, [], max_pages=25)
    P = {}
    for x in accs7:
        prof = (((x.get('_identity') or {}).get('social_profile') or {}).get('name')) or '?'
        p = P.setdefault(prof, [0, 0, 0, set()]); p[0] += 1; p[2] += x.get('spend') or 0
        if (x.get('status') or {}).get('status') == 'Disabled': p[1] += 1
        o = (x.get('owner') or {}).get('name')
        if o: p[3].add(o)
    bad = sorted([(b / c, prof, c, b, sp, own) for prof, (c, b, sp, own) in P.items() if c >= 5 and b / c >= 0.5], key=lambda z: (-z[3], -z[0]))[:10]
    if bad: send_head("🏦 <b>Профілі з найвищим бан-рейтом</b> (кабінети з витратами за тиждень)\n" + '\n'.join(f"• «{esc(prof)}» — забанено {b} з {c} ({r*100:.0f}%) · {money(sp)} · {esc(', '.join(sorted(own))[:40])}" for r, prof, c, b, sp, own in bad))


# ================= v7: buyer Q&A (answered by the hourly run) =================
QBTN = {'📊 Моя статистика': 'stat', '📉 Чому я в мінусі': 'minus', '🏆 Топ офери': 'offers', '🌍 Топ гео': 'geo',
        '🖼 Мої креативи': 'creos', '🔥 Що зливає зараз': 'now', '💡 Що запустити / вимкнути': 'launch',
        '⚖️ Беззбиткова CPL': 'be', '🏦 Мої кабінети': 'accs', '🆚 Порівняй з кращим': 'vs', '📈 Скільки ще влити': 'scale',
        '📍 Плейсменти': 'place', '🔎 Пачка за назвою': 'packhelp', '🧩 PWA': 'pwa', '🌍 Офери на гео': 'geooff', '🆚 Я vs команда по гео': 'meteam'}
MENU_ROWS = [['📊 Моя статистика', '📉 Чому я в мінусі'], ['🏆 Топ офери', '🌍 Топ гео'], ['🖼 Мої креативи', '🔥 Що зливає зараз'],
             ['💡 Що запустити / вимкнути', '⚖️ Беззбиткова CPL'], ['🆚 Порівняй з кращим', '📈 Скільки ще влити'],
             ['🌍 Офери на гео', '🆚 Я vs команда по гео'], ['📍 Плейсменти', '🔎 Пачка за назвою'], ['🧩 PWA', '🏦 Мої кабінети']]
QCMD = {'stat': 'stat', 'minus': 'minus', 'offers': 'offers', 'geo': 'geo', 'creos': 'creos', 'now': 'now', 'launch': 'launch',
        'be': 'be', 'rank': 'rank', 'accs': 'accs', 'menu': 'menu', 'help': 'menu', 'start': 'start', 'vs': 'vs', 'scale': 'scale',
        'place': 'place', 'pack': 'pack', 'combo': 'combo', 'pwa': 'pwa', 'geooff': 'geooff', 'meteam': 'meteam'}
QKW = [('pwa', ['pwa', 'пва', 'преленд', 'прелендинг']), ('be', ['беззбит', 'безубыт', 'безбит', 'ціна рег', 'вартість рег', 'cpl']), ('place', ['плейсмент', 'placement', 'reels', 'рілс', 'рилс', 'stories', 'сторіс', 'audience network', 'marketplace']),
       ('scale', ['влити', 'влить', 'масштаб', 'бюджет']), ('vs', ['порівн', 'сравн', 'кращ', 'лучш']),
       ('minus', ['мінус', 'минус', 'чому', 'почему', 'просі', 'проса', 'падає', 'збит', 'убыт']), ('launch', ['запуст', 'вимкн', 'выключ', 'тестув']),
       ('creos', ['крео', 'креатив']), ('offers', ['офер', 'оффер', 'offer']),
       ('geo', ['гео', 'geo', 'країн', 'стран']), ('now', ['злива', 'слива', 'зараз', 'сейчас']),
       ('accs', ['кабінет', 'кабинет', 'бан', 'акк', 'баланс']), ('meteam', ['проти команди', 'против команды', 'vs команд']), ('stat', ['стат', 'roi', 'рой', 'профіт', 'профит'])]
QCMDS = [('stat', 'Моя статистика'), ('minus', 'Чому я в мінусі'), ('offers', 'Топ офери'), ('geo', 'Топ гео'), ('creos', 'Мої креативи'),
         ('now', 'Що зливає зараз'), ('launch', 'Що запустити / вимкнути'), ('be', 'Беззбиткова CPL по гео'),
         ('vs', 'Порівняй з кращим на моїх звʼязках'), ('pwa', 'Топ PWA / прелендингів'), ('scale', 'Скільки ще влити'), ('place', 'Плейсменти'),
         ('geooff', 'Офери на гео: /geooff DE'), ('meteam', 'Я vs команда по гео: /meteam US'), ('pack', 'Пачка за назвою: /pack EN 51'), ('combo', 'Країна × офер: /combo US golove'), ('accs', 'Мої кабінети'), ('menu', 'Меню')]
QOUT = []   # (chat, text, with_keyboard)
# inline menu under the message (no keyboard panel that covers the chat); buttons send callback 'q:<key>'
KB = json.dumps({'inline_keyboard': [[{'text': t, 'callback_data': 'q:' + QBTN[t]} for t in r] for r in MENU_ROWS]}, ensure_ascii=False)
KB_SMALL = json.dumps({'inline_keyboard': [[{'text': '☰ Меню', 'callback_data': 'q:menu'}]]}, ensure_ascii=False)
KB_RM = json.dumps({'remove_keyboard': True})
QBTN_INV = {v: k for k, v in QBTN.items()}
def cb_text(data):
    """callback_data of an inline button -> the text the bot understands"""
    data = data or ''
    if data == 'q:menu': return '/menu'
    if data.startswith('q:'): return QBTN_INV.get(data[2:], '/menu')
    if data.startswith('be:'): return '⚖️ ' + data[3:]
    if data == 'w:creos': return '🖼 Креативи команди'
    if data.startswith('w:my'): return '🎨 Мої креативи' + (' ' + data[4:] if data[4:] else '')
    return '/menu'
MENU_TXT = ("🤖 <b>Питай бота про свою статистику</b>\nНатисни кнопку під цим повідомленням (меню завжди відкривається командою /menu або кнопкою «☰ Меню» під відповіддю) або напиши питання своїми словами (наприклад «чому я в мінусі», «топ гео»).\n"
            "⏱ Відповідь приходить з найближчою щогодинною перевіркою — до години.\n\n"
            "📊 статистика: факт / з дольотами / прогноз\n📉 чому в мінусі: де втрачаєш і чому (дорога рега, approve, слабкий офер)\n"
            "🏆 / 🌍 твої та командні топ-офери й гео\n🖼 креативи: що тягне, що зливає\n🔥 пачки, що зливають сьогодні\n"
            "💡 що запустити / вимкнути\n⚖️ беззбиткова ціна реги по гео\n🆚 порівняння з кращим баєром на твоїх звʼязках\n"
            "📈 скільки ще можна влити по звʼязках\n📍 плейсменти: які зливають\n🔎 пачка за назвою: напиши «пачка EN 51»\n🧩 PWA: твої та командні прелендинги за 7 днів\n🏦 кабінети: бани, оплата, баланс\n\n💬 Або питай своїми словами — «просів approve, це в мене чи в усіх?», «яка PWA краща на FR?»")

def fetch_updates():
    """getUpdates from stored offset; hourly runs advance the offset, --daily/--dry only peek"""
    peek = DRY or '--daily' in sys.argv
    import os
    if DRY and os.environ.get('QA_TEST'):      # dry-run test: "young:minus,HEAD:stat"
        S.setdefault('upd', 0); fake = []
        for i, it in enumerate(os.environ['QA_TEST'].split(',')):
            who, q = it.split(':', 1)
            if who == 'HEAD': cid = CFG['head_chat']
            else: cid = 900000 + i; S.setdefault('chats', {}).setdefault(who, []).append(cid)
            fake.append({'update_id': 10 ** 9 + i, 'message': {'chat': {'id': cid, 'type': 'private'}, 'from': {'id': cid}, 'date': int(NOW.timestamp()), 'text': q}})
        return fake
    off = S.get('upd'); res = []
    for _ in range(5):
        r = tg('getUpdates', offset=(off + 1) if off is not None else None, limit=100, timeout=0)
        batch = r.get('result') or []
        res += batch
        if len(batch) < 100 or peek: break
        off = max(u['update_id'] for u in batch)
    return res

def parse_q(text, head):
    t = (text or '').strip()
    if not t: return None, None
    if t in QBTN: return QBTN[t], None
    arg = None
    if t.startswith('⚖️ '): return 'be', t[2:].strip()
    if t == '❓ Меню': return 'menu', None
    m_ = re.match(r'^(?:/pack(?:@\S+)?|пачка|пачку|пачки)\s+(.+)$', t, re.I | re.S)
    if m_: return 'pack', m_.group(1).strip()[:60]
    if t.startswith('/'):
        parts = t[1:].split(None, 1); cmd = parts[0].split('@')[0].lower()
        if cmd in QCMD:
            if (head or QCMD[cmd] in ('be', 'combo', 'geooff', 'meteam')) and len(parts) > 1: arg = parts[1].strip()
            return QCMD[cmd], arg
    low = t.lower()
    if head:
        names = {n.lower(): n for n in BUY}
        for w in re.split(r'[\s,.!?:;]+', low):
            if w in names: arg = names[w]
    for k, kws in QKW:
        if any(w in low for w in kws): return k, (t if k == 'be' else arg)
    return 'unknown', arg

class QD:
    """lazily computed data for answers"""
    def __init__(s, ads, ads2, accs): s.ads, s.ads2, s.accs = ads, ads2, accs; s._c = None; s._e = None
    def cohort(s):
        if s._c is not None: return s._c
        a = TODAY - dt.timedelta(days=7)
        L = pivot(str(a), str(TODAY), False, ['campaign_owner_uuid', 'campaign_uuid', 'location_country_code', 'destination_uuids[1]', 'created_at_day'])
        for v in L: v['group_2'], v['cc'] = v['group_3'], v['group_2']          # dest -> group_2 (as before), country -> cc
        names = campaign_names()
        grp = {}
        for v in L: grp.setdefault((v['group_0'], v['group_1'], v['cc'], v['group_4']), []).append(v)
        A, C, D = {}, {}, {}; s.CU = {}; s.AD = {}; s.T0 = {}
        for (o, c, cc, day), rows in grp.items():
            n = OW.get(o)
            if n not in BUY: continue
            s.CU.setdefault(n, set()).add(c)
            d = dt.date.fromisoformat(day); age = (TODAY - d).days
            has = lambda v: gm(v, 'r') or gm(v, 'p') or gm(v, 'rev')
            real = [v for v in rows if (v['group_2'] in DM and DM[v['group_2']][0] != 'IGN') or (v['group_2'] not in DM and has(v))]
            pure_ms = sum(gm(v, 'ms') for v in rows if v['group_2'] not in DM and not has(v))
            R = sum(gm(v, 'r') for v in real)
            cn = names.get(c, '') or '?'; gg = cc_norm(cc)
            items = []
            for v in real:
                sh = gm(v, 'r') / R if R else 1 / len(real)
                of = DM[v['group_2']][0] if v['group_2'] in DM else '?'
                items.append((of, gm(v, 'ms') + pure_ms * sh, gm(v, 'r'), gm(v, 'p'), gm(v, 'rev') * factor(v['group_2'], age), gm(v, 'rev')))
            if not real and pure_ms: items.append(('?', pure_ms, 0, 0, 0, 0))
            for of, ms, r, p, rf, rv in items:
                xs = [D.setdefault(n, {}).setdefault(d, [0] * 5)]
                if d < TODAY: xs += [A.setdefault((n, gg, of), [0] * 5), C.setdefault((n, cn), [0] * 5), s.AD.setdefault((n, gg, of), {}).setdefault(d, [0] * 5)]
                else: xs.append(s.T0.setdefault((n, gg, of), [0] * 5))
                for x in xs:
                    x[0] += ms; x[1] += r; x[2] += p; x[3] += rf; x[4] += rv
        s._c = (A, C, D); return s._c
    def be10(s):
        if getattr(s, '_b', None) is None: s._b = cpl_data()[0]
        return s._b
    def today_combo(s):
        s.cohort(); return s.T0
    def event_combo(s):
        """as in AIO 'Last 7 days' (event time, today included): {(buyer, country, offer): [ms, regs, purch, rev]}"""
        if getattr(s, '_ec', None) is not None: return s._ec
        L = pivot(str(TODAY - dt.timedelta(days=6)), str(TODAY), True, ['campaign_owner_uuid', 'location_country_code', 'destination_uuids[1]', 'created_at_day'])   # day last, or destinations get lost
        grp = {}
        for v in L: grp.setdefault((v['group_0'], v['group_1'], v['group_3']), []).append(v)
        EC = {}
        for (o, cc, _d), rows in grp.items():
            n = OW.get(o)
            if n not in BUY: continue
            has = lambda v: gm(v, 'r') or gm(v, 'p') or gm(v, 'rev')
            real = [v for v in rows if (v['group_2'] in DM and DM[v['group_2']][0] != 'IGN') or (v['group_2'] not in DM and has(v))]
            pure = sum(gm(v, 'ms') for v in rows if v['group_2'] not in DM and not has(v))
            Rg = sum(gm(v, 'r') for v in real)
            for v in real:
                of = DM[v['group_2']][0] if v['group_2'] in DM else '?'
                x = EC.setdefault((n, cc_norm(cc), of), [0] * 4)
                x[0] += gm(v, 'ms') + pure * (gm(v, 'r') / Rg if Rg else 1 / len(real)); x[1] += gm(v, 'r'); x[2] += gm(v, 'p'); x[3] += gm(v, 'rev')
        s._ec = EC; return EC
    def event(s):
        if s._e is not None: return s._e
        E = {}
        for v in pivot(str(TODAY - dt.timedelta(days=7)), str(TODAY), True, ['campaign_owner_uuid', 'created_at_day']):
            n = OW.get(v['group_0'])
            if n not in BUY: continue
            x = E.setdefault(n, {}).setdefault(dt.date.fromisoformat(v['group_1']), [0, 0]); x[0] += gm(v, 'ms'); x[1] += gm(v, 'rev')
        s._e = E; return E

def _sum(vals, k=5):
    out = [0] * k
    for x in vals:
        for i in range(k): out[i] += x[i]
    return out

def _who(n): return esc(n) if n else 'команда'

def q_stat(qd, n):
    A, C, D = qd.cohort(); E = qd.event()
    who = [n] if n else list(BUY)
    y = TODAY - dt.timedelta(days=1)
    out = [f"📊 <b>Статистика · {_who(n)}</b>"]
    w7 = [TODAY - dt.timedelta(days=i) for i in range(1, 8)]
    for lab, days in [(f"Сьогодні · дані станом на {LNOW:%H:%M}", [TODAY]), (f"Учора · {y:%d.%m}", [y]), (f"7 днів · {w7[-1]:%d.%m}–{w7[0]:%d.%m}", w7)]:
        c = _sum([D.get(b, {}).get(d, [0] * 5) for b in who for d in days])
        e = _sum([E.get(b, {}).get(d, [0, 0]) for b in who for d in days], 2)
        ms = c[0] or e[0]
        out.append("")
        if not ms: out.append(f"⚪️ <b>{lab}</b>\nВитрат немає"); continue
        pr = c[3] - ms
        mark = '🟡' if abs(pr) < max(5, 0.01 * ms) else '🟢' if pr > 0 else '🔴'
        out.append(f"{mark} <b>{lab}</b>\n<blockquote>Спенд: <b>{money(ms)}</b>\nROI: {pct(roi(c[4], ms))}\nЗ дольотами: <b>{pct(roi(e[1], ms))}</b>"
                   + (f"\n<i>CPL ${ms/c[1]:.2f} · апрув {c[2]/c[1]*100:.1f}%</i>" if c[1] else '')
                   + f"\nПрогноз: профіт <b>{'+' if pr >= 0 else '−'}{money(abs(pr))}</b> · ROI <b>{pct(roi(c[3], ms))}</b></blockquote>")
    V = {}
    for (b, g, o), x in A.items():
        if b not in who or o == '?': continue
        v = V.setdefault(vert_of(o), [0] * 5)
        for i in range(5): v[i] += x[i]
    V = {k: v for k, v in V.items() if v[0] >= 100}
    if len(V) > 1:
        out += ["", "<b>7 днів по напрямках</b> (прогноз)"] + [f"{esc(k)}: {money(v[0])} · ROI {pct(roi(v[3], v[0]))} · CPL ${v[0]/max(v[1],1):.2f}{_apx(v)}" for k, v in sorted(V.items(), key=lambda kv: -kv[1][0])]
    return out

def _apx(x):
    """approve text; SPL offers (pay per reg, revenue per 'purchase' < $15) have no comparable approve"""
    if len(x) >= 5 and x[2] >= 3 and x[4] / x[2] < 15: return " · SPL"
    return f" · approve {x[2]/max(x[1],1)*100:.1f}%"

def _top(qd, n, idx, title):
    """tops ranked by profit as in AIO (event time, last 7 days incl. today) — a geo with tiny spend can't top the list;
    next to it the cohort fact (only this week's clicks, no future late arrivals)"""
    A, C, D = qd.cohort(); EC = qd.event_combo()
    def collect(src, w):
        agg, team = {}, {}
        for (b, gg, of), x in src.items():
            if (gg == '?' and idx == 'geo') or of == '?': continue
            k = (vert_of(of), gg if idx == 'geo' else of)
            for dct, cond in ((agg, n is None or b == n), (team, n is None or b != n)):   # team = everyone except the asking buyer
                if cond:
                    a = dct.setdefault(k, [0] * w)
                    for i in range(w): a[i] += x[i]
        return agg, team
    eA, eT = collect(EC, 4); cA, cT = collect(A, 5)
    def tline(mark, k, e):                       # team line for a buyer: no team money / ROI / profit
        return f"{mark} {esc(k)} — CPL ${e[0]/max(e[1],1):.2f}" + (f" · approve {e[2]/e[1]*100:.1f}%" if e[1] and e[2] <= e[1] and not (e[2] >= 3 and e[3] / e[2] < 15) else '')
    def line(mark, k, e, c):
        fact = f" · факт {pct(roi(c[4], c[0]))}" if c and c[0] >= 50 else ''
        return (f"{mark} {esc(k)} — {money(e[0])} · ROI <b>{pct(roi(e[3], e[0]))}</b> · профіт {money(e[3] - e[0])}{fact}"
                f" · CPL ${e[0]/max(e[1],1):.2f}" + (f" · approve {e[2]/e[1]*100:.1f}%" if e[1] and e[2] <= e[1] and not (e[2] >= 3 and e[3] / e[2] < 15) else ''))
    out = [f"{title} · {_who(n)}", "<i>ROI і профіт — як в AIO (Last 7 days, за часом події); «факт» — лише кліки цього тижня, без майбутніх дольотів. Сортування за профітом, AI-дейтинг і класику не змішую.</i>"] + (["<i>По команді — лише CPL і approve; спенд, ROI і профіт команди не показую.</i>"] if n else [])
    verts = sorted({v for v, _ in eT}, key=lambda v: -sum(x[0] for (v2, _), x in eT.items() if v2 == v))
    tot = {v: sum(x[0] for (v2, _), x in eT.items() if v2 == v) or 1 for v in verts}
    for v in verts:
        block = []
        if n:
            mine = sorted([(e[3] - e[0], k, e) for (v2, k), e in eA.items() if v2 == v and e[0] >= 100], reverse=True)
            if mine:
                block.append("<u>твої</u>")
                block += [line('🟢' if pf >= 0 else '🔴', k, e, cA.get((v, k))) for pf, k, e in mine[:6]]
        thr = max(1000, 0.02 * tot[v])
        tl = sorted([(e[3] - e[0], k, e) for (v2, k), e in eT.items() if v2 == v and e[0] >= thr], reverse=True)
        if tl and (block or not n or v in {v2 for v2, _ in eA}):
            block.append(f"<u>найкращі по команді</u> (від {money(thr)})")
            block += [(tline('🏆' if pf >= 0 else '🔴', k, e) if n else line('🏆' if pf >= 0 else '🔴', k, e, cT.get((v, k)))) for pf, k, e in tl[:5]]
        if idx == 'geo' and block:
            combos = {}
            for (b, gg, of), e in EC.items():
                if gg == '?' or of == '?' or vert_of(of) != v: continue
                t = combos.setdefault((gg, of), [0] * 4)
                for i in range(4): t[i] += e[i]
            cl = sorted([(e[3] - e[0], k, e) for k, e in combos.items() if e[0] >= thr], reverse=True)[:3]
            if cl: block += ["<u>найкращі звʼязки гео × офер</u>"] + [(f"• {g} · {esc(o)} — CPL ${e[0]/max(e[1],1):.2f}" + (f" · approve {e[2]/e[1]*100:.1f}%" if e[1] and e[2] <= e[1] else '')) if n else f"• {g} · {esc(o)} — ROI {pct(roi(e[3], e[0]))} · профіт {money(e[3] - e[0])} · {money(e[0])}" for pf, (g, o), e in cl]
        if block: out += ["", f"<b>{esc(v)}</b>"] + block
    if n and not eA: out.append("\nУ тебе за 7 днів немає даних із витратами від $100.")
    return out

CAUSE = {'offer': 'звʼязки, які в мінусі в усієї команди (офер/гео)', 'cpl': 'дорогі реги', 'appr': 'низький approve',
         'both': 'дорогі реги + низький approve', 'var': 'просадка при нормальних CPL і approve', 'data': 'мало даних для порівняння'}
def _diag(n, gg, of, x, T):
    """compare with the team (without this buyer): same geo × offer → same offer (all geos) → same geo"""
    cpl = x[0] / max(x[1], 1); ap = x[2] / max(x[1], 1)
    lvls = [('', lambda g, o: g == gg and o == of)] if gg != '?' and of != '?' else []
    if of != '?': lvls.append((f' на {of} (усі гео)', lambda g, o: o == of))
    if gg != '?': lvls.append((f' на {gg} (усі офери)', lambda g, o: g == gg))
    for lab, f in lvls:
        tm = _sum([t for k, t in T.items() if f(*k)])
        tm = [tm[i] - x[i] for i in range(5)]
        if tm[1] >= 30 and tm[0] >= 300: break
    else:
        be, _g = be_for(n, gg if gg != '?' else '')
        if be and x[1] >= 20:
            if cpl > 1.1 * be[0]: return 'cpl', f"у команди немає даних для порівняння, але рега ${cpl:.2f} дорожча за твою беззбиткову ${be[0]:.2f}"
            if ap < 0.85 * be[2]: return 'appr', f"у команди немає даних для порівняння, але approve {ap*100:.1f}% нижчий за твій звичний {be[2]*100:.1f}%"
        return 'data', "у команди мало даних для порівняння, а твої CPL і approve у звичних межах"
    tcpl, tap, troi = tm[0] / tm[1], tm[2] / tm[1], roi(tm[3], tm[0])
    if troi <= -10: return 'offer', f"у команди{lab} теж мінус — слабкий офер/гео, не твоя помилка"
    hi, lo = cpl > 1.15 * tcpl, ap < 0.85 * tap
    if len(x) >= 5 and x[2] >= 3 and x[4] / x[2] < 15: lo = False      # SPL: approve not comparable
    if hi and lo: return 'both', f"реги дорожчі (${cpl:.2f} проти ${tcpl:.2f}) і approve нижчий ({ap*100:.1f}% проти {tap*100:.1f}%) за команду{lab}"
    if hi: return 'cpl', f"дорога рега: ${cpl:.2f} проти ${tcpl:.2f} у команди{lab} → креативи / аудиторія / плейсменти"
    if lo: return 'appr', f"низький approve: {ap*100:.1f}% проти {tap*100:.1f}% у команди{lab} → якість трафіку (вік, плейсменти), прелендинг"
    return 'var', f"CPL і approve на рівні команди{lab} (${tcpl:.2f} · {tap*100:.1f}%) — розкид або ще не долетіло"

def _minus_buyer(A, C, n, T):
    tot = _sum([x for (b, g, o), x in A.items() if b == n])
    loss = sorted([(x[3] - x[0], g, o, x) for (b, g, o), x in A.items() if b == n and x[0] >= 50 and x[3] < x[0]])
    causes = {}; lines = []
    for pf, g, o, x in loss[:6]:
        k, why = _diag(n, g, o, x, T)
        causes[k] = causes.get(k, 0) - pf
        lines.append(f"🔴 <b>{esc(g if g != '?' else 'гео ?')} · {esc(o if o != '?' else 'офер ?')}</b> <i>({VSHORT.get(vert_of(o), '?')})</i> — {money(x[0])}, ROI {pct(roi(x[3], x[0]))}, втрати {money(-pf)}\n   ↳ {why}")
    main = max(causes.items(), key=lambda kv: kv[1])[0] if causes else None
    return tot, loss, lines, main

def q_minus(qd, n):
    A, C, D = qd.cohort()
    T = {}
    for (b, g, o), x in A.items():
        t = T.setdefault((g, o), [0] * 5)
        for i in range(5): t[i] += x[i]
    if not n:
        rows = []
        for b in BUY:
            tot, loss, lines, main = _minus_buyer(A, C, b, T)
            if tot[0] >= 300 and tot[3] < tot[0]: rows.append((tot[3] - tot[0], b, tot, main))
        out = ["📉 <b>Хто в мінусі за 7 днів і чому</b> <i>(прогноз з дольотами)</i>"]
        out += [f"{'👶 ' if b.lower() in NEWB else ''}<b>{esc(b)}</b> — {money(t[0])} · ROI {pct(roi(t[3], t[0]))} · втрати {money(-pf)} · головне: {CAUSE.get(m, '—')}" for pf, b, t, m in sorted(rows)[:15]]
        if len(out) == 1: out.append("Ніхто з баєрів (від $300 витрат) не в мінусі 🎉")
        out.append("\n<i>Деталі по баєру: /minus імʼя</i>")
        return out
    tot, loss, lines, main = _minus_buyer(A, C, n, T)
    out = [f"📉 <b>Чому в мінусі · {esc(n)}</b> <i>(кліки за 7 днів, прогноз з дольотами)</i>"]
    if not tot[0]: return out + ["За 7 днів витрат немає."]
    out.append(f"Разом: {money(tot[0])} · ROI <b>{pct(roi(tot[3], tot[0]))}</b> · профіт {money(tot[3]-tot[0])}")
    td = D.get(n, {}).get(TODAY); yd = D.get(n, {}).get(TODAY - dt.timedelta(days=1))
    for lab, x in [('учора', yd), ('сьогодні', td)]:
        if x and x[0]: out.append(f"{lab}: {money(x[0])} · ROI факт {pct(roi(x[4], x[0]))} / прогноз {pct(roi(x[3], x[0]))}")
    if tot[3] >= tot[0]: out.append("\n✅ За 7 днів ти в плюсі. Нижче — місця, де все ж втрачаєш:")
    if main: out.append(f"\n🎯 <b>Головна причина втрат: {CAUSE[main]}</b>")
    if lines: out += ["", "<b>Де втрачаєш</b> (гео × офер)"] + lines
    else: out.append("Мінусових звʼязок гео × офер (від $50) немає 👍")
    camps = sorted([(x[3] - x[0], c, x) for (b, c), x in C.items() if b == n and x[0] >= 100 and x[3] < x[0]])[:4]
    if camps: out += ["", "<b>Найбільші мінусові кампанії</b>"] + [f"• {esc(c[:60])} — {money(x[0])} · ROI {pct(roi(x[3], x[0]))} · CPL ${x[0]/max(x[1],1):.2f} · {x[2]} пок." for pf, c, x in camps]
    tip = {'cpl': "👉 Онови креативи й перевір аудиторію/плейсменти — рега дорожча, ніж у колег на тих самих звʼязках.",
           'appr': "👉 Реги є, але не купують: перевір вік/стать, плейсменти (Audience Network), прелендинг; порівняй із колегами на тому ж гео.",
           'both': "👉 Звʼязка не тягне ні по ціні, ні по якості — переглянь сетап або перенеси бюджет у звʼязки з плюсом (кнопка 💡).",
           'offer': "👉 Ці звʼязки в мінусі в усієї команди — краще перенести бюджет у те, що працює (кнопки 🌍 і 💡).",
           'var': "👉 Показники нормальні — дай звʼязці ще 1–2 дні, покупки можуть долетіти."}.get(main)
    if tip: out += ["", tip]
    return out

_DES = {}
def q_des(code, days=7):
    """designer's own creatives (by code at the end of the cipher) over N days, all buyers"""
    days = max(1, min(int(days or 7), 30))
    if days not in _DES or (days != 7 and time.time() - _DES[days][0] > 1200): des_fetch(days)   # 7 days is refreshed in the background by the bot server
    return CT.designer_report(_DES[days][1], code, CFG.get('creo_factor', 1.12), days)

def des_fetch(days=7):
    if True:
        raw = fbtable('Facebook\\Ads', str(TODAY - dt.timedelta(days=days - 1)), str(TODAY), 10, list(MET.values()), max_pages=12)
        rows = [{'o': (x.get('owner') or {}).get('name') or '?', 'ad': (x.get('_identity') or {}).get('name'), 'set': (x.get('facebook_adset') or {}).get('name'),
                 'ms': x.get('spend') or 0, 'rev': mv(x, 'rev'), 'p': mv(x, 'p'), 'r': mv(x, 'r'), 'status': x.get('status'),
                 'th': (x.get('_identity') or {}).get('thumbnail_url') or (x.get('_identity') or {}).get('preview_image')} for x in raw]
        _DES[days] = (time.time(), rows)

def q_creos(qd, n):
    ag = {}
    for x in qd.ads2:
        b = (x.get('owner') or {}).get('name')
        if b not in BUY or (n and b != n): continue
        k = (b, ((x.get('facebook_adset') or {}).get('name') or '?').strip(), ((x.get('_identity') or {}).get('name') or '?').strip())
        a = ag.setdefault(k, [0, 0, 0, 0]); a[0] += x.get('spend') or 0; a[1] += mv(x, 'r'); a[2] += mv(x, 'p'); a[3] += mv(x, 'rev')
    lab = lambda k: (f"{esc(k[0])}: " if not n else '') + f"<b>{esc(k[1][:40])}</b> · №{esc(k[2][:30])}"
    good = sorted([(a[3] - a[0], k, a) for k, a in ag.items() if a[2] >= 1 and a[3] > a[0]], reverse=True)[:(10 if not n else 6)]
    bad = sorted([(a[3] - a[0], k, a) for k, a in ag.items() if a[0] >= 40 and a[3] < a[0]])[:(10 if not n else 6)]
    out = [f"🖼 <b>Креативи · {_who(n)}</b> <i>(учора + сьогодні, факт без дольотів)</i>"]
    if good: out += ["\n🟢 <b>Тягнуть</b>"] + [f"• {lab(k)} — {money(a[0])} · {a[2]} пок. · ROI {pct(roi(a[3], a[0]))}" for pf, k, a in good]
    if bad:
        out.append("\n🔴 <b>Зливають</b>")
        for pf, k, a in bad:
            be, gg = be_for(k[0], k[1])
            cpl = a[0] / a[1] if a[1] else None
            note = (f" · CPL ${cpl:.2f}" + (f" (беззб. по гео ${be[0]:.2f}{' — може долетіти' if cpl <= TH['be_lo'] * be[0] else ''})" if be else '')) if cpl else ' · 0 рег'
            out.append(f"• {lab(k)} — {money(a[0])} · {a[2]} пок.{note}")
    if not good and not bad: out.append("Немає креативів із витратами від $40 за учора й сьогодні.")
    out.append("\n<i>Повний розбір із перезапусками — щоранку о 9:30.</i>")
    return out

def q_now(qd, n):
    ag = {}
    for x in qd.ads:
        b = (x.get('owner') or {}).get('name')
        if b not in BUY or (n and b != n): continue
        k = (b, ((x.get('facebook_adset') or {}).get('name') or '?').strip())
        a = ag.setdefault(k, [0, 0, 0, 0, ((x.get('facebook_campaign') or {}).get('name') or '')])
        a[0] += x.get('spend') or 0; a[1] += mv(x, 'r'); a[2] += mv(x, 'p'); a[3] += mv(x, 'rev')
    out = [f"🔥 <b>Сьогодні до {LNOW:%H:%M} · {_who(n)}</b> <i>(факт, покупки ще долітатимуть)</i>"]
    if not n:
        per = {}
        for (b, k), a in ag.items():
            p = per.setdefault(b, [0, 0, 0, 0])
            for i in range(4): p[i] += a[i]
        rows = sorted([(a[3] - a[0], b, a) for b, a in per.items() if a[0] >= 50])
        out += [f"{'🔴' if pf < 0 else '🟢'} <b>{esc(b)}</b> — {money(a[0])} · {a[1]} рег · {a[2]} пок. · ROI {pct(roi(a[3], a[0]))}" for pf, b, a in rows[:20]]
        return out
    rows = sorted([(a[3] - a[0], k[1], a) for k, a in ag.items() if a[0] >= 30])
    if not rows: return out + ["Пачок із витратами від $30 сьогодні немає."]
    for pf, k, a in rows[:8]:
        be, gg = be_for(n, a[4] + ' ' + k)
        cpl = a[0] / a[1] if a[1] else None
        st = '🔴' if pf < 0 and (not cpl or not be or cpl > be[0]) else '🟡' if pf < 0 else '🟢'
        out.append(f"{st} <b>{esc(k[:45])}</b> — {money(a[0])} · {a[1]} рег" + (f" · CPL ${cpl:.2f}" if cpl else '') + (f" (беззб. ${be[0]:.2f})" if be else '') + f" · {a[2]} пок. · ROI {pct(roi(a[3], a[0]))}")
    out.append("\n🔴 рега дорожча за беззбиткову або регів нема · 🟡 мінус, але рега дешева — покупки можуть долетіти\n<i>беззб. — твоя середня по гео; по конкретному оферу — кнопка ⚖️</i>")
    return out

def q_launch(qd, n):
    A, C, D = qd.cohort()
    A4 = {k: x[:4] for k, x in A.items() if k[1] != '?' and k[2] != '?'}
    if n:
        r = recommendations(n, A4)
        return [f"💡 <b>Що запустити / вимкнути · {esc(n)}</b> <i>(кліки за 7 днів, прогноз з дольотами)</i>"] + (r or ["Чітких рекомендацій немає: даних замало (потрібно від $150–300 на звʼязку)."])
    T = team_combos(A4); tot = sum(t[0] for t in T.values()) or 1
    under = sorted([(roi(t[3], t[0]), g, o, t) for (g, o), t in T.items() if t[0] >= 800 and roi(t[3], t[0]) >= 30 and t[0] / tot < 0.05], reverse=True)[:6]
    over = sorted([(roi(t[3], t[0]), g, o, t) for (g, o), t in T.items() if t[0] >= 2000 and roi(t[3], t[0]) <= -15])[:6]
    out = ["💡 <b>Команда: що масштабувати / що різати</b> <i>(кліки за 7 днів)</i>"]
    if under: out += ["🔼 <b>Недовкладаємо</b>"] + [f"• {g} · {esc(o)} — ROI {pct(r)}, {money(t[0])} ({t[0]/tot*100:.1f}% бюджету)" for r, g, o, t in under]
    if over: out += ["🔽 <b>Перевкладаємо</b>"] + [f"• {g} · {esc(o)} — ROI {pct(r)}, {money(t[0])}" for r, g, o, t in over]
    return out

VERTS = [('AI-дейтинг', ['candy', 'lovescape', 'golove', 'xotic', 'joi', 'swipey', 'tyan', 'ourdream', 'brazzers']),
         ('Вебкам', ['stripchat', 'camsoda']), ('Адалт шортси', ['redshorts']), ('Адалт комікси', ['honeytoon', 'hanimax'])]
VSHORT = {'AI-дейтинг': 'AI', 'Класичний дейтинг': 'класика', 'Вебкам': 'вебкам', 'Адалт шортси': 'шортси', 'Адалт комікси': 'комікси'}
def vert_of(offer):
    o = (offer or '').lower()
    for v, kws in VERTS:
        if any(k in o for k in kws): return v
    return 'Класичний дейтинг' if offer and offer not in ('?', '—') else '?'
def is_spl(x):
    """SPL offers pay per registration (recorded as Purchase): revenue per purchase < $15"""
    return x[2] >= 3 and x[3] / x[2] < 15
DIRW = [('AI-дейтинг', ['ai', 'аі', 'аи', 'ші', 'ии']), ('Класичний дейтинг', ['клас', 'classic', 'класика', 'дейтинг', 'dating']),
        ('Вебкам', ['веб', 'webcam', 'cam', 'кам']), ('Адалт шортси', ['шортс', 'shorts']), ('Адалт комікси', ['комікс', 'комикс', 'comics'])]
QSTOP = {'яка', 'який', 'яке', 'які', 'мені', 'моя', 'мій', 'мої', 'для', 'скільки', 'яка', 'какая', 'какой', 'мой', 'моя', 'оферу', 'офер', 'офери', 'оферах', 'покажи', 'скажи', 'зараз', 'сьогодні'}
def parse_filters(text, head):
    """'DE ai', 'young US класика', 'candy' -> (buyer, geo, direction, offer_substr)"""
    geo = dr = buyer = None; rest = []
    names = {b.lower(): b for b in BUY}
    for w in re.split(r'[\s,·|/]+', (text or '').strip()):
        if not w: continue
        lw = w.lower(); uw = re.sub(r'[^A-Z]', '', w.upper())
        if lw in ('усі', 'все', 'всі', 'all', 'мої', 'беззбиткова', 'беззбиткову', 'безубыток', 'cpl', 'ціна', 'реги', 'по', 'на', 'гео', 'напрямок', '⚖️'): continue
        if head and lw in names: buyer = names[lw]; continue
        if uw in GEOS and len(uw) == len(w.strip('.,')): geo = 'GB' if uw == 'UK' else ('ENG' if uw in ('EN', 'ENG') else uw); continue
        d_ = next((v for v, ks in DIRW if any(lw == k or (len(k) > 3 and lw.startswith(k)) for k in ks)), None)
        if d_: dr = d_; continue
        lw = re.sub(r'[^\wа-яіїєґ.]', '', lw)
        if len(lw) >= 3 and lw not in QSTOP: rest.append(lw)
    return buyer, geo, dr, (rest or None)

def q_be(qd, n, arg=None, head=False):
    A10 = qd.be10()
    T0 = qd.today_combo()
    buyer, geo, dr, osub = parse_filters(arg or '', head)
    if head and buyer: n = buyer
    def ok(g, o):
        return g != '?' and o != '?' and geo_match(g, geo) and (not dr or vert_of(o) == dr) and (not osub or any(w in o.lower() for w in osub))
    team = {}
    for (b, g, o), x in A10.items():
        if not ok(g, o): continue
        t = team.setdefault((g, o), [0] * 4)
        for i in range(4): t[i] += x[i]
    mine = {(g, o): x for (b, g, o), x in A10.items() if b == n and ok(g, o)} if n else {}
    # no filter given -> ask to specify geo and direction (unless the choice is obvious)
    if not (geo or dr or osub) and (arg or '').strip().lower() not in ('усі', 'все', 'всі', 'all', 'усі мої'):
        src = mine if n else team
        combos = {}
        for (g, o), x in src.items():
            if x[0] < 100: continue
            k = (g, vert_of(o)); combos[k] = combos.get(k, 0) + x[0]
        if len(combos) > 2:
            opts = [k for k, _ in sorted(combos.items(), key=lambda kv: -kv[1])[:10]]
            sfx = f" {n}" if head and n else ''
            kb = json.dumps({'inline_keyboard': [[{'text': f"{g} · {VSHORT.get(v, v)}", 'callback_data': f"be:{g} · {VSHORT.get(v, v)}{sfx}"[:64]} for g, v in opts[i:i + 2]] for i in range(0, len(opts), 2)]
                             + [[{'text': 'усі', 'callback_data': f"be:усі{sfx}"[:64]}, {'text': '☰ Меню', 'callback_data': 'q:menu'}]]}, ensure_ascii=False)
            return ("KB", kb, ["⚖️ <b>Беззбиткова CPL залежить від офера.</b> Уточни гео і напрямок — натисни кнопку нижче або напиши, напр.: <b>беззбиткова DE AI</b>, <b>беззбиткова US класика</b>, <b>беззбиткова candy</b>.",
                               "\n<i>Твої основні звʼязки за 10 днів:</i> " + ', '.join(f"{g} · {VSHORT.get(v, v)}" for g, v in opts)])
    flt = ' · '.join(x for x in [geo, dr, (f"«{' '.join(osub)}»" if osub else None)] if x) or 'усі'
    out = [f"⚖️ <b>Беззбиткова ціна реги · {_who(n)} · {esc(flt)}</b>",
           "<i>по оферах, кліки D-10…D-4, з дольотами до 30 днів · беззбиткова — до скількох можна платити за регу; фактична — скільки платили (✅ дешевше за беззбиткову → у плюсі) · гео — реальна країна візиту, не пул кампанії</i>"]
    keys = sorted(set(mine) | ({k for k, t in team.items() if not n} if not n else set()), key=lambda k: (vert_of(k[1]), k[0], -(mine.get(k) or team.get(k))[0]))
    cur = None; shown = 0
    for (g, o) in keys:
        x = mine.get((g, o)) if n else team[(g, o)]
        src = ''
        if x[1] < 40 or x[2] < 3:
            t = team.get((g, o))
            if t and t[1] >= 40 and t[2] >= 3: x, src = t, ' <i>(по команді — у тебе мало даних)</i>'
            elif n: continue
            else: continue
        v = vert_of(o)
        if v != cur: out.append(f"\n<b>{esc(v)}</b>"); cur = v
        be = x[3] / x[1]; spl = is_spl(x)
        td = T0.get((n, g, o)) if n else None
        now = f" · сьогодні ${td[0]/td[1]:.2f} {'✅' if td[0]/td[1] <= be else '⚠️'}" if td and td[1] >= 5 else ''
        cpl = x[0] / x[1]; r_ = roi(x[3], x[0])
        fact = f" · фактична ${cpl:.2f} {'✅' if cpl <= be else '❌'} (ROI {pct(r_)})"
        out.append(f"• {esc(g)} · {esc(o)} — беззбиткова <b>${be:.2f}</b>{fact}" + (" · SPL (оплата за регу)" if spl else f" · approve {x[2]/x[1]*100:.1f}%") + now + src)
        shown += 1
        if shown >= 15: break
    if shown == 0: out.append("\n" + ("У тебе за цим фільтром немає звʼязок із достатніми даними (від 40 рег і 3 покупок за D-10…D-4)." if n else "Замало даних по цьому фільтру (від 40 рег і 3 покупок за D-10…D-4)."))
    if n:
        other = sorted([(roi(t[3], t[0]), k, t) for k, t in team.items() if k not in mine and t[1] >= 60 and t[2] >= 5 and t[0] >= 500], reverse=True)[:4]
        if other: out += ["\n<b>Інші офери під цей фільтр у команди</b>"] + [f"• {esc(g)} · {esc(o)} — до ${t[3]/t[1]:.2f} за регу" for r, (g, o), t in other]
    out.append("\n<i>Інший фільтр: «беззбиткова DE AI», «беззбиткова US класика», «беззбиткова candy», «беззбиткова усі».</i>")
    return out

def _my_geos(EC, n, k=3):
    g = {}
    for (b, cc, o), x in EC.items():
        if b == n and cc != '?': g[cc] = g.get(cc, 0) + x[0]
    return [c for c, s in sorted(g.items(), key=lambda kv: -kv[1]) if s >= 30][:k]

def q_geooff(qd, n, arg=None, head=False):
    """🌍 offers on a country: team ranking (by profit) + your numbers on each; last 7 days as in AIO"""
    buyer, geo, dr, osub = parse_filters(arg or '', head)
    if head and buyer: n = buyer
    EC = qd.event_combo(); B10 = qd.be10()
    geos = [geo] if geo else (_my_geos(EC, n) if n else [])
    if not geos: return ["🌍 Вкажи країну: напр. <b>/geooff DE</b> або <b>/geooff US</b>."]
    out = [f"🌍 <b>Офери на гео</b>" + (f" · {esc(n)}" if n else '') + f" · {(TODAY - dt.timedelta(days=6)):%d.%m}–{TODAY:%d.%m}",
           "<i>як в AIO (7 днів, за часом події); рейтинг команди — за профітом" + ("; по команді лише CPL / approve / беззбиткова" if not head else '') + "</i>"]
    for g in geos:
        T, M, B = {}, {}, {}
        for (b, cc, o), x in EC.items():
            if not geo_match(cc, g) or o == '?' or (dr and vert_of(o) != dr): continue
            if b != n:                                   # team = everyone except the asking buyer
                t = T.setdefault(o, [0] * 4)
                for i in range(4): t[i] += x[i]
            if b == n:
                mm = M.setdefault(o, [0] * 4)
                for i in range(4): mm[i] += x[i]
        for (b, cc, o), x in B10.items():
            if geo_match(cc, g) and b != n:
                bb = B.setdefault(o, [0] * 4)
                for i in range(4): bb[i] += x[i]
        rows = sorted([(t[3] - t[0], o, t) for o, t in T.items() if t[0] >= 200], key=lambda z: -z[0])[:7]
        out += ["", f"<b>{esc(g)}</b>"]
        if not rows: out.append("Мало даних по команді."); continue
        for pf, o, t in rows:
            b = B.get(o)
            team = (f"команда: {money(t[0])} · ROI {pct(roi(t[3], t[0]))} · " if head else "команда: ") + f"CPL ${t[0]/max(t[1],1):.2f}" + (f" · approve {t[2]/t[1]*100:.1f}%" if t[1] and t[2] <= t[1] else '') + (f" · беззбит. ${b[3]/b[1]:.2f}" if b and b[1] >= 30 else '')
            mine = M.get(o)
            me = f"\n   ти: {money(mine[0])} · ROI <b>{pct(roi(mine[3], mine[0]))}</b> · CPL ${mine[0]/max(mine[1],1):.2f}" if mine and mine[0] >= 5 else ''
            out.append(f"{'🏆' if pf >= 0 else '🔴'} <b>{esc(o)}</b>\n   {team}{me}")
        shown = {o for _, o, _ in rows}
        rest = sorted([(o, m_) for o, m_ in M.items() if o not in shown and m_[0] >= 50], key=lambda kv: -kv[1][0])[:5]
        if rest:
            out.append("<u>твої інші офери тут</u>")
            for o, m_ in rest:
                t = T.get(o) or [0] * 4
                out.append(f"• <b>{esc(o)}</b> — ти: {money(m_[0])} · ROI <b>{pct(roi(m_[3], m_[0]))}</b> · CPL ${m_[0]/max(m_[1],1):.2f}" + (f" · команда CPL ${t[0]/max(t[1],1):.2f}" if t[1] else ''))
    if not geo: out.append("\n<i>Інша країна: /geooff FR</i>")
    return out

def q_meteam(qd, n, arg=None, head=False):
    """🆚 you vs the team on each of your countries: CPL, approve, break-even; team without money"""
    buyer, geo, dr, osub = parse_filters(arg or '', head)
    if head and buyer: n = buyer
    if not n: return ["Вкажи баєра: <b>/meteam імʼя</b>"]
    EC = qd.event_combo(); B10 = qd.be10()
    geos = [geo] if geo else _my_geos(EC, n, 5)
    if not geos: return ["За 7 днів у тебе немає спенду по країнах."]
    out = [f"🆚 <b>Я vs команда по гео</b> · {esc(n)} · {(TODAY - dt.timedelta(days=6)):%d.%m}–{TODAY:%d.%m}", "<i>як в AIO (7 днів); команда — усі інші баєри разом (без тебе), без імен і без їхніх грошей</i>"]
    for g in geos:
        me, tm, bb = [0] * 4, [0] * 4, [0] * 4
        for (b, cc, o), x in EC.items():
            if not geo_match(cc, g) or (osub and not any(w in o.lower() for w in osub)): continue
            if b == n:
                for i in range(4): me[i] += x[i]
            else:
                for i in range(4): tm[i] += x[i]                  # team = everyone except this buyer
        for (b, cc, o), x in B10.items():
            if geo_match(cc, g) and b != n:
                for i in range(4): bb[i] += x[i]
        if me[0] < 5: continue
        c_me, c_t = me[0] / max(me[1], 1), tm[0] / max(tm[1], 1)
        a_me = me[2] / me[1] * 100 if me[1] else 0; a_t = tm[2] / tm[1] * 100 if tm[1] else 0
        verdict = []
        if me[1] and tm[1]:
            verdict.append('реги ' + ('✅ дешевші' if c_me <= c_t else f"❌ дорожчі на {(c_me / c_t - 1) * 100:.0f}%"))
            verdict.append('approve ' + ('✅ вищий' if a_me >= a_t else '❌ нижчий'))
        out += ["", f"<b>{esc(g)}</b> — ти: {money(me[0])} · ROI <b>{pct(roi(me[3], me[0]))}</b>",
                f"   CPL ти ${c_me:.2f} / команда ${c_t:.2f}" + (f" · беззбит. ${bb[3]/bb[1]:.2f}" if bb[1] >= 30 else ''),
                f"   approve ти {a_me:.1f}% / команда {a_t:.1f}%",
                "   " + ' · '.join(verdict) if verdict else "   мало даних для порівняння"]
    out.append("\n👉 Реги дорожчі — креативи/таргет; approve нижчий — якість трафіку, плейсменти, офер чи PWA. Деталі: /combo DE golove")
    return out

def q_combo(qd, n, arg=None, head=False):
    """country × offer in detail: as in AIO (event time, last 7 days), cohort fact / forecast (clicks D-7…D-1), break-even CPL (D-10…D-4)"""
    buyer, geo, dr, osub = parse_filters(arg or '', head)
    if head and buyer: n = buyer
    if not (geo or dr or osub):
        return ["🔎 Вкажи країну і/або офер, напр.: <b>/combo US golove</b>, <b>/combo DE candy</b>, <b>/combo FR AI</b>."]
    A, C, D = qd.cohort(); EC = qd.event_combo(); B10 = qd.be10()
    ok = lambda g, o: g != '?' and o != '?' and geo_match(g, geo) and (not dr or vert_of(o) == dr) and (not osub or any(w in o.lower() for w in osub))
    def sumk(src, w, who=None, skip=None):
        out = {}
        for (b, g, o), x in src.items():
            if not ok(g, o) or (who and b != who) or (skip and b == skip): continue
            t = out.setdefault((g, o), [0] * w)
            for i in range(w): t[i] += x[i]
        return out
    eT, cT, bT = sumk(EC, 4, skip=n), sumk(A, 5, skip=n), sumk(B10, 4, skip=n)      # team without the asking buyer
    eM, cM, bM = (sumk(EC, 4, n), sumk(A, 5, n), sumk(B10, 4, n)) if n else ({}, {}, {})
    keys = sorted([k for k in eT if eT[k][0] >= 50], key=lambda k: -eT[k][0])[:10]
    flt = ' · '.join(x for x in [geo, dr, (' '.join(osub) if osub else None)] if x)
    out = [f"🔎 <b>Країна × офер · {esc(flt)}</b>" + (f" · {esc(n)}" if n else ''),
           "<i>як в AIO — останні 7 днів за часом події; факт / прогноз — кліки D-7…D-1 (без / з майбутніми дольотами); беззбиткова CPL — кліки D-10…D-4</i>"]
    if not keys: return out + ["Немає даних за цим фільтром за 7 днів."]
    def block(lab, e, c, b):
        L = []
        if e and e[0] >= 1:
            L.append(f"{lab} як в AIO: {money(e[0])} · {e[1]} рег · {e[2]} пок. · ROI <b>{pct(roi(e[3], e[0]))}</b> · профіт {money(e[3] - e[0])} · CPL ${e[0]/max(e[1],1):.2f}"
                     + (f" · approve {e[2]/e[1]*100:.1f}%" if e[1] and e[2] <= e[1] else ''))
        if c and c[0] >= 1:
            L.append(f"   когорта: факт {pct(roi(c[4], c[0]))} / прогноз {pct(roi(c[3], c[0]))} · CPL ${c[0]/max(c[1],1):.2f}" + (f" · approve {c[2]/c[1]*100:.1f}%" if c[1] else ''))
        if b and b[1] >= 30:
            L.append(f"   беззбиткова CPL ${b[3]/b[1]:.2f} · фактична ${b[0]/b[1]:.2f} {'✅' if b[0] <= b[3] else '❌'}")
        return L
    for k in keys:
        g, o = k
        out.append(f"\n<b>{esc(g)} · {esc(o)}</b> <i>({VSHORT.get(vert_of(o), '?')})</i>")
        if n:
            mine = block('👤 ти', eM.get(k), cM.get(k), bM.get(k))
            out += mine or ['👤 у тебе на цій звʼязці витрат немає']
        if head: out += block('👥 команда', eT.get(k), cT.get(k), bT.get(k))
        else:
            e, b = eT.get(k), bT.get(k)
            if e and e[1]: out.append(f"👥 команда: CPL ${e[0]/e[1]:.2f}" + (f" · approve {e[2]/e[1]*100:.1f}%" if e[2] <= e[1] else '') + (f" · беззбиткова CPL ${b[3]/b[1]:.2f}" if b and b[1] >= 30 else ''))
        if head and not n:
            per = sorted([(x[0], b, x) for (b, g2, o2), x in EC.items() if (g2, o2) == k and x[0] >= 100], reverse=True)[:6]
            if per: out.append('   хто ллє: ' + ', '.join(f"{esc(b)} {money(x[0])} ({pct(roi(x[3], x[0]))})" for _, b, x in per))
    return out

OFFER_VISITS = '7fa64203-8bb5-4a65-b5ea-6025db403265'
def q_adv(qd, n, arg=None, head=False):
    """advertiser × country, last 30 days, fact without late arrivals (only these days' clicks): spend, ROI, EPC (revenue/offer visit),
    approve, $ per purchase. PWA spend without a destination is allocated to offers by registrations."""
    if getattr(qd, '_adv', None) is None:
        L = []
        for i in range(3):                                # periods over ~10 days are split (AIO 'Wrong query' on long ranges)
            b = TODAY - dt.timedelta(days=1 + 10 * i); a = b - dt.timedelta(days=9)
            L += pivot(str(a), str(b), False, ['campaign_uuid', 'location_country_code', 'destination_uuids[1]', 'created_at_day'])
        grp = {}
        for v in L: grp.setdefault((v['group_0'], v['group_1'], v['group_3']), []).append(v)
        A = {}
        for (c, cc, day), rows in grp.items():
            has = lambda v: gm(v, 'r') or gm(v, 'p') or gm(v, 'rev')
            real = [v for v in rows if v['group_2'] in DM and DM[v['group_2']][0] != 'IGN' and has(v)]
            pure = sum(gm(v, 'ms') for v in rows if v not in real)
            Rg = sum(gm(v, 'r') for v in real)
            for v in real:
                of = DM[v['group_2']][0]; m_ = re.match(r'(d\d+)', of); adv = m_.group(1) if m_ else of
                x = A.setdefault((adv, cc_norm(cc)), [0] * 5)
                x[0] += gm(v, 'ms') + pure * (gm(v, 'r') / Rg if Rg else 1 / len(real))
                x[1] += v.get(OFFER_VISITS, 0) or 0; x[2] += gm(v, 'r'); x[3] += gm(v, 'p'); x[4] += gm(v, 'rev')
        qd._adv = A
    A = qd._adv
    names = {}
    for u, code in ADV.items():
        m_ = re.match(r'(d\d+)', code)
        if m_: names[m_.group(1)] = code
    buyer, geo, dr, osub = parse_filters(arg or '', head)
    def ok(adv, g): return geo_match(g, geo) and (not osub or any(w in names.get(adv, adv).lower() or w == adv for w in osub))
    tot = {}
    for (adv, g), x in A.items():
        if not ok(adv, g): continue
        t = tot.setdefault(adv, [0] * 5)
        for i in range(5): t[i] += x[i]
    flt = ' · '.join(x for x in [geo, ' '.join(osub) if osub else None] if x) or 'усі'
    ln = lambda x: f"{money(x[0])} · ROI <b>{pct(roi(x[4], x[0]))}</b> · EPC ${x[4]/max(x[1],1):.2f} · approve {x[3]/max(x[2],1)*100:.1f}% · ${x[4]/max(x[3],1):.0f}/пок."
    if not head: ln = lambda x: f"EPC ${x[4]/max(x[1],1):.2f} · approve {x[3]/max(x[2],1)*100:.1f}% · ${x[4]/max(x[3],1):.0f}/пок."
    out = [f"🤝 <b>Рекламодавці · {esc(flt)}</b> <i>(30 днів, факт без дольотів)</i>"]
    for adv, t in sorted(tot.items(), key=lambda kv: -kv[1][0])[:8]:
        if t[0] < 300: continue
        out.append(f"\n<b>{esc(names.get(adv, adv))}</b> — " + ln(t))
        geos = sorted([(x[0], g, x) for (a2, g), x in A.items() if a2 == adv and ok(a2, g) and x[0] >= 1000], reverse=True)[:4]
        out += [f"   {g}: " + ln(x) for _, g, x in geos]
    if len(out) == 1: out.append("Немає даних за цим фільтром.")
    return out

_LPN = [0, {}]
def lp_names():
    """landing (prelanding / PWA) uuid -> name, from AIO Tables 'Landing 1' grouping; cached 6 h"""
    if _LPN[1] and time.time() - _LPN[0] < 21600: return _LPN[1]
    tb = 'Tracker\\Other'; md = {'clickhouse_key': 'landing_uuids[1]', 'key': 'landing-position-1', 'model_key': 'column', 'clickhouse_model_key': None, 'type': 'landing'}
    out = {}
    for page in range(1, 8):
        b = {'request': {tb: {'table': tb, 'page': page, 'limit': 100, 'search': '', 'sort_key': 'spend', 'sort_direction': 'desc', 'analytics_position': 1, 'filters': [],
             'dates': [f'{TODAY - dt.timedelta(days=29)} 00:00:00', f'{TODAY} 23:59:59', 'Europe/Kiev'], 'hide_empty_metrics': True, 'show_empty_fields': False,
             'hide_bots': True, 'unwrap_tree': False, 'hide_trash': True, 'event_time_attribution': False, 'back_fix_attribution': False, 'metric_filters': [],
             'metric_definition': md, 'metric_definitions': [], 'meta_spend_attribution_engine_level': 'campaign', 'metrics': [MET['ms']]}}}
        d = aio('tables/data', b)
        if tb not in d: break
        rows = d[tb]['response']['rows']
        for x in rows:
            i = x.get('_identity') or {}
            if i.get('uuid') or x.get('uuid'): out[i.get('uuid') or x.get('uuid')] = (i.get('name') or '').strip()
        if not d[tb]['response'].get('next') or not rows: break
    _LPN[0], _LPN[1] = time.time(), out
    return out

_CR = {}
def _cr_rows(since, until, ev, lp=False):
    """raw rows buyer × campaign × country × offer × day for an arbitrary period (≤10-day pivot chunks), PWA spend allocated by regs"""
    key = (str(since), str(until), ev, lp)
    if key in _CR and time.time() - _CR[key][0] < (3600 if lp else 1200): return _CR[key][1]
    L = []; b = until; step = 2 if lp else 9           # the prelanding dimension makes AIO answers ~5× bigger: smaller chunks
    dims = ['campaign_owner_uuid', 'campaign_uuid', 'location_country_code', 'destination_uuids[1]'] + (['landing_uuids[1]'] if lp else []) + ['created_at_day']
    while b >= since:
        a = max(since, b - dt.timedelta(days=step))
        part = pivot(str(a), str(b), ev, dims)
        if not part and (b - a).days >= 0 and b <= TODAY: raise RuntimeError(f"AIO не віддав дані за {a:%d.%m}–{b:%d.%m}")
        if not lp:
            for v in part: v['group_5'] = v['group_4']; v['group_4'] = ''
        L += part
        b = a - dt.timedelta(days=1)
    names = campaign_names(); lpn = lp_names() if lp else {}; grp = {}
    for v in L: grp.setdefault((v['group_0'], v['group_1'], v['group_2'], v['group_5']), []).append(v)
    out = []
    for (o, c, cc, day), rows in grp.items():
        has = lambda v: gm(v, 'r') or gm(v, 'p') or gm(v, 'rev')
        real = [v for v in rows if (v['group_3'] in DM and DM[v['group_3']][0] != 'IGN') or (v['group_3'] not in DM and has(v))]
        base = {'buyer': OW.get(o, '?'), 'campaign': names.get(c, '') or c, 'country': cc_norm(cc), 'day': day}
        alloc = {id(v): 0.0 for v in real}
        def spread(amount, targets):
            Rg = sum(gm(v, 'r') for v in targets)
            for v in targets: alloc[id(v)] += amount * (gm(v, 'r') / Rg if Rg else 1 / len(targets))
        pure_lp = {}
        for v in rows:
            if v not in real: pure_lp[v['group_4']] = pure_lp.get(v['group_4'], 0) + gm(v, 'ms')
        for lp, amt in pure_lp.items():           # spend without an offer: to the offers behind the same prelanding, else (no prelanding) to all offers
            same = [v for v in real if v['group_4'] == lp]
            if same: spread(amt, same)
            elif lp and amt: out.append(dict(base, landing=lpn.get(lp) or lp[:8], offer='без офера', advertiser='—', direction='?', spend=amt, visits=0, regs=0, purchases=0, revenue=0))
            elif real: spread(amt, real)
            elif amt: out.append(dict(base, landing='без прелендингу', offer='без офера', advertiser='—', direction='?', spend=amt, visits=0, regs=0, purchases=0, revenue=0))
        for v in real:
            of = DM[v['group_3']][0] if v['group_3'] in DM else '?'
            m_ = re.match(r'(d\d+)', of); adv = m_.group(1) if m_ else of
            out.append(dict(base, landing=lpn.get(v['group_4']) or ('без прелендингу' if not v['group_4'] else v['group_4'][:8]),
                            offer=of, advertiser=next((x for x in ADV.values() if x.startswith(adv + ' ')), adv), direction=vert_of(of),
                            spend=gm(v, 'ms') + alloc[id(v)], visits=v.get(OFFER_VISITS, 0) or 0,
                            regs=gm(v, 'r'), purchases=gm(v, 'p'), revenue=gm(v, 'rev')))
    _CR[key] = (time.time(), out)
    return out

def q_pwa(n):
    """🧩 top prelandings (PWA) for 7 days: the buyer's own and the team's (no names), forecast-free fact + late-arrival factor"""
    a, b = TODAY - dt.timedelta(days=7), TODAY - dt.timedelta(days=1)
    try: rows = _cr_rows(a, b, False, True)
    except RuntimeError as e: return [f"⚠️ {e}. AIO зараз перевантажений — спробуй за 5–10 хв."]
    F = CFG.get('creo_factor', 1.12)
    def agg(cond):
        A = {}
        for x in rows:
            if x['landing'] in ('без прелендингу',) or not cond(x): continue
            t = A.setdefault(x['landing'], [0, 0, 0, 0])
            t[0] += x['spend']; t[1] += x['regs']; t[2] += x['purchases']; t[3] += x['revenue']
        return A
    def ln(k, t): return f"• <b>{esc(k)}</b> — {money(t[0])} · ROI <b>{pct(roi(t[3] * F, t[0]))}</b> · CPL ${t[0]/max(t[1],1):.2f} · approve {t[2]/max(t[1],1)*100:.1f}%"
    out = [f"🧩 <b>PWA / прелендинги · {a:%d.%m}–{b:%d.%m}</b>", "<i>ROI з дольотами (оцінка), рейтинг за профітом</i>"]
    if n:
        mine = agg(lambda x: x['buyer'] == n)
        mine = sorted([(k, t) for k, t in mine.items() if t[0] >= 50], key=lambda kv: -(kv[1][3] * F - kv[1][0]))
        geos = {}
        for x in rows:
            if x['buyer'] == n: geos[x['country']] = geos.get(x['country'], 0) + x['spend']
        out += ["", "<b>Твої</b>"] + ([ln(k, t) for k, t in mine[:6]] or ["Немає спенду на прелендингах."])
        top_geo = [g for g, _ in sorted(geos.items(), key=lambda kv: -kv[1])[:3] if g]
        cond = (lambda x: x['country'] in top_geo) if top_geo else (lambda x: True)
        lab = f"Команда на твоїх гео ({', '.join(top_geo)})" if top_geo else "Команда"
    else: cond, lab = (lambda x: True), "Команда"
    team = sorted([(k, t) for k, t in agg(lambda x: cond(x) and x['buyer'] != n).items() if t[0] >= 500], key=lambda kv: -(kv[1][3] * F - kv[1][0]))
    tl = (lambda k, t: f"{'🏆' if t[3] * F >= t[0] else '🔴'} <b>{esc(k)}</b> — CPL ${t[0]/max(t[1],1):.2f} · approve {t[2]/max(t[1],1)*100:.1f}%") if n else ln
    out += ["", f"<b>{lab}</b>" + (" <i>(за профітом; цифри команди — лише CPL і approve)</i>" if n else '')] + ([tl(k, t) for k, t in team[:6]] or ["Мало даних."])
    if len(team) > 3 and not n: out += ["", "Слабкі з великим спендом: " + ', '.join(f"{esc(k)} ({pct(roi(t[3]*F, t[0]))})" for k, t in sorted(team, key=lambda kv: kv[1][3]*F - kv[1][0])[:2] if t[3]*F < t[0])]
    return out

def evening_summary(ads):
    """22:00 — 3 lines per buyer: how the day closed, what to switch off, what to scale tomorrow.
    Numbers as the buyer sees them in AIO: event time (purchases of today, incl. those from earlier clicks), all ads (no min spend)."""
    if LNOW.hour != 22 or not once(f"evening:{TODAY}"): return
    ads = fbtable('Facebook\\Ads', str(TODAY), str(TODAY), 0.5, list(MET.values()), max_pages=40, ev=True) or ads
    TOT = {}
    for v in pivot(str(TODAY), str(TODAY), True, ['campaign_owner_uuid']):
        TOT[OW.get(v['group_0'])] = (gm(v, 'ms'), gm(v, 'r'), gm(v, 'p'), gm(v, 'rev'))
    P = agg_rows(ads, lambda x: ((x.get('facebook_adset') or {}).get('name') or '?').strip())
    by = {}
    for (n, k), d in P.items(): by.setdefault(n, []).append((k, d))
    F = CFG.get('creo_factor', 1.12)
    for n, packs in by.items():
        ms, r_, p_, rev = TOT.get(n) or (sum(d['ms'] for _, d in packs), sum(d['r'] for _, d in packs), sum(d['p'] for _, d in packs), sum(d['rev'] for _, d in packs))
        if ms < 50: continue
        off = [(k, d) for k, d in packs if d['ms'] >= 50 and roi(d['rev'], d['ms']) <= -40 and (lambda be: not be or not d['r'] or d['ms'] / d['r'] >= 1.2 * be[0])(be_for(n, d['camp'] + ' ' + k)[0])]
        up = [(k, d) for k, d in packs if d['ms'] >= 50 and d['p'] >= 3 and roi(d['rev'], d['ms']) >= 30]
        off.sort(key=lambda kd: kd[1]['rev'] - kd[1]['ms']); up.sort(key=lambda kd: -(kd[1]['rev'] - kd[1]['ms']))
        mark = '🟢' if rev > ms else '🔴'
        txt = (f"🌙 <b>Підсумок дня · {esc(n)}</b> <i>(станом на {LNOW:%H:%M}, як в AIO — за часом події)</i>\n{mark} Спенд {money(ms)} · ROI <b>{pct(roi(rev, ms))}</b> · {r_:.0f} рег · {p_:.0f} пок.\n"
               f"✂️ Вимкнути / переробити: " + (', '.join(f"<b>{esc(k)}</b> ({pct(roi(d['rev'], d['ms']))})" for k, d in off[:3]) or 'нічого критичного') + "\n"
               f"🚀 Масштабувати завтра: " + (', '.join(f"<b>{esc(k)}</b> ({pct(roi(d['rev'], d['ms']))}, {d['p']} пок.)" for k, d in up[:3]) or 'поки немає явних кандидатів'))
        send_to_buyer(n, txt)

def team_drop():
    """📉 approve on one offer × country drops at the same time for 3+ buyers (event time, today vs their own last 7 days) → one signal to the head"""
    if LNOW.hour < 12: return
    L = pivot(str(TODAY - dt.timedelta(days=7)), str(TODAY), True, ['campaign_owner_uuid', 'location_country_code', 'destination_uuids[1]', 'created_at_day'])
    A = {}
    for v in L:
        if v['group_2'] not in DM or DM[v['group_2']][0] == 'IGN': continue
        n = OW.get(v['group_0'])
        if n not in BUY: continue
        a = A.setdefault((DM[v['group_2']][0], cc_norm(v['group_1'])), {}).setdefault(n, [0, 0, 0, 0])
        if v['group_3'] == str(TODAY): a[2] += gm(v, 'r'); a[3] += gm(v, 'p')
        else: a[0] += gm(v, 'r'); a[1] += gm(v, 'p')
    for (of, cc), bs in A.items():
        hit = []
        for n, (r7, p7, rt, pt) in bs.items():
            if r7 < 60 or p7 < 6 or rt < 20: continue
            exp = rt * p7 / r7
            if exp >= 3 and pt <= 0.5 * exp: hit.append((n, pt, exp, rt))
        if len(hit) >= 3 and once(f"teamdrop:{of}:{cc}"):
            tot_t = sum(x[1] for x in hit); tot_e = sum(x[2] for x in hit)
            send_head(f"📉 <b>Просідає вся команда: {esc(of)} · {cc}</b>\nУ {len(hit)} баєрів одночасно approve сьогодні вдвічі нижчий за їхню норму: {tot_t:.0f} покупок замість ~{tot_e:.0f}.\n"
                      + '\n'.join(f"• {esc(n)}: {p:.0f} пок. з {rt:.0f} рег (норма ~{e:.0f})" for n, p, e, rt in sorted(hit, key=lambda z: -z[2])[:6])
                      + "\n👉 Схоже на причину поза баєрами: постбек / рекламодавець / трекер. Перевір і попередь команду.")

def custom_report(n, inp, head):
    """flexible report: any period (≤92 days), any grouping, filters; buyers see only their own rows"""
    try:
        since = dt.date.fromisoformat(inp.get('since') or str(TODAY - dt.timedelta(days=6)))
        until = min(TODAY, dt.date.fromisoformat(inp.get('until') or str(TODAY)))
    except ValueError: return "Дати у форматі YYYY-MM-DD."
    if since > until: since, until = until, since
    gb_m = set(inp.get('group_by') or []) <= {'month', 'buyer', 'country', 'direction', 'advertiser', 'offer'}
    if (until - since).days > (184 if gb_m and 'month' in (inp.get('group_by') or []) else 91):
        return "Максимум 92 дні за раз (або до 6 місяців з group_by month) — розбий період."
    ev = (inp.get('mode') or 'fact') == 'aio'
    gb0 = [{'pwa': 'landing', 'prelanding': 'landing'}.get(g, g) for g in (inp.get('group_by') or [])]
    try: rows = _cr_rows(since, until, ev, 'landing' in gb0 or bool(inp.get('landing')))
    except RuntimeError as e: return [f"⚠️ {e} — AIO зараз перевантажений. Скажи користувачу спробувати за 5–10 хв (дані є, просто не відповідає трекер)."]
    gb = [{'pwa': 'landing', 'prelanding': 'landing'}.get(g, g) for g in (inp.get('group_by') or ['buyer'])]
    gb = [g for g in gb if g in ('buyer', 'country', 'offer', 'advertiser', 'direction', 'campaign', 'landing', 'day', 'week', 'month')]
    if not head: gb = [g for g in gb if g != 'buyer']
    F = {k: str(inp.get(k) or '').lower().strip() for k in ('buyer', 'country', 'offer', 'advertiser', 'direction', 'campaign', 'landing')}
    team_mode = [False]
    def ok(x):
        if not team_mode[0] and not head and x['buyer'] != n: return False
        if not team_mode[0] and inp.get('_allow') is not None and x['buyer'] not in inp['_allow']: return False
        for k, f in F.items():
            if not f or (k == 'buyer' and (not head or team_mode[0])): continue
            vals = [w.strip() for w in re.split(r'[,|]', f) if w.strip()]
            if k == 'country':
                if not any(geo_match(x['country'], w.upper()) for w in vals): return False
            elif not any(w in str(x[k]).lower() for w in vals): return False
        return True
    def key(x):
        d = dt.date.fromisoformat(x['day'])
        m = {'week': f"тиждень з {(d - dt.timedelta(days=d.weekday())):%d.%m}", 'month': f"{d:%m.%Y}"}
        return tuple(m.get(g, x.get(g)) for g in gb)
    A = {}
    for x in rows:
        if not ok(x): continue
        t = A.setdefault(key(x), [0] * 5)
        for i, f in enumerate(('spend', 'visits', 'regs', 'purchases', 'revenue')): t[i] += x[f]
    tot = [sum(t[i] for t in A.values()) for i in range(5)]
    sort = inp.get('sort') or ('key' if any(g in gb for g in ('day', 'week', 'month')) else 'spend')
    sk = {'spend': lambda kv: -kv[1][0], 'profit': lambda kv: -(kv[1][4] - kv[1][0]), 'roi': lambda kv: -roi(kv[1][4], kv[1][0]),
          'loss': lambda kv: kv[1][4] - kv[1][0], 'key': lambda kv: kv[0]}.get(sort, lambda kv: -kv[1][0])
    lim = min(int(inp.get('limit') or 30), 80); mn = float(inp.get('min_spend') or 0)
    def ln(t):
        s = f"спенд {money(t[0])} · ROI {pct(roi(t[4], t[0]))} · профіт {money(t[4] - t[0])} · реги {t[2]:.0f} · CPL ${t[0]/max(t[2],1):.1f} · покупки {t[3]:.0f} · approve {t[3]/max(t[2],1)*100:.1f}%"
        if t[1]: s += f" · EPC ${t[4]/t[1]:.2f}"
        return s
    hdr = f"Звіт {since:%d.%m}–{until:%d.%m} ({'як в AIO, з дольотами' if ev else 'факт без дольотів'}); групування: {', '.join(gb) or '—'}; фільтри: " + (', '.join(f'{k}={v}' for k, v in F.items() if v) or 'немає')
    out = [hdr, "РАЗОМ: " + ln(tot)]
    items = [kv for kv in A.items() if kv[1][0] >= mn or kv[1][4] >= mn]
    for k, t in sorted(items, key=sk)[:lim]: out.append(' | '.join(str(x) for x in k) + ': ' + ln(t))
    if len(items) > lim: out.append(f"…ще {len(items) - lim} рядків (збільш limit або звуж фільтр)")
    if not items: out.append("Немає даних за цими фільтрами.")
    if inp.get('compare_team'):
        team_mode[0] = True; gbt = [g for g in gb if g != 'buyer']; T = {}
        for x in rows:
            if not ok(x) or (n and x['buyer'] == n): continue          # team = everyone except the asking buyer
            k = tuple(key(x)[i] for i, g in enumerate(gb) if g != 'buyer'); t = T.setdefault(k, [0] * 5)
            for i, f in enumerate(('spend', 'visits', 'regs', 'purchases', 'revenue')): t[i] += x[f]
        tt = [sum(t[i] for t in T.values()) for i in range(5)]
        if not head:        # buyers never see team spend / ROI / profit / volumes
            ln = lambda t: f"CPL ${t[0]/max(t[2],1):.1f} · approve {t[3]/max(t[2],1)*100:.1f}%" + (f" · EPC ${t[4]/t[1]:.2f}" if t[1] else '')
        out += ["", "КОМАНДА (усі інші баєри разом, без імен" + (" і без тебе" if n else "") + "; ті самі фільтри" + ("; лише CPL / approve / EPC — спенд, ROI і профіт команди баєру не показуються" if not head else '') + "): " + ln(tt)]
        tk = sorted(T.items(), key=lambda kv: kv[0] if sort == 'key' else -kv[1][0])
        for k, t in tk[:lim]:
            if t[0] >= max(mn, 1) or t[4] >= mn: out.append('команда · ' + ' | '.join(str(x) for x in k) + ': ' + ln(t))
        team_mode[0] = False
    return out

def q_rank(qd, n):
    A, C, D = qd.cohort()
    per = {}
    for (b, g, o), x in A.items():
        p = per.setdefault(b, [0] * 5)
        for i in range(5): p[i] += x[i]
    rows = sorted([(x[3] - x[0], b, x) for b, x in per.items() if x[0] >= 300], reverse=True)
    tt = _sum([x for _, _, x in rows])
    out = [f"🏅 <b>Рейтинг за профітом</b> <i>(кліки за 7 днів, прогноз з дольотами)</i>", f"Команда: {money(tt[0])} · ROI {pct(roi(tt[3], tt[0]))}"]
    if not n:
        out += [f"{i}. {'👶 ' if b.lower() in NEWB else ''}<b>{esc(b)}</b> — {money(pf)} · ROI {pct(roi(x[3], x[0]))} · {money(x[0])}" for i, (pf, b, x) in enumerate(rows[:20], 1)]
        return out
    pos = next((i for i, (pf, b, x) in enumerate(rows, 1) if b == n), None)
    if not pos: return out + ["У тебе за 7 днів менше $300 витрат — у рейтинг не потрапляєш."]
    pf, _, x = rows[pos - 1]
    out.append(f"\nТи <b>{pos}-й із {len(rows)}</b>: профіт {money(pf)} · ROI {pct(roi(x[3], x[0]))} · {money(x[0])}")
    if pos > 3: out.append(f"До топ-3 не вистачає {money(rows[2][0] - pf)} профіту")
    if pos > 1: out.append(f"До наступного місця — {money(rows[pos - 2][0] - pf)}")
    return out

def q_accs(qd, n):
    per = {}
    for a in qd.accs:
        b = (a.get('owner') or {}).get('name')
        if b not in BUY or (n and b != n): continue
        st = (a.get('status') or {}).get('status'); t = kyiv(a.get('suspended_at') or '')
        p = per.setdefault(b, {'act': 0, 'ban24': [], 'uns': [], 'low': []})
        nm = (a.get('_identity') or {}).get('name') or str(a.get('facebook_id'))
        if st == 'Active': p['act'] += 1
        if st == 'Disabled' and t and (LNOW - t).total_seconds() < 86400:
            p['ban24'].append(f"{esc(nm)} · {t:%d.%m %H:%M} · {esc((a.get('facebook_disable_reason') or {}).get('status') or 'причина не вказана')}")
        if st == 'Unsettled': p['uns'].append(esc(nm))
        if st == 'Active' and a.get('facebook_is_prepay_account'):
            try: bal = float(a.get('facebook_balance') or 0)
            except Exception: bal = None
            day = (a.get('spend') or 0) / 2
            if bal is not None and day >= 30 and bal < day: p['low'].append(f"{esc(nm)} — ${bal:.0f} при ~{money(day)}/день")
    if not n:
        out = ["🏦 <b>Кабінети по команді</b> (за добу)"]
        out += [f"<b>{esc(b)}</b> — активних {p['act']} · банів {len(p['ban24'])}" + (f" · Unsettled {len(p['uns'])}" if p['uns'] else '') + (f" · мало балансу {len(p['low'])}" if p['low'] else '')
                for b, p in sorted(per.items(), key=lambda kv: -len(kv[1]['ban24'])) if p['ban24'] or p['uns'] or p['low']][:25]
        return out
    p = per.get(n)
    if not p: return [f"🏦 <b>Кабінети · {esc(n)}</b>", "Не бачу твоїх кабінетів із витратами за учора/сьогодні."]
    out = [f"🏦 <b>Кабінети · {esc(n)}</b>", f"Активних із витратами: {p['act']}"]
    out.append(f"🚫 Банів за добу: {len(p['ban24'])}" + ('\n' + '\n'.join('• ' + x for x in p['ban24'][:12]) if p['ban24'] else ''))
    if p['uns']: out.append("💳 Не пройшла оплата (Unsettled): " + ', '.join(p['uns'][:10]))
    if p['low']: out.append("💰 Закінчується баланс:\n" + '\n'.join('• ' + x for x in p['low'][:10]))
    return out


def _video_share(ads2):
    """share of spend on video ads by (buyer, geo) and buyer, yesterday + today"""
    V = {}
    for x in ads2:
        b = (x.get('owner') or {}).get('name')
        if b not in BUY: continue
        gg = geo_of(((x.get('facebook_campaign') or {}).get('name') or '') + ' ' + ((x.get('facebook_adset') or {}).get('name') or '')) or '?'
        vid = bool((x.get('_identity') or {}).get('is_video'))
        for k in ((b, gg), (b, '*')):
            v = V.setdefault(k, [0, 0]); v[0] += x.get('spend') or 0; v[1] += (x.get('spend') or 0) if vid else 0
    return V

def q_vs(qd, n):
    A, C, D = qd.cohort()
    if not n: return ["🆚 Для порівняння вкажи баєра: /vs імʼя"]
    V = _video_share(qd.ads2)
    mine = sorted([(x[0], g, o, x) for (b, g, o), x in A.items() if b == n and g != '?' and o != '?' and x[0] >= 200], reverse=True)[:4]
    out = [f"🆚 <b>Ти проти кращого баєра на твоїх звʼязках</b> · {esc(n)} <i>(кліки за 7 днів, прогноз з дольотами)</i>"]
    if not mine: return out + ["Замало даних: потрібно від $200 на звʼязку гео × офер за 7 днів."]
    head = n not in BUY or False
    for ms, g, o, x in mine:
        oth = [(roi(y[3], y[0]), b, y) for (b, g2, o2), y in A.items() if g2 == g and o2 == o and b != n and y[0] >= 300 and y[1] >= 20]
        team = _sum([y for (b, g2, o2), y in A.items() if g2 == g and o2 == o and b != n])     # team without this buyer
        out.append(f"\n<b>{esc(g)} · {esc(o)}</b>")
        def row(lab, y, vb=None, own=False):
            vs_ = (V.get((vb, g)) or V.get((vb, '*'))) if vb else None
            vtxt = f" · відео {vs_[1]/vs_[0]*100:.0f}%" if vs_ and vs_[0] >= 50 else ''
            if not own: return f"{lab}: CPL ${y[0]/max(y[1],1):.2f}{_apx(y)}{vtxt}"          # other buyers / team: no money, ROI
            return f"{lab}: CPL ${y[0]/max(y[1],1):.2f}{_apx(y)} · ROI <b>{pct(roi(y[3], y[0]))}</b> · {money(y[0])}{vtxt}"
        out.append(row('👤 ти', x, n, True))
        if oth:
            r_, b, y = max(oth)
            out.append(row('🏆 кращий у команді', y, b))
            tips = []
            if y[0] / max(y[1], 1) < 0.85 * x[0] / max(x[1], 1): tips.append('рега в нього дешевша — дивись креативи/аудиторію')
            if _apx(x) != ' · SPL' and y[2] / max(y[1], 1) > 1.15 * x[2] / max(x[1], 1): tips.append('approve вищий — якісніший трафік (плейсменти, вік)')
            vm, vb_ = V.get((n, g)) or V.get((n, '*')), V.get((b, g)) or V.get((b, '*'))
            if vm and vb_ and vm[0] >= 50 and vb_[0] >= 50 and abs(vm[1] / vm[0] - vb_[1] / vb_[0]) >= 0.3:
                tips.append(f"у нього {'більше' if vb_[1]/vb_[0] > vm[1]/vm[0] else 'менше'} відео — спробуй {'відео' if vb_[1]/vb_[0] > vm[1]/vm[0] else 'статику'}")
            if tips and r_ > roi(x[3], x[0]): out.append('   ↳ ' + '; '.join(tips))
            elif r_ <= roi(x[3], x[0]): out.append('   ↳ ти тут кращий у команді 💪')
        else: out.append("   інших баєрів із $300+ на цій звʼязці немає")
        out.append(row('👥 решта команди', team))
    out.append("\n<i>Відео — частка бюджету на відеокреативи за учора й сьогодні.</i>")
    return out

def q_scale(qd, n):
    A, C, D = qd.cohort(); AD = qd.AD
    keys = [k for k in AD if (n is None or k[0] == n) and k[1] != '?' and k[2] != '?']
    rows = []
    for k in keys:
        days = AD[k]
        last3 = [days.get(TODAY - dt.timedelta(days=i), [0] * 5) for i in range(1, 4)]
        prev4 = [days.get(TODAY - dt.timedelta(days=i), [0] * 5) for i in range(4, 8)]
        l, p = _sum(last3), _sum(prev4)
        if l[0] + p[0] < 300 or l[0] < 100: continue
        r3, r4, r7 = roi(l[3], l[0]), roi(p[3], p[0]) if p[0] else None, roi(l[3] + p[3], l[0] + p[0])
        d3, d4 = l[0] / 3, p[0] / 4 if p[0] else 0
        grow = d4 and d3 >= 1.2 * d4
        if r3 < 0 and r7 < 10: v, tip = '🔻', f"зменшуй: останні 3 дні ROI {pct(r3)}"
        elif r3 >= 30 and r7 >= 25:
            if grow and r4 is not None and r3 >= r4 - 10: v, tip = '🚀', f"бюджет уже ріс (${d4:.0f}→${d3:.0f}/день), а ROI тримається — можна ще +30%"
            elif grow: v, tip = '🟢', f"після росту бюджету ROI просів ({pct(r4)}→{pct(r3)}), але ще в запасі — +15–20%"
            else: v, tip = '🚀', "ROI з запасом — пробуй +20–30% бюджету на день"
        elif grow and r4 is not None and r3 < r4 - 15: v, tip = '⏸', f"при рості бюджету ROI просів ({pct(r4)}→{pct(r3)}) — тримай ~${d4:.0f}/день"
        else: v, tip = '⏸', "тримай поточний рівень"
        rows.append((l[0] + p[0], k, v, tip, d3, r3, r7))
    order = {'🚀': 0, '🟢': 1, '⏸': 2, '🔻': 3}
    rows.sort(key=lambda z: (order[z[2]], -z[0]))
    out = [f"📈 <b>Скільки ще влити · {_who(n)}</b> <i>(7 днів по днях, прогноз з дольотами)</i>"]
    if not rows: return out + ["Замало даних: потрібно від $300 на звʼязку за 7 днів."]
    for ms, (b, g, o), v, tip, d3, r3, r7 in rows[:(12 if n else 15)]:
        out.append(f"{v} {'' if n else esc(b) + ': '}<b>{esc(g)} · {esc(o)}</b> — ~{money(d3)}/день · ROI 3 дні {pct(r3)} / 7 днів {pct(r7)}\n   ↳ {tip}")
    out.append("\n<i>Піднімай кроками 20–30% раз на добу, не різко — щоб не скидати навчання.</i>")
    return out

PL_NAMES = {'Facebook_Mobile_Reels': 'FB Reels', 'Instagram_Reels': 'IG Reels', 'Facebook_Marketplace': 'FB Marketplace', 'Others': 'Інші',
            'Facebook_Mobile_Feed': 'FB Feed', 'Instagram_Feed': 'IG Feed', 'Instagram_Stories': 'IG Stories', 'Facebook_Instream_Video': 'FB In-stream відео',
            'Facebook_Stories': 'FB Stories', 'an': 'Audience Network', 'Facebook_Desktop_Feed': 'FB Desktop Feed', 'Instagram_Explore_Grid_Home': 'IG Explore',
            'Facebook_Profile_Feed': 'FB Profile Feed', 'Instagram_Search': 'IG Search', 'Threads_Feed': 'Threads', 'Facebook_Right_Column': 'FB права колонка',
            'Whatsapp_Status': 'WhatsApp Status'}
def placements(camps=None):
    tb = 'Tracker\\Other'
    md = {"clickhouse_key": "string_fields[58ae7ffd-d1c9-412e-aa8c-191480ddc3b9]", "key": "field-58ae7ffd-d1c9-412e-aa8c-191480ddc3b9", "model_key": "column", "clickhouse_model_key": None, "type": "column"}
    b = {'request': {tb: {'table': tb, 'page': 1, 'limit': 100, 'search': '', 'sort_key': '', 'sort_direction': 'desc', 'analytics_position': 1, 'filters': [],
         'dates': [f'{TODAY - dt.timedelta(days=7)} 00:00:00', f'{TODAY - dt.timedelta(days=1)} 23:59:59', 'Europe/Kiev'], 'hide_empty_metrics': True, 'show_empty_fields': False,
         'hide_bots': True, 'unwrap_tree': False, 'hide_trash': True, 'event_time_attribution': False, 'back_fix_attribution': False,
         'metric_filters': ([{'key': 'campaign_uuid', 'type': 'column', 'operator': 'in', 'value': sorted(camps)}] if camps else []),
         'metric_definition': md, 'metric_definitions': [], 'meta_spend_attribution_engine_level': 'campaign', 'metrics': [MET['ms'], MET['rev'], MET['p'], MET['r']]}}}
    d = aio('tables/data', b)
    if tb not in d: log('placements error', json.dumps(d)[:200]); return {}
    out = {}
    for x in d[tb]['response']['rows']:
        k = x.get('_identity') or ''
        k = PL_NAMES.get(k, 'не передано' if (not k or '{' in k) else k)
        o = out.setdefault(k, [0, 0, 0, 0])
        o[0] += mv(x, 'ms'); o[1] += mv(x, 'r'); o[2] += mv(x, 'p'); o[3] += mv(x, 'rev')
    return out

def _ap(x): return f" · approve {x[2]/x[1]*100:.1f}%" if x[1] and x[2] <= x[1] else ''

def q_place(qd, n):
    A, C, D = qd.cohort()
    def kf(vals):
        t = _sum(vals); return t[3] / t[4] if t[4] else 1.0
    T = placements()
    kt = kf([x for x in A.values()])
    out = [f"📍 <b>Плейсменти · {_who(n)}</b> <i>(кліки за 7 днів; ROI з поправкою на доліти)</i>"]
    if not n:
        tt = _sum([v for v in T.values()], 4)
        for k, x in sorted(T.items(), key=lambda kv: -kv[1][0])[:14]:
            if x[0] < 100: continue
            r_ = roi(x[3] * kt, x[0])
            out.append(f"{'🔴' if r_ <= -10 else '🟢' if r_ >= 20 else '⚪️'} <b>{esc(k)}</b> — {money(x[0])} ({x[0]/max(tt[0],1)*100:.0f}%) · CPL ${x[0]/max(x[1],1):.2f}{_ap(x)} · ROI {pct(r_)}")
        return out
    camps = getattr(qd, 'CU', {}).get(n)
    if not camps: return out + ["Не знайшов твоїх кампаній за 7 днів."]
    M = placements(camps)
    km = kf([x for (b, g, o), x in A.items() if b == n])
    tm = _sum([v for v in M.values()], 4)
    if tm[0] < 100: return out + ["Замало витрат за 7 днів (від $100)."]
    r_all = roi(tm[3] * km, tm[0])
    out.append(f"Разом {money(tm[0])} · ROI {pct(r_all)}")
    bad = []
    for k, x in sorted(M.items(), key=lambda kv: -kv[1][0])[:12]:
        if x[0] < 30: continue
        r_ = roi(x[3] * km, x[0]); t = T.get(k)
        tr = (f" · у команди CPL ${t[0]/max(t[1],1):.2f}" if n else f" · у команди {pct(roi(t[3] * kt, t[0]))}") if t and t[0] >= 300 else ''
        sh = x[0] / tm[0]
        mark = '🔴' if (sh >= 0.05 and r_ < 0 and (r_ <= r_all - 15 or r_ <= -30)) else '🟢' if r_ >= max(r_all, 0) + 15 else '⚪️'
        if mark == '🔴': bad.append((k, x[0], r_))
        out.append(f"{mark} <b>{esc(k)}</b> — {money(x[0])} ({sh*100:.0f}%) · CPL ${x[0]/max(x[1],1):.2f}{_ap(x)} · ROI {pct(r_)}{tr}")
    if bad: out += ["", "👉 Спробуй виключити або винести в окремий сетап: " + ', '.join(f"<b>{esc(k)}</b> ({money(ms)}, ROI {pct(r_)})" for k, ms, r_ in bad)]
    else: out += ["", "👍 Явно збиткових плейсментів немає."]
    out.append("<i>Витрати по плейсментах розподілені AIO за кліками — орієнтир, не точна цифра Meta.</i>")
    return out

def q_pack(qd, n, q):
    ql = (q or '').lower().strip()
    hits = {}
    for src, rows in (('2d', qd.ads2), ('t', qd.ads)):
        for x in rows:
            b = (x.get('owner') or {}).get('name')
            if b not in BUY or (n and b != n): continue
            k = ((x.get('facebook_adset') or {}).get('name') or '?').strip()
            if ql not in k.lower(): continue
            h = hits.setdefault((b, k), {'camp': ((x.get('facebook_campaign') or {}).get('name') or ''), 't': x.get('facebook_created_time') or '', '2d': [0] * 4, 't_': [0] * 4, 'ads': {}})
            a = h['2d' if src == '2d' else 't_']
            a[0] += x.get('spend') or 0; a[1] += mv(x, 'r'); a[2] += mv(x, 'p'); a[3] += mv(x, 'rev')
            if src == '2d':
                an = ((x.get('_identity') or {}).get('name') or '?')
                c = h['ads'].setdefault(an, [0] * 4); c[0] += x.get('spend') or 0; c[1] += mv(x, 'r'); c[2] += mv(x, 'p'); c[3] += mv(x, 'rev')
            if x.get('facebook_created_time') and (not h['t'] or x['facebook_created_time'] < h['t']): h['t'] = x['facebook_created_time']
    out = [f"🔎 <b>Пачка «{esc(q)}»</b> · {_who(n)} <i>(факт без дольотів)</i>"]
    if not hits: return out + ["Не знайшов пачок із такою назвою серед витрат за учора й сьогодні (оголошення від $20 за 2 дні або від $10 сьогодні). Перевір написання або вкажи коротшу частину назви."]
    for (b, k), h in sorted(hits.items(), key=lambda kv: -kv[1]['2d'][0])[:3]:
        t, two = h['t_'], h['2d']; y = [max(two[i] - t[i], 0) for i in range(4)]
        be, gg = be_for(b, h['camp'] + ' ' + k)
        ct = kyiv(h['t']) if h['t'] else None
        out.append(f"\n📦 <b>{esc(k)}</b>" + ('' if n else f" · {esc(b)}") + f"\n📍 {esc(h['camp'][:60])}" + (f" · створено {ct:%d.%m %H:%M}" if ct else ''))
        for lab, a in (('сьогодні', t), ('учора (оголошення від $20)', y)):
            if a[0] < 1: continue
            cpl = a[0] / a[1] if a[1] else None
            out.append(f"{lab}: {money(a[0])} · {a[1]} рег" + (f" · CPL ${cpl:.2f}" if cpl else '') + f" · {a[2]} пок. · ROI {pct(roi(a[3], a[0]))}")
        if be: out.append(f"беззбиткова CPL{' ' + gg if gg else ''} (усі твої офери на гео): ${be[0]:.2f} · точніше по оферу — «беззбиткова {gg or ''}»")
        ads = sorted(h['ads'].items(), key=lambda kv: -kv[1][0])[:6]
        if len(ads) > 1: out += ["креативи (учора + сьогодні):"] + [f"  №{esc(an[:25])} — {money(c[0])} · {c[1]} рег · {c[2]} пок. · ROI {pct(roi(c[3], c[0]))}" for an, c in ads]
    if len(hits) > 3: out.append(f"\n…і ще {len(hits) - 3} пачок з таким текстом — уточни назву.")
    return out

QFN = {'stat': q_stat, 'minus': q_minus, 'offers': lambda qd, n: _top(qd, n, 'offer', '🏆 <b>Топ офери</b>'),
       'geo': lambda qd, n: _top(qd, n, 'geo', '🌍 <b>Топ гео</b>'), 'creos': q_creos, 'now': q_now, 'launch': q_launch,
       'rank': q_rank, 'accs': q_accs, 'vs': q_vs, 'scale': q_scale, 'place': q_place, 'pwa': lambda qd, n: q_pwa(n),
       'geooff': lambda qd, n: q_geooff(qd, n), 'meteam': lambda qd, n: q_meteam(qd, n)}

def answer_questions(upd, ads, ads2, accs):
    """answer buyer questions sent since the last run"""
    if '--daily' in sys.argv: return
    first = 'upd' not in S
    if upd: S['upd'] = max(u['update_id'] for u in upd)
    elif first: S['upd'] = S.get('upd', 0) or 0
    if S.get('qa_cmds') != 1 and not DRY:
        tg('setMyCommands', commands=json.dumps([{'command': c, 'description': d} for c, d in QCMDS], ensure_ascii=False)); S['qa_cmds'] = 1
    # announce: head + CEO always (once), buyers only when enabled in config
    ann = S.setdefault('qa_ann', [])
    for h in HEADS:
        if h not in ann:
            QOUT.append((h, MENU_TXT + "\n\n<i>Тобі й Максиму відповіді — по всій команді; по конкретному баєру: /minus імʼя, /stat імʼя…; рейтинг баєрів: /rank</i>", True)); ann.append(h)
    if CFG.get('qa_announce'):
        for b in BUY:
            for c in buyer_chats(b):
                if c not in ann: QOUT.append((c, MENU_TXT, True)); ann.append(c)
    if first: return
    who = {str(c): b for b, cs in (S.get('chats') or {}).items() for c in (cs if isinstance(cs, list) else [cs])}
    qd = QD(ads, ads2, accs); done = set(); ql = S.setdefault('qlog', [])
    for u in upd[-60:]:
        m = u.get('message') or {}
        if u.get('callback_query'):
            cq = u['callback_query']; tg('answerCallbackQuery', callback_query_id=cq['id'], text='Відповім із найближчою перевіркою (до години)')
            m = {'chat': (cq.get('message') or {}).get('chat') or {}, 'from': cq.get('from') or {}, 'date': int(NOW.timestamp()), 'text': cb_text(cq.get('data'))}
        ch = m.get('chat') or {}
        if ch.get('type') != 'private' or (m.get('from') or {}).get('is_bot'): continue
        chat = str(ch.get('id')); head = chat in HEADS
        n = None if head else who.get(chat)
        if not head and n not in BUY: continue
        key, arg = parse_q(m.get('text'), head)
        if not key: continue
        if key == 'pack':
            if not arg: key = 'packhelp'
        elif key == 'be': pass
        elif head and arg:
            n = next((b for b in BUY if b.lower() == arg.lower().lstrip('@')), None)
            if not n:
                QOUT.append((chat, f"Не знайшов баєра «{esc(arg)}». Імена як в AIO, напр.: {esc(', '.join(sorted(BUY)[:8]))}…", False)); continue
        ql.append({'d': str(TODAY), 'h': LNOW.hour, 'n': n or 'HEAD', 'q': key, **({'t': (m.get('text') or '')[:80]} if key == 'unknown' else {})})
        if (chat, key, n, arg) in done: continue
        done.add((chat, key, n, arg))
        if key == 'rank' and not head: key = 'menu'      # ranking is for head/CEO only
        if key == 'start': continue      # welcome is sent by discover_chats / announce
        if key in ('menu', 'unknown'):
            pre = "Не зрозумів питання 🙈 Обери кнопку або сформулюй інакше.\n\n" if key == 'unknown' else ''
            QOUT.append((chat, pre + MENU_TXT, True)); continue
        if key == 'packhelp':
            QOUT.append((chat, "🔎 Напиши назву пачки (або її частину) після слова «пачка», напр.: <b>пачка EN 51</b> або <b>/pack DE топ 12</b>", True)); continue
        try: body = q_pack(qd, n, arg) if key == 'pack' else q_be(qd, n, arg, head) if key == 'be' else QFN[key](qd, n)
        except Exception as e:
            import traceback; traceback.print_exc(); log('ERR qa', key, e)
            body = ["⚠️ Не вдалося зібрати відповідь — спробую з наступною перевіркою, або напиши ще раз."]
        sent_at = kyiv(dt.datetime.fromtimestamp(m.get('date', 0), dt.timezone.utc).isoformat())
        kb_ = True
        if isinstance(body, tuple): _, kb_, body = body
        QOUT.append((chat, '\n'.join(body) + f"\n\n<i>на запит о {sent_at:%H:%M} · дані станом на {LNOW:%H:%M}</i>", kb_))
    cut = str(TODAY - dt.timedelta(days=14)); S['qlog'] = [x for x in ql if x['d'] >= cut][-2000:]

def flush_qa():
    for chat, text, kb in QOUT:
        if DRY: log('---- QA TO', chat, '\n' + text); continue
        parts = split_html(text)
        for i, p in enumerate(parts):
            mk = (kb if isinstance(kb, str) else (KB if 'Питай бота' in text[:80] else KB_SMALL)) if kb and i == len(parts) - 1 else None
            rm = S.setdefault('kbrm', [])
            if str(chat) not in rm and i == len(parts) - 1 and (mk is None or mk == KB_SMALL): mk = KB_RM; rm.append(str(chat))
            r = tg('sendMessage', chat_id=chat, text=p, parse_mode='HTML', disable_web_page_preview='true', reply_markup=mk)
            if not r.get('ok') and r.get('error_code') == 403: note_blocked(chat, r); break
            if not r.get('ok'): tg('sendMessage', chat_id=chat, text=re.sub(r'<[^>]+>', '', p), disable_web_page_preview='true', reply_markup=mk)
            time.sleep(0.4)

# ---------------- main ----------------
S = {}
if __name__ == '__main__':
    try: S, MID = get_state()
    except StateUnreadable as e:            # never start from scratch: that wipes buyer↔chat links and history
        log('STATE UNREADABLE — run skipped', e)
        if not DRY:
            tg('sendMessage', chat_id=CFG['head_chat'], text=f"⚠️ Алертинг: не вдалося прочитати памʼять (Telegram-файл), перевірку {LNOW:%H:%M} пропущено, нічого не скинуто. Наступна спроба — за годину.")
        print('OK: повідомлень 0 (памʼять не прочиталась — пропуск)'); sys.exit(0)
    SRV = srv_state()
    if SRV is None: SRV = {}; SERVER = True; log('srv state unreadable — assume server alive')
    else: SERVER = srv_alive(SRV)
    for _n, _ids in (CFG.get('chat_seed') or {}).items():      # git-backed backup of buyer↔chat links
        _cur = S.setdefault('chats', {}).setdefault(_n, [])
        if not isinstance(_cur, list): _cur = S['chats'][_n] = [_cur]
        for _i in _ids:
            if str(_i) not in {str(x) for x in _cur}: _cur.append(_i)
    SRV['watchers'] = {**(CFG.get('watcher_seed') or {}), **(SRV.get('watchers') or {})}
    for _n, _ids in (SRV.get('chats') or {}).items():          # chats discovered by the bot server
        _cur = S.setdefault('chats', {}).setdefault(_n, [])
        if not isinstance(_cur, list): _cur = S['chats'][_n] = [_cur]
        for _i in _ids:
            if str(_i) not in {str(x) for x in _cur}: _cur.append(_i)
    log('bot server alive' if SERVER else 'bot server not running')
    for _c in (SRV.get('blocked') or {}): note_blocked(_c, {'error_code': 403, 'description': 'blocked (bot server)'})
    CREO_W[:] = [str(c) for u, c in (SRV.get('watchers') or {}).items() if (CFG.get('watchers', {}).get(u) or {}).get('role') == 'creo']
    PM_W[:] = [str(c) for u, c in (SRV.get('watchers') or {}).items() if (CFG.get('watchers', {}).get(u) or {}).get('role') == 'pm']
    MENT_W.clear()
    for _u, _w in (CFG.get('watchers') or {}).items():          # mentor = watcher chat, or the chat(s) of the mentor's own buyer account
        if _w.get('role') != 'mentor': continue
        _cs = [str((SRV.get('watchers') or {}).get(_u))] if (SRV.get('watchers') or {}).get(_u) else buyer_chats(_w.get('self'))
        for _c in _cs: MENT_W.setdefault(_c, set()).update(set(_w.get('buyers') or []) - {_w.get('self')})
    DES_W.clear(); DES_W.update({(CFG['watchers'][u]).get('code'): str(c) for u, c in (SRV.get('watchers') or {}).items() if (CFG.get('watchers', {}).get(u) or {}).get('role') == 'designer'})
    if SRV.get('alive') and not SERVER and once(f"srvdown:{LNOW:%Y%m%d}{LNOW.hour // 6}"):
        _t = kyiv(SRV['alive'])
        send_head(f"⚠️ <b>Бот-сервер (Railway) не працює</b>{f' з {_t:%d.%m %H:%M}' if _t else ''}. Кнопки й AI-Андрій тимчасово відповідають раз на годину.\n👉 Найімовірніше, закінчився тариф або кредит Railway — поповни баланс у Railway → Settings → Plans / Billing. Якщо з оплатою все гаразд — напиши мені в Claude, перевірю логи.")
    first = not S.get('lr')
    try:
        if not S.get('be') or S.get('be_d') != str(TODAY) or S.get('be_ver') != 4:
            S['be'], S['beg'] = compute_be(); S['beco'], S['bed'] = compute_be_co(); S['be_d'] = str(TODAY); S['be_ver'] = 4; log('be', S['be'], len(S['beco']))
        ads = fbtable('Facebook\\Ads', str(TODAY), str(TODAY), 1, list(MET.values()), max_pages=30)        # small ads add up to ~25% of spend: keep everything ≥ $1
        log('ads today', len(ads))
        accs = fbtable('Facebook\\AdAccounts', str(TODAY - dt.timedelta(days=1)), str(TODAY), 1, [])
        log('accounts', len(accs)); learn_owners(ads); learn_owners(accs); UPD = [] if SERVER else fetch_updates(); discover_chats(UPD)
        # bans in last 24h (for summary)
        b24 = {}
        for a in accs:
            n = (a.get('owner') or {}).get('name'); t = kyiv(a.get('suspended_at') or '')
            if n in BUY and t and (LNOW - t).total_seconds() < 86400: b24[n] = b24.get(n, 0) + 1
        S['bans24'] = b24
        if first:
            send_head(f"🟢 <b>Алертинг AIO запущено</b>: баєри {', '.join(BUY)}, перевірка щогодини, зведення о 9:30.\nБани за останню добу: " + ', '.join(f"{k} — {v}" for k, v in b24.items()) + "\nАлерти по баєрах йдуть сюди, доки вони не натиснуть Start у боті.")
        ads2 = fbtable('Facebook\\Ads', str(TODAY - dt.timedelta(days=1)), str(TODAY), 10, list(MET.values()), max_pages=18)     # ≥$10 over 2 days: every 2-day verdict needs far more; saves ~10 slow pages an hour
        if not first: hourly_bans(accs, list(ads2) + list(ads))
        try: load_mix()
        except Exception as e: log('mix err', e)
        log('ads 2d', len(ads2))
        # guard: AIO sometimes returns an empty / partial Meta table (slow or failed request) — then "nobody spends" alerts would be false
        team_now = sum(x.get('spend') or 0 for x in ads); exp_now = sum((S.get('avg7') or {}).values()) * max(LNOW.hour, 1) / 24
        DATA_OK = not (exp_now >= 500 and team_now < 0.15 * exp_now)
        if not DATA_OK:
            log('DATA BAD: team spend today', team_now, 'expected', exp_now)
            if LNOW.hour >= 8 and once(f"databad:{LNOW:%Y%m%d}{LNOW.hour // 6}"):     # at night spend is far below a linear pace: protect silently, don't wake the head
                send_head(f"⚠️ AIO віддав неповні дані по Meta-вкладці (спенд команди {money(team_now)} станом на {LNOW:%H:%M}, очікувалось ~{money(exp_now)}). Алерти «не крутить / зупинилась» за цю перевірку пропущені, щоб не було хибних.")
        SKIP_BAD = {'hourly_stopped', 'hourly_nospend', 'hourly_react', 'hourly_drain_reminders', 'evening_summary'}
        for fn, args in [(hourly_packs, (ads, ads2)), (hourly_drain_reminders, (ads,)), (hourly_react, (ads,)), (hourly_stopped, (ads,)), (hourly_nospend, (ads,)), (stale_check, (ads,)),
                         (hourly_click_novisit, (ads,)), (hourly_rejects, (ads,)), (hourly_launch_verdict, (ads2,)), (hourly_cpm_spike, (ads, ads2)),
                         (hourly_balance, (accs,)), (hourly_offer_stopped, ()), (hourly_day_pace, ()), (creo_digest, ()), (weekly_tips, ()), (evening_summary, (ads,)), (team_drop, ())]:
            if not DATA_OK and fn.__name__ in SKIP_BAD: continue
            _t = time.time()
            try: fn(*args)
            except Exception as e:
                import traceback; traceback.print_exc(); log('ERR', fn.__name__, e)
            log('step', fn.__name__, f'{time.time() - _t:.0f}s')
        try:
            if not SERVER: answer_questions(UPD, ads, ads2, accs)
        except Exception as e:
            import traceback; traceback.print_exc(); log('ERR qa', e)
        if FORCE_DAILY or (S.get('dd') != str(TODAY) and ('--daily' in sys.argv or LNOW.hour >= CFG.get('report_hour', 10))):
            S['dd'] = str(TODAY)          # mark first: a crash must not resend the summary every hour
            daily(ads)
    except Exception as e:
        import traceback; traceback.print_exc()
        if once(f"err:{LNOW:%Y%m%d}{LNOW.hour // 3}"):
            send_head(f"⚠️ Перевірка AIO впала: {esc(str(e))[:300]}")
    S['lr'] = NOW.isoformat(timespec='minutes')
    S['sent'] = {k: v for k, v in S.get('sent', {}).items() if v == str(TODAY)}
    if '--daily' in sys.argv and not DRY:
        hh, mm = CFG.get('send_at', [9, 30])
        wait = (dt.datetime.now(KYIV).replace(hour=hh, minute=mm, second=0) - dt.datetime.now(KYIV)).total_seconds()
        if 0 < wait < 1200: time.sleep(wait)
    newb_digest()
    flush()
    flush_qa()
    set_state(S, MID)
    print(f"OK: повідомлень {len(OUT)}")
