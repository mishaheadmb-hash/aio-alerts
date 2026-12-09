#!/usr/bin/env python3
"""Daily creative analysis (relaunches by image). Resumable: run repeatedly until it prints DONE.
python3 creos_run.py config_public.json secrets.json [--dry]"""
import json, sys, os, time, math, io, re, subprocess, urllib.request, urllib.parse, datetime as dt
from zoneinfo import ZoneInfo
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import creo_tags as CT

CFG = {}
for a in sys.argv[1:]:
    if a.endswith('.json'): CFG.update(json.load(open(a)))
DRY = '--dry' in sys.argv
KYIV = ZoneInfo('Europe/Kyiv'); NOW = dt.datetime.now(dt.timezone.utc); TODAY = NOW.astimezone(KYIV).date()
HEADCHAT = CFG['head_chat']; EXCL = {x.lower() for x in CFG.get('exclude', [])}
CT.DESIGNERS.update({v['code']: v.get('name') for v in CFG.get('watchers', {}).values() if v.get('role') == 'designer' and v.get('code')})
NEWB = {x.lower() for x in CFG.get('newbies', [])}
HEADS = [str(HEADCHAT)] + [str(x) for x in CFG.get('copy_head', [])]
class _B(dict):
    def __contains__(self, n): return bool(n) and n.lower() not in EXCL
    def __getitem__(self, n): return dict.get(self, n) or {}
BUY = _B({n: v for n, v in CFG.get('buyers', {}).items() if n.lower() not in EXCL})
WD = f'/tmp/aio_creo_{TODAY:%Y%m%d}'; os.makedirs(WD, exist_ok=True)
T0 = time.time(); BUDGET = 150
DAYS = CFG.get('creo_days', 21); MIN_SPEND = CFG.get('creo_min_spend', 30)
M = {'ms': '7778dae7-796e-4f0a-bba4-2af86cd72eba', 'rev': '2c813b55-36be-4117-8772-bd715a992fb2',
     'p': 'd01da5e5-3863-4017-98a9-524565500407', 'r': 'c00e48c8-abdd-48db-adff-b0bfde00ec79'}

def http(url, data=None, timeout=150, headers=None):
    h = {'User-Agent': 'curl/8.7.1'}; h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r: return r.read()
def aio(path, body):
    for i in range(7):
        try: d = json.loads(http(f"https://app.aio.tech/api/v1/{path}?token={CFG['aio_token']}", json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'Accept': 'application/json'}))
        except Exception as e: d = {'error': str(e)}
        if 'Heavy' in json.dumps(d)[:300] or 'error' in d: time.sleep(20 + 5 * i); continue
        return d
    return d
def tg(method, **p):
    for i in range(3):
        try: return json.loads(http(f"https://api.telegram.org/bot{CFG['tg_token']}/{method}", urllib.parse.urlencode(p).encode(), timeout=60))
        except urllib.error.HTTPError as e:
            try: return json.loads(e.read())
            except Exception: pass
        except Exception: pass
        time.sleep(3)
    return {'ok': False}
def out_of_time(): return time.time() - T0 > BUDGET

