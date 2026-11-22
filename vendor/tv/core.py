"""The pure core of the changed-copy slice of the taxonomy visualiser (formalisation revision 4).

Copied from taxonomy-visualiser-changed-copy-rev4/impl/core.py and patched for the Mac v1 draft
(20 Nov 2026):
  * resolve(): ids given at accept are applied as they are given, so two additions under one
    domain get PL.9 and PL.10 (not PL.9 twice) and a second added domain with a prefix the
    first took is refused (refusedPrefix); change() refuses such a domain at once;
  * the accepts made that a start reports as undone can be dismissed (acknowledge_undone), and
    one re-accepted later is not reported; the dismissal is kept in the store;
  * the companion is read only when an accept step needs it, and may be absent;
  * a rename the companion cannot take is a warning, not a refusal (G17, her v1 call);
  * a line can be removed (kind `unlink`); names are checked (parts.name_problem);
  * preview(): the exact content an accept would write, without writing anything.

Every operation takes the state and the current text of the profile's parts and returns a Result:
the new state, the writes the shell must perform, what she is told, and, for a write that can be
refused, the Result to use instead if it is.  No file access, no store, no clock: the shell
(tool.py) supplies the texts and the day, and performs the writes.  Each operation is one action
of spec/ChangedCopy.tla, under the same name; step() takes the one accept step that is due.

State, in the formalisation's names:
  store (the tool's store, one file written whole; survives a restart)
    next_cid  the last copy id given
    copy      the changed copy: cid, base (the original's fingerprint when it was made), rev,
              changes (ordered, each with its change id), known (every change id it has seen)
    accept    the accept record: cid, base_record, base_companion (the parts' content it was
              prepared from), resolved (her changes with the ids given at accept), the intended
              content of each part, line (version, date, change text, cid)
    made      the accepts made: each with its changelog line and the ids it gave (decision 45,
              rules A-G13-1 and A-G21-1)
  vol (the running tool only)
    seen      the seen stamp: (the record's fingerprint, the copy's revision) of the picture shown
    picture   the picture drawn with it
    window    a part's write under way: (part, what was read, what will be written); part is
              'record' or 'companion' between the check and the replace, 'companion-read'
              between the companion's read and its check
    busy      the accept's steps are being resumed (F9 at a start, or her next accept)
    queued    her accept waits for an earlier accept to be completed first (decision 36)
    wait      the steps stop until the next start after a refused store write (rule A-G20-1)
    told      what she was last told, as a code (the words are placeholders)
    undone    the copies whose accepts the last start told her were undone (decision 45)
"""
import copy as _copy
import re
from dataclasses import dataclass, field

from .parts import (ProfileError, VersionError, companion_blocks, companion_holds, edit_companion,
                    edit_record, fingerprint, holds_line, holds_name, mark, missing_blocks, name_problem,
                    read_companion, read_record, rename_warnings, step_version)


def new_store():
    return {'next_cid': 0, 'copy': None, 'accept': None, 'made': [], 'acknowledged': []}


def new_state():
    return {'store': new_store(), 'vol': new_volatile()}


def new_volatile():
    return {'seen': None, 'picture': None, 'window': None, 'busy': False, 'queued': False,
            'wait': False, 'told': 'none', 'undone': [], 'warnings': []}


def upgrade_store(store):
    """A store written by an earlier build gains the keys added since."""
    st = new_store()
    st.update(store or {})
    st['acknowledged'] = [list(x) for x in st.get('acknowledged') or []]
    return st


@dataclass
class Result:
    state: dict
    outcome: str                      # what she is told (or why nothing happened), as a code
    detail: object = None
    writes: list = field(default_factory=list)   # ('store',) | ('record', text) | ('companion', text)
    fail: object = None               # the Result to use if the (first) write is refused
    step: str = ''                    # the specification's action this Result is


# ---------------------------------------------------------------- the picture of a changed copy
def is_key(i):
    return isinstance(i, str) and i.startswith('+')


