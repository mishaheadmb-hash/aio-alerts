"""Weekly accuracy check of alert decisions (⚡ ріж / 🟡 тримай / 🧪 вердикти) for the last 7 days.
Reads alog from the alerting memory, pulls per-day Meta ad stats from AIO and checks what happened to each pack afterwards.
Usage: python3 eval_alerts.py config_public.json secrets.json [--send]   (read-only towards AIO; --send posts the result to the head)"""
import sys, json, collections, datetime as dt
sys.argv = [sys.argv[0]] + sys.argv[1:]
SEND = '--send' in sys.argv
import run as R

S = R.S if getattr(R, 'S', None) else {}
if not S:
    p, _ = R.pinned_ptr(); S = R.read_doc(p['fid'])
F = R.CFG.get('creo_factor', 1.12)
days = [R.TODAY - dt.timedelta(days=i) for i in range(7, 0, -1)]          # D-7 … D-1
A = {}
from concurrent.futures import ThreadPoolExecutor
def pull(d): return d, R.fbtable('Facebook\\Ads', str(d), str(d), 15, list(R.MET.values()), max_pages=8)   # packs with decisions spend ≥$50/day
pulled = [pull(d) for d in days]          # sequential: AIO allows only 3 concurrent requests per account (shared with alerts and the bot)
for d, rows in pulled:
    X = {}
    for x in rows:
        k = f"{(x.get('owner') or {}).get('name')}|{((x.get('facebook_adset') or {}).get('name') or '?').strip()}"
        a = X.setdefault(k, [0, 0, 0, 0]); a[0] += x.get('spend') or 0; a[1] += R.mv(x, 'r'); a[2] += R.mv(x, 'p'); a[3] += R.mv(x, 'rev')
    A[str(d)] = X; print('day', d, len(rows), flush=True)

def roi(ms, rev): return (rev * F - ms) / ms * 100 if ms else 0
res = collections.defaultdict(collections.Counter); miss = collections.defaultdict(list); seen = set()
first = str(days[0]); last = str(days[-1])
for x in S.get('alog') or []:
    d = x['d']
    if d < first or d >= last: continue                     # need the next day to judge
    key = (x['kind'], x['n'], x['k'], d)
    if key in seen: continue
    seen.add(key)
    f = A.get(d, {}).get(f"{x['n']}|{x['k']}")
    nd = str(dt.date.fromisoformat(d) + dt.timedelta(days=1)); nx = A.get(nd, {}).get(f"{x['n']}|{x['k']}")
    K = {'drain': '⚡ ріж', 'hold': '🟡 тримай'}.get(x['kind'], '🧪 ' + (x.get('v') or '?'))
    if not f: continue
    post = [f[0] - x['ms'], f[3] - x['rev']]
    if x['kind'] == 'drain':
        ms = post[0] + (nx[0] if nx else 0); rv = post[1] + (nx[3] if nx else 0)
        if ms < 20: res[K]['зрізали одразу'] += 1; continue
        ok = roi(ms, rv) < 0
    elif x['kind'] == 'hold':
        ms = post[0] + (nx[0] if nx else 0); rv = post[1] + (nx[3] if nx else 0)
        if ms < 20: res[K]['вимкнули'] += 1; continue
        ok = roi(ms, rv) >= -15
    else:
        if not nx or nx[0] < 20: res[K]['наступного дня майже без спенду'] += 1; continue
        ms, rv = nx[0], nx[3]
        ok = (roi(ms, rv) >= 0) if x.get('v') == '🟢' else (roi(ms, rv) < 0) if x.get('v') == '🔴' else (roi(ms, rv) >= -20)
    res[K]['правий' if ok else 'хибний'] += 1
    if not ok: miss[K].append((x['n'], x['k'], round(ms), round(roi(ms, rv))))

out = [f"🎯 <b>Влучність алертів · {days[0]:%d.%m}–{days[-2]:%d.%m}</b> <i>(що було з пачкою далі, ROI з дольотами ~×{F})</i>", ""]
for K in ['⚡ ріж', '🟡 тримай', '🧪 🟢', '🧪 🟡', '🧪 🔴']:
    c = res.get(K)
    if not c: continue
    tot = c['правий'] + c['хибний']
    extra = ', '.join(f"{k} {v}" for k, v in c.items() if k not in ('правий', 'хибний'))
    out.append(f"{K}: <b>{c['правий']} з {tot}</b> праві ({c['правий']/tot*100:.0f}%)" + (f" · {extra}" if extra else '') if tot else f"{K}: {extra}")
    for n, k, ms, r in sorted(miss.get(K, []), key=lambda z: -z[2])[:2]:
        out.append(f"   ✗ {R.esc(n)} · {R.esc(k[:40])} — потім {R.money(ms)}, ROI {r:+d}%")
txt = '\n'.join(out)
print(txt)
if SEND: R.tg('sendMessage', chat_id=R.CFG['head_chat'], text=txt[:3900], parse_mode='HTML')
print('EVAL DONE')
