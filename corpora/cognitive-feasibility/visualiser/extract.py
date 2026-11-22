"""Extract the whole taxonomy folder into one linked entity set (taxonomy.json).

Every Markdown line is assigned to an entity; the script fails if a non-blank line is left over.
The JSON test bank is read in full. From the HTML maps it takes the data they hold that the
Markdown does not (tier names, first-map strata, profile scores, curve shapes, shift values).
"""

import html as H
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from mdlite import blocks, block_html, inline, plain, render, sections, tex

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

MD = ['complete_theoretical_taxonomy.md', 'expanded_dimensions_taxonomy.md', 'instances_and_typologies_catalog.md',
      'axiomatic_system.md', 'taxonomy_v2_spec.md', 'mindware_vs_hardware_audit.md',
      'cognitive_complexity_rubric_and_bank.md', 'phenomenology_and_descriptions.md',
      'encyclopedia_manual_v2.md']

E = {}
ORDER = []
consumed = defaultdict(set)
FILE_LINES = {}
SECTION_OWNER = defaultdict(list)  # file -> [(line, title, level, [entity ids])]


# ---------------------------------------------------------------- entity helpers

def ent(eid, kind=None, title=None, **kw):
    if eid not in E:
        E[eid] = {'id': eid, 'kind': kind, 'title': title, 'facets': [], 'links': [], 'data': {}}
        ORDER.append(eid)
    e = E[eid]
    if kind and not e['kind']:
        e['kind'] = kind
    if title and not e['title']:
        e['title'] = title
    for k, v in kw.items():
        if k == 'data':
            e['data'].update(v)
        else:
            e[k] = v
    return e


def facet(eid, src, where, html_):
    if not html_.strip():
        return
    ent(eid)['facets'].append({'src': src, 'where': where, 'html': html_})


def link(a, b, rel):
    if a == b:
        return
    for x in E[a]['links']:
        if x['to'] == b and x['rel'] == rel:
            return
    E[a]['links'].append({'to': b, 'rel': rel})


def take(src, b):
    consumed[src].update(b['lines'])
    if 'head_lines' in b:
        consumed[src].update(b['head_lines'])


def take_lines(src, lines):
    consumed[src].update(lines)


def give(eid, src, sec, bs, where=None):
    """Render blocks into a facet on eid and mark them consumed."""
    bs = [b for b in bs if b['kind'] != 'hr']
    for b in bs:
        take(src, b)
    facet(eid, src, where or sec_label(sec), render(bs))
    note_owner(src, sec, eid)


def note_owner(src, sec, eid):
    for row in SECTION_OWNER[src]:
        if row[0] == sec['line']:
            if eid not in row[3]:
                row[3].append(eid)
            return
    SECTION_OWNER[src].append([sec['line'], plain_title(sec['title']), sec['level'], [eid]])


def plain_title(t):
    return plain(t).replace('​', '')


def sec_label(sec):
    return plain_title(sec['title'])


def row_dl(header, cells, skip=()):
    out = []
    for h, c in zip(header, cells):
        hp = plain(h)
        if hp in skip or not c.strip():
            continue
        out.append(f'<dt>{inline(h)}</dt><dd>{inline(c)}</dd>')
    return '<dl class="row">' + ''.join(out) + '</dl>'


def give_row(eid, src, sec, tbl, row, where, skip=()):
    lineno, cells = row
    take_lines(src, [lineno] + tbl['head_lines'])
    facet(eid, src, where, row_dl(tbl['header'], cells, skip))
    ent(eid)['data'].setdefault('rows', {})[f'{src} | {where}'] = {plain(h): inline(c) for h, c in zip(tbl['header'], cells)}
    note_owner(src, sec, eid)


def top_items(lst):
    """Split a list block into top-level items, each with its nested children."""
    items = lst['items']
    base = min(it['indent'] for it in items)
    groups = []
    for it in items:
        if it['indent'] == base:
            groups.append([it])
        else:
            groups[-1].append(it)
    out = []
    for g in groups:
        lines = [l for it in g for l in it['lines']]
        out.append({'kind': 'list', 'items': g, 'lines': lines, 'first': g[0]})
    return out


def item_html(group, unwrap=True):
    """Render a top-level list item without its list wrapper."""
    from mdlite import list_html
    first = dict(group['items'][0])
    first['ordered'] = False
    inner = list_html([first] + group['items'][1:])
    if unwrap:
        inner = re.sub(r'^<ul><li>', '<div class="li">', inner)
        inner = re.sub(r'</li></ul>$', '</div>', inner)
    return inner


def bold_lead(text):
    m = re.match(r'\*\*(.+?)\*\*', text)
    return plain(m[1]).rstrip(':').strip() if m else plain(text)


def num(s):
    m = re.search(r'\d+', s)
    return int(m[0]) if m else None


def dom_refs(text):
    """Two-digit domain numbers given in backticks or parentheses, e.g. `03, 09, 13` or (`21`)."""
    found = []
    for m in re.finditer(r'`([0-9][0-9 ,·A-H/]*)`|\((\d\d(?:\s*,\s*\d\d)*)\)', text):
        chunk = m[1] or m[2]
        if '·' in chunk:
            chunk = chunk.split('·')[0]
        for d in re.findall(r'\b(\d\d)\b', chunk):
            if 1 <= int(d) <= 24:
                found.append(f'dom-{d}')
    return found


# ---------------------------------------------------------------- canonical skeleton

CLUSTERS = {
    'A': 'Representational & Symbolic Mechanics', 'B': 'Causal, Quantitative & Systemic Modeling',
    'C': 'Social, Strategic & Normative Intelligence', 'D': 'Self-Referential, Epistemic & Generative Intelligence',
    'E': 'Perceptual, Spatial & Kinetic Cognition', 'F': 'Memory, Retrieval & Meta-Learning Dynamics',
    'G': 'Executive Control, Attention & Latency Management', 'H': 'Linguistic, Aesthetic & Collective/Hybrid Cognition',
}
TIER_BANDS = [(55, 70), (70, 85), (85, 98), (98, 112), (112, 126), (126, 140), (140, 155)]
TIER_RANGE = ['≤ 70', '71–85', '86–97', '98–111', '112–125', '126–139', '≥ 140']
TIER_BASE = [55, 71, 86, 98, 112, 126, 140]

