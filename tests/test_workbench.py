"""Workbench tests: Editor+Git Theory Pack live-reload + lints, and live interests v2.0 sandbox round-trip."""
import http.client
import json
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from engine.ir import ROOT
from engine.workbench.server import WorkbenchApp, make_server

sys.path.insert(0, str(ROOT / 'vendor'))
from tv import session as tv_session  # noqa: E402

HAS_LIVE_INTERESTS = Path(tv_session.LIVE_RECORD).exists() and Path(tv_session.LIVE_COMPANION).exists()


class TestWorkbenchServerAndInterestsV2(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='ca-srv-test-'))
        self.app = WorkbenchApp(mode='sandbox', data_dir=self.tmp / 'data')
        self.srv = make_server(self.app, '127.0.0.1', 0)
        self.port = self.srv.server_address[1]
        self.th = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.th.start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.app.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _get(self, path):
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}{path}') as r:
            return r.status, r.read().decode('utf-8')

    def _post(self, path, payload):
        req = urllib.request.Request(
            f'http://127.0.0.1:{self.port}{path}',
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json', 'X-CA': '1'},
            method='POST',
        )
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode('utf-8'))

    def test_theory_pack_editor_git_workbench_and_lints(self):
        st, html_freud = self._get('/c/freud')
        self.assertEqual(st, 200)
        self.assertIn('Freudian Psychoanalysis', html_freud)
        self.assertIn('window.__CA_WORKBENCH__', html_freud)

        st, body = self._get('/api/corpus/freud')
        self.assertEqual(st, 200)
        data = json.loads(body)
        wb = data['workbench']
        self.assertEqual(wb['adapter'], 'theory_editor_git')
        self.assertEqual(wb['errors'], [])
        self.assertEqual(wb['lints'], [])

    @unittest.skipUnless(HAS_LIVE_INTERESTS, 'private ~/kb/profile/interests.yaml not present')
    def test_interests_v2_sandbox_roundtrip(self):
        st, body = self._get('/api/corpus/interest-profile')
        self.assertEqual(st, 200)
        data = json.loads(body)
        self.assertEqual(data['workbench']['mode'], 'sandbox')
        self.assertTrue(data['workbench']['editable'])

        # Move a node + draw a line -> preview -> accept -> undo
        _, r = self._post('/api/corpus/interest-profile/change', {'id': 'wb1', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'})
        self.assertEqual(r['outcome'], 'none', r)
        _, r = self._post('/api/corpus/interest-profile/change', {'id': 'wb2', 'kind': 'draw', 'entry': 'CRAFT.5', 'to': 'TL.4'})
        self.assertEqual(r['outcome'], 'none', r)

        _, prev_txt = self._get('/api/corpus/interest-profile/preview')
        prev = json.loads(prev_txt)
        self.assertEqual(prev['outcome'], 'none', prev)
        self.assertIn('record', prev['diffs'])
        self.assertIn('companion', prev['diffs'])

        _, acc = self._post('/api/corpus/interest-profile/accept', {'stamp': prev['stamp']})
        self.assertEqual(acc['outcome'], 'accepted', acc)

        _, after_txt = self._get('/api/corpus/interest-profile')
        after = json.loads(after_txt)
        self.assertIsNotNone(after['workbench']['undo'])
        _, undo = self._post('/api/corpus/interest-profile/undo-accept', {'folder': after['workbench']['undo']['folder']})
        self.assertEqual(undo['outcome'], 'undo-done', undo)

    @unittest.skipUnless(HAS_LIVE_INTERESTS, 'private ~/kb/profile/interests.yaml not present')
    def test_interests_all_six_ops_and_reload(self):
        # Stage all 6 tv operations in sandbox: rename, move, addNode, addDomain, draw, unlink
        for payload in (
            {'id': 'op1', 'kind': 'rename', 'entry': 'ST.2', 'name': 'Institutional force (sandbox)'},
            {'id': 'op2', 'kind': 'move', 'entry': 'ST.3', 'to': 'PL'},
            {'id': 'op3', 'kind': 'addNode', 'entry': '+n1', 'to': 'PL', 'name': 'Sandbox verification node'},
            {'id': 'op4', 'kind': 'addDomain', 'entry': '+d1', 'to': 'SBX', 'name': 'Sandbox Domain'},
            {'id': 'op5', 'kind': 'draw', 'entry': 'CRAFT.5', 'to': 'TL.4'},
            {'id': 'op6', 'kind': 'unlink', 'entry': 'ISP.2', 'to': 'HUM.2'},
        ):
            _, r = self._post('/api/corpus/interest-profile/change', payload)
            self.assertEqual(r['outcome'], 'none', (payload, r))

        _, prev_txt = self._get('/api/corpus/interest-profile/preview')
        prev = json.loads(prev_txt)
        self.assertEqual(prev['outcome'], 'none', prev)
        self.assertIn('SBX', prev['diffs']['record'])

        _, acc = self._post('/api/corpus/interest-profile/accept', {'stamp': prev['stamp']})
        self.assertEqual(acc['outcome'], 'accepted', acc)

        _, rel = self._post('/api/corpus/thinkers/reload', {})
        self.assertEqual(rel['outcome'], 'reloaded')

    def test_security_guards_and_error_codes(self):
        # 1. Favicon returns 204 with security headers
        conn = http.client.HTTPConnection('127.0.0.1', self.port)
        conn.request('GET', '/favicon.ico')
        res = conn.getresponse()
        res.read()
        self.assertEqual(res.status, 204)
        self.assertEqual(res.getheader('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(res.getheader('Cross-Origin-Resource-Policy'), 'same-origin')

        # 2. Non-loopback Host header rejected with 403
        conn.request('GET', '/api/corpora', headers={'Host': 'evil.example.com'})
        res = conn.getresponse()
        res.read()
        self.assertEqual(res.status, 403)

        # 3. POST without X-CA rejected with 403
        conn.request('POST', '/api/corpus/freud/reload', body=b'{}', headers={'Content-Type': 'application/json'})
        res = conn.getresponse()
        res.read()
        self.assertEqual(res.status, 403)

        # 4. POST with cross-origin Origin rejected with 403
        conn.request('POST', '/api/corpus/freud/reload', body=b'{}', headers={
            'Content-Type': 'application/json', 'X-CA': '1', 'Origin': 'https://evil.example.com',
        })
        res = conn.getresponse()
        res.read()
        self.assertEqual(res.status, 403)

        # 5. Malformed JSON returns 400 (not 500)
        conn.request('POST', '/api/corpus/freud/reload', body=b'{bad json', headers={
            'Content-Type': 'application/json', 'X-CA': '1',
        })
        res = conn.getresponse()
        res.read()
        self.assertEqual(res.status, 400)

        # 6. Unknown corpus returns 404 everywhere
        for path in ('/c/does-not-exist', '/api/corpus/does-not-exist', '/api/corpus/does-not-exist/preview'):
            conn.request('GET', path)
            res = conn.getresponse()
            res.read()
            self.assertEqual(res.status, 404, path)
        conn.request('POST', '/api/corpus/does-not-exist/reload', body=b'{}', headers={
            'Content-Type': 'application/json', 'X-CA': '1',
        })
        res = conn.getresponse()
        res.read()
        self.assertEqual(res.status, 404)
        conn.close()


if __name__ == '__main__':
    unittest.main()
