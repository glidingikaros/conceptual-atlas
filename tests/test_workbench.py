"""Phase 2 Workbench tests: TheoryPackStore changed-copy lifecycle, live interests v2.0 sandbox, and HTTP server."""
import json
import shutil
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

from engine.ir import ROOT, validate_ir
from engine.theory_pack import compile_theory_pack
from engine.workbench.server import WorkbenchApp, make_server
from engine.workbench.theory_store import TheoryPackStore


class TestTheoryPackStore(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='ca-wb-test-'))
        self.pack_dir = self.tmp / 'freud'
        shutil.copytree(ROOT / 'corpora' / 'freud', self.pack_dir)
        self.store = TheoryPackStore(self.pack_dir, self.tmp / 'store')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_stage_cascade_take_back_preview_accept_and_undo(self):
        orig_ch5 = (self.pack_dir / '05-technique-culture.md').read_text(encoding='utf-8')
        # 1. Stage new entity + link standing on it + rename
        r1 = self.store.change({
            'id': 'c1', 'kind': 'add_entity', 'entry': 't-sublimation', 'title': 'Sublimation',
            'subtitle': 'Deflecting drive energy to cultural aims', 'subtheory': 'sub-technique',
            'loom_col': 'c2-theses', 'role': 'thesis', 'introduced': 1905,
            'chapter': '05-technique-culture.md', 'prose': 'Channeling libido toward art and science.',
        })
        self.assertEqual(r1['outcome'], 'none')
        r2 = self.store.change({'id': 'c2', 'kind': 'link', 'entry': 't-sublimation', 'rel': 'presupposes', 'to': 'm-trieb'})
        self.assertEqual(r2['outcome'], 'none')
        r3 = self.store.change({'id': 'c3', 'kind': 'rename', 'entry': 't-sublimation', 'title': 'Sublimation (Cultural Deflection)'})
        self.assertEqual(r3['outcome'], 'none')

        # Disk files must stay completely untouched until accept (Promise P5)
        self.assertEqual((self.pack_dir / '05-technique-culture.md').read_text(encoding='utf-8'), orig_ch5)

        # Taking back c1 without confirm must report what stands on it (c2, c3)
        tb = self.store.take_back('c1', confirm=False)
        self.assertEqual(tb['outcome'], 'stands-on')
        self.assertEqual(set(tb['detail']), {'c2', 'c3'})

        # Preview produces a clean unified diff and passes strict P3 + schema validation
        prev = self.store.preview()
        self.assertEqual(prev['outcome'], 'none')
        self.assertIn('05-technique-culture.md', prev['diffs'])
        self.assertIn('+id: t-sublimation', prev['diffs']['05-technique-culture.md'])

        # Accept writes atomically with backup and clears copy
        acc = self.store.accept(expected_fingerprint=prev['fingerprint'])
        self.assertEqual(acc['outcome'], 'accepted')
        self.assertIsNone(self.store.store['copy'])
        compiled = compile_theory_pack(self.pack_dir)
        self.assertEqual(validate_ir(compiled, strict_coverage=True, check_jsonschema=True), [])
        self.assertTrue(any(e['id'] == 't-sublimation' and e['title'] == 'Sublimation (Cultural Deflection)' for e in compiled['entities']))

        # Undo restores exact original bytes and puts staged changes back in changed copy
        cand = self.store.undo_candidate()
        self.assertIsNotNone(cand)
        und = self.store.undo_accept(cand['folder'])
        self.assertEqual(und['outcome'], 'undo-done')
        self.assertEqual((self.pack_dir / '05-technique-culture.md').read_text(encoding='utf-8'), orig_ch5)
        self.assertEqual(len(self.store.store['copy']['changes']), 3)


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

    def test_workbench_serves_pages_and_interests_v2_sandbox_roundtrip(self):
        # 1. HTML pages for Freud and Interest Profile render cleanly
        st, html_freud = self._get('/c/freud')
        self.assertEqual(st, 200)
        self.assertIn('Freudian Psychoanalysis', html_freud)
        self.assertIn('window.__CA_WORKBENCH__', html_freud)

        st, body = self._get('/api/corpus/interest-profile')
        self.assertEqual(st, 200)
        data = json.loads(body)
        self.assertEqual(data['workbench']['mode'], 'sandbox')
        self.assertTrue(data['workbench']['editable'])

        # 2. Live v2.0 sandbox round-trip: move a node + draw a line -> preview -> accept -> undo!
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
