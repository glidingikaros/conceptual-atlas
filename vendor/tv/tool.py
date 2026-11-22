"""The shell around the pure core: real files, the tool's store, the clock, and one instance.

Copied from taxonomy-visualiser-changed-copy-rev4/impl/tool.py and patched for the Mac v1 draft
(20 Nov 2026): the lock is released when the start fails (a record that cannot be read, a store
that cannot be loaded); the companion is read only when an accept needs it and may be absent;
each part is copied to a backup folder before an accept first replaces it; she can dismiss
undone accepts and preview an accept.

The store is one JSON file, written whole by writing a temporary file and renaming it over the
old one; each part of the profile is replaced the same way (the file system's whole-file rename
is the assumption X-File-system-1).  Nothing changes two files together.  One instance runs at a
time (C-One-instance-1): a lock file held for the life of the Tool.

Faults, for the API tests only: `faults` may name a store that refuses writes, a part that
refuses writes, kill points, and hooks (a test fixture's outside edit, run once right after a
named step).  A kill point 'before:<Step>' or 'after:<Step>' raises Killed
just before or just after that step's write; 'mid:record' and 'mid:companion' leave the
temporary file written and the rename not done.  A killed Tool is abandoned like a crashed
process; opening a new Tool on the same paths is the next start.
"""
import errno
import fcntl
import json
import os
from datetime import date, datetime

from . import core
from .parts import fingerprint


class Killed(Exception):
    """The process ended at a kill point (a crash)."""


class AlreadyRunning(Exception):
    """Another instance of the tool holds the store."""


class Faults:
    def __init__(self, store_full=False, record_locked=False, companion_locked=False, kill=(), hooks=None,
                 record_full=False):
        self.store_full, self.record_locked, self.companion_locked = store_full, record_locked, companion_locked
        self.record_full = record_full
        self.kill = set(kill)
        self.hooks = dict(hooks or {})    # step name -> fn(tool), run once, right after that step


def _replace_whole(path, text, kill_mid=False):
    tmp = path + '.tmp-taxonomy-visualiser'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    if kill_mid:
        raise Killed('mid-write of ' + os.path.basename(path))
    os.replace(tmp, path)


