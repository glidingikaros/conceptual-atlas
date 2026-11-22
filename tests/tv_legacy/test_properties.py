"""Property-based tests (Hypothesis) on the real, unabstracted backend code.

    app/.venv-test/bin/python -m unittest discover -s app/tests -p 'test_*.py'

Everything here runs on the synthetic fixture (tests/fixture.py) or on generated text, in memory
or in a temporary folder: never on her real files (those are in test_real_copies.py, on copies).
"""
import os
import re
import unittest

from _support import DAY, TimedCase, put, text
import fixture
from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st
from tv import core, parts, thinkers, tool

REC = parts.read_record(fixture.RECORD)
DOMAINS = [i for i, e in REC.entries.items() if e.kind == 'domain']
TAKEN = {i.split('.')[0] for i in REC.entries}
FAST = settings(max_examples=300, deadline=None, suppress_health_check=[HealthCheck.too_slow])
SLOW = settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.too_slow, HealthCheck.filter_too_much])

versions = st.lists(st.integers(0, 40), min_size=1, max_size=4).map(lambda xs: '.'.join(map(str, xs)))
names = st.text(st.characters(blacklist_categories=('Cs', 'Cc', 'Zl', 'Zp')), min_size=1, max_size=40) \
    .map(str.strip).filter(lambda s: parts.name_problem(s) is None)
prefixes = st.text(alphabet='ABCDEFGHIJKMNOUVWXYZ', min_size=1, max_size=4).filter(lambda p: p not in TAKEN and p != 'TL')


def padded(v, n=6):
    p = list(parts.vparts(v))
    return tuple(p + [0] * (n - len(p)))


# ====================================================================== versions (bug 2)
class Versions(TimedCase):
    def test_examples(self):
        self.assertEqual(parts.step_version('1.2'), '1.3')
        self.assertEqual(parts.step_version('1.9'), '1.10')               # not 2.0
        self.assertEqual(parts.step_version('1.10'), '1.11')
        self.assertEqual(parts.step_version('1.2.3'), '1.2.4')            # not 0.1
        self.assertEqual(parts.step_version('1.10', '2.0'), '2.1')
        self.assertEqual(parts.step_version('1.9', '1.10'), '1.11')
        self.assertGreater(parts.vkey('1.10'), parts.vkey('1.9'))
        self.assertLess(parts.vkey('1.10'), parts.vkey('2.0'))
        self.assertNotEqual(parts.vkey('1.10'), parts.vkey('2.0'))
        self.assertEqual(parts.vkey('1.2'), parts.vkey('1.2.0'))
        with self.assertRaises(parts.VersionError):
            parts.step_version('draft', '')

    @FAST
    @given(st.lists(versions, min_size=1, max_size=6))
    def test_step_is_above_every_version_given(self, vs):
        nv = parts.step_version(*vs)
        for v in vs:
            self.assertGreater(parts.vkey(nv), parts.vkey(v), (nv, v))
            self.assertNotEqual(padded(nv), padded(v))

    @FAST
    @given(versions)
    def test_step_adds_one_to_the_last_component(self, v):
        p = parts.vparts(v)
        q = parts.vparts(parts.step_version(v))
        self.assertEqual(q, (p + (1,)) if len(p) == 1 else p[:-1] + (p[-1] + 1,))

    @FAST
    @given(versions, versions)
    def test_order_is_numeric_component_by_component(self, a, b):
        self.assertEqual(parts.vkey(a) < parts.vkey(b), padded(a) < padded(b))
        self.assertEqual(parts.vkey(a) == parts.vkey(b), padded(a) == padded(b))

    @FAST
    @given(st.lists(versions, min_size=1, max_size=4),
           st.lists(st.text(max_size=8).filter(lambda s: parts.vparts(s) is None), min_size=1, max_size=3))
    def test_unreadable_versions_are_ignored_never_reset(self, vs, junk):
        self.assertEqual(parts.step_version(*vs, *junk), parts.step_version(*vs))
        with self.assertRaises(parts.VersionError):
            parts.step_version(*junk)

    @FAST
    @given(versions, st.integers(1, 40))
    def test_repeated_steps_never_repeat(self, v, n):
        seen = [v]
        for _ in range(n):
            seen.append(parts.step_version(*seen))
        self.assertEqual(len({padded(x, 8) for x in seen}), len(seen))


