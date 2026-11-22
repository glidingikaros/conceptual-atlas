"""Shared test plumbing: import paths, a per-test deadline, temporary folders removed after each test."""
import hashlib
import os
import shutil
import signal
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.normpath(os.path.join(HERE, '..', '..', 'vendor'))
for p in (VENDOR, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

PER_TEST_SECONDS = int(os.environ.get('TV_TEST_SECONDS', '180'))
DAY = '2026-11-20'


class Deadline(BaseException):
    """A test ran past its deadline (not an OSError, so the shell cannot take it for a refused write)."""


def _too_long(signum, frame):
    raise Deadline(f'the test ran past its {PER_TEST_SECONDS} s deadline')


class TimedCase(unittest.TestCase):
    """Each test gets a wall-clock deadline and its own temporary folder, removed afterwards."""

    def setUp(self):
        self._old = signal.signal(signal.SIGALRM, _too_long)
        signal.alarm(PER_TEST_SECONDS)
        self.tmp = tempfile.mkdtemp(prefix='tv-v1-test-')

    def tearDown(self):
        signal.alarm(0)
        signal.signal(signal.SIGALRM, self._old)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def subdir(self, name):
        d = tempfile.mkdtemp(prefix=name + '-', dir=self.tmp)
        return d


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def text(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def put(path, t):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(t)