def valid(ents, lines, c):
    """F5's precondition.  A through-line is no node: never moved, never added, renamed and drawn
    to like any entry (decision 43).  An anti-interest has no id, so no change can name it."""
    k = c['kind']
    e = ents.get(c.get('entry'))
    if k == 'move':
        t = ents.get(c.get('to'))
        return e is not None and e['kind'] == 'node' and t is not None and t['kind'] == 'domain'
    if k == 'rename':
        return e is not None and bool(c.get('name'))
    if k == 'addNode':
        t = ents.get(c.get('to'))
        return e is None and is_key(c.get('entry')) and t is not None and t['kind'] == 'domain' and bool(c.get('name'))
    if k == 'addDomain':
        return e is None and is_key(c.get('entry')) and bool(re.fullmatch(r'[A-Z]+', c.get('to') or '')) \
            and c.get('to') != 'TL' and bool(c.get('name'))
    if k == 'draw':
        return e is not None and c.get('to') in ents and c['entry'] != c['to']
    if k == 'unlink':                             # her v1 call on Q13: a line can be taken out
        return (c.get('entry'), c.get('to')) in lines
    return False


def apply(ents, lines, c):
    k = c['kind']
    if k == 'move':
        ents[c['entry']] = dict(ents[c['entry']], parent=c['to'])
    elif k == 'rename':
        ents[c['entry']] = dict(ents[c['entry']], name=c['name'])
    elif k == 'addNode':
        ents[c['entry']] = {'parent': c['to'], 'name': c['name'], 'kind': 'node', 'tier': None}
    elif k == 'addDomain':
        ents[c['entry']] = {'parent': None, 'name': c['name'], 'kind': 'domain', 'tier': None, 'prefix': c['to']}
    elif k == 'draw':
        lines.add((c['entry'], c['to']))
    elif k == 'unlink':
        lines.discard((c['entry'], c['to']))


def original(rec):
    ents = {i: {'parent': e.parent, 'name': e.name, 'kind': e.kind, 'tier': e.tier} for i, e in rec.entries.items()}
    return ents, set(rec.lines)


def replay(rec, changes):
    ents, lines = original(rec)
    bad = []
    for c in changes:
        if valid(ents, lines, c):
            apply(ents, lines, c)
        else:
            bad.append(c['id'])
    return ents, lines, bad


def picture(rec, changes):
    """Its changes replayed in order on the original as it is now; a change that no longer applies
    is not drawn and is listed.  A node takes its domain's tier; an added entry is drawn as new."""
    ents, lines, bad = replay(rec, changes)
    for i, e in ents.items():
        if e['kind'] == 'node':
            e['tier'] = ents.get(e['parent'], {}).get('tier')
        e['new'] = is_key(i)
    return {'entries': ents, 'lines': sorted(lines), 'bad': bad, 'anti_interests': rec.anti_interests,
            'not_drawn': list(rec.not_drawn)}


def stands_on(rec, changes, cid):
    """'What stands on it': changes that apply with it and not without it, closed over what goes."""
    gone = {cid}
    _e, _l, bad_all = replay(rec, changes)
    applied = {c['id'] for c in changes} - set(bad_all)
    while True:
        _e, _l, bad = replay(rec, [c for c in changes if c['id'] not in gone])
        more = (applied - gone) & set(bad)
        if not more:
            return sorted(gone - {cid})
        gone |= more


# ---------------------------------------------------------------- ids and content at accept
def made_ids(store):
    return [i for m in store['made'] for i in m['ids']]


def next_num(ents, pre, given):
    """Decision 6 with rule A-G21-1: one past the highest number any entry, or any id an earlier
    accept gave, holds with that prefix, wherever it now sits."""
    nums = [int(i.split('.')[1]) for i in list(ents) + list(given)
            if '.' in i and i.split('.')[0] == pre and not is_key(i)]
    return max(nums + [0]) + 1


def prefix_in_picture(ents, pre, given):
    """The prefix is taken in the picture: an entry holds it, an earlier accept gave it, or a
    domain added earlier in the copy has it."""
    return prefix_taken(ents, pre, given) or any(e.get('prefix') == pre for e in ents.values())


def prefix_taken(ents, pre, given):
    return any(i.split('.')[0] == pre for i in list(ents) + list(given) if not is_key(i))