# ====================================================================== ids at accept (bug 1)
def add_node(i, to, name):
    return {'id': f'g{i}', 'kind': 'addNode', 'entry': f'+n{i}', 'to': to, 'name': name}


def add_domain(i, pre, name):
    return {'id': f'g{i}', 'kind': 'addDomain', 'entry': f'+d{i}', 'to': pre, 'name': name}


class Additions(TimedCase):
    @FAST
    @given(st.lists(st.tuples(st.sampled_from(DOMAINS), names), min_size=2, max_size=12))
    def test_node_additions_get_distinct_sequential_ids(self, adds):
        changes = [add_node(i, d, n) for i, (d, n) in enumerate(adds)]
        resolved, km, _said = core.resolve(REC, changes, [])
        ids = [r['entry'] for r in resolved]
        self.assertEqual(len(ids), len(set(ids)), ids)
        self.assertFalse(set(ids) & set(REC.entries))
        for d in set(dd for dd, _n in adds):
            got = [int(r['entry'].split('.')[1]) for r in resolved if r['to'] == d]
            first = core.next_num(core.original(REC)[0], d, [])
            self.assertEqual(got, list(range(first, first + len(got))), (d, got))
        self.assertEqual(sorted(km), sorted(c['entry'] for c in changes))

    @FAST
    @given(prefixes, st.integers(2, 5), names)
    def test_two_added_domains_with_one_prefix_are_refused(self, pre, k, name):
        changes = [add_domain(i, pre, f'{name} {i}') for i in range(k)]
        self.assertIsNone(core.resolve(REC, changes, []))
        self.assertIsNotNone(core.resolve(REC, changes[:1], []))

    @FAST
    @given(st.lists(prefixes, min_size=2, max_size=5, unique=True), st.integers(2, 5))
    def test_distinct_prefixes_and_nodes_under_them(self, pres, k):
        changes, n = [], 0
        for pre in pres:
            changes.append(add_domain(n, pre, f'Domain {pre}'))
            dkey = changes[-1]['entry']
            n += 1
            for _j in range(k):
                changes.append(add_node(n, dkey, f'Node {n}'))
                n += 1
        resolved, km, _ = core.resolve(REC, changes, [])
        for pre in pres:
            got = [r['entry'] for r in resolved if r['kind'] == 'addNode' and r['to'] == pre]
            self.assertEqual(got, [f'{pre}.{j}' for j in range(1, k + 1)])

    @FAST
    @given(st.lists(st.sampled_from(DOMAINS), min_size=1, max_size=5), st.lists(st.sampled_from(DOMAINS), min_size=1, max_size=5))
    def test_ids_an_earlier_accept_gave_are_never_given_again(self, given_doms, new_doms):
        given_ids = []
        ents = core.original(REC)[0]
        for d in given_doms:
            given_ids.append(f'{d}.{core.next_num(ents, d, given_ids)}')
        changes = [add_node(i, d, f'n{i}') for i, d in enumerate(new_doms)]
        resolved, _km, _ = core.resolve(REC, changes, given_ids)
        self.assertFalse({r['entry'] for r in resolved} & set(given_ids))


class AdditionsThroughTheTool(TimedCase):
    """The same batches, end to end: change() for each gesture, accept, read the files back."""

    @SLOW
    @given(st.lists(st.tuples(st.sampled_from(['ISP', 'PL', 'ST', 'BR', 'QQ']), names), min_size=2, max_size=6),
           st.lists(prefixes, max_size=2, unique=True))
    def test_batch_accept_writes_distinct_ids_into_both_parts(self, adds, pres):
        d = self.subdir('batch')
        rec, comp, _readme, store = fixture.make(d)
        t = tool.Tool(store, rec, comp, clock=lambda: DAY)
        t.open()
        try:
            t.look()
            n = 0
            for dom, name in adds:
                self.assertEqual(t.change(add_node(n, dom, name)).outcome, 'none')
                n += 1
            for pre in pres:
                self.assertEqual(t.change(add_domain(n, pre, f'Domain {pre}')).outcome, 'none')
                dkey = f'+d{n}'
                n += 1
                self.assertEqual(t.change(add_domain(n, pre, 'Same prefix again')).outcome, 'prefix-taken')
                n += 1
                for _j in range(2):
                    self.assertEqual(t.change(add_node(n, dkey, f'Under {pre} {n}')).outcome, 'none')
                    n += 1
            r = t.accept()
            self.assertEqual(r.outcome, 'accepted', r.detail)
            after = parts.read_record(text(rec))             # refuses a record with an id twice
            new = [i for i in after.entries if i not in REC.entries]
            self.assertEqual(len(new), len(adds) + 3 * len(pres))
            for i, e in REC.entries.items():
                self.assertEqual((after.entries[i].parent, after.entries[i].name), (e.parent, e.name))
            comp_after = parts.read_companion(text(comp))
            for i in new:
                self.assertIn(i, comp_after.entries, i)
            self.assertEqual(after.version, '1.3')
        finally:
            t.close()