GROUPS = [
    ('overview', 'The taxonomy as a whole'),
    ('rule', 'The feasibility tensor and effective-threshold rule'),
    ('grp-domains', '24 cognitive skill domains'),
    ('grp-tiers', 'Seven vertical tiers (T0–T6)'),
    ('grp-rungs', 'Six access rungs (θ1–θ6)'),
    ('grp-ops', 'Ten elementary operations (OP1–OP10)'),
    ('grp-regimes', 'Eight performance regimes (PR1–PR8)'),
    ('grp-archetypes', 'Ten feasibility-curve archetypes'),
    ('grp-primitives', 'Primitives'),
    ('grp-axioms', 'Ten axioms (A1–A10)'),
    ('grp-theorems', 'Seven theorems (T1–T7)'),
    ('grp-criteria', 'Twelve meta-criteria (MC1–MC12)'),
    ('grp-laws', 'Aggregation and governance laws'),
    ('grp-quadrants', 'Mindware vs hardware: four quadrants'),
    ('grp-collapses', '24 audited T3–T5 collapses'),
    ('grp-protocol', 'Diagnostic protocol and test bank'),
    ('grp-profiles', 'Profiles, manifold and typologies'),
]
for gid, title in GROUPS:
    ent(gid, 'group' if gid.startswith('grp') else 'note', title)

for c, name in CLUSTERS.items():
    ent(f'clu-{c}', 'cluster', f'Cluster {c} · {name}', code=c)

for t in range(7):
    lo, hi = TIER_BANDS[t]
    ent(f'tier-{t}', 'tier', f'T{t}', code=f'T{t}', data={'lo': lo, 'hi': hi, 'range': TIER_RANGE[t], 'base': TIER_BASE[t]})
    link(f'tier-{t}', 'grp-tiers', 'part of')

PRIMS = [('prim-C', 'Capacity vector C'), ('prim-K', 'Task complexity K(τ)'), ('prim-E', 'Scaffolding E'),
         ('prim-M', 'Non-g execution state M'), ('prim-Theta', 'Access-mode lattice Θ'),
         ('prim-F', 'Feasibility functional F'), ('prim-rho', 'Population measure ρ and accessibility A')]
for pid, t in PRIMS:
    ent(pid, 'primitive', t, code=t.split()[-1] if pid != 'prim-rho' else 'ρ')
    link(pid, 'grp-primitives', 'part of')
link('prim-Theta', 'grp-rungs', 'orders')
link('prim-F', 'grp-archetypes', 'takes the shapes of')


# ---------------------------------------------------------------- taxonomy_v2_spec.md

def v2():
    src = 'taxonomy_v2_spec.md'
    secs, _ = sections(ROOT / src)
    S = {s['line']: s for s in secs}
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))

    give('overview', src, by('Formal Specification'), by('Formal Specification')['blocks'], 'Header')
    give('rule', src, by('1. Executive'), by('1. Executive')['blocks'])
    give('rule', src, by('Effective Threshold'), by('Effective Threshold')['blocks'])

    s = by('2. Axiomatic Core')
    para, tbl = [b for b in s['blocks'] if b['kind'] == 'para'], next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-axioms', src, s, para)
    for row in tbl['rows']:
        n = num(row[1][0])
        ent(f'ax-{n}', 'axiom', None, code=f'A{n}')
        give_row(f'ax-{n}', src, s, tbl, row, '§2 Axiomatic core summary', skip=('Axiom',))

    s = by('3. Dimension 1')
    para, tbl = [b for b in s['blocks'] if b['kind'] == 'para'], next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-tiers', src, s, para)
    cluster = None
    for row in tbl['rows']:
        cells = row[1]
        d = f'{num(cells[0]):02d}'
        if plain(cells[1]):
            cluster = plain(cells[1])[0]
        eid = f'dom-{d}'
        ent(eid, 'domain', None, code=d, data={'cluster': cluster, 'name_v2': plain(cells[2]), 'gate': plain(cells[3]),
                                               'gate_html': inline(cells[3]),
                                               'milestones': [inline(c) for c in cells[4:10]]})
        link(eid, f'clu-{cluster}', 'in cluster')
        give_row(eid, src, s, tbl, row, '§3 Dimension 1, tier milestones', skip=('ID', 'Cluster', 'Skill Domain'))

    s = by('4. Dimension 2')
    paras = [b for b in s['blocks'] if b['kind'] == 'para']
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-ops', src, s, paras[:1])
    give('op-8', src, s, paras[1:], '§4 note on OP8')
    for row in tbl['rows']:
        n = num(row[1][0])
        ent(f'op-{n}', 'op', plain(row[1][1]), code=f'OP{n}', data={'delta': plain(row[1][3])})
        give_row(f'op-{n}', src, s, tbl, row, '§4 Dimension 2', skip=('Code',))

    s = by('5. Dimension 3')
    give('grp-regimes', src, s, [b for b in s['blocks'] if b['kind'] == 'para'])
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    for row in tbl['rows']:
        n = num(row[1][0])
        ent(f'pr-{n}', 'regime', plain(row[1][1]), code=f'PR{n}', data={'delta': plain(row[1][2])})
        give_row(f'pr-{n}', src, s, tbl, row, '§5 Dimension 3', skip=('Code',))
        for d in dom_refs(row[1][3]):
            link(f'pr-{n}', d, 'taxes')

    note_owner(src, by('6. Manifold'), 'grp-profiles')
    s = by('A. Quantifying')
    ent('prof-signature', 'profile', 'Profile signature: mean, dispersion, coherence (MCI)')
    give('prof-signature', src, s, s['blocks'])
    s = by('B. Canonical')
    tbl = s['blocks'][0]
    for i, row in enumerate(tbl['rows'], 1):
        cells = row[1]
        eid = f'prof-{i}'
        ent(eid, 'profile', re.sub(r'^\d+\.\s*', '', plain(cells[0])), code=f'P{i}',
            data={'mean': plain(cells[1]), 'sd': plain(cells[2]), 'mci': plain(cells[3])})
        give_row(eid, src, s, tbl, row, '§6B Canonical reference profiles')
        for d in dom_refs(cells[4]):
            link(eid, d, 'peaks in')
        for d in dom_refs(cells[5]):
            link(eid, d, 'troughs in')
        link(eid, 'prof-signature', 'measured by')
    s = by('C. Hybrid')
    ent('hybrid-law', 'profile', 'Hybrid complementarity law')
    give('hybrid-law', src, s, s['blocks'])
    link('hybrid-law', 'prof-5', 'defines')

    s = by('7. Collective')
    paras = [b for b in s['blocks'] if b['kind'] == 'para']
    give('grp-laws', src, s, paras, '§7 Collective aggregation (Steiner)')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    for i, g in enumerate(top_items(lst), 1):
        eid = f'steiner-{i}'
        ent(eid, 'law', None, code=f'S{i}')
        take(src, g)
        facet(eid, src, '§7 Collective aggregation', item_html(g))
        note_owner(src, s, eid)
        E[eid]['title'] = E[eid]['title'] or 'Steiner: ' + bold_lead(g['first']['text'][0])

    s = by('8. Taxonomy v2.0 Formal Task')
    ent('card-v2', 'card', 'Task specification card (v2.0, 10 fields)')
    give('card-v2', src, s, s['blocks'])


# ---------------------------------------------------------------- axiomatic_system.md