# ---- 1. pull ads (sorted by spend) ----
fa = f'{WD}/ads.json'
st = json.load(open(fa)) if os.path.exists(fa) else {'page': 1, 'rows': [], 'done': False}
tb = 'Facebook\\Ads'
md = {"clickhouse_key": "meta_ad_ad_id", "key": "meta_ad_ad_id", "model_key": "facebook_id", "clickhouse_model_key": None, "type": "column"}
since = TODAY - dt.timedelta(days=DAYS)
while not st['done'] and not out_of_time():
    b = {'request': {tb: {'table': tb, 'page': st['page'], 'limit': 100, 'search': '', 'sort_key': 'spend', 'sort_direction': 'desc', 'analytics_position': 1,
         'filters': [], 'dates': [f'{since} 00:00:00', f'{TODAY} 23:59:59', 'Europe/Kiev'], 'hide_empty_metrics': True, 'show_empty_fields': False, 'hide_bots': True,
         'unwrap_tree': False, 'hide_trash': True, 'event_time_attribution': False, 'back_fix_attribution': False, 'metric_filters': [], 'metric_definition': md,
         'metric_definitions': [], 'meta_spend_attribution_engine_level': 'campaign', 'metrics': list(M.values())}}}
    d = aio('tables/data', b)
    if tb not in d: print('pull error', json.dumps(d)[:200]); break
    r = d[tb]['response']
    for x in r['rows']:
        o = (x.get('owner') or {}).get('name')
        if o not in BUY: continue
        i = x.get('_identity') or {}
        def mv(k):
            v = x.get('metric_' + M[k], 0); return (v.get('value') if isinstance(v, dict) else v) or 0
        st['rows'].append({'o': o, 'id': i.get('uuid'), 'ad': i.get('name'), 'th': i.get('thumbnail_url') or i.get('preview_image'),
                           'set': (x.get('facebook_adset') or {}).get('name'), 'camp': (x.get('facebook_campaign') or {}).get('name'),
                           't': x.get('facebook_created_time'), 'status': x.get('status'), 'ms': x.get('spend') or 0,
                           'rev': mv('rev'), 'p': mv('p'), 'r': mv('r')})
    st['page'] += 1
    if not r.get('next') or not r['rows'] or min((x.get('spend') or 0) for x in r['rows']) < MIN_SPEND: st['done'] = True
    json.dump(st, open(fa, 'w'))
if not st['done']: print(f"CONTINUE (ads page {st['page']}, rows {len(st['rows'])})"); sys.exit(0)

# ---- 2. fingerprints ----
fh = f'{WD}/hash.json'
H = json.load(open(fh)) if os.path.exists(fh) else {}
def dhash(im, n=12):
    im = im.convert('L').resize((n + 1, n)); px = list(im.getdata()); bits = 0
    for rr in range(n):
        for c in range(n): bits = (bits << 1) | (px[rr * (n + 1) + c] > px[rr * (n + 1) + c + 1])
    return bits
todo = [x for x in st['rows'] if x['th'] and x['id'] not in H]
for x in todo:
    if out_of_time(): break
    try: H[x['id']] = dhash(Image.open(io.BytesIO(http(x['th'], timeout=20))))
    except Exception: H[x['id']] = None
json.dump(H, open(fh, 'w'))
if any(x['th'] and x['id'] not in H for x in st['rows']): print(f"CONTINUE (hashed {len(H)} of {sum(1 for x in st['rows'] if x['th'])})"); sys.exit(0)

# placeholder hashes (e.g. "Privacy Check Fail"): any hash shared by >= 15 ads of different packs
from collections import Counter
cnt = Counter(h for h in H.values() if h is not None)
PLACE = {h for h, c in cnt.items() if c >= 15}