# ====================================================================== YAML and Markdown round trips
class RecordRoundTrips(TimedCase):
    @FAST
    @given(st.text(st.characters(blacklist_categories=('Cs',)), min_size=1, max_size=60), st.sampled_from(['ISP.1', 'PL', 'ST.7', 'TL.4', 'QQ.1']))
    def test_any_name_written_reads_back_exactly(self, name, eid):
        assume(name.strip() == name and name)
        new = parts.edit_record(fixture.RECORD, [{'id': 'x', 'kind': 'rename', 'entry': eid, 'to': None, 'name': name}],
                                '1.3', DAY, 'a change')
        r = parts.read_record(new)
        self.assertEqual(r.entries[eid].name, name)
        self.assertEqual(r.version, '1.3')
        for i, e in REC.entries.items():
            if i != eid:
                self.assertEqual((r.entries[i].parent, r.entries[i].name), (e.parent, e.name))

    @FAST
    @given(st.text(st.characters(blacklist_categories=('Cs', 'Cc', 'Zl', 'Zp')), min_size=1, max_size=40),
           st.text(st.characters(blacklist_categories=('Cs', 'Cc', 'Zl', 'Zp')), max_size=30))
    def test_a_trailing_comment_is_not_part_of_a_plain_scalar(self, plain, comment):
        plain = plain.strip()
        assume(plain and not re.search(r'(^|\s)#', plain) and plain[0] not in '"\'')
        self.assertEqual(parts.value(f'{plain}  # {comment}'), plain)
        self.assertEqual(parts.value(f'{parts.scalar(plain)}  # {comment}'), plain)   # however the tool writes it

    @FAST
    @given(names, st.text(st.characters(blacklist_categories=('Cs', 'Cc', 'Zl', 'Zp')), max_size=20))
    def test_a_commented_label_is_read_without_its_comment_and_renamed_keeping_it(self, name, comment):
        src = fixture.RECORD.replace('        label: First system\n', f'        label: First system  # {comment}\n', 1)
        self.assertEqual(parts.read_record(src).entries['ISP.1'].name, 'First system')
        new = parts.edit_record(src, [{'id': 'x', 'kind': 'rename', 'entry': 'ISP.1', 'to': None, 'name': name}], '1.3', DAY, 'c')
        self.assertEqual(parts.read_record(new).entries['ISP.1'].name, name)
        self.assertIn(f'  # {comment}', new)

    @SLOW
    @given(st.data())
    def test_an_accept_writes_exactly_the_picture(self, data):
        """P1/P2 on the record: for a random sequence of moves, renames, additions, drawn and
        removed lines, the record the accept writes reads back as the picture showed it, with
        the additions under their given ids, and every other entry as it was."""
        ents, lines = core.original(REC)
        changes = []
        for n in range(data.draw(st.integers(1, 10), label='changes')):
            pic = core.picture(REC, changes)
            E, L = pic['entries'], [tuple(x) for x in pic['lines']]
            doms = [i for i, e in E.items() if e['kind'] == 'domain']
            nodes = [i for i, e in E.items() if e['kind'] == 'node']
            kinds = ['rename', 'addNode', 'draw'] + (['move'] if nodes else []) + (['unlink'] if L else []) + ['addDomain']
            k = data.draw(st.sampled_from(kinds), label='kind')
            g = {'id': f'g{n}', 'kind': k, 'entry': None, 'to': None, 'name': None}
            if k == 'move':
                g.update(entry=data.draw(st.sampled_from(nodes)), to=data.draw(st.sampled_from(doms)))
            elif k == 'rename':
                g.update(entry=data.draw(st.sampled_from(sorted(E))), name=data.draw(names))
            elif k == 'addNode':
                g.update(entry=f'+n{n}', to=data.draw(st.sampled_from(doms)), name=data.draw(names))
            elif k == 'addDomain':
                pre = data.draw(prefixes)
                if core.prefix_in_picture(E, pre, []):
                    continue
                g.update(entry=f'+d{n}', to=pre, name=data.draw(names))
            elif k == 'draw':
                a = data.draw(st.sampled_from(sorted(E)))
                b = data.draw(st.sampled_from(sorted(E)))
                if a == b:
                    continue
                g.update(entry=a, to=b)
            else:
                a, b = data.draw(st.sampled_from(L))
                g.update(entry=a, to=b)
            if core.valid(E, set(L), g):
                changes.append(g)
        assume(changes)
        pic = core.picture(REC, changes)
        self.assertEqual(pic['bad'], [])
        resolved, km, said = core.resolve(REC, changes, [])
        new = parts.edit_record(fixture.RECORD, resolved, '1.3', DAY, said)
        r = parts.read_record(new)
        idof = lambda i: km.get(i, i)                              # noqa: E731
        want = {idof(i): (idof(e['parent']) if e['parent'] else None, e['name']) for i, e in pic['entries'].items()}
        got = {i: (e.parent, e.name) for i, e in r.entries.items()}
        self.assertEqual(got, want)
        self.assertEqual(set(r.lines), {(idof(a), idof(b)) for a, b in pic['lines']})
        old = fixture.RECORD.split('\n')
        for key in r.not_drawn:                                    # blocks the picture does not draw stay as they were
            if key in ('version', 'updated', 'changelog'):
                continue
            a, b = REC.keys[key], r.keys[key]
            self.assertEqual(old[a], new.split('\n')[b])


