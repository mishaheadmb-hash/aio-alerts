"""Creative naming of the design team: 2026-09-26_Matvii_eng_S12-R-F-AS-YA-BB-DOM_D
date of the creative (Trello card) _ buyer _ geo _ cipher (template S/V+n, then tag codes from the TAGS sheet) _ maker (D designer / B buyer).
Tolerant to human errors in the date, underscores and dashes. Codes: creo_tags.json (from the sheet «Таблица с категориями TAGS»)."""
import re, json, os
CODE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'creo_tags.json'), encoding='utf-8'))
DATE=re.compile(r'(20\d{2})\s*[-_.]?\s*(\d{1,2})\s*[-_.]?\s*(\d{1,2})')
MK=re.compile(r'^(D\d{0,2}|B)$')
GRP=re.compile(r'(?<![A-Za-z0-9])([SsVv]\d{1,3})((?:\s*[-–_.]\s*[A-Za-z0-9]{1,4})+)')
def parse(name):
    """tolerant parser of '2026-09-26_Matvii_eng_S12-R-F-AS-YA-BB-DOM_D' inside any adset / ad name"""
    if not name: return None
    m=GRP.search(name)
    if not m: return None
    fmt=m.group(1).upper(); toks=[t.upper() for t in re.split(r'\s*[-–_.]\s*', m.group(2)) if t]
    tags={}; unk=[]; maker=None
    for i,t in enumerate(toks):
        if MK.match(t) and i==len(toks)-1 and i>0: maker=t; continue
        if t in CODE:
            for cat,lab in CODE[t]: tags.setdefault(cat,[]).append(lab)
        else: unk.append(t)
    tail=name[m.end():]
    mm=re.match(r'\s*[_\- ]+\s*([DBdb]\s*\d{0,2})(?![A-Za-z0-9])', tail)
    if mm: maker=re.sub(r'\s','',mm.group(1)).upper()
    head=name[:m.start()]
    d=DATE.search(head); date=None; buyer=geo=None
    if d:
        date=f"{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}"
        mid=[x for x in re.split(r'[_\s]+', head[d.end():]) if x.strip('-_ ')]
        if mid: buyer=mid[0]
        if len(mid)>1: geo=mid[-1]
    code=m.group(0)
    if maker and MK.match(toks[-1] if toks else ''): code=re.sub(r'\s*[-–_.]\s*[A-Za-z0-9]{1,4}$','',code)
    return {'fmt':'відео' if fmt[0]=='V' else 'статика','tpl':int(fmt[1:]),'tags':tags,'unk':unk,'maker':maker,'date':date,'buyer_tag':buyer,'geo':geo,'code':code}

def label(t):
    """short human line: статика · шаблон 12 · Реалистичная · Азиатка · … · дизайнер"""
    if not t: return ''
    parts = [t['fmt'] + (f" · шаблон {t['tpl']}" if t['tpl'] else ' без шаблону')]
    for cat, labs in t['tags'].items(): parts += labs
    if t['maker']: parts.append(maker_label(t['maker']))
    return ' · '.join(parts)

DESIGNERS = {}          # code (D1…) -> name, filled from config watchers
def maker_label(mk):
    if not mk: return 'не вказано'
    if mk == 'B': return 'баєр'
    return f"дизайнер {DESIGNERS.get(mk, mk)}" if mk != 'D' else 'дизайнер'

