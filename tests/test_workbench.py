"""Workbench tests: Editor+Git Theory Pack live-reload + lints, and live interests v2.0 sandbox round-trip."""
import json
import shutil
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

from engine.workbench.server import WorkbenchApp, make_server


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
        self.assertGreater(len(wb['lints']), 0)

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


if __name__ == '__main__':
    unittest.main()
