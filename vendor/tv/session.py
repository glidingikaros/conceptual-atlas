"""The running app's session: which copy of the interest profile is open (sandbox or live), the
Tool on it, the picture as the UI draws it, the accept preview as a diff, and undoing an accept
from its backup.  One session per process; the server serialises calls with a lock.
"""
import difflib
import json
import os
import threading

from . import core, parts, products, thinkers
from .tool import AlreadyRunning, Tool, _replace_whole

KB_DIR = os.path.expanduser(os.environ.get('CA_KB_DIR', '~/kb'))
LIVE_RECORD = os.path.join(KB_DIR, 'profile', 'interests.yaml')
LIVE_COMPANION = os.path.join(KB_DIR, 'profile', 'interests-taxonomy.md')
DATA_DIR = os.path.expanduser('~/Library/Application Support/Taxonomy Visualiser')

TOLD = {   # what she is told, for each outcome code of the core (placeholder words in rev4)
    'none': '',
    'held': 'An accept is being completed; changes wait until it is done.',
    'repeat': '',
    'does-not-apply': 'That change does not apply to the picture as it is now.',
    'bad-name': 'That name cannot be used',
    'prefix-taken': 'That prefix is already taken by a domain or by ids an earlier accept gave.',
    'unreadable': 'interests.yaml cannot be read',
    'record-unreadable': 'interests.yaml cannot be read',
    'companion-unreadable': 'interests-taxonomy.md cannot be read',
    'stale': 'The profile changed since the picture was drawn. The picture is drawn again: look at it and accept again.',
    'refusedEmpty': 'The changed copy holds no change to accept.',
    'refusedBad': 'Some changes no longer apply to the profile as it is now. Take them back first.',
    'refusedPrefix': 'A prefix of a domain you added is taken now.',
    'refusedBlock': 'The companion has no block to write this change into',
    'refusedVersion': 'The version cannot be stepped',
    'storeRefused': "The tool's store could not be written (full disk or no permission). Nothing was stored.",
    'accepted': 'Accepted: both files now hold your changes.',
    'partial': 'Accepted in interests.yaml, but the companion does not hold every change',
    'undone': 'interests.yaml no longer holds this accept (it was overwritten).',
    'outOfStep': 'interests.yaml holds the accept but interests-taxonomy.md could not be written: they are out of step.',
    'dropped': 'The accept was dropped before it changed anything; your changes are still in the copy.',
    'recordRefused': 'interests.yaml could not be written; nothing changed and your changes are still in the copy.',
    'stands-on': 'Other changes stand on this one',
    'gone': 'That change is no longer in the copy.',
    'no-copy': 'There is no changed copy.',
    'ignored': '',
    'completing-earlier': 'An earlier accept is completed first.',
    'nothing-to-confirm': '',
    'nothing-to-dismiss': '',
}


def _sha(text):
    return parts.fingerprint(text) if text is not None else None