def resolve(rec, changes, given):
    """Ids at accept: each addition gets its id from the record as it is now.  None if an added
    domain's prefix is taken.  Returns (resolved changes, key map, the changelog's list of changes)."""
    ents, lines = original(rec)
    km, out, said = {}, [], []
    for c in changes:
        k = c['kind']
        if k == 'addDomain':
            if prefix_taken(ents, c['to'], given):
                return None
            r = dict(c, entry=c['to'])
            km[c['entry']] = c['to']
            said.append(f'added domain {r["entry"]}')
        elif k == 'addNode':
            par = km.get(c['to'], c['to'])
            r = dict(c, entry=f'{par}.{next_num(ents, par, given)}', to=par)
            km[c['entry']] = r['entry']
            said.append(f'added {r["entry"]} under {par}')
        else:
            r = dict(c, entry=km.get(c['entry'], c['entry']),
                     to=km.get(c.get('to'), c.get('to')) if c.get('to') else c.get('to'))
            if k == 'move':
                said.append(f'moved {r["entry"]} from {ents.get(r["entry"], {}).get("parent")} to {r["to"]}')
            elif k == 'rename':
                said.append(f'renamed {r["entry"]}')
            elif k == 'unlink':
                said.append(f'removed the line from {r["entry"]} to {r["to"]}')
            else:
                said.append(f'drew a line from {r["entry"]} to {r["to"]}')
        # Bug fix (v1): an addition carries its given id from here on, which valid() (written for
        # provisional keys) would refuse, so it is applied as given; the next addition under the
        # same domain then sees it, and a second domain with the same prefix finds it taken.
        if k in ('addNode', 'addDomain'):
            apply(ents, lines, r)
        elif valid(ents, lines, r):
            apply(ents, lines, r)
        out.append({kk: r.get(kk) for kk in ('id', 'kind', 'entry', 'to', 'name')})
    return out, km, '; '.join(said)


def touched_result(base_record_text, resolved):
    """The record-side result, after her changes, of every entry they move, rename or add, with
    which of the two (where it sits, its name) her changes set."""
    ents, lines = original(read_record(base_record_text))
    for c in resolved:
        if valid(ents, lines, c) or (c['kind'] in ('addNode', 'addDomain') and c['entry'] not in ents):
            apply(ents, lines, c)
    want = {}
    for c in resolved:
        if c['kind'] not in ('draw', 'unlink') and c['entry'] in ents:
            e = ents[c['entry']]
            prev = want.get(c['entry'], (None, None, False, False))
            want[c['entry']] = ('TL' if e['kind'] == 'through-line' else e['parent'], e['name'],
                                prev[2] or c['kind'] in ('move', 'addNode', 'addDomain'),
                                prev[3] or c['kind'] in ('rename', 'addNode', 'addDomain'))
    return want


def missing_at_end(comp_text, a):
    """What she is told is missing at the end: an entry her changes touch whose result the
    companion does not hold: where a moved or added entry sits, and the name of a renamed or
    added one (held as a whole name after its id).  A rename she was warned of at the press is
    not counted again."""
    comp = read_companion(comp_text)
    lines = comp_text.split('\n')
    blocks = companion_blocks(lines)
    warned = {i for i, _w in a.get('warnings') or []}
    want = touched_result(a['base_record'], a['resolved'])
    miss = []
    for i, (p, n, placed, named) in want.items():
        if i not in comp.entries:
            if i not in warned:
                miss.append(i)
            continue
        if placed and comp.entries[i][0] != p:
            miss.append(i)
        elif named and i not in warned and not holds_name(lines, blocks, i, n):
            miss.append(i)
    return sorted(miss)


# ---------------------------------------------------------------- helpers
def _s(state):
    return _copy.deepcopy(state)


def in_progress(st):
    a, c = st['store']['accept'], st['store']['copy']
    return a is not None and c is not None and a['cid'] == c['cid']


def stuck(st):
    return st['store']['accept'] is not None and not in_progress(st)


def holding(st):
    return in_progress(st) or st['vol']['busy']


def in_made(store, line):
    return any(m['line']['version'] == line['version'] and m['line']['cid'] == line['cid'] for m in store['made'])


def draw(st, rec, rec_text):
    c = st['store']['copy']
    chs = c['changes'] if c else []
    st['vol']['seen'] = (fingerprint(rec_text), c['rev'] if c else 0)
    st['vol']['picture'] = picture(rec, chs)