class Tool:
    def __init__(self, store_path, record_path, companion_path, clock=None, faults=None, backup_dir=None):
        self.store_path, self.record_path, self.companion_path = store_path, record_path, companion_path
        self.backup_dir = backup_dir      # where each part is copied before an accept first replaces it
        self.clock = clock or (lambda: date.today().isoformat())
        self.faults = faults or Faults()
        self.state = None
        self.last = None              # the last Result
        self.writes = []              # every write performed: (kind, path, step), for the tests
        self.attempts = []            # every write attempted, refused ones included: (kind, step)
        self._lock = None

    # ------------------------------------------------------------ files
    def read_record(self):
        with open(self.record_path, encoding='utf-8') as f:
            return f.read()

    def read_companion(self):
        """The companion's text, or None when the file is absent (read only when needed)."""
        try:
            with open(self.companion_path, encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return None

    def _load_store(self):
        if not os.path.exists(self.store_path):
            return core.new_state()['store']
        with open(self.store_path, encoding='utf-8') as f:
            return core.upgrade_store(json.load(f))

    def _backup(self, kind, text):
        """Before an accept first replaces a part, its current content is copied to
        <backup_dir>/<day>-v<version>-copy<cid>/, with what is about to be written beside it."""
        a = (self.state or {}).get('store', {}).get('accept')
        if not self.backup_dir or a is None:
            return
        line = a['line']
        folder = os.path.join(self.backup_dir, f"{line['date']}-v{line['version']}-copy{line['cid']}")
        path = self.record_path if kind == 'record' else self.companion_path
        name = os.path.basename(path)
        dest = os.path.join(folder, name)
        if os.path.exists(dest):
            return
        os.makedirs(folder, exist_ok=True)
        try:
            with open(path, encoding='utf-8') as f:
                before = f.read()
        except FileNotFoundError:
            before = None
        if before is not None:
            _replace_whole(dest, before)
        meta_path = os.path.join(folder, 'backup.json')
        meta = {}
        if os.path.exists(meta_path):
            with open(meta_path, encoding='utf-8') as f:
                meta = json.load(f)
        meta.setdefault('cid', line['cid'])
        meta.setdefault('version', line['version'])
        meta.setdefault('date', line['date'])
        meta.setdefault('change', line['change'])
        meta.setdefault('changes', (self.state['store'].get('copy') or {}).get('changes', []))
        meta.setdefault('files', {})
        meta['files'][kind] = {'path': path, 'backup': name, 'sha256_before': fingerprint(before) if before is not None else None,
                               'sha256_written': fingerprint(text), 'saved_at': datetime.now().isoformat(timespec='seconds')}
        _replace_whole(meta_path, json.dumps(meta, indent=1, ensure_ascii=False))

    def _write(self, w, step):
        kind = w[0]
        self.attempts.append((kind, step))
        if f'before:{step}' in self.faults.kill:
            raise Killed(f'before {step}')
        if kind == 'store':
            if self.faults.store_full:
                raise OSError(errno.ENOSPC, 'No space left on device (simulated)')
            _replace_whole(self.store_path, json.dumps(self.state_after['store'], indent=1, sort_keys=True))
            self.writes.append(('store', self.store_path, step))
        else:
            path = self.record_path if kind == 'record' else self.companion_path
            if (kind == 'record' and self.faults.record_locked) or (kind == 'companion' and self.faults.companion_locked):
                raise PermissionError(errno.EACCES, f'{os.path.basename(path)} is not writable (simulated)')
            if kind == 'record' and self.faults.record_full:
                raise OSError(errno.ENOSPC, 'No space left on device (simulated)')
            if os.path.exists(path) and not os.access(path, os.W_OK):   # a rename would replace a read-only file
                raise PermissionError(errno.EACCES, f'{os.path.basename(path)} is not writable')
            self._backup(kind, w[1])
            _replace_whole(path, w[1], kill_mid=f'mid:{kind}' in self.faults.kill)
            self.writes.append((kind, path, step))
        if f'after:{step}' in self.faults.kill:
            raise Killed(f'after {step}')

    def _perform(self, r):
        """Perform a Result's writes; a refused write switches to its fail Result."""
        while True:
            self.state_after = r.state
            try:
                for w in r.writes:
                    self._write(w, r.step)
            except Killed:
                raise
            except OSError as e:
                if r.fail is None:
                    raise
                r = r.fail
                r.detail = r.detail if r.detail is not None else str(e)
                continue
            self.state = r.state
            self.last = r
            hook = self.faults.hooks.pop(r.step, None)
            if hook is not None:
                hook(self)
            return r

    # ------------------------------------------------------------ the life of the tool
    def open(self):
        """The tool's start: F9, then the accept steps it resumes."""
        lock_path = self.store_path + '.lock'
        self._lock = open(lock_path, 'a+')
        try:
            fcntl.flock(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self._lock.close()
            self._lock = None
            raise AlreadyRunning(lock_path)
        try:
            st = core.new_state()
            st['store'] = self._load_store()
            self.state = st
            r = self._perform(core.start(st, self.read_record()))
            self.run_steps()
        except BaseException:
            self.close()              # bug fix (v1): a failed start no longer keeps the lock
            raise
        return r

    def close(self):
        if self._lock is not None:
            fcntl.flock(self._lock, fcntl.LOCK_UN)
            self._lock.close()
            self._lock = None

    def run_steps(self):
        """Take every accept step that is due, in order; return the last Result."""
        last = None
        while core.step_due(self.state):
            r = core.step(self.state, self.read_record(), self.read_companion, self.clock())
            if r is None:
                return last
            last = self._perform(r)
        return last

    # ------------------------------------------------------------ her actions
    def look(self):
        return self._perform(core.look(self.state, self.read_record()))

    def change(self, g):
        return self._perform(core.change(self.state, self.read_record(), g))

    def take_back(self, cid, confirm=False):
        return self._perform(core.take_back(self.state, self.read_record(), cid, confirm))

    def throw_away(self):
        return self._perform(core.throw_away(self.state, self.read_record()))

    def accept(self, stamp='shown'):
        """She presses accept on the picture she is shown; `stamp` overrides it in tests."""
        if stamp == 'shown':
            stamp = self.state['vol']['seen']
        r = self._perform(core.accept(self.state, self.read_record(), self.read_companion(), stamp, self.clock()))
        last = self.run_steps()
        return last or r

    def acknowledge_undone(self, cids=None):
        return self._perform(core.acknowledge_undone(self.state, cids))

    def preview(self):
        return core.preview(self.state, self.read_record(), self.read_companion(), self.clock())

    # ------------------------------------------------------------ what she sees
    @property
    def told(self):
        return self.state['vol']['told']

    @property
    def picture(self):
        return self.state['vol']['picture']

    @property
    def copy(self):
        return self.state['store']['copy']

    @property
    def undone(self):
        return self.state['vol']['undone']