def _read(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return None


class Session:
    def __init__(self, mode='sandbox', data_dir=DATA_DIR, live_record=LIVE_RECORD, live_companion=LIVE_COMPANION,
                 clock=None, thinkers_path=None, products_paths=None):
        self.data_dir = data_dir
        self.live_record, self.live_companion = live_record, live_companion
        self.clock = clock
        self.thinkers_path = thinkers_path or thinkers.DEFAULT
        self.products_paths = products_paths or (products.EXTRACTION, products.RECORDS)
        self.lock = threading.RLock()
        self.tool = None
        self.mode = None
        self.error = None
        self.last = None                 # (outcome, detail) of her last action, for the UI
        self.open(mode)

    # ------------------------------------------------------------ which copy is open
    def paths(self, mode):
        if mode == 'live':
            d = os.path.join(self.data_dir, 'live')
            return {'record': self.live_record, 'companion': self.live_companion,
                    'store': os.path.join(d, 'store.json'), 'backups': os.path.join(d, 'backups')}
        d = os.path.join(self.data_dir, 'sandbox')
        return {'record': os.path.join(d, 'interests.yaml'), 'companion': os.path.join(d, 'interests-taxonomy.md'),
                'store': os.path.join(d, 'store.json'), 'backups': os.path.join(d, 'backups')}

    def _seed_sandbox(self, force=False):
        p = self.paths('sandbox')
        os.makedirs(os.path.dirname(p['record']), exist_ok=True)
        for live, mine in ((self.live_record, p['record']), (self.live_companion, p['companion'])):
            if force or not os.path.exists(mine):
                text = _read(live)
                if text is not None:
                    _replace_whole(mine, text)
        if force and os.path.exists(p['store']):
            os.remove(p['store'])

    def open(self, mode):
        with self.lock:
            if mode not in ('sandbox', 'live'):
                raise ValueError(mode)
            self.close()
            if mode == 'sandbox':
                self._seed_sandbox()
            p = self.paths(mode)
            os.makedirs(os.path.dirname(p['store']), exist_ok=True)
            kw = {'clock': self.clock} if self.clock else {}
            self.tool = Tool(p['store'], p['record'], p['companion'], backup_dir=p['backups'], **kw)
            self.mode = mode
            self.error = None
            try:
                r = self.tool.open()
                self.last = (r.outcome, r.detail)
            except AlreadyRunning:
                self.tool = None
                self.error = ('already-running', 'Another Taxonomy Visualiser has this profile open.')
            except FileNotFoundError as e:
                self.tool.close()
                self.tool = None
                self.error = ('missing', f'{e.filename} does not exist.')

    def close(self):
        with self.lock:
            if self.tool is not None:
                self.tool.close()
                self.tool = None

    def reset_sandbox(self):
        with self.lock:
            was = self.mode
            self.close()
            self._seed_sandbox(force=True)
            self.open('sandbox' if was == 'sandbox' else was)

    # ------------------------------------------------------------ her actions
    def act(self, name, **kw):
        with self.lock:
            if self.tool is None:
                return {'outcome': 'closed', 'message': (self.error or ('', 'The profile is not open.'))[1]}
            t = self.tool
            if name == 'change':
                g = kw['g']
                r = t.change(g)
            elif name == 'take_back':
                r = t.take_back(kw['cid'], kw.get('confirm', False))
            elif name == 'throw_away':
                r = t.throw_away()
            elif name == 'accept':
                stamp = kw.get('stamp')
                stamp = tuple(stamp) if isinstance(stamp, list) else stamp
                r = t.accept(stamp=stamp)
            elif name == 'dismiss':
                r = t.acknowledge_undone(kw.get('cids'))
            else:
                raise ValueError(name)
            self.last = (r.outcome, r.detail)
            return {'outcome': r.outcome, 'detail': _jsonable(r.detail), 'message': message(r.outcome, r.detail)}

    def preview(self):
        with self.lock:
            if self.tool is None:
                return {'outcome': 'closed'}
            p = self.tool.preview()
            out = {k: v for k, v in p.items() if k not in ('record', 'companion', 'base_record', 'base_companion')}
            out['message'] = message(p['outcome'], p.get('detail'))
            if p['outcome'] == 'none':
                out['diff'] = {
                    'record': _diff(p['base_record'], p['record'], os.path.basename(self.tool.record_path)),
                    'companion': _diff(p['base_companion'], p['companion'], os.path.basename(self.tool.companion_path)),
                }
                out['stamp'] = self.tool.state['vol']['seen']
            return _jsonable(out)

    # ------------------------------------------------------------ undoing an accept from its backup
    def undo_candidate(self):
        """The most recent backup whose accept both files still hold exactly as it wrote them."""
        if self.tool is None:
            return None
        root = self.tool.backup_dir
        if not root or not os.path.isdir(root):
            return None
        rec, comp = _read(self.tool.record_path), _read(self.tool.companion_path)
        best = None
        for name in os.listdir(root):
            meta_path = os.path.join(root, name, 'backup.json')
            if not os.path.exists(meta_path):
                continue
            with open(meta_path, encoding='utf-8') as f:
                meta = json.load(f)
            files = meta.get('files', {})
            if set(files) != {'record', 'companion'}:
                continue
            if files['record']['sha256_written'] != _sha(rec) or files['companion']['sha256_written'] != _sha(comp):
                continue
            mtime = os.path.getmtime(meta_path)
            if best is None or mtime > best[0]:
                best = (mtime, name, meta)
        if best is None:
            return None
        _m, name, meta = best
        return {'folder': name, 'version': meta['version'], 'cid': meta['cid'], 'date': meta['date'],
                'change': meta['change'], 'changes': len(meta.get('changes', []))}

    def undo_accept(self, folder):
        """Put both files back as they were before the accept (record first), only if both still
        hold exactly what that accept wrote; tell the store the accept was undone by her (so it is
        not reported), and put its changes back into a changed copy if none is open."""
        with self.lock:
            cand = self.undo_candidate()
            if cand is None or cand['folder'] != folder:
                return {'outcome': 'undo-unavailable', 'message': 'That accept can no longer be undone: a file changed since.'}
            t = self.tool
            if core.holding(t.state) or t.state['store']['accept'] is not None:
                return {'outcome': 'held', 'message': message('held')}
            base = os.path.join(t.backup_dir, folder)
            with open(os.path.join(base, 'backup.json'), encoding='utf-8') as f:
                meta = json.load(f)
            before_rec = _read(os.path.join(base, meta['files']['record']['backup']))
            before_comp = _read(os.path.join(base, meta['files']['companion']['backup']))
            if before_rec is None or before_comp is None:
                return {'outcome': 'undo-unavailable', 'message': 'The backup is incomplete.'}
            _replace_whole(t.record_path, before_rec)
            _replace_whole(t.companion_path, before_comp)
            meta['undone_by_her'] = True
            _replace_whole(os.path.join(base, 'backup.json'), json.dumps(meta, indent=1, ensure_ascii=False))
            # The record no longer holds that accept: it is undone, by her, so it is dismissed at once.
            t.state['vol']['undone'] = core.undone_cids(t.state['store'], parts.read_record(before_rec))
            if meta['cid'] in t.state['vol']['undone']:
                t.acknowledge_undone([meta['cid']])
            restored, skipped = 0, 0
            if t.state['store']['copy'] is None:
                t.look()
                for g in meta.get('changes', []):
                    r = t.change(dict(g, id=f"{g['id']}-undo-{meta['cid']}"))
                    if r.outcome == 'none':
                        restored += 1
                    else:
                        skipped += 1
            t.look()
            self.last = ('undo-done', None)
            msg = f"Undone: both files are as they were before version {meta['version']}."
            if restored:
                msg += f' Its {restored} change{"s" if restored != 1 else ""} are back in the changed copy.'
            if skipped:
                msg += f' {skipped} could not be put back.'
            return {'outcome': 'undo-done', 'message': msg}

    # ------------------------------------------------------------ what the UI draws
    def profile_view(self):
        with self.lock:
            p = self.paths(self.mode)
            base = {'mode': self.mode, 'paths': p, 'live_paths': {'record': self.live_record, 'companion': self.live_companion}}
            if self.tool is None:
                return dict(base, open=False, error=self.error)
            t = self.tool
            r = t.look()
            rec_text, comp_text = t.read_record(), t.read_companion()
            base.update(open=True, told=t.told, outcome=r.outcome, last=self.last and {
                'outcome': self.last[0], 'message': message(*self.last)})
            base['files'] = {'record': {'path': t.record_path, 'sha256': _sha(rec_text)},
                             'companion': {'path': t.companion_path, 'sha256': _sha(comp_text), 'absent': comp_text is None}}
            if r.outcome == 'unreadable':
                return dict(base, unreadable=_jsonable(r.detail), message=message('unreadable', r.detail))
            pic = t.picture
            if pic is None:            # held: an accept being completed
                return dict(base, held=True, message=message('held'))
            rec = parts.read_record(rec_text)
            base['version'] = rec.version
            base['updated'] = rec.updated
            orig_lines = set(rec.lines)
            pic_lines = {tuple(x) for x in pic['lines']}
            entries = []
            for i, e in pic['entries'].items():
                node = {'id': i, 'name': e['name'], 'kind': e['kind'], 'parent': e['parent'], 'tier': e.get('tier'),
                        'new': bool(e.get('new')), 'prefix': e.get('prefix')}
                if i in rec.entries:
                    src = parts.entry_source(rec_text, i)
                    if src:
                        node['yaml'] = {'line': src[0], 'text': src[1]}
                        node['fields'] = parts.item_fields(src[1])
                    o = rec.entries[i]
                    node['was'] = {'parent': o.parent, 'name': o.name}
                    cs = parts.companion_source(comp_text, i)
                    if cs:
                        node['companion'] = {'line': cs[0], 'text': cs[1]}
                entries.append(node)
            lines = [{'from': a, 'to': b, 'state': 'kept' if (a, b) in orig_lines else 'drawn'} for a, b in sorted(pic_lines)]
            lines += [{'from': a, 'to': b, 'state': 'removed'} for a, b in sorted(orig_lines - pic_lines)]
            copy = t.copy
            changes = []
            names = {x['id']: x['name'] for x in entries}
            if copy:
                for c in copy['changes']:
                    changes.append(dict(c, text=describe(c, names, rec), bad=c['id'] in pic['bad']))
            base.update(
                entries=entries, lines=lines, anti_interests=pic['anti_interests'], not_drawn=pic['not_drawn'],
                tiers=_tiers(rec_text),
                copy=copy and {'cid': copy['cid'], 'rev': copy['rev'], 'changes': changes},
                stamp=t.state['vol']['seen'],
                undone=core.undone_details(t.state),
                warnings=t.state['vol'].get('warnings') or [],
                accept_pending=t.state['store']['accept'] is not None,
                undo=self.undo_candidate(),
                changelog=rec.changelog[:8],
            )
            return _jsonable(base)

    def taxonomy(self, which):
        if which == 'thinkers':
            return thinkers.read(self.thinkers_path)
        if which == 'products':
            return products.read(*self.products_paths)
        raise KeyError(which)

    def taxonomies(self):
        out = [{'id': 'profile', 'title': 'Interest profile', 'editable': True, 'path': self.live_record,
                'available': os.path.exists(self.live_record)},
               {'id': 'products', 'title': 'Knowledge products', 'editable': False, 'path': self.products_paths[0],
                'available': os.path.exists(self.products_paths[0])},
               {'id': 'thinkers', 'title': 'Thinkers', 'editable': False, 'path': self.thinkers_path,
                'available': os.path.exists(self.thinkers_path)}]
        return out


def _tiers(rec_text):
    """The `tiers:` block's descriptions, for the legend."""
    out, on = {}, False
    for raw in rec_text.split('\n'):
        if raw.startswith('tiers:'):
            on = True
            continue
        if on:
            if raw and not raw.startswith(' '):
                break
            m = raw.strip().split(':', 1)
            if len(m) == 2 and raw.startswith('  ') and not raw.startswith('   '):
                out[m[0].strip()] = parts.value(m[1])
    return out


def describe(c, names, rec):
    k = c['kind']
    nm = lambda i: f'{i if not core.is_key(i) else "new"} “{names.get(i, i)}”'  # noqa: E731
    if k == 'move':
        frm = rec.entries[c['entry']].parent if c['entry'] in rec.entries else '?'
        return f'Move {nm(c["entry"])} from {frm} to {c["to"]}'
    if k == 'rename':
        old = rec.entries[c['entry']].name if c['entry'] in rec.entries else None
        return f'Rename {c["entry"] if not core.is_key(c["entry"]) else "the new entry"}' + \
            (f' “{old}”' if old else '') + f' to “{c["name"]}”'
    if k == 'addNode':
        return f'Add node “{c["name"]}” under {c["to"] if not core.is_key(c["to"]) else names.get(c["to"], "a new domain")} (its id is given at accept)'
    if k == 'addDomain':
        return f'Add domain {c["to"]} “{c["name"]}”'
    if k == 'draw':
        return f'Draw a line {c["entry"]} → {c["to"]}'
    if k == 'unlink':
        return f'Remove the line {c["entry"]} → {c["to"]}'
    return k


def message(outcome, detail=None):
    base = TOLD.get(outcome, outcome)
    if outcome in ('unreadable', 'record-unreadable', 'companion-unreadable') and detail:
        part, line, why = (list(detail) + [None, None, None])[:3]
        return f'{base}: line {line}: {why}.' if line else f'{base}: {why}.'
    if outcome in ('bad-name', 'refusedVersion') and detail:
        return f'{base}: {detail}.'
    if outcome in ('refusedBlock', 'partial') and detail:
        return f'{base}: {", ".join(map(str, detail))}.'
    if outcome == 'stands-on' and detail:
        return f'{base}: {len(detail)} change{"s" if len(detail) != 1 else ""} would go with it.'
    if outcome == 'refusedBad' and detail:
        return f'{base} ({len(detail)} change{"s" if len(detail) != 1 else ""}).'
    return base


def _diff(a, b, name):
    a = a or ''
    b = b or ''
    return ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), f'{name} (now)', f'{name} (after accept)', n=2))


def _jsonable(x):
    if isinstance(x, tuple):
        return [_jsonable(v) for v in x]
    if isinstance(x, list):
        return [_jsonable(v) for v in x]
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, set):
        return sorted(_jsonable(v) for v in x)
    return x