def designer_report(rows, code, fac=1.12, days=7, full=True):
    """per-creative stats for one designer. rows: [{o, ad, set, ms, rev, p, r, status, th}] at ad level.
    A creative = same date + cipher (template + tags) signed with the designer code. Returns (lines, photos[(th, caption)])."""
    def m(v): return f"${v:,.0f}".replace(',', ' ')
    def e(s): return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    C = {}
    for x in rows:
        t = parse(x.get('ad')) or parse(x.get('set'))
        if not t or (t['maker'] or '') != code: continue
        k = (t['date'] or '', re.sub(r'[\s_\-–.]+', '-', t['code'].upper()))
        c = C.setdefault(k, {'t': t, 'ms': 0, 'rev': 0, 'p': 0, 'r': 0, 'buyers': set(), 'sets': set(), 'rej': 0, 'th': None, 'thms': 0})
        c['ms'] += x['ms']; c['rev'] += x['rev'] * fac; c['p'] += x['p']; c['r'] += x['r']
        c['buyers'].add(x['o']); c['sets'].add(x.get('set') or '?')
        st = x.get('status') or ''
        if 'Disapproved' in st or 'With Issues' in st or 'Rejected' in st: c['rej'] += 1
        if x.get('th') and x['ms'] >= c['thms']: c['th'] = x['th']; c['thms'] = x['ms']
    nm = DESIGNERS.get(code, code)
    if not C:
        return [f"🎨 <b>Твої креативи · {e(nm)} ({code})</b> · {days} днів", "",
                f"Поки не знайшов жодного оголошення з твоїм шифром <b>{code}</b> в кінці назви за {days} днів.",
                f"👉 Попроси баєрів, щоб у назві пачки або оголошення був повний шифр, напр. <code>2026-12-08_Konor_de_S12-R-F-AS_{code}</code>. Як тільки зʼявляться витрати — статистика прийде сюди."], []
    def roi(c): return (c['rev'] - c['ms']) / c['ms'] * 100 if c['ms'] else 0
    def verdict(c):
        r = roi(c)
        if c['ms'] < 50 or (c['p'] < 3 and r > -40): return '⚪️'
        return '🟢' if r >= 20 else '🔴' if r <= -20 else '🟡'
    L = sorted(C.values(), key=lambda c: -c['ms'])
    ms = sum(c['ms'] for c in L); rv = sum(c['rev'] for c in L); p = sum(c['p'] for c in L)
    cnt = {k: sum(1 for c in L if verdict(c) == k) for k in ('🟢', '🟡', '🔴', '⚪️')}
    rej = [c for c in L if c['rej']]
    out = [f"🎨 <b>Твої креативи · {e(nm)} ({code})</b> · {days} днів, ROI з дольотами",
           f"Креативів у роботі: <b>{len(L)}</b> · спенд {m(ms)} · {p:.0f} пок. · ROI <b>{(rv - ms) / ms * 100 if ms else 0:+.0f}%</b>",
           f"🟢 заходять {cnt['🟢']} · 🟡 в нулі {cnt['🟡']} · 🔴 не заходять {cnt['🔴']} · ⚪️ мало даних {cnt['⚪️']}" + (f" · 🚷 з реджектом {len(rej)}" if rej else ''), ""]
    for c in L[:15 if full else 8]:
        t = c['t']; lab = label(dict(t, maker=None))
        out.append(f"{verdict(c)} <b>{e(t['code'])}</b>{(' · ' + t['date'][8:10] + '.' + t['date'][5:7]) if t['date'] else ''} — {m(c['ms'])} · {c['p']:.0f} пок. · ROI <b>{roi(c):+.0f}%</b> · баєрів {len(c['buyers'])}, пачок {len(c['sets'])}" + (f" · 🚷 {c['rej']}" if c['rej'] else '') + f"\n   <i>{e(lab)}</i>")
    if len(L) > (15 if full else 8): out.append(f"…ще {len(L) - (15 if full else 8)} креативів з меншим спендом")
    # what works across own tags
    agg = {}
    for c in L:
        for cat, labs in c['t']['tags'].items():
            for lb in labs:
                a = agg.setdefault(lb, [0, 0, 0]); a[0] += c['ms']; a[1] += c['rev']; a[2] += c['p']
    good = sorted([(k, a) for k, a in agg.items() if a[0] >= 150], key=lambda z: -(z[1][1] - z[1][0]) / z[1][0])
    if len(good) >= 4 and len(L) >= 3:
        out.append("")
        top = [z for z in good[:3] if (z[1][1] - z[1][0]) / z[1][0] * 100 > 0]
        if top: out.append("✅ Краще заходять: " + ', '.join(f"{e(k)} ({(a[1]-a[0])/a[0]*100:+.0f}%)" for k, a in top))
        bad = [z for z in good[::-1][:3] if (z[1][1] - z[1][0]) / z[1][0] * 100 < 0 and z not in top]
        if bad: out.append("❌ Гірше: " + ', '.join(f"{e(k)} ({(a[1]-a[0])/a[0]*100:+.0f}%)" for k, a in bad))
    out.append("\n<i>🟢 ROI ≥ +20% · 🟡 від −20% до +20% · 🔴 ≤ −20% · ⚪️ менше $50 спенду або &lt;3 покупок — рано судити.</i>")
    photos = []
    for c in [c for c in L if verdict(c) == '🟢'][:3] + [c for c in L if verdict(c) == '🔴'][:2] + [c for c in rej if verdict(c) not in ('🟢', '🔴')][:2]:
        if c['th']:
            photos.append((c['th'], f"{verdict(c)} <b>{e(c['t']['code'])}</b> — {m(c['ms'])} · {c['p']:.0f} пок. · ROI <b>{roi(c):+.0f}%</b>" + (f" · 🚷 реджект у {c['rej']} огол." if c['rej'] else '') + f"\n<i>{e(label(dict(c['t'], maker=None)))}</i>"))
    return out, photos