# ---- 3. cluster & score ----
FAC = CFG.get('creo_factor', 1.12)
def pois_le(k, e): return sum(math.exp(-e) * e ** i / math.factorial(i) for i in range(int(k) + 1)) if e > 0 else 1
def money(v): return f"${v:,.0f}".replace(',', ' ')
def esc(s): return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
res = {}
for o in sorted({x['o'] for x in st['rows']}):
    rows = [x for x in st['rows'] if x['o'] == o and H.get(x['id']) is not None and H[x['id']] not in PLACE]
    allrows = [x for x in st['rows'] if x['o'] == o]
    P = sum(x['p'] for x in allrows)
    if P < 10 or not rows: continue
    cpa = sum(x['ms'] for x in allrows) / P
    cl = []
    for x in sorted(rows, key=lambda x: x['t'] or ''):
        h = H[x['id']]
        for c in cl:
            if bin(c['h'] ^ h).count('1') <= 8: c['ads'].append(x); break
        else: cl.append({'h': h, 'ads': [x]})
    good, bad, burn = [], [], []
    for c in cl:
        L = {}
        for x in c['ads']:
            d = L.setdefault(x['set'] or '?', {'set': x['set'] or '?', 't': x['t'] or '', 'ms': 0, 'rev': 0, 'p': 0, 'r': 0, 'ads': set()})
            d['ms'] += x['ms']; d['rev'] += x['rev']; d['p'] += x['p']; d['r'] += x['r']; d['ads'].add(x['ad'] or '?'); d['t'] = min(d['t'], x['t'] or d['t'])
        launches = sorted(L.values(), key=lambda d: d['t'])
        if len(launches) < 2: continue
        ms = sum(d['ms'] for d in launches); p = sum(d['p'] for d in launches); rev = sum(d['rev'] for d in launches) * FAC
        if ms < 100: continue
        roi = (rev - ms) / ms * 100; pos = sum(1 for d in launches if d['rev'] * FAC > d['ms'])
        tg_ = next((t for x in reversed(c['ads']) for t in (CT.parse(x['ad']), CT.parse(x['set'])) if t), None)
        item = {'th': c['ads'][-1]['th'], 'launches': launches, 'ms': ms, 'p': p, 'roi': roi, 'pos': pos, 'exp': ms / cpa, 'tag': tg_}
        lr = [((d['rev'] * FAC - d['ms']) / d['ms'] * 100 if d['ms'] else 0) for d in launches]
        early = [d for d in launches[:-2]]
        if len(launches) >= 3 and early and sum(d['ms'] for d in early) >= 80:
            er = (sum(d['rev'] for d in early) * FAC - sum(d['ms'] for d in early)) / sum(d['ms'] for d in early) * 100
            if er >= 20 and lr[-1] < 0 and lr[-1] < lr[-2] and launches[-1]['ms'] >= 40:
                item['early_roi'] = er; burn.append(item); continue
        if p >= 6 and roi >= 30 and pos >= math.ceil(len(launches) * 2 / 3): good.append(item)
        elif (pois_le(p, ms / cpa) < 0.1 and roi <= -20) or (roi <= -30 and launches[-1]['rev'] * FAC < launches[-1]['ms']): bad.append(item)
    res[o] = {'good': sorted(good, key=lambda i: -i['roi'] * min(i['p'], 20)), 'bad': sorted(bad, key=lambda i: -i['ms']), 'burn': burn, 'cpa': cpa,
              'n': len(cl), 'relaunched': sum(1 for c in cl if len({x['set'] for x in c['ads']}) >= 2), 'cover': f"{len(rows)}/{len(allrows)}"}

def launch_lines(i):
    out = []
    for d in i['launches'][-5:]:
        r = (d['rev'] * FAC - d['ms']) / d['ms'] * 100 if d['ms'] else 0
        out.append(f"   {(d['t'] or '')[8:10]}.{(d['t'] or '')[5:7]} · {esc(d['set'][:28])} №{esc(','.join(sorted(d['ads']))[:8])} · {money(d['ms'])} · {d['p']} пок. · <b>{r:+.0f}%</b>")
    if len(i['launches']) > 5: out.insert(0, f"   …ще {len(i['launches'])-5} ранніх запусків")
    return out

def tagline(i): return (f"\n🏷 {esc(CT.label(i.get('tag')))}" if i.get('tag') else '')