class CompanionRoundTrips(TimedCase):
    BLOCKS = sorted(parts.companion_blocks(fixture.COMPANION.split('\n')))

    @FAST
    @given(names, st.sampled_from(BLOCKS))
    def test_any_rename_is_written_into_the_heading_after_its_id(self, name, eid):
        """G17 (her v1 call): a rename is never refused.  Every block form in the fixture has
        heading text after its id, so the companion holds the new name there, and nothing
        but that line, the version line and one changelog line changes."""
        old_name = REC.entries[eid].name if eid in REC.entries else None
        res = [{'id': 'x', 'kind': 'rename', 'entry': eid, 'to': None, 'name': name}]
        names_ = {i: e.name for i, e in REC.entries.items()}
        self.assertEqual(parts.rename_warnings(fixture.COMPANION, res, names_), [])
        new, miss = parts.edit_companion(fixture.COMPANION, res, '1.3', DAY, 'a change', names_)
        self.assertEqual(miss, [])
        lines = new.split('\n')
        blocks = parts.companion_blocks(lines)
        self.assertTrue(parts.holds_name(lines, blocks, eid, name), lines[blocks[eid][0]])
        c = parts.read_companion(new)
        self.assertEqual(c.version, '1.3')
        old = fixture.COMPANION.split('\n')
        self.assertEqual(len(lines), len(old) + 1)                  # one changelog line added
        changed = [i for i, (a, b) in enumerate(zip(old, [x for x in lines if not x.startswith('- 1.3 (')])) if a != b]
        self.assertLessEqual(set(changed), {blocks[eid][0], next(i for i, s in enumerate(old) if s.startswith('- **Version:**'))})
        del old_name

    def test_an_id_only_bold_item_holding_the_name_is_renamed_in_place(self):
        comp = fixture.COMPANION.replace('- **BR.2 Second bridge.** Invented prose.', '- **BR.2** Second bridge: invented prose.')
        res = [{'id': 'x', 'kind': 'rename', 'entry': 'BR.2', 'to': None, 'name': 'Renamed bridge'}]
        names_ = {i: e.name for i, e in REC.entries.items()}
        self.assertEqual(parts.rename_warnings(comp, res, names_), [])
        new, _ = parts.edit_companion(comp, res, '1.3', DAY, 'c', names_)
        self.assertIn('- **BR.2** Renamed bridge: invented prose.', new)

    def test_an_id_only_bold_item_is_a_warning_not_a_refusal(self):
        comp = fixture.COMPANION.replace('- **BR.2 Second bridge.** Invented prose.', '- **BR.2** A bridge, reworded: invented prose.')
        res = [{'id': 'x', 'kind': 'rename', 'entry': 'BR.2', 'to': None, 'name': 'Renamed bridge'}]
        names_ = {i: e.name for i, e in REC.entries.items()}
        w = parts.rename_warnings(comp, res, names_)
        self.assertEqual([i for i, _ in w], ['BR.2'])
        self.assertEqual(parts.missing_blocks(comp, res, names_), [])
        new, _ = parts.edit_companion(comp, res, '1.3', DAY, 'c', names_)
        self.assertIn('- **BR.2** A bridge, reworded: invented prose.', new)


