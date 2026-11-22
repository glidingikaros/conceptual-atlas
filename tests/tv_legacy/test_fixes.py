"""The four known bugs of the rev4 derivation, one test (or more) each, on the synthetic fixture."""
import json
import os
import unittest

from _support import DAY, TimedCase, put, sha, text
import fixture
from tv import core, parts, tool


def add_node(n, to, name):
    return {'id': f'a{n}', 'kind': 'addNode', 'entry': f'+n{n}', 'to': to, 'name': name}


class Case(TimedCase):
    def setUp(self):
        super().setUp()
        self.rec, self.comp, _readme, self.store = fixture.make(self.tmp)
        self.tool = None

    def tearDown(self):
        if self.tool is not None:
            self.tool.close()
        super().tearDown()

    def open(self, **kw):
        if self.tool is not None:
            self.tool.close()
        self.tool = tool.Tool(self.store, self.rec, self.comp, clock=lambda: DAY, **kw)
        self.tool.open()
        return self.tool


class Bug1Resolve(Case):
    def test_two_nodes_added_under_one_domain_get_two_ids(self):
        t = self.open()
        t.look()
        t.change(add_node(1, 'PL', 'Fifth practice'))
        t.change(add_node(2, 'PL', 'Sixth practice'))
        self.assertEqual(t.accept().outcome, 'accepted')
        r = parts.read_record(text(self.rec))
        self.assertEqual((r.entries['PL.5'].name, r.entries['PL.6'].name), ('Fifth practice', 'Sixth practice'))
        c = parts.read_companion(text(self.comp))
        self.assertIn('PL.5', c.entries)
        self.assertIn('PL.6', c.entries)

    def test_a_second_domain_with_the_same_prefix_is_refused_at_once(self):
        t = self.open()
        t.look()
        self.assertEqual(t.change({'id': 'd1', 'kind': 'addDomain', 'entry': '+d1', 'to': 'XX', 'name': 'One'}).outcome, 'none')
        self.assertEqual(t.change({'id': 'd2', 'kind': 'addDomain', 'entry': '+d2', 'to': 'XX', 'name': 'Two'}).outcome, 'prefix-taken')
        self.assertEqual(t.change({'id': 'd3', 'kind': 'addDomain', 'entry': '+d3', 'to': 'PL', 'name': 'Taken'}).outcome, 'prefix-taken')
        self.assertEqual(len(t.copy['changes']), 1)


class Bug2Versions(Case):
    def test_the_accept_after_1_9_writes_1_10_and_after_1_2_3_writes_1_2_4(self):
        for old, new in (('1.9', '1.10'), ('1.2.3', '1.2.4')):
            put(self.rec, fixture.RECORD.replace('version: "1.2"', f'version: "{old}"', 1))
            put(self.comp, fixture.COMPANION.replace('**Version:** 1.2', f'**Version:** {old}', 1))
            if os.path.exists(self.store):
                os.remove(self.store)
            t = self.open()
            t.look()
            t.change({'id': 'r1', 'kind': 'rename', 'entry': 'PL.1', 'name': 'Renamed'})
            self.assertEqual(t.accept().outcome, 'accepted')
            self.assertEqual(parts.read_record(text(self.rec)).version, new)
            self.assertEqual(parts.read_companion(text(self.comp)).version, new)

    def test_an_unreadable_version_refuses_the_accept_rather_than_restart_at_0_1(self):
        put(self.rec, fixture.RECORD.replace('version: "1.2"', 'version: "draft"', 1))
        put(self.comp, fixture.COMPANION.replace('**Version:** 1.2', '**Version:** draft', 1))
        t = self.open()
        t.look()
        t.change({'id': 'r1', 'kind': 'rename', 'entry': 'PL.1', 'name': 'Renamed'})
        r0 = sha(self.rec)
        self.assertEqual(t.accept().outcome, 'refusedVersion')
        self.assertEqual(sha(self.rec), r0)

    def test_a_plain_version_that_a_yaml_parser_would_read_as_a_float_is_quoted(self):
        put(self.rec, fixture.RECORD.replace('version: "1.2"', 'version: 1.9', 1))
        put(self.comp, fixture.COMPANION.replace('**Version:** 1.2', '**Version:** 1.9', 1))
        t = self.open()
        t.look()
        t.change({'id': 'r1', 'kind': 'rename', 'entry': 'PL.1', 'name': 'Renamed'})
        self.assertEqual(t.accept().outcome, 'accepted')
        self.assertIn('version: "1.10"', text(self.rec).split('\n'))