def caption(o, i, kind):
    if kind == 'burn':
        alt = res[o]['good'][:3]
        repl = ('\n🔄 На заміну — твої стабільні: ' + '; '.join(f"{esc(g['launches'][-1]['set'][:22])} №{esc(','.join(sorted(g['launches'][-1]['ads']))[:6])} ({g['roi']:+.0f}%)" for g in alt)) if alt else ''
        return ('\n'.join([f"📉 <b>Креатив вигорає</b> · {esc(o)}{tagline(i)}", f"Перші запуски: ROI {i['early_roi']:+.0f}%, останні — у мінусі"] + launch_lines(i) + ['👉 Готуй заміну, не перезапускай цей у нових пачках' + repl]))[:1020]
    if kind == 'good': head = f"🟢 <b>Стабільний креатив</b> — {len(i['launches'])} запуски, у плюсі {i['pos']}"; tip = '👉 Перезапускай у нових пачках / гео'
    else: head = f"🔴 <b>Креатив не заходить</b> — {len(i['launches'])} запуски"; tip = f"👉 Очікувалось ~{i['exp']:.0f} пок. (CPA ${res[o]['cpa']:.0f}), більше не перезапускай"
    return '\n'.join([f"{head} · {esc(o)}{tagline(i)}", f"Разом: {money(i['ms'])} · {i['p']} пок. · ROI з дольотами <b>{i['roi']:+.0f}%</b>"] + launch_lines(i) + [tip])[:1020]

# ---- 4. send (not before 09:30 Kyiv) ----
_send_at = dt.datetime.now(KYIV).replace(hour=CFG.get('send_at', [9, 30])[0], minute=CFG.get('send_at', [9, 30])[1], second=0)
_wait = (_send_at - dt.datetime.now(KYIV)).total_seconds()
if not DRY and 0 < _wait < 3600:
    time.sleep(min(_wait, 140))
    if (_send_at - dt.datetime.now(KYIV)).total_seconds() > 0: print('CONTINUE (waiting for 09:30)'); sys.exit(0)

state_chats = {}; CREO_W = []; PM_W = []; DES_W = {}; MENT_W = {}
try:
    pm = (tg('getChat', chat_id=HEADCHAT).get('result') or {}).get('pinned_message') or {}
    t = pm.get('text') or ''
    if 'MAS2:' in t:
        ptr = json.loads(t.split('MAS2:', 1)[1]); fp = tg('getFile', file_id=ptr['fid'])['result']['file_path']
        state_chats = json.loads(http(f"https://api.telegram.org/file/bot{CFG['tg_token']}/{fp}")).get('chats', {})
        if ptr.get('srv'):          # bot server state: chats discovered by the server + creative watchers
            fp2 = tg('getFile', file_id=ptr['srv']['fid'])['result']['file_path']
            srv = json.loads(http(f"https://api.telegram.org/file/bot{CFG['tg_token']}/{fp2}"))
            for n_, ids in (srv.get('chats') or {}).items():
                cur = state_chats.setdefault(n_, [])
                if not isinstance(cur, list): cur = state_chats[n_] = [cur]
                cur += [i for i in ids if str(i) not in {str(x) for x in cur}]
            CREO_W = [str(c_) for u, c_ in (srv.get('watchers') or {}).items() if (CFG.get('watchers', {}).get(u) or {}).get('role') == 'creo']
            PM_W = [str(c_) for u, c_ in (srv.get('watchers') or {}).items() if (CFG.get('watchers', {}).get(u) or {}).get('role') == 'pm']
            for u, w_ in (CFG.get('watchers') or {}).items():
                if w_.get('role') != 'mentor': continue
                v_ = (srv.get('watchers') or {}).get(u)
                cs_ = [v_] if v_ else (state_chats.get(w_.get('self')) or [])
                for c_ in (cs_ if isinstance(cs_, list) else [cs_]): MENT_W.setdefault(str(c_), set()).update(set(w_.get('buyers') or []) - {w_.get('self')})
            DES_W = {CFG['watchers'][u]['code']: str(c_) for u, c_ in (srv.get('watchers') or {}).items() if (CFG.get('watchers', {}).get(u) or {}).get('role') == 'designer'}
except Exception as e: print('state read', e)

