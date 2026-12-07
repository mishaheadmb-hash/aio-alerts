"""Creative naming of the design team: 2026-09-26_Matvii_eng_S12-R-F-AS-YA-BB-DOM_D
date of the creative (Trello card) _ buyer _ geo _ cipher (template S/V+n, then tag codes from the TAGS sheet) _ maker (D designer / B buyer).
Tolerant to human errors in the date, underscores and dashes. Codes: creo_tags.json (from the sheet «Таблица с категориями TAGS»)."""
import re, json, os
CODE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'creo_tags.json'), encoding='utf-8'))
DATE=re.compile(r'(20\d{2})\s*[-_.]?\s*(\d{1,2})\s*[-_.]?\s*(\d{1,2})')
GRP=re.compile(r'(?<![A-Za-z0-9])([SsVv]\d{1,3})((?:\s*[-–_.]\s*[A-Za-z0-9]{1,4})+)')
def parse(name):
    """tolerant parser of '2026-09-26_Matvii_eng_S12-R-F-AS-YA-BB-DOM_D' inside any adset / ad name"""
    if not name: return None
    m=GRP.search(name)
    if not m: return None
    fmt=m.group(1).upper(); toks=[t.upper() for t in re.split(r'\s*[-–_.]\s*', m.group(2)) if t]
    tags={}; unk=[]; maker=None
    for i,t in enumerate(toks):
        if t in ('D','B') and i==len(toks)-1 and i>0: maker=t; continue
        if t in CODE:
            for cat,lab in CODE[t]: tags.setdefault(cat,[]).append(lab)
        else: unk.append(t)
    tail=name[m.end():]
    mm=re.match(r'\s*[_\- ]+\s*([DBdb])\b', tail)
    if mm: maker=mm.group(1).upper()
    head=name[:m.start()]
    d=DATE.search(head); date=None; buyer=geo=None
    if d:
        date=f"{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}"
        mid=[x for x in re.split(r'[_\s]+', head[d.end():]) if x.strip('-_ ')]
        if mid: buyer=mid[0]
        if len(mid)>1: geo=mid[-1]
    return {'fmt':'відео' if fmt[0]=='V' else 'статика','tpl':int(fmt[1:]),'tags':tags,'unk':unk,'maker':maker,'date':date,'buyer_tag':buyer,'geo':geo,'code':m.group(0)}

def label(t):
    """short human line: статика · шаблон 12 · Реалистичная · Азиатка · … · дизайнер"""
    if not t: return ''
    parts = [t['fmt'] + (f" · шаблон {t['tpl']}" if t['tpl'] else ' без шаблону')]
    for cat, labs in t['tags'].items(): parts += labs
    if t['maker']: parts.append('дизайнер' if t['maker'] == 'D' else 'баєр')
    return ' · '.join(parts)