def unchanged(state, outcome, detail=None, step=''):
    return Result(state, outcome, detail, step=step)


def refused_store(state, step=''):
    """A store write refused: nothing is stored or deleted, and she is told (decision 46)."""
    st = _s(state)
    st['vol']['told'] = 'storeRefused'
    return Result(st, 'storeRefused', step=step)


def stop(state, base=None, step=''):
    """Rule A-G20-1: a store write refused in the accept's own steps stops them until the next start."""
    st = _s(base if base is not None else state)
    st['vol'].update(wait=True, busy=False, queued=False, told='storeRefused', window=None)
    return Result(st, 'storeRefused', step=step)


def _rec(rec_text):
    try:
        return read_record(rec_text), None
    except ProfileError as e:
        return None, (e.part, e.line, e.why)


# ---------------------------------------------------------------- her actions
def look(state, rec_text):
    """F2 (and F10 at her next action): draw the picture and write its seen stamp."""
    if holding(state):
        return unchanged(state, 'held')
    rec, err = _rec(rec_text)
    if rec is None:                     # no picture of the profile; which file and why
        st = _s(state)
        st['vol']['seen'] = st['vol']['picture'] = None
        st['vol']['told'] = 'unreadable'
        return Result(st, 'unreadable', err, step='Look')
    st = _s(state)
    draw(st, rec, rec_text)
    st['vol']['told'] = 'none'
    return Result(st, 'none', step='Look')


def change(state, rec_text, g):
    """F5: a move, rename, addition or drawn line, with the change id the picture gave it."""
    if holding(state):
        return unchanged(state, 'held')
    c = state['store']['copy']
    if c is not None and g['id'] in c['known']:
        return unchanged(state, 'repeat')          # the same gesture delivered again: ignored
    rec, err = _rec(rec_text)
    if rec is None:
        return unchanged(state, 'unreadable', err)
    pic = picture(rec, c['changes'] if c else [])
    if not valid(pic['entries'], set(map(tuple, pic['lines'])), g):
        return unchanged(state, 'does-not-apply')
    if g['kind'] in ('rename', 'addNode', 'addDomain'):
        why = name_problem(g.get('name'))
        if why:
            return unchanged(state, 'bad-name', why)
    if g['kind'] == 'addDomain' and prefix_in_picture(pic['entries'], g['to'], made_ids(state['store'])):
        return unchanged(state, 'prefix-taken', g['to'])
    st = _s(state)
    s = st['store']
    g = {kk: g.get(kk) for kk in ('id', 'kind', 'entry', 'to', 'name')}
    if s['copy'] is None:
        s['next_cid'] += 1
        s['copy'] = {'cid': s['next_cid'], 'base': fingerprint(rec_text), 'rev': 1, 'changes': [g], 'known': [g['id']]}
    else:
        s['copy']['rev'] += 1
        s['copy']['changes'].append(g)
        s['copy']['known'].append(g['id'])
    draw(st, rec, rec_text)
    st['vol']['told'] = 'none'
    return Result(st, 'none', writes=[('store',)], fail=refused_store(state, 'Change'), step='Change')


def take_back(state, rec_text, cid, confirm=False):
    """F6.  With changes standing on it and no confirmation, she is shown them and nothing changes;
    with her confirmation they go together; a confirmation with nothing standing on it, or a
    change already gone, changes nothing."""
    if holding(state):
        return unchanged(state, 'held')
    c = state['store']['copy']
    if c is None or cid not in [x['id'] for x in c['changes']]:
        return unchanged(state, 'gone')
    rec, err = _rec(rec_text)
    if rec is None:
        return unchanged(state, 'unreadable', err)
    deps = stands_on(rec, c['changes'], cid)
    if deps and not confirm:
        return unchanged(state, 'stands-on', deps)
    if confirm and not deps:
        return unchanged(state, 'nothing-to-confirm')
    st = _s(state)
    gone = {cid} | set(deps)
    cc = st['store']['copy']
    cc['changes'] = [x for x in cc['changes'] if x['id'] not in gone]
    cc['rev'] += 1
    draw(st, rec, rec_text)
    st['vol']['told'] = 'none'
    name = 'TakeBackWith' if deps else 'TakeBack'
    return Result(st, 'none', sorted(gone), writes=[('store',)], fail=refused_store(state, name), step=name)