def axiomatic():
    src = 'axiomatic_system.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    s = secs[1]
    give('grp-axioms', src, s, s['blocks'], 'Epistemic status')

    s = by('I. Primitive')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    targets = ['prim-C', 'prim-K', 'prim-E', 'prim-Theta', 'prim-F', 'prim-rho']
    give('grp-primitives', src, s, [b for b in s['blocks'] if b['kind'] != 'list'], 'I. Primitive signature')
    for g, pid in zip(top_items(lst), targets):
        take(src, g)
        facet(pid, src, 'I. Primitive signature', item_html(g))
        note_owner(src, s, pid)
    link('prim-C', 'prim-M', 'pairs with')

    note_owner(src, by('II. The Ten'), 'grp-axioms')
    for s in secs:
        t = s['title']
        m = re.match(r'\$\\mathbf\{A(\d+)\}\$\s*·\s*(.*)$', t)
        if m:
            n = int(m[1])
            name = re.sub(r'\s*\*\((.*)\)\*\s*$', '', m[2])
            alt = re.search(r'\*\((.*)\)\*', m[2])
            ent(f'ax-{n}', 'axiom', plain(name), code=f'A{n}',
                data={'alt': plain(alt[1]) if alt else ''})
            link(f'ax-{n}', 'grp-axioms', 'part of')
            give(f'ax-{n}', src, s, s['blocks'], 'II. Foundational axioms')

    s = by('III. Seven')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    for row in tbl['rows']:
        cells = row[1]
        n = num(cells[0])
        name = re.sub(r'\s*\*\((.*)\)\*\s*$', '', cells[1])
        alt = re.search(r'\*\((.*)\)\*', cells[1])
        eid = f'thm-{n}'
        ent(eid, 'theorem', plain(name), code=f'T{n}', data={'alt': plain(alt[1]) if alt else ''})
        link(eid, 'grp-theorems', 'part of')
        give_row(eid, src, s, tbl, row, 'III. Core theorems', skip=('#',))
        for a in re.findall(r'A(\d+)', cells[2]):
            link(eid, f'ax-{a}', 'deduced from')
    give('grp-theorems', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])

    s = by('IV. Meta-Axiomatic')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    give('grp-criteria', src, s, [b for b in s['blocks'] if b['kind'] != 'list'], 'IV. Meta-axiomatic mapping')
    for g in top_items(lst):
        text = ' '.join(g['first']['text'])
        mcs = [int(x) for x in re.findall(r'MC(\d+)', text.split('enforce')[0])]
        rest = text.split('enforce', 1)[1]
        take(src, g)
        for n in mcs:
            eid = f'mc-{n}'
            ent(eid, 'criterion', None, code=f'MC{n}')
            facet(eid, src, 'IV. Meta-axiomatic mapping', item_html(g))
            note_owner(src, s, eid)
            for a in re.findall(r'\{A(\d+)\}', rest):
                link(eid, f'ax-{a}', 'enforces')
            for t in re.findall(r'\*\*T(\d+)\*\*', rest):
                link(eid, f'thm-{t}', 'enforces')


# ---------------------------------------------------------------- complete_theoretical_taxonomy.md

def complete():
    src = 'complete_theoretical_taxonomy.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    s = secs[1]
    give('overview', src, s, s['blocks'], 'Scope')

    s = by('Module I')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    give('grp-primitives', src, s, [b for b in s['blocks'] if b['kind'] != 'list'])
    for g, pid in zip(top_items(lst), ['prim-C', 'prim-K', 'prim-E', 'prim-M']):
        take(src, g)
        facet(pid, src, 'Module I, ontological primitives', item_html(g))
        note_owner(src, s, pid)
    s = by('Feasibility vs.')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    gs = top_items(lst)
    take(src, gs[0]); facet('prim-F', src, 'Module I, feasibility vs accessibility', item_html(gs[0])); note_owner(src, s, 'prim-F')
    take(src, gs[1]); facet('prim-rho', src, 'Module I, feasibility vs accessibility', item_html(gs[1]))
    give('prim-rho', src, s, [b for b in s['blocks'] if b['kind'] != 'list'])

    s = by('Module II')
    give('grp-domains', src, s, s['blocks'], 'Module II (14-domain version)')
    for s in secs:
        m = re.match(r'Cluster ([A-D]) — (.*)', plain_title(s['title']))
        if m and s['level'] == 3:
            c = m[1]
            note_owner(src, s, f'clu-{c}')
            ent(f'clu-{c}')['data'].setdefault('names', []).append(['Module II', plain(m[2])])
            tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
            for row in tbl['rows']:
                d = f'{num(row[1][0]):02d}'
                ent(f'dom-{d}', 'domain', plain(row[1][1]), code=d)
                give_row(f'dom-{d}', src, s, tbl, row, 'Module II, 14-domain table', skip=('#', 'Skill Domain'))
                E[f'dom-{d}']['data']['collapse_v1'] = inline(row[1][4])

    s = by('Module III')
    give('grp-tiers', src, s, s['blocks'], 'Module III')
    s = by('A. Seven-Tier')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-tiers', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        t = num(row[1][0])
        give_row(f'tier-{t}', src, s, tbl, row, 'Module III A, seven-tier stratification', skip=('Tier',))
        E[f'tier-{t}']['data'].update({'share': plain(row[1][2]), 'pool': plain(row[1][3])})
    s = by('B. Six Functional')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-rungs', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        n = int(re.search(r'theta_(\d)', row[1][0])[1])
        ent(f'rung-{n}', 'rung', plain(row[1][1]), code=f'θ{n}', data={'shift_range': plain(row[1][2])})
        link(f'rung-{n}', 'grp-rungs', 'part of')
        give_row(f'rung-{n}', src, s, tbl, row, 'Module III B, access thresholds', skip=('Threshold',))

    s = by('Module IV')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-archetypes', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        n = num(row[1][0])
        ent(f'arc-{n}', 'archetype', plain(row[1][1]), code=f'Curve {n}')
        link(f'arc-{n}', 'grp-archetypes', 'part of')
        give_row(f'arc-{n}', src, s, tbl, row, 'Module IV, feasibility archetypes', skip=('#', 'Archetype'))

    s = by('Module V')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    give('grp-laws', src, s, [b for b in s['blocks'] if b['kind'] != 'list'], 'Module V')
    for i, g in enumerate(top_items(lst), 1):
        eid = f'law-{i}'
        ent(eid, 'law', bold_lead(g['first']['text'][0]).removeprefix('The '), code=f'L{i}')
        link(eid, 'grp-laws', 'part of')
        take(src, g)
        facet(eid, src, 'Module V, aggregation laws', item_html(g))
        note_owner(src, s, eid)

    s = by('Module VI')
    give('grp-criteria', src, s, s['blocks'], 'Module VI')
    for s in secs:
        m = re.match(r'Family (\d) — (.*)', plain_title(s['title']))
        if not m:
            continue
        note_owner(src, s, 'grp-criteria')
        lst = next(b for b in s['blocks'] if b['kind'] == 'list')
        for g in top_items(lst):
            n = int(g['first']['num'].rstrip('.'))
            eid = f'mc-{n}'
            ent(eid, 'criterion', bold_lead(g['first']['text'][0]), code=f'MC{n}',
                data={'family': f'{m[1]}. {m[2]}'})
            E[eid]['title'] = bold_lead(g['first']['text'][0])
            link(eid, 'grp-criteria', 'part of')
            take(src, g)
            facet(eid, src, f'Module VI, family {m[1]}', item_html(g))
            note_owner(src, s, eid)

    s = by('Module VII')
    ent('card-v1', 'card', 'Meta-audit checklist (8 fields)')
    give('card-v1', src, s, s['blocks'])
    link('card-v1', 'card-v2', 'superseded by')


