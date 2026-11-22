#!/usr/bin/env python3
"""API tests of the changed-copy slice (formalisation revision 4), through the public operations.

Carried over from taxonomy-visualiser-changed-copy-rev4/impl/test_api.py to check that the v1
patches keep every behaviour they were not meant to change; the tests whose expectation the v1
calls change on purpose (G17 renames, removable lines, version stepping) say so in their titles.

    python3 -I app/tests/test_rev4_api.py            TAP on stdout

Each test runs on the synthetic fixture (fixture.py) in a fresh temporary folder, removed after the
test: no test reads or writes her real profile.  Each title starts with the ids of the
requirements whose oracle it decides.  Outside writers are played by the test, writing the
fixture's files directly; kill points stand for a crash; a full disk is simulated.
"""
import json
import os
import re
import shutil
import signal
import stat
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fixture  # noqa: E402
from tv import core, parts, tool  # noqa: E402

DAY = '2026-11-19'
TESTS = []


def test(title):
    def deco(f):
        TESTS.append((title, f))
        return f
    return deco


class Case:
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix='tv-rev4-test-')
        self.rec, self.comp, self.readme, self.store = fixture.make(self.dir)
        self.tool = None
        self.n = 0

    # the tool
    def open(self, **faults):
        if self.tool is not None:
            self.tool.close()
        self.tool = tool.Tool(self.store, self.rec, self.comp, clock=lambda: DAY, faults=tool.Faults(**faults))
        self.tool.open()
        return self.tool

    def kill(self, fn, **faults):
        """Run fn(tool) with faults; it must end at a kill point; the process is gone."""
        t = self.tool
        t.faults = tool.Faults(**faults)
        try:
            fn(t)
        except tool.Killed:
            t.close()
            self.tool = None
            return True
        raise AssertionError('the kill point was not reached')

    def gid(self):
        self.n += 1
        return f'c{self.n}'

    def move(self, e, to):
        return self.tool.change({'id': self.gid(), 'kind': 'move', 'entry': e, 'to': to})

    def rename(self, e, name):
        return self.tool.change({'id': self.gid(), 'kind': 'rename', 'entry': e, 'name': name})

    def add_node(self, key, to, name):
        return self.tool.change({'id': self.gid(), 'kind': 'addNode', 'entry': key, 'to': to, 'name': name})

    def add_domain(self, key, prefix, name):
        return self.tool.change({'id': self.gid(), 'kind': 'addDomain', 'entry': key, 'to': prefix, 'name': name})

    def draw(self, a, b):
        return self.tool.change({'id': self.gid(), 'kind': 'draw', 'entry': a, 'to': b})

    # files
    def text(self, p):
        with open(p, encoding='utf-8') as f:
            return f.read()

    def put(self, p, t):
        with open(p, 'w', encoding='utf-8') as f:
            f.write(t)

    def sha(self, p):
        return parts.fingerprint(self.text(p))

    def record(self):
        return parts.read_record(self.text(self.rec))

    def companion(self):
        return parts.read_companion(self.text(self.comp))

    def store_json(self):
        return json.load(open(self.store)) if os.path.exists(self.store) else None

    # an outside writer of the record, by the profile's rule (version and changelog bumped)
    def outside_rec(self, edit, bump=True, why='outside edit'):
        lines = self.text(self.rec).split('\n')
        edit(lines)
        t = '\n'.join(lines)
        if bump:
            r = parts.read_record(t)
            v = parts.step_version(r.version)
            t = re.sub(r'^version: "[^"]*"', f'version: "{v}"', t, count=1, flags=re.M)
            t = t.replace('changelog:\n', f'changelog:\n  - version: "{v}"\n    date: "{DAY}"\n    change: {why}\n', 1)
        self.put(self.rec, t)

    def outside_add_node(self, dom, nid, label, bump=True):
        self.outside_rec(lambda ls: parts.insert_node(ls, dom, [f'      - id: {nid}', f'        label: {label}']), bump)

    def outside_rename(self, eid, name, bump=True):
        def ed(ls):
            n, ind = parts.find_entry_line(ls, eid)
            parts.set_field(ls, n, parts.block_end(ls, n, ind), ind + 2, 'name' if eid.startswith('TL.') else 'label', name)
        self.outside_rec(ed, bump)

    def outside_remove_node(self, eid):
        def ed(ls):
            n, ind = parts.find_entry_line(ls, eid)
            parts.cut(ls, n, parts.block_end(ls, n, ind))
        self.outside_rec(ed, True, 'a test fixture removes a node on purpose')

    def outside_comp(self, fn):
        self.put(self.comp, fn(self.text(self.comp)))

    def remove_comp_block(self, eid):
        def fn(t):
            ls = t.split('\n')
            s, e, _f, _p = parts.companion_blocks(ls)[eid]
            parts.cut(ls, s, e)
            return '\n'.join(ls)
        self.outside_comp(fn)

    def done(self):
        if self.tool is not None:
            self.tool.close()
        for p in (self.rec, self.comp):
            if os.path.exists(p):
                os.chmod(p, stat.S_IRUSR | stat.S_IWUSR)
        shutil.rmtree(self.dir, ignore_errors=True)


def eq(a, b, what=''):
    if a != b:
        raise AssertionError(f'{what}: {a!r} != {b!r}')


def ok(cond, what):
    if not cond:
        raise AssertionError(what)


def picture_has(t, eid, parent=None, name=None):
    e = t.picture['entries'].get(eid)
    ok(e is not None, f'{eid} is not in the picture')
    if parent is not None:
        eq(e['parent'], parent, f'{eid} parent')
    if name is not None:
        eq(e['name'], name, f'{eid} name')
    return e


def readonly(p):
    os.chmod(p, stat.S_IRUSR)


def writable(p):
    os.chmod(p, stat.S_IRUSR | stat.S_IWUSR)


def my_lines(text_changelog, cid):
    return [c for c in text_changelog if parts.is_mine(c['change'], cid)]


# ======================================================================== F5: changes in the copy
@test('B-9-1 S-9-1 a rename and an addition go into the copy in order with change ids; the parts are as they were')
def _(c):
    t = c.open(); t.look()
    r0, c0 = c.sha(c.rec), c.sha(c.comp)
    c.move('ST.3', 'PL'); c.rename('ST.3', 'Third study renamed'); c.rename('ST.1', 'First renamed'); c.add_node('+1', 'PL', 'Added practice')
    kinds = [(x['id'], x['kind']) for x in t.copy['changes']]
    eq(kinds, [('c1', 'move'), ('c2', 'rename'), ('c3', 'rename'), ('c4', 'addNode')], 'changes')
    eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'parts')


@test('C-10-1 C-11-1 C-Picture-1 C-Version-at-accept-1 C-Change-2 C-I19-1 the stored copy is its fingerprint, revision and changes by id or key; no picture, version or name in place of an id')
def _(c):
    t = c.open(); t.look()
    c.move('ST.3', 'PL'); c.add_node('+1', 'PL', 'New'); c.draw('+1', 'ST.3')
    s = c.store_json()
    eq(sorted(s['copy']), ['base', 'changes', 'cid', 'known', 'rev'], 'copy fields')
    ok(re.fullmatch(r'[0-9a-f]{64}', s['copy']['base']), 'base is a fingerprint')
    blob = json.dumps(s)
    for word in ('picture', 'version', 'changelog', 'updated', 'Third study', 'Practice lines'):
        ok(word not in blob, f'{word!r} in the store')
    line = s['copy']['changes'][2]
    eq((line['entry'], line['to']), ('+1', 'ST.3'), 'a line holds a key and an id')
    ok(c.text(c.rec).count('+1') == 0 and 'New' not in c.text(c.rec), 'the copy is only in the store')


@test('S-10-1 at most one changed copy: a move, a rename, a throw away and a move again')
def _(c):
    t = c.open(); t.look()
    c.move('ST.3', 'PL'); cid1 = t.copy['cid']
    c.rename('ST.1', 'X'); eq(t.copy['cid'], cid1, 'the rename lands in the same copy')
    eq(len(t.copy['changes']), 2, 'two changes')
    t.throw_away(); ok(c.store_json()['copy'] is None, 'no copy')
    c.move('ST.3', 'PL'); ok(t.copy['cid'] != cid1 and len(t.copy['changes']) == 1, 'a new copy')


