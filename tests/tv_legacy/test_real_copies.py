"""Write-path tests on temporary copies of her real interest profile, plus the read-only readers
on her real thinkers and knowledge-products files.

The real files are only read: each test copies interests.yaml and interests-taxonomy.md into its
own temporary folder and works there.  Their sha256 is taken before the first test and checked
after the last; a change fails the run.  Nothing of their content is printed.
"""
import difflib
import os
import shutil
import unittest

from _support import DAY, TimedCase, sha, text
from tv import parts, products, session, thinkers, tool

REAL_REC = os.path.expanduser('~/kb/profile/interests.yaml')
REAL_COMP = os.path.expanduser('~/kb/profile/interests-taxonomy.md')
HAVE = os.path.exists(REAL_REC) and os.path.exists(REAL_COMP)
BEFORE = {}


def setUpModule():
    if HAVE:
        BEFORE.update({p: sha(p) for p in (REAL_REC, REAL_COMP, thinkers.DEFAULT, products.EXTRACTION, products.RECORDS)
                       if os.path.exists(p)})


def tearDownModule():
    changed = [p for p, h in BEFORE.items() if sha(p) != h]
    if changed:
        raise AssertionError(f'a real file changed during the tests: {changed}')


def changed_lines(a, b):
    """The numbers of lines removed from a and added in b."""
    rem, add = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a.split('\n'), b=b.split('\n'), autojunk=False).get_opcodes():
        if tag != 'equal':
            rem += list(range(i1, i2))
            add += list(range(j1, j2))
    return rem, add