def throw_away(state, rec_text):
    """F7: the copy is deleted; the original stays as it was."""
    if holding(state):
        return unchanged(state, 'held')
    if state['store']['copy'] is None:
        return unchanged(state, 'gone')
    st = _s(state)
    st['store']['copy'] = None
    rec, _err = _rec(rec_text)
    if rec is not None:
        draw(st, rec, rec_text)
    else:
        st['vol']['seen'] = st['vol']['picture'] = None
    st['vol']['told'] = 'none'
    return Result(st, 'none', writes=[('store',)], fail=refused_store(state, 'ThrowAway'), step='ThrowAway')


def _version(store, rec, comp):
    """Rule A-G15-1: one step above the record's, the companion's and every earlier accept's version."""
    return step_version(rec.version, comp.version, *[m['line']['version'] for m in store['made']])


def _prepare(st, rec_text, comp_text, today):
    """The accept record for the copy, or a refusal code (the state is then not changed)."""
    s = st['store']
    c = s['copy']
    rec, err = _rec(rec_text)
    if rec is None:
        return None, 'record-unreadable', err
    if not c['changes']:
        return None, 'refusedEmpty', None
    pic = picture(rec, c['changes'])
    if pic['bad']:
        return None, 'refusedBad', pic['bad']
    r = resolve(rec, c['changes'], made_ids(s))
    if r is None:
        return None, 'refusedPrefix', None
    resolved, _km, said = r
    try:
        comp = read_companion(comp_text)
    except ProfileError as e:
        return None, 'companion-unreadable', (e.part, e.line, e.why)
    names = {i: e.name for i, e in rec.entries.items()}
    miss = missing_blocks(comp_text, resolved, names)
    if miss:
        return None, 'refusedBlock', miss
    try:
        v = _version(s, rec, comp)
    except VersionError as e:
        return None, 'refusedVersion', str(e)
    warnings = rename_warnings(comp_text, resolved, names)
    change_text = mark(c['cid']) + said
    line = {'version': v, 'date': today, 'change': change_text, 'cid': c['cid']}
    return {'cid': c['cid'], 'base_record': rec_text, 'base_companion': comp_text, 'resolved': resolved,
            'intended_record': edit_record(rec_text, resolved, v, today, change_text),
            'intended_companion': edit_companion(comp_text, resolved, v, today, change_text, names)[0],
            'line': line, 'warnings': [list(w) for w in warnings]}, 'none', None


def accept(state, rec_text, comp_text, stamp, today):
    """F8, the press.  The accept carries the stamp of the picture she pressed it on."""
    if holding(state):
        return unchanged(state, 'ignored')         # a second accept while one is in progress
    c = state['store']['copy']
    if c is None:
        return unchanged(state, 'no-copy')         # an accept that has ended: the copy is gone
    rec, err = _rec(rec_text)
    if rec is None:
        return unchanged(state, 'record-unreadable', err)
    # The stamp must be the one the running tool drew (it holds none after a restart) and must
    # still match the original as it is now and the copy's revision.
    if stamp is None or stamp != state['vol']['seen'] or stamp != (fingerprint(rec_text), c['rev']):
        st = _s(state)
        draw(st, rec, rec_text)
        st['vol']['told'] = 'stale'
        return Result(st, 'stale', step='Accept')   # refused, and the picture is drawn again
    if stuck(state):
        st = _s(state)
        st['vol'].update(busy=True, queued=True, told='none')
        return Result(st, 'none', 'completing-earlier', step='Accept')
    st = _s(state)
    acc, outcome, detail = _prepare(st, rec_text, comp_text, today)
    if acc is None:
        if outcome in ('record-unreadable', 'companion-unreadable'):
            return unchanged(state, outcome, detail)
        draw(st, rec, rec_text)                   # refused, and the picture is drawn again
        st['vol']['told'] = outcome
        return Result(st, outcome, detail, step='Accept')
    st['store']['accept'] = acc
    st['vol']['told'] = 'none'
    st['vol']['warnings'] = acc['warnings']
    # Decision 46: if the store refuses the accept record, the accept does not start.
    return Result(st, 'none', writes=[('store',)], fail=refused_store(state, 'Accept'), step='Accept')