@test('C-10-2 C-Change-remembered-1 B-37-2 C-State-machine-representation-1 a copy, a drawn line and every change id survive a restart; a gesture redelivered after ten changes and a restart is ignored')
def _(c):
    t = c.open(); t.look()
    g0 = {'id': 'first', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'}
    t.change(g0); c.move('ST.4', 'PL'); c.draw('TL.4', 'ST.3')
    for i in range(8):
        c.rename('ST.1', f'name {i}')
    before = json.dumps(c.tool.copy, sort_keys=True)
    t = c.open(); t.look()
    eq(json.dumps(t.copy, sort_keys=True), before, 'the copy after a restart')
    ok(('TL.4', 'ST.3') in t.picture['lines'], 'the drawn line is in the picture after a restart')
    ok('see_also: [ST.3]' not in c.text(c.rec), 'neither file holds the line')
    r = t.change(g0); eq(r.outcome, 'repeat', 'redelivered'); eq(len(t.copy['changes']), 11, 'changes')


@test('S-11-1 S-Changes-carry-over-1 B-Changed-copy-Open-Open-on-an-outside-change-1 B-The-picture-of-an-original-1 C-Where-state-lives-2 an outside rename shows at her next action, replayed with her move, under a new seen stamp')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    stamp = t.state['vol']['seen']
    c.outside_rename('ST.3', 'Third renamed outside'); c.outside_rename('ST.1', 'First renamed outside')
    t.look()
    picture_has(t, 'ST.3', 'PL', 'Third renamed outside'); picture_has(t, 'ST.1', 'ST', 'First renamed outside')
    ok(t.state['vol']['seen'] != stamp and t.state['vol']['seen'][0] == c.sha(c.rec), 'a new seen stamp')


@test('B-Changed-copy-revision-1 the revision rises by one at each change and each take back')
def _(c):
    t = c.open(); t.look()
    c.move('ST.3', 'PL'); eq(t.copy['rev'], 1, 'rev'); c.move('ST.4', 'PL'); eq(t.copy['rev'], 2, 'rev')
    t.take_back('c1'); eq(t.copy['rev'], 3, 'rev')


@test("B-Changed-copy-None-Open-1 B-F2-2 C-4-1 S-A-node-s-tier-1 S-An-entry-s-kind-1 S-5-1 the first move makes the copy; ST.3 is drawn under PL with its id and PL's tier; the files are unchanged")
def _(c):
    t = c.open(); t.look(); r0, c0 = c.sha(c.rec), c.sha(c.comp)
    ok(t.copy is None, 'no copy before'); c.move('ST.3', 'PL')
    eq(len(t.copy['changes']), 1, 'one change'); eq(t.copy['base'], r0, 'the fingerprint of the record as it was')
    e = picture_has(t, 'ST.3', 'PL'); eq(e['tier'], 'core', 'PL\'s tier'); eq(e['kind'], 'node', 'kind')
    for i in ('ST.3', 'ISP', 'TL.4'):
        ok(i in t.picture['entries'], f'{i}: the file\'s ids')
    eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'files')


@test('B-Changed-copy-Open-Open-on-a-change-1 B-37-1 B-43-2 B-24-1 a move, a rename and a line from TL.4 to ST.3 are held in order; the line is one draw change from TL.4; the files are unchanged')
def _(c):
    t = c.open(); t.look(); r0 = c.sha(c.rec)
    c.move('ST.3', 'PL'); c.rename('ST.1', 'X'); c.draw('TL.4', 'ST.3')
    eq([x['kind'] for x in t.copy['changes']], ['move', 'rename', 'draw'], 'order')
    d = t.copy['changes'][2]; eq((d['entry'], d['to']), ('TL.4', 'ST.3'), 'ends')
    eq(sum(1 for e in t.picture['entries'].values() if e['kind'] == 'through-line'), 4, 'through-lines drawn as their own kind')
    eq([l for l in t.picture['lines'] if l[0] == 'TL.4'], [('TL.4', 'ST.3')], 'the line from TL.4')
    eq(c.sha(c.rec), r0, 'record unchanged')


@test('B-Changed-copy-Open-Open-on-a-take-back-1 B-12-1 S-12-1 S-I5-1 five moves, take back the third: the copy is Open with 1, 2, 4, 5 in order, the picture is their replay, and it takes a further change and an accept')
def _(c):
    t = c.open(); t.look()
    for e in ('ST.1', 'ST.2', 'ST.3', 'ST.4', 'ST.5'):
        c.move(e, 'PL')
    t.take_back('c3')
    eq([x['id'] for x in t.copy['changes']], ['c1', 'c2', 'c4', 'c5'], 'kept in order')
    picture_has(t, 'ST.3', 'ST'); [picture_has(t, e, 'PL') for e in ('ST.1', 'ST.2', 'ST.4', 'ST.5')]
    c.rename('ST.6', 'Y'); eq(len(t.copy['changes']), 5, 'a further change')
    eq(t.accept().outcome, 'accepted', 'an accept')


@test("B-Changed-copy-Open-Accepting-1 the accept record holds 1.3, the day, the changelog line and both parts' prepared content before interests.yaml changes")
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); r0 = c.text(c.rec)
    c.kill(lambda t: t.accept(), kill={'after:Accept'})
    a = c.store_json()['accept']
    eq((a['line']['version'], a['line']['date']), ('1.3', DAY), 'version and day')
    ok('moved ST.3 from ST to PL' in a['line']['change'], 'the line')
    eq(a['base_record'], r0, 'prepared from'); ok('version: "1.3"' in a['intended_record'], 'intended record')
    ok('1.3 (' in a['intended_companion'], 'intended companion'); eq(c.text(c.rec), r0, 'record not yet changed')


@test('S-Changed-copy-a-drawn-line-needs-no-block-1 B-38-1 B-43-2 B-38-3 B-15-changelog-line-1 a line from TL.4 to ST.3 needs no block; TL.4 gains see_also [ST.3]; the companion gets only its version and changelog lines')
def _(c):
    t = c.open(); t.look(); c0 = c.text(c.comp)
    c.draw('TL.4', 'ST.3'); eq(t.accept().outcome, 'accepted', 'accepted')
    eq(c.record().entries['TL.4'].see_also, ('ST.3',), 'see_also on TL.4')
    diff = [l for l in c.text(c.comp).split('\n') if l not in c0.split('\n')]
    eq(len(diff), 2, 'two companion lines differ'); ok(diff[0].startswith('- **Version:** 1.3'), 'version line')
    ok('drew a line from TL.4 to ST.3' in diff[1], 'changelog line lists the line by its ids')


@test('R-Changed-copy-accept-with-no-change-1 B-Changed-copy-Open-and-empty-1 a copy whose move was taken back is Open and empty; its accept is refused with nothing written; a further move is added to it')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.take_back('c1'); r0, c0 = c.sha(c.rec), c.sha(c.comp)
    ok(t.copy is not None and t.copy['changes'] == [], 'Open and empty')
    eq(t.accept().outcome, 'refusedEmpty', 'refused'); ok(c.store_json()['accept'] is None, 'no accept record')
    eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'files'); c.move('ST.4', 'PL'); eq(len(t.copy['changes']), 1, 'added')


@test('R-Changed-copy-accept-with-a-change-that-no-longer-applies-1 S-The-picture-of-a-changed-copy-1 B-The-picture-of-a-changed-copy-1 B-Changes-carry-over-1 ST.3 removed outside: the move is not drawn, is listed, stays through a restart until taken back, and the accept is refused')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.outside_remove_node('ST.3'); left = c.text(c.rec)
    t.look(); ok('ST.3' not in t.picture['entries'], 'not drawn'); eq(t.picture['bad'], ['c1'], 'listed')
    eq(t.accept().outcome, 'refusedBad', 'refused'); eq(c.text(c.rec), left, 'record as the fixture left it')
    t = c.open(); t.look(); eq(t.picture['bad'], ['c1'], 'listed after a restart'); eq(len(t.copy['changes']), 1, 'kept')
    t.take_back('c1'); eq(t.copy['changes'], [], 'gone only when taken back')


@test('R-Ids-at-accept-1 a domain XX added in the copy and outside: the accept is refused, the copy keeps the addition, the record is as the outside writer left it')
def _(c):
    t = c.open(); t.look(); c.add_domain('+1', 'XX', 'Mine')
    def add_xx(ls):
        end = parts.block_end(ls, next(i for i, s in enumerate(ls) if s.startswith('domains:')), 0)
        ls[end:end] = ['  - id: XX', '    label: Theirs', '    nodes: []']
    c.outside_rec(add_xx); left = c.text(c.rec); t.look()
    eq(t.accept().outcome, 'refusedPrefix', 'refused'); eq(t.copy['changes'][0]['to'], 'XX', 'kept')
    eq(c.text(c.rec), left, 'record unchanged')


@test('R-Changed-copy-accept-with-a-block-missing-1 A-G16-1 the ### ST.3 block deleted from the companion: the accept is refused, no accept record, the record unchanged')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.remove_comp_block('ST.3'); r0 = c.sha(c.rec)
    r = t.accept(); eq(r.outcome, 'refusedBlock', 'refused'); eq(r.detail, ['ST.3'], 'names the block')
    ok(c.store_json()['accept'] is None, 'no accept record'); eq(c.sha(c.rec), r0, 'record')


@test("G17 v1 (changed on purpose; was A-G17-1's refusal) a rename of an entry whose block does not hold the record's name (ST.7, TL.3) goes ahead: the record is renamed and the heading text after the id is replaced; other renames go ahead as before")
def _(c):
    t = c.open(); t.look(); c.rename('ST.7', 'Seventh renamed')
    r = t.accept(); eq((r.outcome, r.detail), ('accepted', []), 'ST.7 accepted')
    eq(c.record().entries['ST.7'].name, 'Seventh renamed', 'record renamed')
    ok('### ST.7 Seventh renamed' in c.text(c.comp).split('\n'), 'heading text after the id replaced')
    t.look(); c.rename('TL.3', 'Third renamed')
    r = t.accept(); eq((r.outcome, r.detail), ('accepted', []), 'TL.3 accepted')
    ok(any(l.startswith('3. **Third renamed') for l in c.text(c.comp).split('\n')), 'numbered item renamed')
    t.look(); c.rename('ST.1', 'First renamed'); eq(t.accept().outcome, 'accepted', 'ST.1 accepted')