class Bug3Undone(Case):
    def test_a_dismissed_undone_accept_is_not_reported_again(self):
        stale = text(self.rec)
        t = self.open()
        t.look()
        t.change({'id': 'm1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'})
        self.assertEqual(t.accept().outcome, 'accepted')
        put(self.rec, stale)                                   # an outside writer puts its old copy back
        t = self.open()
        self.assertEqual(t.undone, [1])
        self.assertEqual([u['version'] for u in core.undone_details(t.state)], ['1.3'])
        t = self.open()
        self.assertEqual(t.undone, [1], 'reported at each start until dismissed')
        self.assertEqual(t.acknowledge_undone().outcome, 'none')
        self.assertEqual(t.undone, [])
        for _ in range(2):
            t = self.open()
            self.assertEqual(t.undone, [], 'not reported again after a dismissal')
        with open(self.store, encoding='utf-8') as f:
            st = json.load(f)
        self.assertEqual(st['acknowledged'], [['1.3', 1]])
        self.assertEqual(len(st['made']), 1, 'the accept made is kept, so its ids are never given again')

    def test_a_re_accepted_copy_is_not_reported(self):
        """Rule A-G13-1: a crash after the commit, a stale copy written back, a start: the copy is
        Open again; accepting it again makes a second accept of the same copy, and its first,
        undone accept is no longer reported once the record holds the second."""
        stale = text(self.rec)
        t = self.open()
        t.look()
        t.change({'id': 'm1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'})
        t.faults = tool.Faults(kill={'after:MarkMade'})
        with self.assertRaises(tool.Killed):
            t.accept()
        t.close()
        self.tool = None
        put(self.rec, stale)
        t = self.open()
        self.assertEqual((t.told, t.undone), ('dropped', [1]))
        self.assertIsNotNone(t.copy)
        t.look()
        self.assertEqual(t.accept().outcome, 'accepted')
        t = self.open()
        self.assertEqual(t.undone, [], 'the re-accepted copy is not reported')

    def test_an_old_store_without_the_new_key_still_opens(self):
        put(self.store, json.dumps({'next_cid': 0, 'copy': None, 'accept': None, 'made': []}))
        t = self.open()
        self.assertEqual(t.undone, [])
        self.assertEqual(t.acknowledge_undone().outcome, 'nothing-to-dismiss')


class Bug4ShellAndParser(Case):
    def test_the_lock_is_released_when_the_start_fails(self):
        os.remove(self.rec)
        t = tool.Tool(self.store, self.rec, self.comp, clock=lambda: DAY)
        with self.assertRaises(FileNotFoundError):
            t.open()
        put(self.rec, fixture.RECORD)
        self.open()                                           # would raise AlreadyRunning if the lock were kept

    def test_the_lock_is_released_when_the_store_cannot_be_loaded(self):
        put(self.store, '{not json')
        t = tool.Tool(self.store, self.rec, self.comp, clock=lambda: DAY)
        with self.assertRaises(ValueError):
            t.open()
        put(self.store, json.dumps(core.new_store()))
        self.open()

    def test_a_missing_companion_does_not_stop_the_tool(self):
        os.remove(self.comp)
        t = self.open()
        self.assertEqual(t.look().outcome, 'none')
        self.assertEqual(t.change({'id': 'm1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'}).outcome, 'none')
        r = t.accept()
        self.assertEqual(r.outcome, 'companion-unreadable')
        self.assertEqual(r.detail[2], 'the file is absent')
        self.assertEqual(parts.read_record(text(self.rec)).version, '1.2', 'nothing written')
        put(self.comp, fixture.COMPANION)
        t.look()
        self.assertEqual(t.accept().outcome, 'accepted')

    def test_a_trailing_comment_after_label_is_not_part_of_the_name(self):
        src = fixture.RECORD.replace('        label: First system\n', '        label: First system   # kept as it is\n', 1)
        src = src.replace('    label: Practice lines\n', '    label: "Practice lines" # quoted, with a comment\n', 1) \
            if '    label: Practice lines\n' in src else src
        put(self.rec, src)
        r = parts.read_record(src)
        self.assertEqual(r.entries['ISP.1'].name, 'First system')
        t = self.open()
        t.look()
        t.change({'id': 'r1', 'kind': 'rename', 'entry': 'ISP.1', 'name': 'First system, renamed'})
        self.assertEqual(t.accept().outcome, 'accepted')
        out = text(self.rec)
        self.assertIn('        label: "First system, renamed"   # kept as it is', out.split('\n'))
        self.assertEqual(parts.read_record(out).entries['ISP.1'].name, 'First system, renamed')

    def test_comments_after_ids_and_see_also_lists_are_read(self):
        src = fixture.RECORD.replace('      - id: ISP.1\n', '      - id: ISP.1  # the first\n', 1)
        r = parts.read_record(src)
        self.assertIn('ISP.1', r.entries)
        self.assertEqual(parts.parse_list('[A.1, B.2]  # two', 'x', 0), ('A.1', 'B.2'))


class Removals(Case):
    def test_a_line_can_be_removed_and_its_reference_goes(self):
        r = parts.read_record(fixture.RECORD)
        a, b = sorted(r.lines)[0]
        t = self.open()
        t.look()
        self.assertEqual(t.change({'id': 'u1', 'kind': 'unlink', 'entry': a, 'to': b}).outcome, 'none')
        self.assertNotIn([a, b], t.picture['lines'])
        self.assertEqual(t.change({'id': 'u2', 'kind': 'unlink', 'entry': a, 'to': b}).outcome, 'does-not-apply')
        self.assertEqual(t.accept().outcome, 'accepted')
        after = parts.read_record(text(self.rec))
        self.assertNotIn((a, b), after.lines)
        self.assertEqual(set(after.lines), set(r.lines) - {(a, b)})

    def test_taking_back_a_drawn_line_takes_back_its_removal_with_it(self):
        t = self.open()
        t.look()
        t.change({'id': 'd1', 'kind': 'draw', 'entry': 'ST.1', 'to': 'PL.2'})
        t.change({'id': 'u1', 'kind': 'unlink', 'entry': 'ST.1', 'to': 'PL.2'})
        self.assertEqual(t.take_back('d1').outcome, 'stands-on')
        self.assertEqual(t.take_back('d1', confirm=True).outcome, 'none')
        self.assertEqual(t.copy['changes'], [])


if __name__ == '__main__':
    unittest.main()
