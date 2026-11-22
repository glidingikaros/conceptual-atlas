"""A loopback-only HTTP server for the Taxonomy Visualiser: the page in web/, and a small JSON API
over the session.  Standard library only; it runs in the foreground and stops with Ctrl-C.

Every POST must carry `Content-Type: application/json` and the header `X-TV: 1`, and every
request a Host of this loopback address, so no other web page open in the browser can drive it.
"""
import json
import mimetypes
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web')
ID = re.compile(r'^[A-Za-z0-9+._:-]{1,64}$')
KINDS = ('move', 'rename', 'addNode', 'addDomain', 'draw', 'unlink')


class Handler(BaseHTTPRequestHandler):
    session = None
    server_version = 'TaxonomyVisualiser/1'

    def log_message(self, fmt, *args):            # quiet; errors still reach stderr through send_error
        pass

    # ------------------------------------------------------------ plumbing
    def _host_ok(self):
        host = (self.headers.get('Host') or '').split(':')[0]
        return host in ('127.0.0.1', 'localhost', '[::1]')

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > 1_000_000:
            raise ValueError('request too large')
        raw = self.rfile.read(n) if n else b'{}'
        return json.loads(raw.decode('utf-8') or '{}')

    def _static(self, path):
        name = 'index.html' if path in ('/', '') else path.lstrip('/')
        full = os.path.realpath(os.path.join(WEB, name))
        if not full.startswith(os.path.realpath(WEB) + os.sep) or not os.path.isfile(full):
            return self._json({'error': 'not found'}, 404)
        with open(full, 'rb') as f:
            body = f.read()
        ctype = mimetypes.guess_type(full)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype in ('application/javascript',):
            ctype += '; charset=utf-8'
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ------------------------------------------------------------ routes
    def do_GET(self):
        if not self._host_ok():
            return self._json({'error': 'bad host'}, 403)
        path = urlparse(self.path).path
        s = self.session
        try:
            if path == '/api/ping':
                return self._json({'app': 'taxonomy-visualiser', 'mode': s.mode})
            if path == '/api/taxonomies':
                return self._json({'taxonomies': s.taxonomies()})
            if path == '/api/profile':
                return self._json(s.profile_view())
            if path == '/api/profile/preview':
                return self._json(s.preview())
            m = re.match(r'^/api/taxonomy/(thinkers|products)$', path)
            if m:
                try:
                    return self._json(s.taxonomy(m.group(1)))
                except FileNotFoundError as e:
                    return self._json({'error': f'{e.filename} does not exist'}, 404)
            if path.startswith('/api/'):
                return self._json({'error': 'not found'}, 404)
            return self._static(path)
        except Exception as e:                    # noqa: BLE001  the page shows it; the server stays up
            return self._json({'error': f'{type(e).__name__}: {e}'}, 500)

    def do_POST(self):
        if not self._host_ok():
            return self._json({'error': 'bad host'}, 403)
        if self.headers.get('X-TV') != '1' or not (self.headers.get('Content-Type') or '').startswith('application/json'):
            return self._json({'error': 'refused: not from the app'}, 403)
        path = urlparse(self.path).path
        s = self.session
        try:
            b = self._body()
            if path == '/api/profile/change':
                g = {k: b.get(k) for k in ('id', 'kind', 'entry', 'to', 'name')}
                if g['kind'] not in KINDS or not isinstance(g['id'], str) or not ID.match(g['id']):
                    return self._json({'error': 'bad change'}, 400)
                for k in ('entry', 'to'):
                    if g[k] is not None and (not isinstance(g[k], str) or not ID.match(g[k])):
                        return self._json({'error': f'bad {k}'}, 400)
                if g['name'] is not None and not isinstance(g['name'], str):
                    return self._json({'error': 'bad name'}, 400)
                if isinstance(g['name'], str):
                    g['name'] = g['name'].strip()
                return self._json(s.act('change', g=g))
            if path == '/api/profile/take-back':
                return self._json(s.act('take_back', cid=b.get('cid'), confirm=bool(b.get('confirm'))))
            if path == '/api/profile/throw-away':
                return self._json(s.act('throw_away'))
            if path == '/api/profile/accept':
                return self._json(s.act('accept', stamp=b.get('stamp')))
            if path == '/api/profile/dismiss-undone':
                return self._json(s.act('dismiss', cids=b.get('cids')))
            if path == '/api/profile/undo-accept':
                return self._json(s.undo_accept(b.get('folder')))
            if path == '/api/mode':
                mode = b.get('mode')
                if mode not in ('sandbox', 'live'):
                    return self._json({'error': 'bad mode'}, 400)
                s.open(mode)
                return self._json({'mode': s.mode, 'error': s.error})
            if path == '/api/sandbox/reset':
                s.reset_sandbox()
                return self._json({'mode': s.mode, 'error': s.error})
            return self._json({'error': 'not found'}, 404)
        except Exception as e:                    # noqa: BLE001
            return self._json({'error': f'{type(e).__name__}: {e}'}, 500)


def make_server(session, host='127.0.0.1', port=0):
    handler = type('BoundHandler', (Handler,), {'session': session})
    httpd = ThreadingHTTPServer((host, port), handler)
    httpd.daemon_threads = True
    return httpd