@test('R-Changed-copy-accept-on-a-stale-seen-stamp-1 R-Changes-carry-over-1 B-Changed-copy-refused-accept-redraws-1 an outside node and 1.3 between her look and her accept: refused, redrawn with the node beside ST.3 under PL; the record holds 1.3 and nothing of hers')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); stamp = t.state['vol']['seen']
    c.outside_add_node('PL', 'PL.9', 'Outside practice'); left = c.text(c.rec)
    eq(t.accept(stamp).outcome, 'stale', 'refused'); eq(c.text(c.rec), left, 'record unchanged')
    eq(c.record().version, '1.3', 'the agent\'s 1.3')
    picture_has(t, 'PL.9', 'PL'); picture_has(t, 'ST.3', 'PL')


@test('R-Changed-copy-second-accept-ignored-1 S-I7-2 an accept pressed again while it runs is ignored: one accept record, one changelog line in each part')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    seen = []
    def again(t2):
        seen.append(core.accept(t2.state, t2.read_record(), t2.read_companion(), t2.state['vol']['seen'], DAY).outcome)
    t.faults = tool.Faults(hooks={'Accept': again, 'ReplaceRecord': again, 'ReplaceCompanion': again})
    eq(t.accept().outcome, 'accepted', 'accepted'); eq(seen, ['ignored'] * 3, 'ignored while it runs')
    eq(len(my_lines(c.record().changelog, 1)), 1, 'one line in the record'); eq(len(my_lines(c.companion().changelog, 1)), 1, 'one in the companion')


@test('R-Changed-copy-her-events-during-an-accept-1 R-Changed-copy-her-events-during-an-accept-2 R-Changed-copy-her-events-during-an-accept-3 B-Changed-copy-picture-held-1 while an accept runs, a change, a take back and a throw away are refused and the picture is held, even when the record changes')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); got = []
    def during(t2):
        pic = json.dumps(t2.picture, sort_keys=True)
        c.outside_add_node('ISP', 'ISP.3', 'Outside system')
        got.append(t2.change({'id': 'z1', 'kind': 'move', 'entry': 'ST.4', 'to': 'PL'}).outcome)
        got.append(t2.take_back('c1').outcome); got.append(t2.throw_away().outcome); got.append(t2.look().outcome)
        got.append(json.dumps(t2.picture, sort_keys=True) == pic)
        got.append(len(t2.copy['changes']))
    t.faults = tool.Faults(hooks={'ReplaceRecord': during})
    t.accept(); eq(got, ['held', 'held', 'held', 'held', True, 1], 'refused and held')


@test('B-Changed-copy-Committed-Accepted-1 B-Changed-copy-Committed-Accepted-2 B-Accept-shown-accepted-1 S-I7-1 S-I2-1 S-5-1 S-I4-1 B-15-step-1 B-15-updated-1 after "accepted" both parts hold the line, 1.3 and the day; ST.3 is under PL with its id; no copy and no accept record remain')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    eq(t.accept().outcome, 'accepted', 'accepted')
    r = c.record(); co = c.companion()
    eq(len(my_lines(r.changelog, 1)), 1, 'record line'); eq(len(my_lines(co.changelog, 1)), 1, 'companion line')
    eq((r.version, r.updated, co.version), ('1.3', DAY, '1.3'), 'version and day')
    eq(r.entries['ST.3'].parent, 'PL', 'under PL'); ok(not any(i.startswith('PL.') and r.entries[i].name == 'Third study' and i != 'ST.3' for i in r.entries), 'no new PL id')
    eq(r.entries['PL.1'].see_also, ('ST.1',), 'citations still find their ends')
    s = c.store_json(); ok(s['copy'] is None and s['accept'] is None, 'no copy, no accept record')


@test('R-Changed-copy-Committed-Accepted-companion-not-written-1 R-36-accept-record-stays-1 R-I7-1 C-Accept-1 a read-only companion after the commit: the record holds the accept, the copy is gone, the accept record stays under its copy id, and she is told out of step, not "accepted"')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); cid = t.copy['cid']
    t.faults = tool.Faults(hooks={'MarkMade': lambda t2: readonly(c.comp)})
    r = t.accept(); eq(r.outcome, 'outOfStep', 'told out of step'); ok('not writable' in str(r.detail), 'and why')
    eq(len(my_lines(c.record().changelog, cid)), 1, 'record holds it')
    s = c.store_json(); ok(s['copy'] is None, 'no copy'); eq(s['accept']['cid'], cid, 'the accept record stays')


@test('B-Changed-copy-Open-Thrown-away-1 S-I5-3 S-I5-4 C-Dropped-2 S-Throw-away-F7-1 throw away: the copy is deleted, both files as before, none after a restart, nothing of it in the store; a second throw away changes nothing')
def _(c):
    t = c.open(); t.look(); r0, c0 = c.sha(c.rec), c.sha(c.comp)
    c.move('ST.3', 'PL'); t.throw_away(); s1 = c.text(c.store)
    eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'files'); ok('ST.3' not in s1, 'nothing of it in the store')
    eq(t.throw_away().outcome, 'gone', 'second'); eq(c.text(c.store), s1, 'store unchanged')
    t = c.open(); ok(t.copy is None, 'none after a restart')


@test('R-Changed-copy-crash-in-Accepting-1 S-Record-first-1 R-Record-first-1 a kill after the accept record and before the record is replaced: unchanged files, and at the next start no accept record and the copy Open with its change')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); r0, c0 = c.sha(c.rec), c.sha(c.comp)
    c.kill(lambda t: t.accept(), kill={'after:Accept'}); eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'files')
    t = c.open(); ok(c.store_json()['accept'] is None, 'dropped'); eq(len(t.copy['changes']), 1, 'Open with its change')
    eq(t.told, 'dropped', 'told')


@test('S-Changed-copy-terminal-1 R-Accept-repeat-refused-1 an accepted copy is gone for good: a repeated accept is refused, the line is in the record once, and a later gesture makes a copy with a new id')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); cid = t.copy['cid']; t.accept()
    eq(t.accept().outcome, 'no-copy', 'refused'); eq(len(my_lines(c.record().changelog, cid)), 1, 'once')
    t.look(); c.move('ST.4', 'PL'); ok(t.copy['cid'] == cid + 1, 'a new id')


@test('R-F5-1 S-25-1 S-25-3 a move onto a node, an addition under a node and a move of a through-line are not added')
def _(c):
    t = c.open(); t.look()
    for r in (c.move('ST.3', 'PL.4'), c.add_node('+1', 'ST.3', 'Under a node'), c.move('TL.4', 'ST.3')):
        eq(r.outcome, 'does-not-apply', 'refused')
    ok(t.copy is None, 'no change added')


@test('R-F5-line-ends-1 S-43-3 an anti-interest has no id: no change can name it, and the anti-interests are drawn')
def _(c):
    t = c.open(); t.look()
    for r in (c.draw('an invented thing she does not follow', 'ST.3'), c.draw('ST.3', 'anti:1'),
              c.rename('anti:1', 'X'), c.move('anti:1', 'PL')):
        eq(r.outcome, 'does-not-apply', 'refused')
    eq(t.picture['anti_interests'], 3, 'the anti-interests are drawn'); ok(t.copy is None, 'nothing added')


@test('S-Take-back-F6-1 a take back delivered twice: the changes, revision and picture are as after the first')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.move('ST.4', 'PL'); t.take_back('c1')
    after = json.dumps([t.copy, t.picture], sort_keys=True)
    eq(t.take_back('c1').outcome, 'gone', 'second'); eq(json.dumps([t.copy, t.picture], sort_keys=True), after, 'unchanged')


@test('S-Carry-a-copy-over-F10-1 S-Read-the-profile-duplicate-1 two pictures of the same copy on the same record are equal')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.rename('ST.1', 'X'); c.draw('TL.4', 'ST.3')
    t.look(); a = json.dumps(t.picture, sort_keys=True); t.look(); eq(json.dumps(t.picture, sort_keys=True), a, 'equal')


@test('S-Changes-carry-over-2 an outside node under PL appears in the picture of her copy beside her moves')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.move('ST.4', 'PL'); c.outside_add_node('PL', 'PL.5', 'Outside practice'); t.look()
    [picture_has(t, e, 'PL') for e in ('PL.5', 'ST.3', 'ST.4')]