# ---------------------------------------------------------------- the accept's own steps
def step_due(state):
    """Whether an accept step may be due (cheap; reads no file)."""
    s, v = state['store'], state['vol']
    a = s['accept']
    if v['queued'] and a is None and s['copy'] is not None and not v['wait']:
        return True
    return not (a is None or v['wait'] or not (in_progress(state) or v['busy']))


def _text(x):
    return x() if callable(x) else x


def step(state, rec_text, comp, today):
    """Take the one accept step that is due, or return None.  `comp` is the companion's text, or
    a function that reads it (None when the file is absent): it is read only when a step needs it."""
    s, v = state['store'], state['vol']
    a = s['accept']
    if v['queued'] and a is None and s['copy'] is not None and not v['wait']:
        return _prepare_queued(state, rec_text, _text(comp), today)
    if a is None or v['wait'] or not (in_progress(state) or v['busy']):
        return None
    comp_text = None
    if v['window'] is not None and v['window'][0] == 'companion-read':
        comp_text = _text(comp)
    if v['window'] is not None:
        part, read, text = v['window']
        if part == 'companion-read':              # CheckCompanion: still as it was read?
            st = _s(state)
            st['vol']['window'] = ('companion', read, text) if comp_text == read else None
            return Result(st, 'none', step='CheckCompanion')
        if part == 'record':
            return _replace_record(state, text)
        return _replace_companion(state, text)
    rec, err = _rec(rec_text)
    if rec is None:                               # rule A-G19-1: half-edited outside; the accept waits
        st = _s(state)
        st['vol'].update(wait=True, busy=False, told='record-unreadable')
        return Result(st, 'record-unreadable', err, step='Wait')
    made = in_made(s, a['line'])
    held = holds_line(rec, a['line'])
    if not (made or held):
        return _check_record(state, rec, rec_text)
    if held and not made:                         # MarkMade (rule A-G13-1)
        st = _s(state)
        st['store']['made'].append({'line': dict(a['line']), 'ids': _added_ids(a['resolved'])})
        return Result(st, 'none', writes=[('store',)], fail=stop(state, step='MarkMade'), step='MarkMade')
    comp_text = _text(comp)
    try:
        comp = read_companion(comp_text)
    except ProfileError:                          # rule A-G19-1: a companion that does not parse
        return _companion_refused(state, 'ReadCompanion')
    if not companion_holds(comp, a['line']):      # ReadCompanion
        st = _s(state)
        if comp_text == a['base_companion']:
            new = a['intended_companion']
        else:
            names = {i: e.name for i, e in read_record(a['base_record']).entries.items()}
            new, _miss = edit_companion(comp_text, a['resolved'], a['line']['version'], a['line']['date'],
                                        a['line']['change'], names)
        st['vol']['window'] = ('companion-read', comp_text, new)
        return Result(st, 'none', step='ReadCompanion')
    return _finish(state, rec, comp_text)


def _added_ids(resolved):
    return sorted(c['entry'] for c in resolved if c['kind'] in ('addNode', 'addDomain'))


def _prepare_queued(state, rec_text, comp_text, today):
    """After the earlier accept is completed, her accept goes on, checked again as at the press."""
    st = _s(state)
    st['vol']['queued'] = False
    c = st['store']['copy']
    rec, err = _rec(rec_text)
    if rec is None:
        st['vol']['told'] = 'record-unreadable'
        return Result(st, 'record-unreadable', err, step='PrepareQueued')
    if st['vol']['seen'] == (fingerprint(rec_text), c['rev']):
        acc, outcome, detail = _prepare(st, rec_text, comp_text, today)
        if acc is not None:
            ok = _s(st)
            ok['store']['accept'] = acc
            ok['vol']['told'] = 'none'
            bad = _s(st)
            bad['vol']['told'] = 'storeRefused'
            return Result(ok, 'none', writes=[('store',)], fail=Result(bad, 'storeRefused', step='PrepareQueued'),
                          step='PrepareQueued')
    else:
        outcome, detail = 'stale', None
    draw(st, rec, rec_text)
    st['vol']['told'] = outcome
    return Result(st, outcome, detail, step='PrepareQueued')


