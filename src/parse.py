import re, json
raw = open('/home/claude/s.txt', encoding='utf8').read().replace('\u200b', '').replace('\u200e', '').replace('\f', '\n')
blocks = re.split(r'(?m)^(?:●\s*)?URL Slug:', raw)[1:]
BUL = re.compile(r'^[●○]\s*')
TERM = re.compile(r'[.!?]$')
def is_head(l, prev):
    if BUL.match(l) or re.match(r'^\d+\.\s', l) or l.startswith('['): return False
    if re.match(r'^(Phase|Stage) \d', l) or re.match(r'^Why .*\?$', l): return True
    if len(l) >= 72 and ': ' in l: return False
    if len(l) > 80 or re.search(r'[.,;:)?!]$', l): return False
    return prev is None or bool(re.search(r'[.?!:)\]]$', prev))
def parse(b):
    lines = [x.strip() for x in b.split('\n')]
    slug = lines[0]; i = 1; meta = {}; cur = None
    while i < len(lines):
        l = lines[i]
        m = re.match(r'^(?:●\s*)?(Meta Title|Meta Description|Primary Keyword|Secondary Keywords):\s*(.*)', l)
        if m: cur = m.group(1); meta[cur] = m.group(2)
        elif l and cur: meta[cur] += ' ' + l
        elif not l and 'Meta Description' in meta:
            j = i
            while lines[j] == '': j += 1
            if not re.match(r'^(?:●\s*)?(Primary|Secondary)', lines[j]): i += 1; break
        i += 1
    rest = [l for l in lines[i:] if l not in ('│', '▼', 'None') and not l.startswith('[Phase')]
    while rest and rest[0] == '': rest.pop(0)
    h1 = rest.pop(0); sub = []
    while not rest[0].startswith('['): sub.append(rest.pop(0))
    cta = rest.pop(0)
    while not cta.rstrip().endswith(']'): cta += ' ' + rest.pop(0)
    book = re.findall(r'\[([^\]]+)\]', cta)[-1]
    for k, l in enumerate(rest):
        if l.startswith('Clinic Information'): rest = rest[:k]; break
    secs = [{'h': None, 'items': []}]; sec = secs[0]; prev = None; k = 0
    while k < len(rest):
        l = rest[k]; k += 1
        if not l: continue
        if l.startswith('Frequently Asked Questions'): break
        if is_head(l, prev):
            if len(l) > 55 and rest[k] and len(rest[k]) < 25 and not re.search(r'[.:]$', rest[k]): l += ' ' + rest[k]; k += 1
            sec = {'h': l, 'items': []}; secs.append(sec); prev = '.'; continue
        last = sec['items'][-1] if sec['items'] else None
        if BUL.match(l):
            if not BUL.sub('', l): prev = l; continue
            sec['items'].append(['li', BUL.sub('', l), l.startswith('○')])
        elif len(l) >= 72 and ': ' in l and not l.startswith('['): sec['items'].append(['li', l, False])
        elif re.match(r'^\d+\.\s', l): sec['items'].append(['li', re.sub(r'^\d+\.\s*', '', l), False])
        elif last and prev and ((last[0] == 'li' and not TERM.search(prev)) or (last[0] == 'p' and (not TERM.search(prev) or len(prev) >= 88))):
            last[1] += ' ' + l
        else: sec['items'].append(['p', l])
        prev = l
    faq = []; cur = None
    for l in rest[k:]:
        if not l: continue
        m = re.match(r'^(\d+)\.\s+(.*)', l)
        if m and int(m.group(1)) == len(faq) + 1 and (cur is None or cur['a']):
            cur = {'q': m.group(2), 'a': '', 'open': not m.group(2).endswith('?')}; faq.append(cur)
        elif cur is not None:
            if cur['open']: cur['q'] += ' ' + l; cur['open'] = not l.endswith('?')
            else: cur['a'] += (' ' if cur['a'] else '') + l
    return dict(slug=slug, title=meta['Meta Title'], desc=meta['Meta Description'], h1=h1, sub=' '.join(sub), book=book,
                secs=[s for s in secs if s['h'] or s['items']], faq=[{'q': f['q'], 'a': f['a']} for f in faq])
out = [parse(b) for b in blocks]
json.dump(out, open('/home/claude/mcure/src/services.json', 'w'), indent=1, ensure_ascii=False)
for s in out:
    print(s['slug'], len(s['faq']), 'FAQ |', s['h1'])
    for x in s['secs']: print('   ', (x['h'] or '-')[:70], len(x['items']), ''.join(i[0][0] for i in x['items']))