@test('S-I5-2 S-What-stands-on-it-3 B-What-stands-on-it-1 S-What-stands-on-it-4 add a domain, move ST.3 into it, take back the addition: she is shown the move; declining keeps both; confirming takes both, and ST.3 is in ST')
def _(c):
    t = c.open(); t.look(); c.add_domain('+1', 'XX', 'Added'); c.move('ST.3', '+1'); rev = t.copy['rev']
    r = t.take_back('c1'); eq((r.outcome, r.detail), ('stands-on', ['c2']), 'shown')
    eq((len(t.copy['changes']), t.copy['rev']), (2, rev), 'declining keeps both')
    t.take_back('c1', confirm=True); eq(t.copy['changes'], [], 'both go'); picture_has(t, 'ST.3', 'ST')


@test('S-What-stands-on-it-1 S-What-stands-on-it-2 a rename of an added node and a line from it stand on the addition, and go only on confirmation')
def _(c):
    t = c.open(); t.look(); c.add_node('+1', 'PL', 'New'); c.rename('+1', 'Newer'); c.draw('+1', 'ST.3')
    r = t.take_back('c1'); eq((r.outcome, r.detail), ('stands-on', ['c2', 'c3']), 'both stand on it')
    eq(len(t.copy['changes']), 3, 'nothing taken'); t.take_back('c1', confirm=True); eq(t.copy['changes'], [], 'all go')


@test('S-Last-remaining-change-wins-1 S-Last-remaining-change-wins-2 two moves of ST.3: the last still in the copy wins; with both taken back it is in ST')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.move('ST.3', 'ISP'); t.take_back('c2'); picture_has(t, 'ST.3', 'PL')
    t.throw_away(); c.move('ST.3', 'PL'); c.move('ST.3', 'ISP'); t.take_back('c3'); picture_has(t, 'ST.3', 'ISP')
    t.take_back('c4'); picture_has(t, 'ST.3', 'ST')


@test('S-Last-remaining-change-wins-3 two renames of ST.1: the last still in the copy wins; with both taken back it has its own name')
def _(c):
    t = c.open(); t.look(); c.rename('ST.1', 'X'); c.rename('ST.1', 'Y'); t.take_back('c2'); picture_has(t, 'ST.1', name='X')
    t.take_back('c1'); picture_has(t, 'ST.1', name='First study')


@test('S-A-move-and-a-rename-of-one-entry-1 S-Changes-to-different-entries-in-one-copy-1 S-A-drawn-line-and-a-move-or-rename-of-one-of-its-ends-1 changes in either order give the same picture')
def _(c):
    def pic(gs):
        t = c.open(); t.throw_away() if t.copy else None; t.look()
        for g in gs:
            g()
        out = json.dumps(t.picture['entries'], sort_keys=True), t.picture['lines']
        t.throw_away(); return out
    a = pic([lambda: c.move('ST.3', 'PL'), lambda: c.rename('ST.3', 'R')]); b = pic([lambda: c.rename('ST.3', 'R'), lambda: c.move('ST.3', 'PL')])
    eq(a, b, 'move and rename')
    a = pic([lambda: c.move('ST.3', 'PL'), lambda: c.rename('ISP.1', 'R')]); b = pic([lambda: c.rename('ISP.1', 'R'), lambda: c.move('ST.3', 'PL')])
    eq(a, b, 'different entries')
    a = pic([lambda: c.draw('ST.1', 'ST.3'), lambda: c.move('ST.3', 'PL')]); b = pic([lambda: c.move('ST.3', 'PL'), lambda: c.draw('ST.1', 'ST.3')])
    eq(a, b, 'a line and a move of its end'); ok(('ST.1', 'ST.3') in a[1], 'the line runs from ST.1 to ST.3')


@test('S-I6-1 S-Change-repeat-ignored-1 C-Change-1 one move delivered twice is held once; the revision does not move; one take back leaves none')
def _(c):
    t = c.open(); t.look(); g = {'id': 'g-1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'}
    t.change(g); rev = t.copy['rev']; eq(t.change(dict(g)).outcome, 'repeat', 'ignored')
    eq((len(t.copy['changes']), t.copy['rev']), (1, rev), 'once'); t.take_back('g-1'); eq(t.copy['changes'], [], 'none')


@test('C-Seen-stamp-1 C-Seen-stamp-2 C-Seen-stamp-3 B-Seen-stamp-1 the running tool holds one stamp (fingerprint, revision); an accept on a stamp from before a restart is refused, one on the picture drawn since goes ahead; the stamp is the one shown at the press')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); stamp = t.state['vol']['seen']
    eq(stamp, (c.sha(c.rec), t.copy['rev']), 'two fields'); ok('seen' not in c.text(c.store), 'not stored')
    t = c.open(); ok(t.state['vol']['seen'] is None, 'no stamp after a restart')
    eq(t.accept(stamp).outcome, 'stale', 'refused'); c.move('ST.4', 'PL'); t.take_back('c2')
    eq(t.accept().outcome, 'accepted', 'on the picture the take back drew')


@test('S-Record-first-2 S-Record-first-3 a kill just before the record is replaced drops the accept; just after, the next start completes the companion; the record is written before the companion')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.kill(lambda t: t.accept(), kill={'before:ReplaceRecord'})
    t = c.open(); eq(t.told, 'dropped', 'dropped'); ok(t.copy is not None, 'Open'); t.look()
    c.kill(lambda t: t.accept(), kill={'after:ReplaceRecord'})
    t = c.open(); eq(t.told, 'accepted', 'completed at the next start'); eq(len(my_lines(c.companion().changelog, 1)), 1, 'companion')
    kinds = [w[0] for w in t.writes if w[0] != 'store']; eq(kinds, ['companion'], 'only the companion left to write')


@test("S-16-proof-1 A-G14-1 L-Record-first-1 L-I8-1 commit, an agent edits the record, crash: at the next start the accept is recognised by its line (version and copy) and the companion gets her change; the agent's edit is kept and the parts end in step")
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    def agent(t2):
        c.outside_add_node('ISP', 'ISP.3', 'Third system', bump=False)
        raise tool.Killed('crash after the agent\'s edit')
    t.faults = tool.Faults(hooks={'ReplaceRecord': agent})
    try:
        t.accept()
    except tool.Killed:
        t.close(); c.tool = None
    t = c.open(); eq(t.told, 'accepted', 'completed')
    co = c.companion(); r = c.record()
    eq(co.entries['ST.3'][0], 'PL', 'her change in the companion'); ok('ISP.3' in r.entries, 'the agent\'s edit kept')
    ok(set(i for i in r.entries if i not in ('ISP.3',)) <= set(co.entries), 'in step for the tool\'s writes')
    ok(c.store_json()['accept'] is None, 'no accept record')
    line = my_lines(r.changelog, 1)[0]; ok(line['version'] == '1.3' and line['change'].startswith(parts.mark(1)), 'version and copy mark')


@test('L-I7-1 S-I7-2 a kill after the record holds the accept and before the companion is written: the next start completes it, each part holds the line once; twice more, crash and restart, no line is written twice')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.kill(lambda t: t.accept(), kill={'before:ReplaceCompanion'})
    c.open(); c.tool.close(); c.tool = None
    t = c.open()
    eq(len(my_lines(c.record().changelog, 1)), 1, 'record once'); eq(len(my_lines(c.companion().changelog, 1)), 1, 'companion once')
    eq(c.companion().entries['ST.3'][0], 'PL', 'her change'); ok(c.store_json()['accept'] is None, 'no accept record')


KILLS = ['after:Accept', 'before:ReplaceRecord', 'mid:record', 'after:ReplaceRecord', 'before:MarkMade', 'after:MarkMade',
         'before:ReplaceCompanion', 'mid:companion', 'after:ReplaceCompanion', 'before:Finish', 'after:Finish']


@test('R-I7-2 R-Write-the-record-part-crash-1 X-File-system-1 R-Store-in-the-tool-s-store-crash-1 C-No-two-files-together-1 a kill at each of the 11 points of an accept, 3 rounds each: each part is whole (old or prepared); before the commit both keep their sha256 and the copy is Open; every store write is whole')
def _(c):
    for rnd in range(3):
        for k in KILLS:
            cc = Case()
            try:
                t = cc.open(); t.look(); cc.move('ST.3', 'PL')
                if rnd == 1:
                    cc.rename('ST.1', 'Renamed')
                if rnd == 2:
                    cc.add_node('+1', 'PL', 'Added')
                old_r, old_c = cc.text(cc.rec), cc.text(cc.comp)
                pre_r = None
                def go(t2):
                    t2.accept()
                cc.kill(go, kill={k})
                json.loads(cc.text(cc.store))                       # the store is whole
                now_r, now_c = cc.text(cc.rec), cc.text(cc.comp)
                parts.read_record(now_r); parts.read_companion(now_c)  # each part is whole
                committed = k not in ('after:Accept', 'before:ReplaceRecord', 'mid:record')
                if not committed:
                    eq((now_r, now_c), (old_r, old_c), f'{k}: both parts as they were')
                t = cc.open()
                if not committed:
                    ok(t.copy is not None and t.state['store']['accept'] is None, f'{k}: the copy Open')
                else:
                    eq(t.told, 'accepted' if k != 'after:Finish' else 'none', f'{k}: completed')
                    eq(len(my_lines(cc.record().changelog, 1)), 1, f'{k}: record once')
                    eq(len(my_lines(cc.companion().changelog, 1)), 1, f'{k}: companion once')
            finally:
                cc.done()


