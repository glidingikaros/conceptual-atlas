"""End-to-end smoke check of the running app: the real HTTP server on an OS-assigned port, over
temporary copies of her profile (never the real files), driven the way the page drives it."""
import json
import os
import shutil
import threading
import unittest
import urllib.error
import urllib.request

from _support import DAY, TimedCase, sha, text
from tv import parts, products, session, thinkers
from tv.server import make_server

REAL_REC = os.path.expanduser('~/kb/profile/interests.yaml')
REAL_COMP = os.path.expanduser('~/kb/profile/interests-taxonomy.md')
FIXTURE = not (os.path.exists(REAL_REC) and os.path.exists(REAL_COMP))


class Smoke(TimedCase):
    def setUp(self):
        super().setUp()
        self.rec = os.path.join(self.tmp, 'interests.yaml')
        self.comp = os.path.join(self.tmp, 'interests-taxonomy.md')
        if FIXTURE:
            import fixture
            fixture_dir = self.subdir('fx')
            r, c, _x, _s = fixture.make(fixture_dir)
            shutil.copyfile(r, self.rec)
            shutil.copyfile(c, self.comp)
        else:
            self.real = (sha(REAL_REC), sha(REAL_COMP))
            shutil.copyfile(REAL_REC, self.rec)
            shutil.copyfile(REAL_COMP, self.comp)
        self.live0 = text(self.rec)
        self.s = session.Session('sandbox', data_dir=os.path.join(self.tmp, 'data'), live_record=self.rec,
                                 live_companion=self.comp, clock=lambda: DAY)
        self.httpd = make_server(self.s, '127.0.0.1', 0)
        self.base = f'http://127.0.0.1:{self.httpd.server_address[1]}'
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)
        self.s.close()
        if not FIXTURE:
            self.assertEqual((sha(REAL_REC), sha(REAL_COMP)), self.real, 'the real files are untouched')
        super().tearDown()

    def get(self, path, raw=False):
        with urllib.request.urlopen(self.base + path, timeout=10) as r:
            body = r.read()
            return (r.status, r.headers.get('Content-Type'), body) if raw else json.loads(body)

    def post(self, path, body, headers=None):
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode(), method='POST',
                                     headers=headers if headers is not None else {'Content-Type': 'application/json', 'X-TV': '1'})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_every_view_loads_and_an_edit_is_saved_on_the_copy(self):
        st, ctype, body = self.get('/', raw=True)
        self.assertEqual(st, 200)
        self.assertIn('text/html', ctype)
        self.assertIn(b'Taxonomy Visualiser', body)
        for asset in ('/app.js', '/app.css'):
            self.assertEqual(self.get(asset, raw=True)[0], 200)
        self.assertEqual(self.get('/api/ping')['app'], 'taxonomy-visualiser')
        tax = self.get('/api/taxonomies')['taxonomies']
        self.assertEqual([t['id'] for t in tax], ['profile', 'products', 'thinkers'])

        v = self.get('/api/profile')
        self.assertEqual((v['open'], v['mode']), (True, 'sandbox'))
        self.assertTrue(v['paths']['record'].startswith(os.path.join(self.tmp, 'data', 'sandbox')))
        n0 = len(v['entries'])
        dom = next(e['id'] for e in v['entries'] if e['kind'] == 'domain')
        node = next(e['id'] for e in v['entries'] if e['kind'] == 'node' and e['parent'] != dom)

        if os.path.exists(thinkers.DEFAULT):
            t = self.get('/api/taxonomy/thinkers')
            self.assertEqual(len([d for d in t['dimensions'] if d['section']]), 8)
        if os.path.exists(products.EXTRACTION):
            p = self.get('/api/taxonomy/products')
            self.assertEqual(sum(1 for x in p['nodes'] if x['kind'] == 'domain'), 120)

        # an edit: two nodes under one domain, a move, then preview and accept
        for n, g in enumerate([{'kind': 'addNode', 'entry': '+a', 'to': dom, 'name': 'Smoke one'},
                               {'kind': 'addNode', 'entry': '+b', 'to': dom, 'name': 'Smoke two'},
                               {'kind': 'move', 'entry': node, 'to': dom}]):
            st, r = self.post('/api/profile/change', dict(g, id=f'smoke{n}'))
            self.assertEqual((st, r['outcome']), (200, 'none'), r)
        st, r = self.post('/api/profile/change', {'id': 'smoke0', 'kind': 'addNode', 'entry': '+a', 'to': dom, 'name': 'Smoke one'})
        self.assertEqual(r['outcome'], 'repeat', 'a gesture delivered twice is held once')
        v = self.get('/api/profile')
        self.assertEqual(len(v['copy']['changes']), 3)
        self.assertEqual(len(v['entries']), n0 + 2)
        pv = self.get('/api/profile/preview')
        self.assertEqual(pv['outcome'], 'none', pv)
        self.assertEqual(len(set(pv['ids'].values())), 2)
        self.assertIn('Smoke one', pv['diff']['record'])
        self.assertIn('Smoke two', pv['diff']['companion'])
        sb = v['paths']['record']
        before = text(sb)
        st, r = self.post('/api/profile/accept', {'stamp': pv['stamp']})
        self.assertEqual(r['outcome'], 'accepted', r)
        after = parts.read_record(text(sb))
        for i in pv['ids'].values():
            self.assertIn(i, after.entries)
        self.assertEqual(after.entries[node].parent, dom)
        self.assertNotEqual(text(sb), before)
        self.assertEqual(text(self.rec), self.live0, 'the live copy is untouched in sandbox mode')
        v = self.get('/api/profile')
        self.assertIsNone(v['copy'])
        self.assertIsNotNone(v['undo'])

    def test_a_stale_stamp_is_refused_and_the_picture_redrawn(self):
        v = self.get('/api/profile')
        node = next(e for e in v['entries'] if e['kind'] == 'node')
        self.post('/api/profile/change', {'id': 'x1', 'kind': 'rename', 'entry': node['id'], 'name': 'Renamed by smoke'})
        st, r = self.post('/api/profile/accept', {'stamp': ['0' * 64, 1]})
        self.assertEqual(r['outcome'], 'stale')

    def test_requests_not_from_the_page_are_refused(self):
        st, r = self.post('/api/profile/throw-away', {}, headers={'Content-Type': 'text/plain'})
        self.assertEqual(st, 403)
        req = urllib.request.Request(self.base + '/api/profile', headers={'Host': 'evil.example:80'})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req, timeout=10)
        self.assertEqual(cm.exception.code, 403)
        st, r = self.post('/api/profile/change', {'id': 'bad id with spaces', 'kind': 'move'})
        self.assertEqual(st, 400)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(self.base + '/../../etc/passwd', timeout=10)
        self.assertEqual(cm.exception.code, 404)

    def test_mode_switch_and_sandbox_reset(self):
        st, r = self.post('/api/mode', {'mode': 'live'})
        self.assertEqual(r['mode'], 'live')
        v = self.get('/api/profile')
        self.assertEqual(v['paths']['record'], self.rec)
        st, r = self.post('/api/mode', {'mode': 'sandbox'})
        self.assertEqual(r['mode'], 'sandbox')
        st, r = self.post('/api/sandbox/reset', {})
        self.assertEqual((st, r['mode']), (200, 'sandbox'))


if __name__ == '__main__':
    unittest.main()