@unittest.skipUnless(HAVE, 'her profile is not on this Mac')
class RealProfileOnCopies(TimedCase):
    def setUp(self):
        super().setUp()
        self.rec = os.path.join(self.tmp, 'interests.yaml')
        self.comp = os.path.join(self.tmp, 'interests-taxonomy.md')
        self.store = os.path.join(self.tmp, 'store.json')
        shutil.copyfile(REAL_REC, self.rec)
        shutil.copyfile(REAL_COMP, self.comp)
        self.rec0, self.comp0 = text(self.rec), text(self.comp)
        self.tool = None

    def tearDown(self):
        if self.tool is not None:
            self.tool.close()
        super().tearDown()

    def fresh(self):
        if self.tool is not None:
            self.tool.close()
            self.tool = None
        shutil.copyfile(REAL_REC, self.rec)
        shutil.copyfile(REAL_COMP, self.comp)
        if os.path.exists(self.store):
            os.remove(self.store)
        return self.open()

    def open(self):
        if self.tool is not None:
            self.tool.close()
        self.tool = tool.Tool(self.store, self.rec, self.comp, clock=lambda: DAY,
                              backup_dir=os.path.join(self.tmp, 'backups'))
        self.tool.open()
        return self.tool

    def mismatched(self):
        r = parts.read_record(self.rec0)
        lines = self.comp0.split('\n')
        blocks = parts.companion_blocks(lines)
        return [i for i, e in r.entries.items()
                if i not in blocks or (parts.rename_plan(blocks, lines, i, e.name) or ('none',))[0] != 'name']

    # ------------------------------------------------------------ reading
    def test_the_reader_finds_her_profile_as_the_brief_describes_it(self):
        r = parts.read_record(self.rec0)
        kinds = [e.kind for e in r.entries.values()]
        self.assertGreaterEqual(kinds.count('domain'), 10)
        self.assertGreaterEqual(kinds.count('node'), 59)
        self.assertGreaterEqual(kinds.count('through-line'), 13)
        self.assertGreaterEqual(r.anti_interests, 1)
        self.assertGreaterEqual(len(r.lines), 50)
        c = parts.read_companion(self.comp0)
        self.assertEqual(c.version, r.version)
        # Every node and through-line has a companion block (v3.1 groups secondary domains under shared headings)
        node_and_tl = [i for i, e in r.entries.items() if e.kind != 'domain']
        self.assertEqual(len([i for i in node_and_tl if i in c.entries]), len(node_and_tl), 'a block for every node & through-line')

    def test_mismatched_headings_are_detected_cleanly(self):
        mm = self.mismatched()
        r = parts.read_record(self.rec0)
        self.assertTrue(all(i in r.entries for i in mm))
        self.assertGreaterEqual(len(mm), 1)

    # ------------------------------------------------------------ G17: renames of the mismatched headings
    def test_renaming_each_mismatched_entry_is_not_refused(self):
        r0 = parts.read_record(self.rec0)
        lines0 = self.comp0.split('\n')
        blocks0 = parts.companion_blocks(lines0)
        report = {}
        for eid in self.mismatched():
            with self.subTest(entry=eid):
                t = self.fresh()
                t.look()
                new_name = f'Renamed {eid} in the draft'
                self.assertEqual(t.change({'id': 'r1', 'kind': 'rename', 'entry': eid, 'name': new_name}).outcome, 'none')
                res = t.accept()
                self.assertEqual(res.outcome, 'accepted', (eid, res.detail))
                rec1, comp1 = text(self.rec), text(self.comp)
                after = parts.read_record(rec1)
                self.assertEqual(after.entries[eid].name, new_name)
                self.assertEqual(after.version, parts.step_version(r0.version))
                lines1 = comp1.split('\n')
                blocks1 = parts.companion_blocks(lines1)
                warned = [w[0] for w in t.state['vol']['warnings']]
                if warned:
                    self.assertEqual(warned, [eid])
                    if eid in blocks0:
                        self.assertEqual(blocks0[eid][2], 'item', 'only an id-only bold item or unheaded domain is warned about')
                        self.assertEqual(lines1[blocks1[eid][0]], lines0[blocks0[eid][0]], 'its line is left as it was')
                    report[eid] = 'warned'
                else:
                    self.assertTrue(parts.holds_name(lines1, blocks1, eid, new_name), lines1[blocks1[eid][0]][:80])
                    report[eid] = 'heading replaced'
                # P2: the record changes only in the label/name line, version, updated and the changelog item
                rem, add = changed_lines(self.rec0, rec1)
                self.assertEqual((len(rem), len(add)), (3, 6), (eid, rem, add))
                # ...and the companion only in the heading line (unless warned), the version line and one changelog line
                rem, add = changed_lines(self.comp0, comp1)
                self.assertEqual((len(rem), len(add)), ((1, 2) if warned else (2, 3)), (eid, rem, add))
        self.assertEqual(len(report), len(self.mismatched()))

    def test_a_mismatched_node_moved_is_accepted_not_partial(self):
        t = self.fresh()
        t.look()
        t.change({'id': 'm1', 'kind': 'move', 'entry': 'ISP.2', 'to': 'PL'})
        t.change({'id': 'm2', 'kind': 'move', 'entry': 'EX.7', 'to': 'CRAFT'})
        res = t.accept()
        self.assertEqual((res.outcome, res.detail), ('accepted', []))
        after = parts.read_record(text(self.rec))
        self.assertEqual((after.entries['ISP.2'].parent, after.entries['EX.7'].parent), ('PL', 'CRAFT'))
        c = parts.read_companion(text(self.comp))
        self.assertEqual((c.entries['ISP.2'][0], c.entries['EX.7'][0]), ('PL', 'CRAFT'))

    # ------------------------------------------------------------ multi-addition batches
    def test_two_nodes_added_to_one_domain_and_two_to_another(self):
        t = self.fresh()
        t.look()
        for n, (dom, name) in enumerate([('PL', 'Taxonomy visualisation'), ('PL', 'Faceted classification'),
                                         ('EX', 'Ontology sharing'), ('EX', 'Graph drawing')]):
            self.assertEqual(t.change({'id': f'a{n}', 'kind': 'addNode', 'entry': f'+n{n}', 'to': dom, 'name': name}).outcome, 'none')
        self.assertEqual(t.change({'id': 'd1', 'kind': 'addDomain', 'entry': '+d1', 'to': 'TAX', 'name': 'Taxonomies'}).outcome, 'none')
        self.assertEqual(t.change({'id': 'd2', 'kind': 'addDomain', 'entry': '+d2', 'to': 'TAX', 'name': 'Again'}).outcome, 'prefix-taken')
        self.assertEqual(t.change({'id': 'd3', 'kind': 'addDomain', 'entry': '+d3', 'to': 'ISP', 'name': 'Taken'}).outcome, 'prefix-taken')
        prev = t.preview()
        self.assertEqual(prev['ids'], {'+n0': 'PL.10', '+n1': 'PL.11', '+n2': 'EX.8', '+n3': 'EX.9', '+d1': 'TAX'})
        res = t.accept()
        self.assertEqual(res.outcome, 'accepted', res.detail)
        after = parts.read_record(text(self.rec))
        self.assertEqual([after.entries[i].name for i in ('PL.10', 'PL.11', 'EX.8', 'EX.9', 'TAX')],
                         ['Taxonomy visualisation', 'Faceted classification', 'Ontology sharing', 'Graph drawing', 'Taxonomies'])
        self.assertEqual((after.entries['PL.11'].parent, after.entries['EX.9'].parent), ('PL', 'EX'))
        r0 = parts.read_record(self.rec0)
        for i, e in r0.entries.items():
            self.assertEqual((after.entries[i].parent, after.entries[i].name), (e.parent, e.name), i)
        self.assertEqual(set(after.lines), set(r0.lines))
        comp = text(self.comp).split('\n')
        self.assertTrue(any('PL.10' in ln and 'Taxonomy visualisation' in ln for ln in comp))
        self.assertTrue(any('PL.11' in ln and 'Faceted classification' in ln for ln in comp))
        self.assertTrue(any('EX.8' in ln and 'Ontology sharing' in ln for ln in comp))
        self.assertTrue(any('EX.9' in ln and 'Graph drawing' in ln for ln in comp))
        self.assertIn('## TAX — Taxonomies', comp)
        self.assertEqual(parts.read_companion(text(self.comp)).version, after.version)

    def test_a_line_removed_and_one_drawn(self):
        t = self.fresh()
        t.look()
        r0 = parts.read_record(self.rec0)
        orig_sa = r0.entries['ISP.2'].see_also
        t.change({'id': 'u1', 'kind': 'unlink', 'entry': 'ISP.2', 'to': 'HUM.2'})
        t.change({'id': 'd1', 'kind': 'draw', 'entry': 'TL.11', 'to': 'CRAFT.4'})
        self.assertEqual(t.accept().outcome, 'accepted')
        after = parts.read_record(text(self.rec))
        self.assertEqual(set(after.lines), (set(r0.lines) - {('ISP.2', 'HUM.2')}) | {('TL.11', 'CRAFT.4')})
        self.assertEqual(after.entries['ISP.2'].see_also, tuple(x for x in orig_sa if x != 'HUM.2'))

    # ------------------------------------------------------------ backups, undo, the undone notice
    def test_an_accept_keeps_backups_and_can_be_undone_byte_for_byte(self):
        data = os.path.join(self.tmp, 'data')
        r0 = parts.read_record(self.rec0)
        s = session.Session('live', data_dir=data, live_record=self.rec, live_companion=self.comp, clock=lambda: DAY)
        try:
            for n, g in enumerate([{'kind': 'rename', 'entry': 'ST.2', 'name': 'The S-theory'},
                                   {'kind': 'addNode', 'entry': '+a', 'to': 'ST', 'name': 'Typed acts'}]):
                self.assertEqual(s.act('change', g=dict(g, id=f'g{n}'))['outcome'], 'none')
            v = s.profile_view()
            r = s.act('accept', stamp=v['stamp'])
            self.assertEqual(r['outcome'], 'accepted')
            self.assertNotEqual(sha(self.rec), sha(REAL_REC))
            cand = s.undo_candidate()
            self.assertEqual(cand['version'], parts.step_version(r0.version))
            folder = os.path.join(data, 'live', 'backups', cand['folder'])
            self.assertEqual(text(os.path.join(folder, 'interests.yaml')), self.rec0)
            self.assertEqual(text(os.path.join(folder, 'interests-taxonomy.md')), self.comp0)
            r = s.undo_accept(cand['folder'])
            self.assertEqual(r['outcome'], 'undo-done', r)
            self.assertEqual((text(self.rec), text(self.comp)), (self.rec0, self.comp0))
            v = s.profile_view()
            self.assertEqual(v['undone'], [], 'her own undo is not reported as undone')
            self.assertEqual(len(v['copy']['changes']), 2, 'its changes are back in a changed copy')
        finally:
            s.close()
        s = session.Session('live', data_dir=data, live_record=self.rec, live_companion=self.comp, clock=lambda: DAY)
        try:
            self.assertEqual(s.profile_view()['undone'], [], 'nor at the next start')
        finally:
            s.close()

    def test_an_undone_accept_is_reported_until_dismissed(self):
        t = self.fresh()
        t.look()
        t.change({'id': 'm1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'})
        self.assertEqual(t.accept().outcome, 'accepted')
        shutil.copyfile(REAL_REC, self.rec)                   # an agent writes back its old copy
        t = self.open()
        self.assertEqual(t.undone, [1])
        t = self.open()
        self.assertEqual(t.undone, [1])
        t.acknowledge_undone([1])
        t = self.open()
        self.assertEqual(t.undone, [])

    def test_sandbox_mode_never_writes_the_live_files(self):
        data = os.path.join(self.tmp, 'data')
        s = session.Session('sandbox', data_dir=data, live_record=self.rec, live_companion=self.comp, clock=lambda: DAY)
        try:
            s.act('change', g={'id': 'g1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'})
            v = s.profile_view()
            self.assertEqual(s.act('accept', stamp=v['stamp'])['outcome'], 'accepted')
            self.assertEqual((text(self.rec), text(self.comp)), (self.rec0, self.comp0), 'the live copies are untouched')
            sb = s.paths('sandbox')
            self.assertEqual(parts.read_record(text(sb['record'])).entries['ST.3'].parent, 'PL')
            s.reset_sandbox()
            self.assertEqual(text(sb['record']), self.rec0)
        finally:
            s.close()

    def test_the_view_carries_fields_and_companion_text(self):
        data = os.path.join(self.tmp, 'data')
        r0 = parts.read_record(self.rec0)
        s = session.Session('live', data_dir=data, live_record=self.rec, live_companion=self.comp, clock=lambda: DAY)
        try:
            v = s.profile_view()
            e = next(x for x in v['entries'] if x['id'] == 'ISP.2')
            keys = [k for k, _v in e['fields']]
            self.assertEqual(keys[:3], ['id', 'label', 'state'])
            self.assertIn('definition', keys)
            self.assertIn('see_also', keys)
            self.assertTrue('ISP.2' in e['companion']['text'])
            self.assertEqual(len([x for x in v['lines'] if x['state'] == 'kept']), len(r0.lines))
        finally:
            s.close()