@test('S-I20-1 S-An-outside-writer-s-stale-copy-of-the-record-and-her-accept-1 A-G13-1 an agent writes back the copy of interests.yaml it read before her accept: at the next start she is told the accept is no longer in the profile')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.move('ST.3', 'PL'); eq(t.accept().outcome, 'accepted', 'accepted')
    c.put(c.rec, stale); t = c.open(); eq(t.undone, [1], 'told of copy 1'); t = c.open(); eq(t.undone, [1], 'and at each start')


@test('A-G13-1 S-I7-1 a stale copy written back between the commit and the end: she is told "undone", not "accepted", and the next start tells her again')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.faults = tool.Faults(hooks={'MarkMade': lambda t2: c.put(c.rec, stale)})
    eq(t.accept().outcome, 'undone', 'told undone'); t = c.open(); eq(t.undone, [1], 'and at the next start')


@test('A-G13-1 an accept left Committed by a read-only companion, then undone by a stale copy: the next start tells her it is undone and drops it')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.move('ST.3', 'PL'); readonly(c.comp); eq(t.accept().outcome, 'outOfStep', 'left Committed')
    c.put(c.rec, stale); writable(c.comp); t = c.open()
    eq(t.undone, [1], 'told undone'); ok(c.store_json()['accept'] is None, 'dropped'); eq(t.told, 'dropped', 'told dropped')


@test('A-G13-1 a crash after the commit, then a stale copy, then a start: the copy is Open again with its changes and she is told the accept was dropped; accepting it again gives a second accept made of the same copy, told apart by version')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.kill(lambda t: t.accept(), kill={'after:MarkMade'})
    c.put(c.rec, stale); t = c.open(); eq((t.told, t.undone), ('dropped', [1]), 'told'); eq(len(t.copy['changes']), 1, 'Open again')
    t.look(); eq(t.accept().outcome, 'accepted', 'accepted again')
    made = c.store_json()['made']; eq([(m['line']['cid'], m['line']['version']) for m in made], [(1, '1.3'), (1, '1.4')], 'two accepts made of copy 1')


@test('A-G14-1 S-I20-1 an agent edits the copy it read before her 1.3 accept and writes it back, with its own 1.3 line: the next start reports her accept undone, since the 1.3 line in the record is not hers')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.move('ST.3', 'PL'); eq(t.accept().outcome, 'accepted', 'accepted'); eq(c.record().version, '1.3', 'hers')
    c.put(c.rec, stale); c.outside_add_node('ISP', 'ISP.3', 'Agent system')
    eq(c.record().version, '1.3', 'the agent wrote 1.3 too'); t = c.open(); eq(t.undone, [1], 'her accept reported undone')


@test('B-45-1 C-45-1 C-Accepts-made-1 two accepts: the store keeps both with copy id and line, across a restart; a line removed by a fixture is reported at the next start, the other is not')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.accept(); t.look(); c.move('ST.4', 'PL'); t.accept()
    t = c.open(); made = c.store_json()['made']
    eq([(m['line']['cid'], m['line']['version']) for m in made], [(1, '1.3'), (2, '1.4')], 'two accepts made'); eq(t.undone, [], 'none undone')
    c.outside_rec(lambda ls: ls.__setitem__(slice(None), [l for l in ls if 'copy 1:' not in l and '"1.3"' not in l]), bump=False)
    t = c.open(); eq(t.undone, [1], 'told of the first only')


@test('A-G15-1 S-I3-3 after a stale copy rolls the record back to 1.2, the next accept writes 1.4, not the 1.3 the undone accept and the companion already hold')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.accept(); c.put(c.rec, stale)
    t = c.open(); t.look(); c.move('ST.4', 'PL'); t.accept()
    eq(c.record().version, '1.4', 'version'); vs = [x['version'] for x in c.companion().changelog]
    eq(len(vs), len(set(vs)), 'no version twice in the companion\'s changelog')


@test('A-G21-1 S-I4-3 after a stale copy undoes an accept that added PL.5, the next node added under PL gets PL.6, never PL.5 again; a prefix an undone accept gave is taken')
def _(c):
    stale = c.text(c.rec)
    t = c.open(); t.look(); c.add_node('+1', 'PL', 'First added'); c.add_domain('+2', 'XX', 'Mine'); t.accept()
    ok('PL.5' in c.record().entries, 'PL.5 given'); c.put(c.rec, stale)
    t = c.open(); t.look(); c.add_node('+1', 'PL', 'Second added'); t.accept(); r = c.record()
    ok('PL.6' in r.entries and 'PL.5' not in r.entries, 'PL.6, not PL.5 again')
    t.look(); eq(c.add_domain('+1', 'XX', 'Again').outcome, 'prefix-taken', 'XX is taken (v1: refused at the change, not only at the press)')


@test('S-Accept-1 S-Accept-2 C-Accept-record-1 C-Accept-record-2 C-Accept-record-3 C-Changed-copy-1 C-I1-2 C-1-1 C-I1-1 every write of a copy, an accept record, the accepts made and the parts, over a battery of runs, is by a step of F5 to F9; an accept record has its fields and survives a restart')
def _(c):
    steps = {'store': set(), 'record': set(), 'companion': set()}
    acc_steps, made_steps = set(), set()
    t = c.open(); t.look()
    def track(t2):
        for kind, _p, step in t2.writes:
            steps[kind].add(step)
    c.move('ST.3', 'PL'); c.rename('ST.1', 'X'); t.take_back('c2'); t.accept(); track(t)
    t = c.open(); t.look(); c.move('ST.4', 'PL'); readonly(c.comp); t.accept(); track(t)
    a = c.store_json()['accept']; eq(sorted(a), ['base_companion', 'base_record', 'cid', 'intended_companion', 'intended_record', 'line', 'resolved', 'warnings'], 'fields (v1 adds warnings)')
    t = c.open(); ok(c.store_json()['accept'] is not None, 'survives a restart'); track(t); writable(c.comp)
    t = c.open(); track(t); t.look(); c.move('ST.5', 'PL'); t.throw_away(); track(t)
    allowed = {'Change', 'TakeBack', 'TakeBackWith', 'ThrowAway', 'Accept', 'PrepareQueued', 'CheckRecord', 'ReplaceRecord',
               'MarkMade', 'ReadCompanion', 'ReplaceCompanion', 'Finish', 'Restart'}
    ok(steps['store'] <= allowed, f'store writes by {steps["store"]}')
    eq(steps['record'], {'ReplaceRecord'}, 'record writes'); eq(steps['companion'], {'ReplaceCompanion'}, 'companion writes')


@test("B-Accept-Committed-Completed-1 B-Moved-companion-block-1 B-15-step-1 the companion's ### ST.3 block moves whole to the end of PL's section, the version line reads 1.3 and the changelog line is added; every other byte is as it was")
def _(c):
    c0 = c.text(c.comp); block = c0[c0.index('### ST.3'):c0.index('### ST.4')].rstrip('\n')
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.accept(); c1 = c.text(c.comp)
    pl = c1[c1.index('## 2. PL'):c1.index('## 3. ST')]
    ok(pl.rstrip().endswith(block + '\n\n---'), 'the block at the end of PL\'s section, before its rule')
    rest = c1.replace(block + '\n\n', '', 1)
    rest = re.sub(r'- \*\*Version:\*\* 1\.3 \(2026-11-19\)', '- **Version:** 1.2 (2026-11-01)', rest)
    rest = re.sub(r'^- 1\.3 \(2026-11-19\): .*\n', '', rest, flags=re.M)
    eq(rest, c0.replace(block + '\n\n', '', 1), 'every other byte')


@test('R-Accept-Committed-Committed-1 B-Accept-Committed-Committed-1 B-36-2 C-Accept-record-3 a companion that stays read-only: each of three starts tries it once and tells her it is out of step, the accept record stays; writable again, the next start completes it and she is not told again')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); readonly(c.comp); t.accept()
    for _i in range(3):
        t = c.open(); eq(t.told, 'outOfStep', 'told'); eq([w[0] for w in t.writes], [], 'refused')
        eq([k for k, _s in t.attempts if k == 'companion'], ['companion'], 'one attempt at the companion per start')
        ok(c.store_json()['accept'] is not None, 'stays'); eq(len(my_lines(c.record().changelog, 1)), 1, 'record holds it')
    writable(c.comp); t = c.open(); eq(t.told, 'accepted', 'completed'); t = c.open(); eq(t.told, 'none', 'not told again')


@test('L-Accept-Committed-Committed-1 L-31-1 a companion read-only at the accept, writable before the next start: the start completes it before the first picture; no accept record remains')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); readonly(c.comp); t.accept(); t.close(); c.tool = None
    writable(c.comp); t = c.open()
    eq(len(my_lines(c.companion().changelog, 1)), 1, 'companion holds it'); ok(c.store_json()['accept'] is None, 'no accept record')