# ---------------------------------------------------------------- expanded_dimensions_taxonomy.md

def expanded():
    src = 'expanded_dimensions_taxonomy.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    give('overview', src, secs[1], secs[1]['blocks'], 'Purpose')
    s = by('Part I')
    give('grp-domains', src, s, s['blocks'], 'Part I')
    for s in secs:
        t = plain_title(s['title'])
        m = re.match(r'Cluster ([A-H]) — (.*)', t)
        if m:
            note_owner(src, s, f'clu-{m[1]}')
            give(f'clu-{m[1]}', src, s, s['blocks'])
        m = re.match(r'Domain (\d\d) — (.*)', t)
        if m:
            give(f'dom-{m[1]}', src, s, s['blocks'], 'Part I, attribute taxonomy')

    s = by('Part II')
    give('grp-primitives', src, s, s['blocks'], 'Part II, five orthogonal dimensions')
    for prefix, eid in [('1. Task Complexity', 'prim-K'), ('2. Access-Depth', 'grp-rungs'),
                        ('3. Feasibility Curve', 'prim-F'), ('4. Scaffolding', 'prim-E'), ('5. Confounder', 'prim-M')]:
        s = by(prefix)
        give(eid, src, s, s['blocks'], 'Part II, ' + sec_label(s))
    link('prim-F', 'grp-archetypes', 'curve parameters for')
    for code, fl in [('P', 'flag-P'), ('D', 'flag-D'), ('I', 'flag-I')]:
        ent(fl, 'flag', None, code=code)
        link('prim-M', fl, 'confounder code')

    s = by('Part III')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-criteria', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        n = num(re.search(r'MC\d+', row[1][1])[0])
        give_row(f'mc-{n}', src, s, tbl, row, 'Part III, operational table', skip=('Family', 'Meta-Criterion'))


# ---------------------------------------------------------------- instances_and_typologies_catalog.md

def catalog():
    src = 'instances_and_typologies_catalog.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    give('overview', src, secs[1], secs[1]['blocks'], 'Scope (catalog)')
    s = by('Part I')
    give('grp-domains', src, s, s['blocks'], 'Part I (24-domain catalog)')
    for s in secs:
        t = plain_title(s['title'])
        m = re.match(r'Cluster ([A-H]) — (.*)', t)
        if m and s['level'] == 2:
            note_owner(src, s, f'clu-{m[1]}')
            E[f'clu-{m[1]}']['data'].setdefault('names', []).append(['Catalog', plain(m[2])])
            give(f'clu-{m[1]}', src, s, s['blocks'])
        m = re.match(r'(\d\d) · (.*)', t)
        if m and s['level'] == 3:
            d = m[1]
            ent(f'dom-{d}', 'domain', None, code=d)
            E[f'dom-{d}']['data']['name_24'] = plain(m[2])
            give(f'dom-{d}', src, s, s['blocks'], 'Part I, instances and typologies')

    s = by('Part II')
    give('grp-ops', src, s, s['blocks'], 'Part II')
    s = by('1. The 10 Elementary')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-ops', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        n = num(row[1][0])
        give_row(f'op-{n}', src, s, tbl, row, 'Part II §1, instances by field', skip=('#', 'Operation'))
    s = by('2. The 8 Performance')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-regimes', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        n = num(row[1][0])
        give_row(f'pr-{n}', src, s, tbl, row, 'Part II §2, concrete dissociations', skip=('#',))

    s = by('3. Typologies')
    give('grp-profiles', src, s, s['blocks'], 'Part II §3, typologies of the structural laws')
    typ = [('A. SLODR', 'typ-slodr', 'SLODR and ability-tilt profile typology'),
           ('B. Stanovich', 'typ-stanovich', 'Stanovich tripartite failure typology'),
           ('D. Human vs. AI', 'typ-human-ai', 'Human vs AI manifold typology'),
           ('E. Role-Strata', 'typ-roles', 'Role-strata separation typology')]
    for prefix, eid, title in typ:
        s = by(prefix)
        ent(eid, 'typology', title)
        link(eid, 'grp-profiles', 'part of')
        give(eid, src, s, s['blocks'], 'Part II §3 ' + sec_label(s))
        for d in dom_refs(' '.join(' '.join(it['text']) for b in s['blocks'] if b['kind'] == 'list' for it in b['items'])):
            link(eid, d, 'mentions')
    s = by("C. Steiner")
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    give('grp-laws', src, s, [b for b in s['blocks'] if b['kind'] != 'list'])
    for i, g in enumerate(top_items(lst), 1):
        take(src, g)
        facet(f'steiner-{i}', src, 'Part II §3C, Steiner typologies', item_html(g))
        note_owner(src, s, f'steiner-{i}')


# ---------------------------------------------------------------- phenomenology_and_descriptions.md

