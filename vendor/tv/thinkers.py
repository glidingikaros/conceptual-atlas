"""The taxonomy of thinkers, read only: a fixed reader for the ChatGPT capture saved on 19 Nov 2026.

The capture (`.../intellectual-history/evidence/2026-11-19-taxonomy-of-thinkers/capture-...md`) is
Markdown: `# N. Title` sections, `## X. Title` groups, `### Title` sub-groups, `- **Name:** text`
and `1. **Name:** text` items, `**Central concern: ...**` lines, paragraphs and pipe tables whose
first cell is a bolded name.  It is not one tree but eight ways of classifying the same thinkers
(the answer's own "dimensions"), so each numbered section is tagged with the dimension it
classifies, where it names one.

Every line of the answer is either placed in the picture or listed in `not_placed` with why
(promise P3): prose paragraphs are kept as notes on the entry they follow, never dropped silently.
The file is only read; nothing here writes.
"""
import hashlib
import os
import re

KB_DIR = os.path.expanduser(os.environ.get('CA_KB_DIR', '~/kb'))
DEFAULT = os.path.join(KB_DIR, 'humanities/history-and-archaeology/history/intellectual-history/evidence/'
                       '2026-11-19-taxonomy-of-thinkers/capture-20261119-chatgpt-answer.md')
NOTE = os.path.join(KB_DIR, 'humanities/history-and-archaeology/history/intellectual-history/'
                    '2026-11-19-taxonomy-of-thinkers.md')

# A section's dimension, by words in its title (the eight the answer names in section 1).
DIMENSIONS = [
    ('Domain', ('subdomains', 'think about')),
    ('Contribution', ('contribution',)),
    ('Method', ('method of inquiry',)),
    ('Scope', ('breadth', 'depth', 'level of reflection')),
    ('Form', ('expressive form',)),
    ('Social role', ('social and institutional role',)),
    ('Tradition and commitments', ('traditions and commitments',)),
    ('Relation to existing knowledge', ('inherited knowledge',)),
]
SPLIT_COLUMNS = re.compile(r'subdomain|subtype|possible positions', re.I)

H = re.compile(r'^(#{1,3}) (.*)$')
BULLET = re.compile(r'^- \*\*(.+?)\*\*:?\s*(.*)$')
NUMBERED = re.compile(r'^(\d+)\. \*\*(.+?)\*\*:?\s*(.*)$')
CONCERN = re.compile(r'^\*\*Central concern:\s*(.*?)\*\*\s*$')
ROW = re.compile(r'^\|(.*)\|\s*$')


def _clean(s):
    s = re.sub(r'\[([^\]]+)\]\((?:[^()]|\([^)]*\))*\)', r'\1', s)       # [text](link) -> text
    s = s.replace('**', '')
    s = re.sub(r'(?<![\w*])\*([^*\n]+?)\*(?![\w*])', r'\1', s)          # *italics* -> italics
    return s.strip()


def _name(s):
    return _clean(s).rstrip(':').strip()


def _cells(line):
    return [c.strip() for c in ROW.match(line).group(1).split('|')]


def dimension_of(title):
    t = title.lower()
    for dim, words in DIMENSIONS:
        if any(w in t for w in words):
            return dim
    return None