@test('B-Accept-next-accept-completes-it-1 B-36-1 R-36-next-accept-refused-1 an accept left Committed: a new copy can be made; its accept is refused with the out-of-step message while the companion is read-only; once writable, the earlier accept reaches the companion before the new accept record')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); readonly(c.comp); t.accept(); t.look()
    c.move('ST.1', 'PL'); ok(t.copy is not None and len(t.copy['changes']) == 1, 'a new copy')
    eq(t.accept().outcome, 'outOfStep', 'refused with the message'); eq(len(my_lines(c.record().changelog, 2)), 0, 'only the earlier accept')
    writable(c.comp); t.look(); order = []
    def note(t2):
        order.append(('earlier in companion', len(my_lines(c.companion().changelog, 1)) == 1, 'new accept record', t2.state['store']['accept']['cid']))
    t.faults = tool.Faults(hooks={'PrepareQueued': note})
    eq(t.accept().outcome, 'accepted', 'accepted'); eq(order, [('earlier in companion', True, 'new accept record', 2)], 'order')


@test("C-Complete-an-interrupted-accept-F9-1 S-Write-the-record-part-1 S-Write-the-companion-part-1 each resumed step reads the part first: a completed step replayed leaves its part's sha256 as it is")
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.kill(lambda t: t.accept(), kill={'after:ReplaceCompanion'})
    r1, c1 = c.sha(c.rec), c.sha(c.comp); t = c.open()
    eq((c.sha(c.rec), c.sha(c.comp)), (r1, c1), 'neither part written again'); eq([w[0] for w in t.writes], ['store'], 'only the store')


@test('S-Accept-against-an-outside-write-1 R-Accept-against-an-outside-write-1 B-Accept-against-an-outside-write-1 B-Accept-against-an-outside-write-2 a node added outside after the accept record: the record is not replaced, the accept is dropped writing neither part, the copy is Open with ST.3 under PL beside the node, and an accept on that picture goes ahead')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    t.faults = tool.Faults(hooks={'Accept': lambda t2: c.outside_add_node('ST', 'ST.8', 'Eighth study')})
    left = []
    eq(t.accept().outcome, 'dropped', 'dropped'); left.append(c.text(c.rec))
    ok('ST.8' in c.record().entries and c.record().entries['ST.3'].parent == 'ST', 'not replaced'); ok(not my_lines(c.companion().changelog, 1), 'companion not written')
    picture_has(t, 'ST.8', 'ST'); picture_has(t, 'ST.3', 'PL'); eq(len(t.copy['changes']), 1, 'Open')
    c.move('ST.4', 'PL'); eq(len(t.copy['changes']), 2, 'takes a further change'); eq(t.accept().outcome, 'accepted', 'goes ahead')


@test('S-Accept-against-an-outside-write-2 R-Accept-against-an-outside-write-2 S-Accept-against-an-outside-write-3 S-Accept-against-an-outside-write-4 S-I3-2 companion edits after the commit and between the read and the write are kept beside her change')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    e1 = lambda t2: c.outside_comp(lambda x: x.replace('Invented orientation', 'Edit one, orientation'))
    e2 = lambda t2: c.outside_comp(lambda x: x.replace('Invented intro.', 'Edit two, intro.'))
    t.faults = tool.Faults(hooks={'MarkMade': e1, 'ReadCompanion': e2})
    eq(t.accept().outcome, 'accepted', 'accepted'); x = c.text(c.comp)
    ok('Edit one, orientation' in x and 'Edit two, intro.' in x, 'both edits kept'); eq(c.companion().entries['ST.3'][0], 'PL', 'her change')


@test('S-I3-1 C-I3-1 C-14-1 S-14-1 an accept that adds a node writes only the two parts, keeps comments and odd spacing, and leaves README.md as it was')
def _(c):
    r0, c0, rd = c.text(c.rec), c.text(c.comp), c.sha(c.readme)
    t = c.open(); t.look(); c.add_node('+1', 'PL', 'Added practice'); t.accept()
    eq({w[1] for w in t.writes if w[0] != 'store'}, {c.rec, c.comp}, 'only the two parts'); eq(c.sha(c.readme), rd, 'README')
    for s in ('# an invented comment the accept must leave as it is', 'Invented orientation   with  unusual   spacing.', '<!-- an invented comment'):
        ok(s in c.text(c.rec) + c.text(c.comp), f'kept: {s[:30]}')
    gone = [l for l in r0.split('\n') if l not in c.text(c.rec).split('\n')]
    ok(all(l.startswith(('version:', 'updated:')) for l in gone), f'record lines removed: {gone}')


@test("S-Version-at-accept-1 S-I3-2 an agent bumps to 1.3 and adds a node; she accepts again on the new picture: 1.4, the agent's node kept")
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.outside_add_node('PL', 'PL.5', 'Agent practice'); t.look()
    eq(t.accept().outcome, 'accepted', 'accepted'); r = c.record(); eq(r.version, '1.4', 'version'); ok('PL.5' in r.entries, 'kept')


@test('S-Ids-at-accept-1 S-I4-3 B-I2-1 she adds a node under PL and draws a line from it to ST.3; an agent adds PL.9 first: her node gets PL.10 and the see_also names PL.10')
def _(c):
    t = c.open(); t.look(); c.add_node('+1', 'PL', 'Mine'); c.draw('+1', 'ST.3'); c.outside_add_node('PL', 'PL.9', 'Agent')
    t.look(); t.accept(); r = c.record()
    eq(r.entries['PL.10'].name, 'Mine', 'PL.10'); eq(r.entries['PL.10'].see_also, ('ST.3',), 'the line names PL.10')


@test('S-Ids-at-accept-2 with ST.1 to ST.7 and ST.3 moved under PL, a node added under ST gets ST.8')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.add_node('+1', 'ST', 'Eighth'); t.accept(); eq(c.record().entries['ST.8'].parent, 'ST', 'ST.8')


@test('B-6-1 an added node is drawn as new, with no id, until the accept')
def _(c):
    t = c.open(); t.look(); c.add_node('+1', 'PL', 'New'); e = picture_has(t, '+1', 'PL'); ok(e['new'], 'new')
    ok(not any(i.startswith('PL.5') for i in t.picture['entries']), 'no id yet')


@test('C-I4-1 S-I4-1 a moved and renamed ST.3 keeps its id in both parts')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.rename('ST.3', 'Renamed'); t.accept()
    eq((c.record().entries['ST.3'].parent, c.companion().entries['ST.3'][:2]), ('PL', ('PL', 'Renamed')), 'ST.3')


@test('B-7-1 B-7-2 B-7-3 S-25-2 a domain with prefix XX is added at the top: id XX, no tier, a companion section with no number after the last domain section; numbered sections keep their numbers')
def _(c):
    c0 = c.text(c.comp); t = c.open(); t.look()
    eq(c.add_domain('+1', 'XX', 'Added').outcome, 'none', 'at the top'); eq(t.copy['changes'][0]['to'], 'XX', 'holds XX')
    t.accept(); r = c.record(); eq((r.entries['XX'].kind, r.entries['XX'].tier), ('domain', None), 'no tier')
    x = c.text(c.comp); ok(x.index('## XX — Added') > x.index('## 5. QQ') and x.index('## XX — Added') < x.index('## 6. Cross'), 'after the last domain section')
    eq(re.findall(r'^## \d+\..*$', x, re.M), re.findall(r'^## \d+\..*$', c0, re.M), 'numbered sections as they were')


@test('B-I8-1 B-42-1 B-42-2 B-42-3 A-G16-1 a node added under PL (headings) is a ### heading after PL.4, one under BR (items) a list item after BR.3, one under QQ a list item; id and name only; nothing else moves')
def _(c):
    c0 = c.text(c.comp); t = c.open(); t.look()
    c.add_node('+1', 'PL', 'Added practice'); c.add_node('+2', 'BR', 'Added bridge'); c.add_node('+3', 'QQ', 'Added quiet'); t.accept()
    x = c.text(c.comp)
    ok(x.index('### PL.5 Added practice') > x.index('### PL.4') and x.index('### PL.5') < x.index('## 3. ST'), 'PL.5 after PL.4')
    ok(x.index('- **BR.4 Added bridge**\n') > x.index('- **BR.3') and x.index('- **BR.4') < x.index('A closing paragraph'), 'BR.4 after BR.3')
    ok('- **QQ.2 Added quiet**\n' in x, 'QQ.2 an item'); ok('### PL.5 Added practice\n\n---' in x, 'no prose')
    stripped = [l for l in x.split('\n') if not re.search(r'PL\.5|BR\.4|QQ\.2|Version:|2026-11-19', l)]
    eq([l for l in stripped if l.strip()], [l for l in c0.split('\n') if l.strip() and 'Version:' not in l], 'nothing else moves')


@test('A-G16-1 a node added under a domain added in the same copy is a list item in its section; TL.2 renamed in its numbered item')
def _(c):
    t = c.open(); t.look(); c.add_domain('+1', 'XX', 'Added'); c.add_node('+2', '+1', 'Under added'); c.rename('TL.2', 'Second renamed'); t.accept()
    x = c.text(c.comp)
    ok('---\n\n## XX — Added\n\n- **XX.1 Under added**\n\n---\n\n## 6. Cross' in x, 'an item in its own ruled section')
    ok('2. **Second renamed.**' in x, 'TL.2 renamed')