def _check_record(state, rec, rec_text):
    """Accept against an outside write: replaced only if it still holds what the accept was
    prepared from; otherwise the accept is dropped and the copy is Open."""
    a = state['store']['accept']
    st = _s(state)
    if fingerprint(rec_text) == fingerprint(a['base_record']):
        st['vol']['window'] = ('record', a['base_record'], a['intended_record'])
        return Result(st, 'none', step='CheckRecord')
    st['store']['accept'] = None
    st['vol'].update(told='dropped', busy=False, queued=False, window=None)
    draw(st, rec, rec_text)
    return Result(st, 'dropped', writes=[('store',)], fail=stop(state, step='CheckRecord'), step='CheckRecord')


def _replace_record(state, text):
    """The commit point (rule "Record first").  If the record cannot be written, nothing changes
    and the accept is dropped: the copy stays Open and she is told why."""
    ok = _s(state)
    ok['vol']['window'] = None
    drop = _s(state)
    drop['store']['accept'] = None
    drop['vol'].update(told='recordRefused', busy=False, queued=False, window=None)
    try:
        rec_text = state['store']['accept']['base_record']
        draw(drop, read_record(rec_text), rec_text)
    except ProfileError:
        drop['vol']['seen'] = drop['vol']['picture'] = None
    dropped = Result(drop, 'recordRefused', writes=[('store',)], fail=stop(state, step='ReplaceRecord'),
                     step='ReplaceRecord')
    return Result(ok, 'none', writes=[('record', text)], fail=dropped, step='ReplaceRecord')


def _companion_refused(state, step_name):
    """Decision 36: the companion cannot be written after the record holds the accept.  The copy
    ends, she is told the companion is out of step and why, and the accept record stays."""
    st = _s(state)
    st['vol'].update(told='outOfStep', busy=False, queued=False, window=None)
    if not in_progress(state):
        return Result(st, 'outOfStep', step=step_name)
    st['store']['copy'] = None
    st['vol']['seen'] = st['vol']['picture'] = None
    return Result(st, 'outOfStep', writes=[('store',)], fail=stop(state, step=step_name), step=step_name)


def _replace_companion(state, text):
    ok = _s(state)
    ok['vol']['window'] = None
    return Result(ok, 'none', writes=[('companion', text)], fail=_companion_refused(state, 'ReplaceCompanion'),
                  step='ReplaceCompanion')


def _finish(state, rec, comp_text):
    """The end: the copy and the accept record are deleted in one store write.  "accepted" only if
    both parts hold the accept; "undone" if the record no longer does; "partial" if a block is
    missing."""
    a = state['store']['accept']
    st = _s(state)
    if not holds_line(rec, a['line']):
        told, miss = 'undone', []
    else:
        miss = missing_at_end(comp_text, a)
        told = 'partial' if miss else 'accepted'
    st['store']['accept'] = None
    st['vol'].update(busy=False, told=told, warnings=a.get('warnings') or [])
    if in_progress(state):
        st['store']['copy'] = None
        st['vol']['seen'] = st['vol']['picture'] = None
    return Result(st, told, miss, writes=[('store',)], fail=stop(state, step='Finish'), step='Finish')


# ---------------------------------------------------------------- accepts undone, and her dismissal
def _key(line):
    return [line['version'], line['cid']]


def undone_cids(store, rec):
    """Decision 45, less what she has dismissed: the copies of accepts made whose changelog line
    the record no longer holds, unless she dismissed that accept or the same copy was accepted
    again since and the record holds that later accept."""
    ack = [list(x) for x in store.get('acknowledged') or []]
    out = set()
    made = store['made']
    for n, m in enumerate(made):
        if holds_line(rec, m['line']) or _key(m['line']) in ack:
            continue
        again = any(later['line']['cid'] == m['line']['cid'] and holds_line(rec, later['line'])
                    for later in made[n + 1:])
        if not again:
            out.add(m['line']['cid'])
    return sorted(out)


def undone_details(state):
    """What she is told of each undone accept: its copy, version, day and changelog text."""
    ack = [list(x) for x in state['store'].get('acknowledged') or []]
    out = []
    for m in state['store']['made']:
        if m['line']['cid'] in state['vol']['undone'] and _key(m['line']) not in ack:
            out.append({'cid': m['line']['cid'], 'version': m['line']['version'], 'date': m['line']['date'],
                        'change': m['line']['change'], 'ids': m.get('ids', [])})
    return out