def phenomenology():
    src = 'phenomenology_and_descriptions.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    give('overview', src, secs[1], secs[1]['blocks'], 'Scope (phenomenology)')
    s = by('Meta-Law')
    ent('meta-law', 'note', 'Meta-law of collapse phenomenology: four masks')
    give('meta-law', src, s, s['blocks'])
    link('meta-law', 'ax-3', 'derived from')
    s = by('Part I')
    give('grp-domains', src, s, s['blocks'], 'Part I (phenomenology)')
    for s in secs:
        t = plain_title(s['title'])
        m = re.match(r'Cluster ([A-H]) — (.*)', t)
        if m and s['level'] == 2:
            note_owner(src, s, f'clu-{m[1]}')
            E[f'clu-{m[1]}']['data'].setdefault('names', []).append(['Phenomenology', plain(m[2])])
            give(f'clu-{m[1]}', src, s, s['blocks'])
        m = re.match(r'(\d\d) · (.*)', t)
        if m and s['level'] == 3:
            give(f'dom-{m[1]}', src, s, s['blocks'], 'Part I, phenomenology')

    s = by('Part II')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-rungs', src, s, [b for b in s['blocks'] if b['kind'] != 'table'], 'Part II (phenomenology)')
    for row in tbl['rows']:
        n = int(re.search(r'theta_(\d)', row[1][0])[1])
        E[f'rung-{n}']['data']['shift_point'] = plain(row[1][2])
        E[f'rung-{n}']['data']['label'] = plain(row[1][1])
        give_row(f'rung-{n}', src, s, tbl, row, 'Part II, phenomenology of the rungs', skip=('Rung',))

    s = by('Part III')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    give('grp-ops', src, s, [b for b in s['blocks'] if b['kind'] != 'list'], 'Part III (phenomenology)')
    for g in top_items(lst):
        n = int(re.search(r'OP(\d+)', g['first']['text'][0])[1])
        take(src, g)
        facet(f'op-{n}', src, 'Part III, phenomenology of the operations', item_html(g))
        note_owner(src, s, f'op-{n}')

    s = by('Part IV')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-regimes', src, s, [b for b in s['blocks'] if b['kind'] != 'table'], 'Part IV (phenomenology)')
    for row in tbl['rows']:
        n = num(row[1][0])
        give_row(f'pr-{n}', src, s, tbl, row, 'Part IV, phenomenology of the regimes', skip=('Code',))

    note_owner(src, by('Part V'), 'grp-profiles')
    s = by('1. Inside a SLODR')
    give('typ-slodr', src, s, s['blocks'], 'Part V §1, inside a SLODR-tilted mind')
    s = by('2. Inside the Human')
    give('typ-human-ai', src, s, s['blocks'], 'Part V §2, inside the human–AI hybrid frontier')
    s = by('3. Introspective')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-quadrants', src, s, [b for b in s['blocks'] if b['kind'] != 'table'], 'Part V §3, introspective diagnostic')
    for row in tbl['rows']:
        n = int(re.search(r'Q(\d)', row[1][1])[1])
        give_row(f'q-{n}', src, s, tbl, row, 'Part V §3, how the quadrant feels', skip=('Likely Quadrant',))


# ---------------------------------------------------------------- mindware_vs_hardware_audit.md

def mindware():
    src = 'mindware_vs_hardware_audit.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    give('grp-quadrants', src, secs[1], secs[1]['blocks'], 'Purpose')
    s = by('1. The Four')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    ti = s['blocks'].index(tbl)
    give('grp-quadrants', src, s, s['blocks'][:ti])
    for row in tbl['rows']:
        n = int(re.search(r'Q(\d)', row[1][0])[1])
        name = plain(row[1][0]).split('·', 1)[1].strip()
        ent(f'q-{n}', 'quadrant', name, code=f'Q{n}',
            data={'train': plain(row[1][1]), 'tool': plain(row[1][2])})
        link(f'q-{n}', 'grp-quadrants', 'part of')
        give_row(f'q-{n}', src, s, tbl, row, '§1 Four-mechanism model', skip=('Quadrant',))
    give('q-3', src, s, s['blocks'][ti + 1:], '§1 note on Q3')

    s = by('2. Master')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-collapses', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        cells = row[1]
        n = f'{num(cells[0]):02d}'
        name = re.sub(r'\s*\*\((.*)\)\*\s*$', '', cells[1])
        eid = f'col-{n}'
        q = re.findall(r'Q(\d)', cells[6])
        ent(eid, 'collapse', plain(name), code=f'C{n}',
            data={'train': float(plain(cells[4])), 'tool': float(plain(cells[5])), 'quadrant': plain(cells[6]),
                  'tier': plain(cells[3]), 'example': plain(re.search(r'\*\((.*)\)\*', cells[1])[1]) if '*(' in cells[1] else ''})
        link(eid, 'grp-collapses', 'part of')
        give_row(eid, src, s, tbl, row, '§2 Master audit matrix', skip=('ID',))
        for d in dom_refs(cells[2]):
            link(eid, d, 'in domain')
        for x in q:
            link(eid, f'q-{x}', 'in quadrant')

    s = by('3. The "Near')
    ent('near-transfer', 'note', 'The near-transfer illusion')
    give('near-transfer', src, s, s['blocks'])
    link('near-transfer', 'grp-quadrants', 'qualifies')
    s = by('4. Operational')
    ent('decision-tree', 'note', 'Decision tree for auditing a new collapse')
    give('decision-tree', src, s, s['blocks'])
    for n in range(1, 5):
        link('decision-tree', f'q-{n}', 'routes to')


# ---------------------------------------------------------------- rubric + JSON bank

AXIS_DOMAIN = {1: ['dom-04'], 2: ['dom-05'], 3: ['dom-06'], 4: ['dom-09', 'dom-10'], 5: ['dom-01'],
               6: ['dom-03'], 7: ['dom-08'], 8: ['dom-13'], 9: ['dom-11', 'dom-10']}
CURVE_ARC = {'steep_cliff': 1, 'graded_logistic': 2, 'o_ring_chain': 3, 'non_g_bottleneck': 5,
             'convex_frontier': 6, 'scaffoldable': 7, 'inverted_u_midwit': 8}


def rubric():
    src = 'cognitive_complexity_rubric_and_bank.md'
    secs, _ = sections(ROOT / src)
    by = lambda prefix: next(s for s in secs if plain_title(s['title']).startswith(prefix))
    give('grp-protocol', src, secs[1], secs[1]['blocks'], 'Introduction')
    s = by('1. The 4-Stage')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-protocol', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        letter = re.search(r'Stage ([A-D])', row[1][0])[1]
        name = plain(row[1][0]).split('—', 1)[1].strip()
        ent(f'stage-{letter}', 'stage', name, code=f'Stage {letter}')
        link(f'stage-{letter}', 'grp-protocol', 'part of')
        give_row(f'stage-{letter}', src, s, tbl, row, '§1 Four-stage protocol', skip=('Stage',))
    s = by('Diagnostic Classification')
    ent('matrix', 'note', 'Diagnostic classification matrix')
    give('matrix', src, s, s['blocks'])
    link('matrix', 'grp-protocol', 'part of')

    s = by('2. Core 0')
    ent('scale', 'note', 'Scoring scale 0–4')
    give('scale', src, s, s['blocks'])
    link('scale', 'grp-protocol', 'part of')
    s = by('Mandatory Diagnostic Flags')
    lst = next(b for b in s['blocks'] if b['kind'] == 'list')
    for g in top_items(lst):
        code = re.search(r'`([A-Z])`', g['first']['text'][0])[1]
        title = re.search(r'\(([^)]+)\)', plain(g['first']['text'][0]))[1]
        ent(f'flag-{code}', 'flag', title, code=f'Flag {code}')
        E[f'flag-{code}']['title'] = title
        link(f'flag-{code}', 'grp-protocol', 'part of')
        take(src, g)
        facet(f'flag-{code}', src, '§2 Mandatory flags', item_html(g))
        note_owner(src, s, f'flag-{code}')

    s = by('3. Derived')
    ent('metrics', 'note', 'Derived profile metrics')
    give('metrics', src, s, s['blocks'])
    link('metrics', 'grp-protocol', 'part of')

    s = by('4. Quick-Reference')
    tbl = next(b for b in s['blocks'] if b['kind'] == 'table')
    give('grp-protocol', src, s, [b for b in s['blocks'] if b['kind'] != 'table'])
    for row in tbl['rows']:
        iid = plain(row[1][0])
        give_row(f'item-{iid}', src, s, tbl, row, '§4 Quick-reference index', skip=('ID',))

    s = by('5. LLM')
    ent('judge', 'note', 'LLM-as-judge scoring prompt')
    give('judge', src, s, s['blocks'])
    link('judge', 'scale', 'applies')