@test('B-I8-2 B-43-1 renaming ST.1, BR.2 and TL.4 renames them in interests.yaml and in their companion heading, item and numbered item')
def _(c):
    t = c.open(); t.look(); c.rename('ST.1', 'First renamed'); c.rename('BR.2', 'Second renamed'); c.rename('TL.4', 'Fourth renamed'); t.accept()
    r, co = c.record(), c.companion()
    eq([r.entries[i].name for i in ('ST.1', 'BR.2', 'TL.4')], ['First renamed', 'Second renamed', 'Fourth renamed'], 'record')
    eq([co.entries[i][1] for i in ('ST.1', 'BR.2', 'TL.4')], ['First renamed', 'Second renamed', 'Fourth renamed'], 'companion')


@test('B-38-2 a line from domain PL to TL.4: PL gains a see_also list holding TL.4, before its nodes')
def _(c):
    t = c.open(); t.look(); c.draw('PL', 'TL.4'); t.accept(); eq(c.record().entries['PL'].see_also, ('TL.4',), 'PL see_also')


@test('S-37-already-held-1 S-Her-drawn-line-and-an-outside-writer-s-identical-line-1 a line the record already holds, and one an outside writer adds too, appear once')
def _(c):
    t = c.open(); t.look(); c.draw('ST.3', 'PL.2'); c.draw('ST.1', 'ST.4')
    def add(ls):
        parts.add_see_also(ls, 'ST.1', 'ST.4')
    c.outside_rec(add); t.look(); t.accept(); r = c.record()
    eq(r.entries['ST.3'].see_also, ('PL.2',), 'once'); eq(r.entries['ST.1'].see_also, ('ST.4',), 'once')


@test('S-37-1 TL.4 to ST.3 and ST.3 to TL.4 are two lines, written on TL.4 and on ST.3')
def _(c):
    t = c.open(); t.look(); c.draw('TL.4', 'ST.3'); c.draw('ST.3', 'TL.4'); eq(len(t.copy['changes']), 2, 'two'); t.accept()
    r = c.record(); eq((r.entries['TL.4'].see_also, r.entries['ST.3'].see_also), (('ST.3',), ('PL.2', 'TL.4')), 'both')


@test('R-Write-the-record-part-refusal-1 R-Write-the-record-part-refusal-2 R-Write-the-record-part-refusal-3 R-Write-the-record-part-refusal-4 a read-only interests.yaml, then a full disk: the record keeps its sha256, no accept record, the copy Open with the move, and she is told why')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); r0 = c.sha(c.rec); readonly(c.rec)
    r = t.accept(); eq(r.outcome, 'recordRefused', 'told'); ok('not writable' in str(r.detail), 'why')
    eq(c.sha(c.rec), r0, 'unchanged'); ok(c.store_json()['accept'] is None, 'no accept record'); eq(len(t.copy['changes']), 1, 'Open')
    writable(c.rec); t.look(); t.faults = tool.Faults(record_full=True)
    r = t.accept(); eq(r.outcome, 'recordRefused', 'told'); ok('No space' in str(r.detail), 'the disk is full')
    eq(c.sha(c.rec), r0, 'unchanged'); eq(len(t.copy['changes']), 1, 'Open')


@test('R-Write-the-companion-part-block-removed-1 R-Write-the-companion-part-block-removed-2 R-Write-the-companion-part-block-removed-3 the ### ST.3 block deleted after the commit: the rename, version and line reach the companion, she is told ST.3 is missing, no accept record remains, the next start does nothing more')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.rename('ST.1', 'First renamed')
    t.faults = tool.Faults(hooks={'MarkMade': lambda t2: c.remove_comp_block('ST.3')})
    r = t.accept(); eq((r.outcome, r.detail), ('partial', ['ST.3']), 'told which block')
    co = c.companion(); eq(co.entries['ST.1'][1], 'First renamed', 'rename'); eq(co.version, '1.3', 'version'); eq(len(my_lines(co.changelog, 1)), 1, 'line')
    ok(c.store_json()['accept'] is None, 'no accept record'); t = c.open(); eq([w[0] for w in t.writes], [], 'nothing more')


@test('S-I4-2 IdsNeverNameTwoEntries on the parts: the reader refuses a record in which one id names two entries')
def _(c):
    c.outside_rec(lambda ls: parts.insert_node(ls, 'PL', ['      - id: ST.1', '        label: Twice']), bump=False)
    t = c.open(); eq(t.look().outcome, 'unreadable', 'refused'); ok('names two entries' in str(t.last.detail), 'why')


@test('S-43-1 S-43-2 S-8-1 S-34-1 S-I18-1 S-Carried-details-1 the picture offers only move, rename, add (a domain at the top, a node under a domain) and draw; nothing takes out, edits carried details or kinds, or moves or adds a through-line')
def _(c):
    t = c.open(); t.look()
    for kind in ('remove', 'delete', 'setTier', 'editTopics', 'addThroughLine', 'nameLine'):
        eq(t.change({'id': c.gid(), 'kind': kind, 'entry': 'ST.3', 'to': 'PL', 'name': 'x'}).outcome, 'does-not-apply', kind)
    eq(c.move('TL.4', 'PL').outcome, 'does-not-apply', 'TL move'); eq(c.add_node('+1', 'TL.4', 'x').outcome, 'does-not-apply', 'under a TL')
    eq(c.add_domain('+2', 'TL', 'x').outcome, 'does-not-apply', 'a TL prefix')
    c.move('ST.3', 'PL'); c.rename('ST.1', 'R'); c.add_node('+3', 'PL', 'N'); c.draw('TL.4', 'ST.3'); t.accept()
    y = c.text(c.rec); blk = y[y.index('- id: ST.3'):]; ok('topics:\n          - a topic\n        see_also: [PL.2]' in blk, 'carried details kept')


@test('S-34-2 S-I18-2 LinesNeverLost every write of interests.yaml by the tool keeps every entry and see_also reference')
def _(c):
    t = c.open(); t.look(); r0 = c.record()
    c.move('ST.3', 'PL'); c.rename('ST.1', 'R'); c.add_node('+1', 'PL', 'N'); c.draw('TL.4', 'ST.3'); c.draw('ST.3', 'PL.2'); t.accept(); r = c.record()
    ok(set(r0.entries) <= set(r.entries), 'entries kept'); ok(set(r0.lines) <= set(r.lines), 'lines kept')


@test('S-I19-2 a line ST.1 to ST.3, then an outside rename and move of ST.3: after the accept the line still runs from ST.1 to ST.3')
def _(c):
    t = c.open(); t.look(); c.draw('ST.1', 'ST.3'); c.outside_rename('ST.3', 'Renamed outside')
    def mv(ls):
        n, ind = parts.find_entry_line(ls, 'ST.3'); e = parts.block_end(ls, n, ind); blk = ls[n:e]; parts.cut(ls, n, e); parts.insert_node(ls, 'BR', blk)
    c.outside_rec(mv); t.look(); t.accept(); eq(c.record().entries['ST.1'].see_also, ('ST.3',), 'the line by id')


@test("S-I19-1 (profile part) every line in the profile's picture is a see_also reference of the record or one she drew")
def _(c):
    t = c.open(); t.look(); c.draw('TL.4', 'ST.3'); lines = set(t.picture['lines'])
    eq(lines, set(c.record().lines) | {('TL.4', 'ST.3')}, 'lines')


@test('B-Line-1 B-3-2 S-I11-1 C-I11-1 B-24-1 the fixed reader on the fixture: 5 domains, 17 nodes, 4 through-lines, 3 anti-interests, 2 lines, and the 13 undrawn top-level keys by name')
def _(c):
    t = c.open(); t.look(); p = t.picture; kinds = [e['kind'] for e in p['entries'].values()]
    eq((kinds.count('domain'), kinds.count('node'), kinds.count('through-line'), p['anti_interests'], len(p['lines'])),
       (5, 17, 4, 3, 2), 'counts'); eq(p['not_drawn'], fixture.NOT_DRAWN, 'undrawn keys')


@test('B-F1-1 opening the profile stores nothing: the store is as it was')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); s0 = c.text(c.store); t = c.open(); t.look(); t.look(); eq(c.text(c.store), s0, 'store')


@test('B-Bring-a-taxonomy-F1-1 B-Read-the-profile-out-of-order-1 an outside edit of the record alone shows at the next opening')
def _(c):
    t = c.open(); t.look(); c.outside_add_node('PL', 'PL.5', 'Outside', bump=False); t = c.open(); t.look(); picture_has(t, 'PL.5', 'PL')


@test('R-Read-the-profile-refusal-1 R-Read-the-profile-refusal-2 R-Read-the-profile-refusal-3 R-Read-the-profile-refusal-4 a half-edited interests.yaml: no picture, she is told which file and where; a pending copy is kept and its accept refused; repaired, its picture is drawn again')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); good = c.text(c.rec); c.put(c.rec, good.replace('  - id: PL\n', '  - id PL\n', 1))
    r0, c0 = c.sha(c.rec), c.sha(c.comp)
    r = t.look(); eq(r.outcome, 'unreadable', 'refused'); ok(t.picture is None, 'no picture'); eq(r.detail[0], 'interests.yaml', 'which file'); ok(r.detail[1] > 0, 'where')
    eq(t.accept().outcome, 'record-unreadable', 'accept refused'); eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'files'); eq(len(t.copy['changes']), 1, 'kept')
    c.put(c.rec, good); t.look(); picture_has(t, 'ST.3', 'PL')