def deliver(chat, items_kinds, o):
    for i, kind in items_kinds:
        cap = caption(o, i, kind)
        if DRY: print('---- PHOTO to', chat, i['th'][:60], '\n' + cap); continue
        r = tg('sendPhoto', chat_id=chat, photo=i['th'], caption=cap, parse_mode='HTML')
        if not r.get('ok'): tg('sendMessage', chat_id=chat, text=cap, parse_mode='HTML')
        time.sleep(0.5)

summary = [f"🖼 <b>Креативи за перезапусками</b> · {DAYS} днів (той самий креатив знайдено за зображенням)"]
def chats_of(o):
    v = state_chats.get(o) or BUY[o].get('chat')
    return [str(x) for x in (v if isinstance(v, list) else [v])] if v else []
for o, r in sorted(res.items(), key=lambda kv: -(len(kv[1]['good']) + len(kv[1]['bad']))):
    chats = chats_of(o)
    items = [(i, 'good') for i in r['good']] + [(i, 'burn') for i in r.get('burn', [])] + [(i, 'bad') for i in r['bad']]
    summary.append(('👶 ' if o.lower() in NEWB else '') + f"<b>{esc(o)}</b>: креативів {r['n']}, перезапускались {r['relaunched']} · 🟢 {len(r['good'])} · 📉 {len(r.get('burn', []))} · 🔴 {len(r['bad'])} · превʼю {r['cover']}" + ('' if chats else ' · ⚪️'))
    if not items: continue
    for ch in chats: deliver(ch, items, o)
    for ch in CREO_W:
        if ch not in chats: deliver(ch, items, o)
    for mc, bs in MENT_W.items():
        if o in bs and mc not in chats: deliver(mc, items, o)
    if o.lower() in NEWB:
        for h in HEADS:
            if h not in chats: deliver(h, items, o)
    elif not chats and BUY[o].get('fwd'): deliver(HEADCHAT, items, o)
# tag analytics (design team naming), for head + creative watchers
def tag_report():
    rows = st['rows']; tot = sum(x['ms'] for x in rows) or 1
    per, agg, tagged = {}, {}, 0
    for x in rows:
        t = CT.parse(x['ad']) or CT.parse(x['set'])
        b = per.setdefault(x['o'], [0, 0]); b[0] += x['ms']
        if not t: continue
        b[1] += x['ms']; tagged += x['ms']
        keys = [('Формат', t['fmt']), ('Хто робив', CT.maker_label(t['maker'])), ('Шаблон', 'без шаблону' if not t['tpl'] else f"шаблон {t['tpl']}")]
        keys += [(cat, lab) for cat, labs in t['tags'].items() for lab in labs]
        for k in keys:
            a = agg.setdefault(k, [0, 0, 0, 0]); a[0] += x['ms']; a[1] += x['rev'] * FAC; a[2] += x['p']; a[3] += x['r']
    cov = sorted(per.items(), key=lambda kv: -kv[1][0])[:20]
    out = [f"🏷 <b>Креативи за тегами</b> · {DAYS} днів, ROI з дольотами",
           f"Підписано за шифром: <b>{tagged / tot * 100:.0f}%</b> спенду ({money(tagged)} з {money(tot)})",
           "По баєрах (частка підписаного спенду): " + ', '.join(f"{esc(o)} {b[1] / b[0] * 100:.0f}%" for o, b in cov if b[0] >= 200)]
    if tagged < CFG.get('tags_min_spend', 2000):
        out.append(f"\nЗамало підписаних креативів для висновків (потрібно від {money(CFG.get('tags_min_spend', 2000))}). Що більше баєрів підписують пачки й оголошення шифром — то точніший розбір.")
        return out
    cats = {}
    for (cat, lab), a in agg.items():
        if a[0] >= CFG.get('tags_min_value', 300): cats.setdefault(cat, []).append((lab, a))
    for cat, L in sorted(cats.items(), key=lambda kv: -sum(a[0] for _, a in kv[1])):
        if len(L) < 2: continue
        out.append(f"\n<b>{esc(cat)}</b>")
        for lab, a in sorted(L, key=lambda z: -((z[1][1] - z[1][0]) / z[1][0])):
            r_ = (a[1] - a[0]) / a[0] * 100
            out.append(f"{'🟢' if r_ >= 20 else '🔴' if r_ <= -15 else '⚪️'} {esc(lab)} — {money(a[0])} ({a[0] / tagged * 100:.0f}%) · {a[2]} пок. · ROI <b>{r_:+.0f}%</b>" + (f" · CPA ${a[0] / a[2]:.0f}" if a[2] else ''))
    out.append("\n<i>Розбір за назвами пачок і оголошень; дрібні помилки в шифрі (дата, _ та -) бот розпізнає. Один креатив має кілька тегів, тож суми по категорії не дорівнюють 100%.</i>")
    return out