def bank():
    src = 'diagnostic_test_bank.json'
    d = json.load(open(ROOT / src, encoding='utf-8'))
    facet('grp-protocol', src, 'Header', f'<p><strong>{H.escape(d["name"])}</strong> (schema {H.escape(d["schema_version"])}). '
                                         f'{H.escape(d["description"])}</p>')
    rows = ''.join(f'<tr><td>{k}</td><td>{H.escape(v["label"])}</td><td>{H.escape(v["definition"])}</td></tr>'
                   for k, v in d['scoring_scale'].items())
    facet('scale', src, 'scoring_scale', f'<div class="tw"><table><thead><tr><th>Score</th><th>Label</th><th>Definition</th></tr></thead><tbody>{rows}</tbody></table></div>')
    for k, v in d['flags'].items():
        facet(f'flag-{k}', src, f'flags.{k}', f'<p>{H.escape(v)}</p>')
    for it in d['items']:
        eid = f'item-{it["id"]}'
        ax = int(re.match(r'(\d)', it['axis'])[1])
        arc = CURVE_ARC.get(it['feasibility_curve'])
        tier = int(it['target_tier'][1])
        stage = lambda k: H.escape(it[k])
        sig = ''.join(f'<li value="{k}"><span class="sc">{k}</span> {H.escape(v)}</li>' for k, v in it['collapse_signatures'].items())
        body = (f'<dl class="row"><dt>Axis</dt><dd>{H.escape(it["axis"])}</dd><dt>Field</dt><dd>{H.escape(it["domain"].replace("_", " "))}</dd>'
                f'<dt>Target tier</dt><dd>{it["target_tier"]} (IQ {H.escape(it["approx_iq_anchor"])})</dd>'
                f'<dt>Curve</dt><dd>{H.escape(it["feasibility_curve"].replace("_", " "))}</dd></dl>'
                f'<h5>Stage A · spontaneous</h5><p>{stage("stage_a_spontaneous")}</p>'
                f'<h5>Stage B · cued</h5><p>{stage("stage_b_cued")}</p>'
                f'<h5>Stage C · scaffolded</h5><p>{stage("stage_c_scaffolded")}</p>'
                f'<h5>Stage D · neutral isomorph</h5><p>{stage("stage_d_isomorph_deconfounder")}</p>'
                f'<h5>Collapse signatures (score 0–4)</h5><ol class="sig">{sig}</ol>')
        title = None
        ent(eid, 'item', title, code=it['id'], data={'axis': it['axis'], 'axis_n': ax, 'field': it['domain'],
                                                      'tier': it['target_tier'], 'curve': it['feasibility_curve']})
        facet(eid, src, 'items[]', body)
        link(eid, 'grp-protocol', 'part of')
        link(eid, f'tier-{tier}', 'targets')
        if arc:
            link(eid, f'arc-{arc}', 'curve')
        for dm in AXIS_DOMAIN[ax]:
            link(eid, dm, 'axis matches domain (by name)')
        for st in 'ABCD':
            link(eid, f'stage-{st}', 'probes')


# ---------------------------------------------------------------- HTML maps

def js_array(text, name):
    i = text.index(f'const {name} = [')
    j = text.index('[', i)
    depth = 0
    for k in range(j, len(text)):
        if text[k] == '[':
            depth += 1
        elif text[k] == ']':
            depth -= 1
            if depth == 0:
                return text[j:k + 1]


def script_of(name):
    s = open(ROOT / name, encoding='utf-8').read()
    return re.findall(r'<script[^>]*>(.*?)</script>', s, flags=re.S)[0]


def maps():
    sc = script_of('bell_curve_complete_map.html')
    for m in re.finditer(r'id: "T(\d)".*?name: "([^"]+)"', js_array(sc, 'TIERS')):
        E[f'tier-{m[1]}']['data']['name'] = m[2]
    for m in re.finditer(r'label: "\\u03B8\\u208(\d) ([^"]+)",\s*shiftSD:\s*([-+.\d]+),\s*shiftIQ:\s*([-+\d]+),\s*desc:\s*"([^"]+)"',
                         js_array(sc, 'THETAS')):
        n = int(m[1])
        E[f'rung-{n}']['data'].update({'shift_sd': float(m[3]), 'shift_iq': int(m[4]), 'short': m[2]})
        facet(f'rung-{n}', 'bell_curve_complete_map.html', 'THETAS', f'<p>{H.escape(m[5])} (shift {m[3]} SD, {m[4]} IQ points)</p>')

    sc = script_of('intelligence_task_taxonomy.html')
    for m in re.finditer(r'label: "T(\d) · ([^"]+)",\s*range: "([^"]+)",\s*cum: "([^"]+)",\s*band: "([^"]+)",\s*desc: "([^"]+)"',
                         js_array(sc, 'strata') if 'const strata = [' in sc else ''):
        t = int(m[1])
        facet(f'tier-{t}', 'intelligence_task_taxonomy.html', 'first map, strata',
              f'<p><strong>T{t} · {H.escape(m[2])}</strong>, IQ {H.escape(m[3])}, band {H.escape(m[5])}, cumulative {H.escape(m[4])}. {H.escape(m[6])}</p>')

    sc = script_of('bell_curve_v2_jagged_map.html')
    profs = js_array(sc, 'PROFILES')
    keymap = {'median': 'prof-1', 'quant': 'prof-2', 'verbal': 'prof-3', 'llm': 'prof-4', 'hybrid': 'prof-5'}
    for m in re.finditer(r'id: "(\w+)",\s*name: "([^"]+)",.*?scores: \[([^\]]+)\]', profs, flags=re.S):
        scores = [int(x) for x in m[3].split(',')]
        assert len(scores) == 24, m[1]
        eid = keymap[m[1]]
        E[eid]['data']['scores'] = scores
        E[eid]['data']['map_name'] = m[2].encode().decode('unicode_escape') if '\\u' in m[2] else m[2]
    for m in re.finditer(r'code: "PR8",\s*name: "[^"]+",\s*shift:\s*([-+\d]+)', js_array(sc, 'PRS')):
        E['pr-8']['data']['map_shift'] = int(m[1])
    for m in re.finditer(r'code: "OP8",\s*name: "[^"]+",\s*shift:\s*([-+\d]+)', js_array(sc, 'OPS')):
        E['op-8']['data']['map_shift'] = int(m[1])

    sc = script_of('intelligence_task_taxonomy.html')
    curves = []
    for m in re.finditer(r'name: "([^"]+)",\s*color: "[^"]+",\s*dash: "[^"]*",\s*fn: (x => [^\n]+|x => \{.*?\n      \})', sc, flags=re.S):
        curves.append((m[1], m[2]))
    return curves