class RealReadOnlyTaxonomies(TimedCase):
    @unittest.skipUnless(os.path.exists(thinkers.DEFAULT), 'the thinkers capture is not on this Mac')
    def test_thinkers_counts_match_the_note(self):
        m = thinkers.read()
        self.assertEqual(thinkers.counts(m), {'sections': 11, 'families': 15, 'subtypes': 129, 'domain_families': 29,
                                              'methods': 17, 'roles': 16, 'profiles': 9})
        self.assertEqual([d['name'] for d in m['dimensions'] if d['section']],
                         ['Domain', 'Contribution', 'Method', 'Scope', 'Form', 'Social role', 'Tradition and commitments',
                          'Relation to existing knowledge'])
        self.assertTrue(all(d.get('question') for d in m['dimensions']))
        self.assertEqual(m['not_placed'], [])

    @unittest.skipUnless(os.path.exists(products.EXTRACTION), 'the product-hub extraction is not on this Mac')
    def test_knowledge_products_counts_match_the_brief(self):
        m = products.read()
        self.assertEqual({k: v for k, v in products.counts(m).items() if k != 'shelf'},
                         {'family': 24, 'domain': 120, 'collection': 6, 'concept': 18})
        by = {x['id']: x for x in m['nodes']}
        for x in m['nodes']:
            if x['kind'] == 'concept':
                self.assertEqual(by[x['parent']]['kind'], 'collection', x['name'])
        self.assertFalse([x for x in m['not_placed'] if 'collection' in x['why']])


if __name__ == '__main__':
    unittest.main()