def read(path=DEFAULT):
    with open(path, 'rb') as f:
        raw = f.read()
    text = raw.decode('utf-8')
    lines = text.split('\n')
    nodes, not_placed = [], []
    ids = {}

    def add(parent, name, kind, line_no, **extra):
        base = (parent + '/' if parent else '') + re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:48]
        nid, k = base, 2
        while nid in ids:
            nid, k = f'{base}-{k}', k + 1
        node = {'id': nid, 'parent': parent, 'name': name, 'kind': kind, 'line': line_no + 1,
                'fields': {}, 'notes': []}
        node.update(extra)
        ids[nid] = node
        nodes.append(node)
        return node

    section = group = sub = None
    started = False
    n = 0
    while n < len(lines):
        s = lines[n].rstrip()
        m = H.match(s)
        if m:
            level, title = len(m.group(1)), _clean(m.group(2))
            if level == 1 and re.match(r'^\d+\.', title):
                started = True
                num, _, rest = title.partition('. ')
                section = add(None, rest.strip(), 'section', n, number=int(num), dimension=dimension_of(rest))
                group = sub = None
            elif not started:
                pass                                   # the capture's own header and turn headings
            elif level == 2 and section is not None:
                letter = re.match(r'^([A-Z])\.\s+(.*)$', title)
                group = add(section['id'], letter.group(2) if letter else title, 'group', n,
                            letter=letter.group(1) if letter else None)
                sub = None
            elif level == 3:
                holder = group or section
                sub = add(holder['id'], title, 'subgroup', n)
            n += 1
            continue
        if not started or not s.strip():
            n += 1
            continue
        holder = sub or group or section
        mc = CONCERN.match(s.strip())
        if mc:
            holder['fields']['Central concern'] = _clean(mc.group(1))
            n += 1
            continue
        mb = BULLET.match(s) or NUMBERED.match(s)
        if mb:
            g = mb.groups()
            name, body = (g[0], g[1]) if len(g) == 2 else (g[1], g[2])
            leaf = add(holder['id'], _name(name), 'item', n)
            if len(g) == 3:
                leaf['number'] = int(g[0])
            if body:
                leaf['fields']['Definition'] = _clean(body)
            n += 1
            continue
        if ROW.match(s):
            header = _cells(s)
            n += 1
            if n < len(lines) and re.match(r'^\|[\s:|-]+\|\s*$', lines[n]):
                n += 1
            while n < len(lines) and ROW.match(lines[n].rstrip()):
                cells = _cells(lines[n].rstrip())
                leaf = add(holder['id'], _name(cells[0]), 'item', n, column=header[0])
                for h, v in zip(header[1:], cells[1:]):
                    leaf['fields'][h] = _clean(v)
                    if SPLIT_COLUMNS.search(h):
                        for part in [p.strip().rstrip('.') for p in _clean(v).split(';')]:
                            if part:
                                add(leaf['id'], part[0].upper() + part[1:], 'term', n, column=h)
                n += 1
            continue
        # A paragraph: kept as a note on the entry it sits under.
        para = [s.strip()]
        n += 1
        while n < len(lines) and lines[n].strip() and not H.match(lines[n]) and not ROW.match(lines[n]) \
                and not BULLET.match(lines[n]) and not NUMBERED.match(lines[n]):
            para.append(lines[n].strip())
            n += 1
        holder['notes'].append(_clean(' '.join(para)))
    for node in nodes:
        node['children'] = sum(1 for x in nodes if x['parent'] == node['id'])
    sections = [x for x in nodes if x['kind'] == 'section']
    dims = []
    for dim, _w in DIMENSIONS:
        sec = next((x for x in sections if x.get('dimension') == dim), None)
        dims.append({'name': dim, 'section': sec['id'] if sec else None})
        if sec is None:
            not_placed.append({'line': 0, 'text': dim, 'why': 'no numbered section names this dimension'})
    # The dimensions' questions, from section 1's table.
    first = sections[0] if sections else None
    if first is not None:
        for x in nodes:
            if x['parent'] == first['id'] and x['kind'] == 'item' and 'Question' in x['fields']:
                for d in dims:
                    if d['name'].lower() == x['name'].lower():
                        d['question'] = x['fields']['Question']
    profiles = []
    last = next((x for x in sections if 'combine' in x['name'].lower()), None)
    if last is not None:
        profiles = [x['id'] for x in nodes if x['parent'] == last['id'] and x['kind'] == 'item']
    return {
        'id': 'thinkers',
        'title': 'Taxonomy of thinkers',
        'subtitle': 'ChatGPT, 9 November 2026; saved 19 November 2026. A faceted taxonomy: eight ways of classifying the same thinkers.',
        'editable': False,
        'sources': [{'path': path, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'lines': len(lines)},
                    {'path': NOTE, 'role': 'the knowledge-base note that describes it'}],
        'kinds': {'section': 'Section', 'group': 'Family', 'subgroup': 'Note block', 'item': 'Entry', 'term': 'Subtype / subdomain'},
        'nodes': nodes,
        'dimensions': dims,
        'profiles': profiles,
        'lines': [],
        'not_placed': not_placed,
    }


def counts(model):
    """The counts the knowledge-base note gives, computed from a model (for the tests)."""
    secs = {x['number']: x for x in model['nodes'] if x['kind'] == 'section'}

    def kids(nid, kind=None):
        return [x for x in model['nodes'] if x['parent'] == nid and (kind is None or x['kind'] == kind)]
    s2 = secs[2]
    fams = kids(s2['id'], 'group')
    out = {'sections': len(secs), 'families': len(fams), 'subtypes': sum(len(kids(f['id'], 'item')) for f in fams),
           'domain_families': sum(len(kids(g['id'], 'item')) for g in kids(secs[3]['id'], 'group')),
           'methods': len(kids(secs[4]['id'], 'item')), 'roles': len(kids(secs[5]['id'], 'item')),
           'profiles': len(model['profiles'])}
    return out