# ---------------------------------------------------------------- generic mention links

def mention_links():
    pat = [(r'\bOP(\d{1,2})\b', 'op-{}'), (r'\bPR([1-8])\b', 'pr-{}'), (r'\bMC(\d{1,2})\b', 'mc-{}'),
           (r'\bQ([1-4])\b', 'q-{}'), (r'θ<sub>([1-6])</sub>', 'rung-{}'), (r'<b>A(\d{1,2})</b>', 'ax-{}'),
           (r'\bAxioms? A(\d{1,2})\b', 'ax-{}'), (r'\b(AX\d-[A-Z]+-\d\d)\b', 'item-{}')]
    for eid in list(E):
        text = ' '.join(f['html'] for f in E[eid]['facets'])
        found = set()
        for rx, tpl in pat:
            for m in re.finditer(rx, text):
                tgt = tpl.format(m[1])
                if tgt in E:
                    found.add(tgt)
        for m in re.finditer(r'<code>([^<]+)</code>', text):
            for d in dom_refs('`' + H.unescape(m[1]) + '`'):
                found.add(d)
        for tgt in sorted(found):
            if not any(l['to'] == tgt for l in E[eid]['links']):
                link(eid, tgt, 'mentions')


# ---------------------------------------------------------------- numbers for the demand rule

def _nums(text):
    return [float(x.replace('−', '-')) for x in re.findall(r'[−+-]?\d+(?:\.\d+)?', text)]