def acknowledge_undone(state, cids=None):
    """She dismisses the notice of accepts undone (all of them, or those of the copies named):
    they are kept in the store as dismissed and no later start reports them again.  The accepts
    made stay as they are, so their ids are still never given again (rule A-G21-1)."""
    want = set(state['vol']['undone']) if cids is None else set(cids) & set(state['vol']['undone'])
    if not want:
        return unchanged(state, 'nothing-to-dismiss')
    st = _s(state)
    s = st['store'] = upgrade_store(st['store'])
    for m in s['made']:
        if m['line']['cid'] in want and _key(m['line']) not in s['acknowledged']:
            s['acknowledged'].append(_key(m['line']))
    st['vol']['undone'] = [c for c in st['vol']['undone'] if c not in want]
    return Result(st, 'none', sorted(want), writes=[('store',)], fail=refused_store(state, 'Acknowledge'),
                  step='Acknowledge')


# ---------------------------------------------------------------- preview (writes nothing)
def preview(state, rec_text, comp_text, today):
    """What an accept pressed now would write: the content of both parts, the version, the
    changelog text, the ids additions would get, and any warning; or why it would be refused.
    Nothing is stored or written."""
    if holding(state):
        return {'outcome': 'held'}
    c = state['store']['copy']
    if c is None:
        return {'outcome': 'no-copy'}
    if stuck(state):
        return {'outcome': 'completing-earlier'}
    acc, outcome, detail = _prepare(_s(state), rec_text, comp_text, today)
    if acc is None:
        return {'outcome': outcome, 'detail': detail}
    ids = {}
    for orig, res in zip(c['changes'], acc['resolved']):
        if orig['kind'] in ('addNode', 'addDomain'):
            ids[orig['entry']] = res['entry']
    return {'outcome': 'none', 'version': acc['line']['version'], 'date': today, 'change': acc['line']['change'],
            'record': acc['intended_record'], 'companion': acc['intended_companion'],
            'base_record': rec_text, 'base_companion': comp_text, 'warnings': acc['warnings'], 'ids': ids,
            'resolved': acc['resolved']}


# ---------------------------------------------------------------- crash and start
def crash(state):
    st = _s(state)
    st['vol'] = new_volatile()
    return Result(st, 'none', step='Crash')


def start(state, rec_text):
    """F9 at the tool's start.  Decision 45: she is told of every accept made whose changelog line
    the record no longer holds.  Rule "Record first": an accept whose line the record holds is
    resumed, after it is added to the accepts made if a crash came first (rule A-G13-1); any
    other is dropped, and its copy, if still there, is pending again."""
    st = _s(state)
    st['vol'] = new_volatile()
    rec, err = _rec(rec_text)
    if rec is None:                               # rule A-G19-1: nothing is resumed or dropped
        st['vol'].update(wait=True, told='record-unreadable')
        return Result(st, 'record-unreadable', err, step='Restart')
    s = st['store'] = upgrade_store(st['store'])
    st['vol']['undone'] = undone_cids(s, rec)
    a = s['accept']
    if a is None:
        return Result(st, 'none', step='Restart')
    if not holds_line(rec, a['line']):
        ok = _s(st)
        ok['store']['accept'] = None
        ok['vol']['told'] = 'dropped'
        bad = _s(st)
        bad['vol'].update(told='storeRefused', wait=True)
        return Result(ok, 'dropped', writes=[('store',)], fail=Result(bad, 'storeRefused', step='Restart'),
                      step='Restart')
    if not in_made(s, a['line']):
        ok = _s(st)
        ok['store']['made'].append({'line': dict(a['line']), 'ids': _added_ids(a['resolved'])})
        ok['vol']['busy'] = True
        bad = _s(st)
        bad['vol'].update(told='storeRefused', wait=True)
        return Result(ok, 'none', writes=[('store',)], fail=Result(bad, 'storeRefused', step='Restart'),
                      step='Restart')
    st['vol']['busy'] = True
    return Result(st, 'none', step='Restart')