# ====================================================================== the thinkers reader (Markdown)
md_word = st.text(alphabet='abcdefghijklmnopqrstuvwxyz', min_size=2, max_size=9)
md_name = st.lists(md_word, min_size=1, max_size=4).map(lambda ws: ' '.join(ws).capitalize())
md_item = st.tuples(md_name, st.lists(md_word, min_size=1, max_size=8).map(' '.join))
md_group = st.tuples(md_name, st.lists(md_item, min_size=1, max_size=5, unique_by=lambda x: x[0]),
                     st.lists(md_item, max_size=4, unique_by=lambda x: x[0]))
md_section = st.tuples(md_name, st.lists(md_group, max_size=4, unique_by=lambda g: g[0]),
                       st.lists(md_item, max_size=4, unique_by=lambda x: x[0]), st.booleans())


def render_md(sections):
    out = ['# Capture header (not part of the answer)', '', '## You said', '', 'a request', '']
    for n, (title, groups, items, para) in enumerate(sections, 1):
        out += [f'# {n}. {title}', '']
        if para:
            out += ['A paragraph about the section.', '']
        for name, body in items:
            out.append(f'- **{name}:** {body}')
        out.append('')
        for k, (gname, bullets, rows) in enumerate(groups):
            out += [f'## {chr(65 + k)}. {gname}', '']
            for name, body in bullets:
                out.append(f'- **{name}:** {body}')
            out.append('')
            if rows:
                out += ['| Type | What it does |', '|---|---|'] + [f'| **{name}** | {body} |' for name, body in rows] + ['']
    return '\n'.join(out)


class ThinkersReader(TimedCase):
    @settings(max_examples=150, deadline=None)
    @given(st.lists(md_section, min_size=1, max_size=4))
    def test_every_heading_item_and_row_is_placed_in_order(self, sections):
        p = os.path.join(self.tmp, 'capture.md')
        put(p, render_md(sections))
        m = thinkers.read(p)
        kids = {}
        for x in m['nodes']:
            kids.setdefault(x['parent'], []).append(x)
        secs = [x for x in m['nodes'] if x['kind'] == 'section']
        self.assertEqual([s['name'] for s in secs], [s[0] for s in sections])
        for s, (title, groups, items, para) in zip(secs, sections):
            under = kids.get(s['id'], [])
            self.assertEqual([x['name'] for x in under if x['kind'] == 'item'], [i[0] for i in items])
            gs = [x for x in under if x['kind'] == 'group']
            self.assertEqual([g['name'] for g in gs], [g[0] for g in groups])
            self.assertEqual(len(s['notes']), 1 if para else 0)
            for g, (gname, bullets, rows) in zip(gs, groups):
                leaves = [x for x in kids.get(g['id'], []) if x['kind'] == 'item']
                self.assertEqual([x['name'] for x in leaves], [b[0] for b in bullets] + [r[0] for r in rows])
                self.assertEqual([x['fields'].get('Definition') or x['fields'].get('What it does') for x in leaves],
                                 [b[1] for b in bullets] + [r[1] for r in rows])
        self.assertEqual(len({x['id'] for x in m['nodes']}), len(m['nodes']))


if __name__ == '__main__':
    unittest.main()