def derive_numbers():
    for n in range(1, 7):
        d = E[f'rung-{n}']['data']
        r = [x * 15 for x in _nums(d['shift_range'])]
        lo, hi = (min(r), max(r)) if len(r) > 1 else (r[0], r[0])
        d['iq'] = {'point': d['shift_iq'], 'lo': lo, 'hi': hi,
                   'point_src': 'phenomenology Part II (single value per rung) = v2 and complete maps',
                   'range_src': 'complete_theoretical_taxonomy.md Module III B'}
    for n in range(1, 11):
        d = E[f'op-{n}']['data']
        v = _nums(d['delta'])
        if len(v) == 1:
            d['iq'] = {'point': v[0], 'lo': v[0], 'hi': v[0], 'point_src': 'taxonomy_v2_spec.md §4'}
        else:
            d['iq'] = {'point': d['map_shift'], 'lo': min(v), 'hi': max(v), 'point_src': 'bell_curve_v2_jagged_map.html',
                       'range_src': 'taxonomy_v2_spec.md §4'}
    for n in range(1, 9):
        d = E[f'pr-{n}']['data']
        v = _nums(d['delta'])
        if len(v) == 1:
            d['iq'] = {'point': v[0], 'lo': v[0], 'hi': v[0], 'point_src': 'taxonomy_v2_spec.md §5'}
        else:
            d['iq'] = {'point': d['map_shift'], 'lo': min(v), 'hi': max(v), 'point_src': 'bell_curve_v2_jagged_map.html',
                       'range_src': 'taxonomy_v2_spec.md §5'}
    for e in E.values():
        first = next((f for f in e['facets'] if f['html'].strip()), None)
        if first:
            m = re.search(r'<(p|li|dd|div class="li")[^>]*>(.*?)</(?:p|li|dd|div)>', first['html'], flags=re.S)
            src_html = m[2] if m else first['html']
            txt = re.sub(r'</?(?:sub|sup|span|strong|em|code|b|a)\b[^>]*>', '', src_html)
            txt = H.unescape(re.sub(r'<[^>]+>', ' ', txt))
            txt = re.sub(r'\s+', ' ', txt).strip()
            if not m and '<table' in first['html']:
                heads = [H.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<th[^>]*>(.*?)</th>', first['html'])]
                rows = first['html'].count('<tr>') - 1
                txt = f'A table of {rows} rows: ' + ' · '.join(heads) + '.'
            e['excerpt'] = txt if len(txt) <= 220 else txt[:220].rsplit(' ', 1)[0] + '…'


# ---------------------------------------------------------------- run

def coverage():
    report, ok = {}, True
    for src in MD:
        lines = open(ROOT / src, encoding='utf-8').read().split('\n')
        missing = []
        for no, text in enumerate(lines, 1):
            st = text.strip()
            if not st or st.startswith('#') or re.fullmatch(r'-{3,}', st):
                continue
            if no not in consumed[src]:
                missing.append((no, st[:90]))
        content = sum(1 for t in lines if t.strip() and not t.strip().startswith('#') and not re.fullmatch(r'-{3,}', t.strip()))
        report[src] = {'content_lines': content, 'placed': content - len(missing), 'missing': missing}
        if missing:
            ok = False
    return report, ok


def encyclopedia():
    src = 'encyclopedia_manual_v2.md'
    secs, _ = sections(ROOT / src)
    ent('manual-epistemic', 'note', 'Epistemic status & non-reification boundary (v2.2)')
    link('manual-epistemic', 'overview', 'qualifies')
    ent('trav-a', 'card', 'Traversal A · $50k Buyer Grant & Automated Eligibility')
    link('trav-a', 'card-v2', 'applies')
    ent('trav-b', 'card', 'Traversal B · Review-Gated Regulatory Distillation & Sign-Off')
    link('trav-b', 'card-v2', 'applies')
    lex_links = {
        1: ['ax-4', 'grp-rungs', 'dom-24'],
        2: ['ax-9', 'grp-profiles'],
        3: ['ax-8', 'op-9', 'dom-12'],
        4: ['ax-3', 'ax-7', 'dom-13'],
        5: ['grp-regimes', 'dom-20'],
        6: ['ax-10', 'grp-laws', 'dom-04', 'dom-10'],
    }
    mode = 'intro'
    for s in secs:
        t = plain_title(s['title'])
        bs = s['blocks']
        if t.startswith('Book I '):
            mode = 'book1'
            if bs:
                give('grp-domains', src, s, bs, 'Encyclopedia Manual v2.2 · Book I')
            continue
        if t.startswith('Book II '):
            mode = 'book2'
            if bs:
                give('grp-laws', src, s, bs, 'Encyclopedia Manual v2.2 · Book II')
            continue
        if t.startswith('Case A '):
            mode = 'caseA'
            if bs:
                give('trav-a', src, s, bs, 'Case A · Scenario')
            continue
        if t.startswith('Case B '):
            mode = 'caseB'
            if bs:
                give('trav-b', src, s, bs, 'Case B · Scenario')
            continue
        if t.startswith('Book III '):
            mode = 'book3'
            if bs:
                give('overview', src, s, bs, 'Encyclopedia Manual v2.2 · Book III')
            continue

        if mode == 'intro':
            if t.startswith('Epistemic Status'):
                give('manual-epistemic', src, s, bs, 'Epistemic Status & Non-Reification Boundary')
            elif bs:
                give('overview', src, s, bs, f'Encyclopedia Manual v2.2 · {t or "Header"}')
        elif mode == 'book1':
            m = re.match(r'^(\d{2})\s*·', t)
            if m:
                did = f'dom-{m[1]}'
                deep = '★' in t
                if deep:
                    ent(did)['data']['deep_voce'] = True
                label = 'Encyclopedia Manual v2.2 · Deep Voce ★' if deep else 'Encyclopedia Manual v2.2 · Compact Voce'
                give(did, src, s, bs, label)
            elif bs:
                give('grp-domains', src, s, bs, f'Encyclopedia Manual v2.2 · {t}')
        elif mode == 'caseA':
            if bs:
                give('trav-a', src, s, bs, f'Case A · {t}')
        elif mode == 'caseB':
            if bs:
                give('trav-b', src, s, bs, f'Case B · {t}')
        elif mode == 'book3':
            m = re.match(r'^L(\d)\s*·\s*(.+)$', t)
            if m:
                n = int(m[1])
                eid = f'lex-{n}'
                ent(eid, 'note', f'L{n} · {m[2].strip()}', code=f'L{n}')
                give(eid, src, s, bs, f'Book III Lexicon · L{n}')
                link(eid, 'overview', 'part of')
                for tgt in lex_links.get(n, []):
                    if tgt in E:
                        link(eid, tgt, 'qualifies')
            elif bs:
                give('overview', src, s, bs, f'Book III · {t}')

    for d in ('dom-04', 'dom-05', 'dom-06', 'dom-07', 'dom-08', 'dom-10', 'dom-11', 'dom-12', 'dom-13', 'dom-21', 'dom-24'):
        link('trav-a', d, 'applies')
    for d in ('dom-24', 'dom-03', 'dom-04', 'dom-10', 'dom-12', 'dom-13', 'dom-20', 'dom-21'):
        link('trav-b', d, 'applies')


def personal_leverage():
    p = HERE / 'src' / 'personal_leverage.json'
    if not p.exists():
        return None
    data = json.loads(p.read_text(encoding='utf-8'))
    tp = data['target_profile']
    ent(tp['id'], 'profile', tp['title'], code=tp['code'], data={
        'scores': tp['scores'], 'mean': tp['mean'], 'sd': tp['sd'], 'mci': tp['mci'],
        'is_personal': True, 'short': tp['short']
    })
    facet(tp['id'], 'visualiser/src/personal_leverage.json', 'Personal target allocation (profile v2.0)',
          f'<p>{H.escape(tp["note"])}</p><p class="cap">Source: {H.escape(data["meta"]["profile_source"])}</p>')
    for lane in data['lanes']:
        for item in lane['items']:
            eid = item['entity']
            if eid in E:
                nodes = ', '.join(item['nodes'])
                body = (f'<dl class="row">'
                        f'<dt>Allocation lane</dt><dd>{H.escape(lane["title"])}</dd>'
                        f'<dt>Target / role</dt><dd>{H.escape(item["target"])}</dd>'
                        f'<dt>Profile v2.0 nodes</dt><dd><code>{H.escape(nodes)}</code></dd>'
                        f'<dt>Why</dt><dd>{H.escape(item["why"])}</dd>'
                        f'<dt>AI / harness boundary</dt><dd>{H.escape(item["ai_boundary"])}</dd>'
                        f'<dt>Operational drill</dt><dd>{H.escape(item["drill"])}</dd>'
                        f'</dl>')
                facet(eid, 'visualiser/src/personal_leverage.json', f'Personal leverage · {item["title"]}', body)
    return data


def main():
    v2()
    axiomatic()
    complete()
    expanded()
    catalog()
    phenomenology()
    mindware()
    rubric()
    bank()
    curves = maps()
    encyclopedia()
    pl_data = personal_leverage()

    # canonical titles and structural links
    for d in range(1, 25):
        eid = f'dom-{d:02d}'
        e = E[eid]
        e['title'] = e['data'].get('name_24') or e['title']
        link(eid, 'grp-domains', 'part of')
    for c in CLUSTERS:
        link(f'clu-{c}', 'grp-domains', 'part of')
    for n in range(1, 11):
        link(f'op-{n}', 'grp-ops', 'part of')
    for n in range(1, 9):
        link(f'pr-{n}', 'grp-regimes', 'part of')
    for n in range(1, 6):
        link(f'steiner-{n}', 'grp-laws', 'part of')
    for i in range(1, 7):
        if f'prof-{i}' in E:
            link(f'prof-{i}', 'grp-profiles', 'part of')
    for x in ('prof-signature', 'hybrid-law'):
        link(x, 'grp-profiles', 'part of')
    for x in ('card-v1', 'card-v2', 'trav-a', 'trav-b', 'rule', 'meta-law', 'manual-epistemic'):
        if x in E:
            link(x, 'overview', 'part of')
    for gid, _ in GROUPS:
        if gid.startswith('grp'):
            link('overview', gid, 'has layer')
    for e in E.values():
        if e['kind'] == 'item':
            e['title'] = re.sub('<[^>]+>', '', next((f['html'] for f in e['facets'] if f['src'].endswith('.md')), ''))
            m = re.search(r'Core Phenomenon Tested</dt><dd>(.*?)</dd>', next(f['html'] for f in e['facets'] if f['src'].endswith('.md')))
            e['title'] = H.unescape(re.sub('<[^>]+>', '', m[1])) if m else e['code']
    mention_links()
    derive_numbers()

    missing_titles = [e['id'] for e in E.values() if not e['title']]
    report, ok = coverage()
    for src, r in report.items():
        print(f"{src}: {r['placed']}/{r['content_lines']} content lines placed")
        for no, t in r['missing'][:12]:
            print(f'   missing {no}: {t}')
    if missing_titles:
        print('untitled:', missing_titles)
    kinds = defaultdict(int)
    for e in E.values():
        kinds[e['kind']] += 1
    print(dict(kinds), 'entities', len(E), 'facets', sum(len(e['facets']) for e in E.values()),
          'links', sum(len(e['links']) for e in E.values()))

    outline = {src: sorted(rows) for src, rows in SECTION_OWNER.items()}
    out = {'entities': [E[i] for i in ORDER], 'outline': outline, 'coverage': {k: {'content_lines': v['content_lines'], 'placed': v['placed']} for k, v in report.items()},
           'curves_from_first_map': [c[0] for c in curves], 'personal_leverage': pl_data}
    (HERE / 'taxonomy.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    if not ok or missing_titles:
        sys.exit(1)


if __name__ == '__main__':
    main()