@test('S-Read-the-profile-companion-at-accept-1 a corrupt companion: the picture is drawn as before; only the accept reports it')
def _(c):
    t = c.open(); t.look(); a = json.dumps(t.picture, sort_keys=True); c.put(c.comp, 'not a companion')
    t.look(); eq(json.dumps(t.picture, sort_keys=True), a, 'picture'); c.move('ST.3', 'PL'); eq(t.accept().outcome, 'companion-unreadable', 'reported at accept')


@test('R-Read-the-profile-crash-1 a kill during the read of the profile leaves the store and both parts as they were')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); s0, r0, c0 = c.sha(c.store), c.sha(c.rec), c.sha(c.comp)
    def boom():
        raise tool.Killed('during the read')
    t.read_record = boom
    try:
        t.look()
    except tool.Killed:
        t.close(); c.tool = None
    eq((c.sha(c.store), c.sha(c.rec), c.sha(c.comp)), (s0, r0, c0), 'unchanged')


@test("S-I1-1 a move, a take back, looks and a throw away leave both parts' sha256 as they were")
def _(c):
    r0, c0 = c.sha(c.rec), c.sha(c.comp); t = c.open(); t.look(); c.move('ST.3', 'PL'); t.take_back('c1'); t.look(); c.move('ST.3', 'PL'); t.look(); t.throw_away()
    eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'unchanged')


@test('S-I14-1 B-31-1 C-I14-1 C-I14-2 C-Retry-and-ordering-1 C-Retry-and-ordering-2 C-Where-state-lives-1 a tool killed mid-accept: nothing runs until she opens it; the code starts no thread, timer or process, and repeats only at its start')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.kill(lambda t: t.accept(), kill={'after:ReplaceRecord'})
    s0, r0, c0 = c.sha(c.store), c.sha(c.rec), c.sha(c.comp)
    eq((c.sha(c.store), c.sha(c.rec), c.sha(c.comp)), (s0, r0, c0), 'nothing ran while closed')
    src = ''.join(open(os.path.join(HERE, '..', '..', 'vendor', 'tv', f), encoding='utf-8').read() for f in ('core.py', 'parts.py', 'tool.py'))
    for word in ('threading', 'sched', 'subprocess', 'Timer', 'asyncio', 'signal.', 'time.sleep', 'atexit'):
        ok(word not in src, f'{word} in the code')
    c.open(); eq(len(my_lines(c.companion().changelog, 1)), 1, 'taken up at the start')


@test('R-Store-in-the-tool-s-store-refusal-1 R-Store-in-the-tool-s-store-refusal-2 R-Store-in-the-tool-s-store-refusal-3 S-Store-in-the-tool-s-store-1 with the store full a move is not stored, not shown and she is told; a throw away refused keeps the copy')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); s0 = c.text(c.store); t.faults = tool.Faults(store_full=True)
    r = c.move('ST.4', 'PL'); eq(r.outcome, 'storeRefused', 'told'); ok('No space' in str(r.detail), 'why')
    eq(c.text(c.store), s0, 'store'); picture_has(t, 'ST.4', 'ST'); eq(len(t.copy['changes']), 1, 'not made')
    eq(t.throw_away().outcome, 'storeRefused', 'told'); ok(t.copy is not None and c.store_json()['copy'] is not None, 'still there')


@test('R-46-1 R-46-2 R-46-3 with the store full, an accept does not start: both parts keep their sha256, the copy is Open with the move, she is told')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); r0, c0 = c.sha(c.rec), c.sha(c.comp); t.faults = tool.Faults(store_full=True)
    r = t.accept(); eq(r.outcome, 'storeRefused', 'told'); ok('No space' in str(r.detail), 'why the disk')
    eq((c.sha(c.rec), c.sha(c.comp)), (r0, c0), 'files'); eq(len(t.copy['changes']), 1, 'Open'); ok(c.store_json()['accept'] is None, 'no accept record')


@test('B-46-1 A-G20-1 a kill after both parts hold the accept and before the copy is deleted, and separately a refused deletion: the next start deletes both and the accept is not done twice; meanwhile the steps stop and her events are refused')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); c.kill(lambda t: t.accept(), kill={'before:Finish'})
    t = c.open(); s = c.store_json(); ok(s['copy'] is None and s['accept'] is None, 'deleted'); eq(len(my_lines(c.record().changelog, 1)), 1, 'once')
    t.look(); c.move('ST.4', 'PL')
    t.faults = tool.Faults(hooks={'ReplaceCompanion': lambda t2: setattr(t2.faults, 'store_full', True)})
    r = t.accept(); eq(r.outcome, 'storeRefused', 'told'); ok(t.state['vol']['wait'], 'steps stopped')
    eq(c.move('ST.5', 'PL').outcome, 'held', 'her events refused'); t.faults = tool.Faults()
    t = c.open(); s = c.store_json(); ok(s['copy'] is None and s['accept'] is None, 'repeated at the start'); eq(len(my_lines(c.record().changelog, 2)), 1, 'once')


@test('C-One-instance-1 a second instance cannot open the store while one is open')
def _(c):
    c.open(); t2 = tool.Tool(c.store, c.rec, c.comp, clock=lambda: DAY)
    try:
        t2.open()
        raise AssertionError('a second instance opened')
    except tool.AlreadyRunning:
        pass


@test('C-Fingerprint-1 two contents differing in one byte have different fingerprints; the fingerprint is the sha256 of the whole text')
def _(c):
    a = c.text(c.rec); b = a[:-2] + ('x' if a[-2] != 'x' else 'y') + a[-1]
    ok(parts.fingerprint(a) != parts.fingerprint(b), 'differ'); eq(parts.fingerprint(a), c.sha(c.rec), 'the whole text')


@test("X-Outside-writers-1 an outside writer's next write by the profile's rule keeps the accept's line and ST.3 under PL")
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.accept(); c.outside_add_node('ISP', 'ISP.3', 'Third system')
    r = c.record(); eq(r.entries['ST.3'].parent, 'PL', 'kept'); eq(len(my_lines(r.changelog, 1)), 1, 'line kept'); t = c.open(); eq(t.undone, [], 'nothing undone')


@test('X-Outside-writers-2 A-G19-1 a record half-edited after the commit: the accept waits and writes nothing more; repaired, the next start completes it')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL')
    def breaks(t2):
        c.put(c.rec, c.text(c.rec).replace('  - id: PL\n', '  - id PL\n', 1))
    t.faults = tool.Faults(hooks={'ReplaceRecord': breaks})
    r = t.accept(); eq(r.outcome, 'record-unreadable', 'waits'); eq(len(my_lines(c.companion().changelog, 1)), 0, 'nothing more')
    c.put(c.rec, c.text(c.rec).replace('  - id PL\n', '  - id: PL\n', 1)); t = c.open(); eq(t.told, 'accepted', 'completed')


@test('A-G19-1 a companion that stops parsing after the commit is treated as one that cannot be written: she is told it is out of step')
def _(c):
    t = c.open(); t.look(); c.move('ST.3', 'PL'); t.faults = tool.Faults(hooks={'MarkMade': lambda t2: c.put(c.comp, 'not a companion')})
    eq(t.accept().outcome, 'outOfStep', 'out of step'); ok(c.store_json()['accept'] is not None, 'the accept record stays')


@test('S-33-1 S-33-2 a stored or drawn line holds its two ends and no name; nothing in the picture names a relation')
def _(c):
    t = c.open(); t.look(); c.draw('TL.4', 'ST.3'); d = t.copy['changes'][0]; ok(d['name'] is None, 'no name')
    ok(all(len(l) == 2 for l in t.picture['lines']), 'two ends only')


# ======================================================================== runner
PER_TEST_SECONDS = 20


class Deadline(BaseException):
    """A test ran past its deadline.  Not an OSError, so the shell cannot take it for a refused write."""


def _too_long(signum, frame):
    raise Deadline(f'the test ran past its {PER_TEST_SECONDS} s deadline')


def main():
    print('TAP version 13')
    passed = failed = 0
    signal.signal(signal.SIGALRM, _too_long)
    for n, (title, f) in enumerate(TESTS, 1):
        c = Case()
        signal.alarm(PER_TEST_SECONDS)
        try:
            f(c)
            print(f'ok {n} - {title}')
            passed += 1
        except (Exception, Deadline) as e:               # noqa: BLE001
            print(f'not ok {n} - {title}')
            for line in traceback.format_exception(type(e), e, e.__traceback__)[-3:]:
                for ln in line.rstrip().split('\n'):
                    print(f'  # {ln}')
            failed += 1
        finally:
            signal.alarm(0)
            c.done()
    print(f'1..{len(TESTS)}')
    print(f'# tests {len(TESTS)}')
    print(f'# pass {passed}')
    print(f'# fail {failed}')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