try:
    TRL = tag_report(); TR = '\n'.join(TRL)
    for h in PM_W:                      # PM: only naming coverage (who signs creatives), no ROI
        cov = '\n'.join(TRL[:3] + ["👉 Нагадай баєрам підписувати пачки й оголошення шифром дизайн-відділу."])
        if DRY: print('---- TAGS(PM) TO', h, '\n' + cov); continue
        tg('sendMessage', chat_id=h, text=re.sub(r' \(\$[^)]*\)', '', cov)[:4000], parse_mode='HTML')
    for h in HEADS + CREO_W:
        if DRY: print('---- TAGS TO', h, '\n' + TR); continue
        tg('sendMessage', chat_id=h, text=TR[:4000], parse_mode='HTML')
except Exception as e: print('tag report error', e)
# designers: each gets the stats of their own creatives (code at the end of the cipher)
for code, ch in DES_W.items():
    try:
        lines, photos = CT.designer_report(st['rows'], code, FAC, DAYS)
        if DRY: print('---- DESIGNER', code, ch, '\n' + '\n'.join(lines), len(photos)); continue
        for th, cap in photos[:5]:
            r_ = tg('sendPhoto', chat_id=ch, photo=th, caption=cap[:1020], parse_mode='HTML'); time.sleep(0.5)
        tg('sendMessage', chat_id=ch, text='\n'.join(lines)[:4000], parse_mode='HTML')
    except Exception as e: print('designer report error', code, e)
# team best
allg = [(o, i) for o, r in res.items() for i in r['good']]
for h in HEADS + CREO_W:
    if DRY: print('---- TO', h, '\n' + '\n'.join(summary)); continue
    tg('sendMessage', chat_id=h, text='\n'.join(summary), parse_mode='HTML')
top = sorted(allg, key=lambda x: -x[1]['roi'] * min(x[1]['p'], 20))[:CFG.get('creo_top_team', 10)]
if top:
    msg = '🏆 <b>Топ-10 креативів команди</b> (стабільні за перезапусками, з дольотами)\n' + '\n'.join(f"{k+1}. <b>{esc(o)}</b> — {len(i['launches'])} запуски · {money(i['ms'])} · {i['p']} пок. · ROI {i['roi']:+.0f}%" for k, (o, i) in enumerate(top))
    weekly_des = list(DES_W.values()) if dt.datetime.now(KYIV).weekday() == 0 else []   # Mondays: designers get the team top too
    for h in HEADS + CREO_W + weekly_des:
        if DRY: print('---- TO', h, msg); continue
        tg('sendMessage', chat_id=h, text=(msg.replace('🏆 <b>Топ-10 креативів команди</b>', '🏆 <b>Тижневий рейтинг: топ-10 креативів команди</b>') if h in weekly_des else msg), parse_mode='HTML')
        for k, (o, i) in enumerate(top):
            cap = f"🏆 #{k+1} · " + caption(o, i, 'good')
            tg('sendPhoto', chat_id=h, photo=i['th'], caption=cap[:1020], parse_mode='HTML'); time.sleep(0.5)
print('DONE', {o: (len(r['good']), len(r['bad'])) for o, r in res.items()})
