"""Local Loopback Workbench Server for Conceptual Atlas.

Architecture (Mode A private bench -> Mode B published atlases):
  - Theory Packs (freud): authored in your text editor + git; Workbench recompiles live from disk,
    surfaces structural & epistemic compiler lints, and exports clean public static HTML.
  - Living Interest Profile (interest-profile): formalised vendor/tv Sandbox/Live atomic home writer.
  - Reference corpora (cognitive-feasibility-private, thinkers, knowledge-products): preview + export.
"""
import html as H
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from ..adapters.cognitive import compile_cognitive
from ..adapters.epistemic_verifier import compile_epistemic_verifier
from ..adapters.interests import compile_interests
from ..adapters.products import compile_products
from ..adapters.thinkers import compile_thinkers
from ..ir import CORE_REL_TYPES, ROOT, derive_capabilities, lint_theory_pack, validate_ir
from ..publish import KIT, REGISTRY, WEB, publish_one, substitute_template
from ..theory_pack import compile_theory_pack

sys.path.insert(0, str(ROOT / 'vendor'))
from tv.session import Session as TvSession  # noqa: E402

DATA_DIR = Path('~/Library/Application Support/Conceptual Atlas').expanduser()
THEORY_PACKS = {
    'freud': ROOT / 'corpora' / 'freud',
}
MAX_POST_BYTES = 1_048_576  # 1 MB body cap
_LOOPBACK_HOSTS = {'127.0.0.1', 'localhost', '[::1]', '::1'}


class UnknownCorpusError(KeyError):
    """Raised exclusively for unknown corpus slugs so internal KeyErrors never become 404s."""


def _is_loopback_host(host_header: str | None) -> bool:
    if not host_header:
        return True
    h = host_header.strip().lower()
    if h.startswith('['):
        bracket_end = h.find(']')
        if bracket_end == -1:
            return False
        hostname = h[:bracket_end + 1]
    else:
        hostname = h.split(':', 1)[0]
    return hostname in _LOOPBACK_HOSTS


def _is_loopback_origin(origin: str | None) -> bool:
    if not origin:
        return True
    u = urlparse(origin)
    if u.scheme not in ('http', 'https'):
        return False
    return (u.hostname or '').lower() in _LOOPBACK_HOSTS


def _fallback_interests_doc(message: str, paths: dict) -> dict:
    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': 'interest-profile',
            'title': 'Intellectual & Scientific Interests',
            'subtitle': message,
            'version': 'unavailable',
            'updated': '',
            'kind': 'taxonomy',
            'editable': False,
            'home': {'adapter': 'tv_interests', 'record_path': paths.get('record', ''), 'companion_path': paths.get('companion', '')},
            'sources': [],
            'plugins': [],
        },
        'kinds': {'domain': {'singular': 'Domain', 'plural': 'Domains', 'category': 'taxonomic'}},
        'relation_types': {'part_of': CORE_REL_TYPES['part_of']},
        'eras': [], 'strata': [], 'loom_columns': [], 'classifications': [],
        'entities': [{
            'id': 'status-notice',
            'kind': 'domain',
            'code': 'STATUS',
            'title': 'Interest Profile Unavailable',
            'subtitle': message,
            'parent': None,
            'data': {'tier': 'muted'},
            'facets': [{'src': 'workbench', 'where': 'Session status', 'format': 'html', 'content': f'<p>{H.escape(message)}</p>'}],
        }],
        'relations': [],
        'overlays': [],
        'coverage': {'files': [], 'not_placed': []},
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return doc


def _interests_doc_from_session(sess: TvSession) -> tuple[dict, dict]:
    """Compile Canonical IR v1 from whichever copy (sandbox/live) is open, overlaid with tv's changed copy."""
    pv = sess.profile_view()
    paths = pv.get('paths') or {}
    rec_raw = paths.get('record')
    comp_raw = paths.get('companion')
    err_msg = pv.get('message') or (pv.get('error')[1] if isinstance(pv.get('error'), (list, tuple)) and len(pv['error']) > 1 else pv.get('error'))
    base_doc = None
    if rec_raw and Path(rec_raw).exists():
        try:
            base_doc = compile_interests(Path(rec_raw), Path(comp_raw) if comp_raw else Path(rec_raw).with_name('interests-taxonomy.md'))
        except Exception as exc:
            err_msg = err_msg or f'Could not compile interests profile: {exc}'
    if base_doc is None:
        base_doc = _fallback_interests_doc(str(err_msg or 'Interests profile is currently locked, missing, or unreadable.'), paths)

    if pv.get('open') and pv.get('entries') and not pv.get('unreadable') and not pv.get('held'):
        base_by_id = {e['id']: e for e in base_doc['entities']}
        entities, relations = [], []
        for entry in pv['entries']:
            eid = entry['id']
            orig = base_by_id.get(eid)
            facets = list(orig['facets']) if orig else [{
                'src': 'changed-copy', 'where': 'Added in changed copy', 'format': 'yaml',
                'content': f"{eid}: {entry['name']} (gets permanent ID on accept)",
            }]
            entities.append({
                'id': eid,
                'kind': entry['kind'],
                'code': 'new' if entry.get('new') else eid,
                'title': entry['name'],
                'subtitle': orig.get('subtitle') if orig else None,
                'parent': entry['parent'],
                'epistemic_role': orig.get('epistemic_role') if orig else None,
                'data': {'tier': entry.get('tier'), 'new': bool(entry.get('new')), 'prefix': entry.get('prefix')},
                'facets': facets,
            })
            if entry['parent']:
                relations.append({'from': eid, 'to': entry['parent'], 'rel': 'part_of', 'status': 'drawn' if entry.get('new') else 'stated'})
        valid_ids = {e['id'] for e in entities}
        for ln in pv.get('lines', []):
            if ln.get('state') != 'removed' and ln['from'] in valid_ids and ln['to'] in valid_ids:
                relations.append({'from': ln['from'], 'to': ln['to'], 'rel': 'see_also', 'status': 'drawn' if ln.get('state') == 'drawn' else 'stated'})
        base_doc['entities'] = entities
        base_doc['relations'] = relations
        base_doc['capabilities'] = derive_capabilities(base_doc)

    wb = {
        'editable': bool(pv.get('open') and not pv.get('held') and not pv.get('unreadable')),
        'adapter': 'tv_interests',
        'mode': pv.get('mode'),
        'paths': paths,
        'copy': pv.get('copy'),
        'stamp': pv.get('stamp'),
        'undo': pv.get('undo'),
        'warnings': pv.get('warnings') or [],
        'undone': pv.get('undone') or [],
        'held': bool(pv.get('held')),
        'unreadable': bool(pv.get('unreadable')),
        'error': str(err_msg) if (err_msg and (not pv.get('open') or pv.get('held') or pv.get('unreadable'))) else None,
    }
    return base_doc, wb


class WorkbenchApp:
    def __init__(self, mode: str = 'sandbox', data_dir: Path = DATA_DIR):
        self.data_dir = Path(data_dir)
        self.lock = threading.RLock()
        self.tv_session = TvSession(mode=mode, data_dir=str(self.data_dir / 'interests'))
        self._ro_cache = {}

    def close(self):
        with self.lock:
            self.tv_session.close()

    def list_corpora(self) -> list[dict]:
        return [
            {'id': 'freud', 'title': 'Freudian Psychoanalysis (Editor + Git)', 'kind': 'theory', 'editable': False, 'visibility': 'public'},
            {'id': 'interest-profile', 'title': f"Interest Profile ({self.tv_session.mode.upper()})", 'kind': 'taxonomy', 'editable': True, 'visibility': 'private'},
            {'id': 'cognitive-feasibility-private', 'title': 'Cognitive Taxonomy + Personal Leverage', 'kind': 'hybrid', 'editable': False, 'visibility': 'private'},
            {'id': 'cognitive-feasibility', 'title': 'Cognitive Taxonomy (Public Build)', 'kind': 'hybrid', 'editable': False, 'visibility': 'public'},
            {'id': 'thinkers', 'title': 'Taxonomy of Thinkers (8 sections)', 'kind': 'taxonomy', 'editable': False, 'visibility': 'private'},
            {'id': 'knowledge-products', 'title': 'Knowledge-Products Domains', 'kind': 'taxonomy', 'editable': False, 'visibility': 'private'},
            {'id': 'epistemic-verifier', 'title': 'Epistemic Viewer · Stage A Audit (Read-Only)', 'kind': 'hybrid', 'editable': False, 'visibility': 'private'},
        ]

    def get_corpus(self, slug: str) -> dict:
        with self.lock:
            if slug in THEORY_PACKS:
                pack_path = THEORY_PACKS[slug]
                doc = compile_theory_pack(pack_path)
                errors = validate_ir(doc, strict_coverage=True, check_jsonschema=True)
                lints = lint_theory_pack(doc)
                wb = {
                    'editable': False,
                    'adapter': 'theory_editor_git',
                    'source_path': str(pack_path),
                    'errors': errors,
                    'lints': lints,
                    'visibility': 'public',
                }
            elif slug == 'interest-profile':
                doc, wb = _interests_doc_from_session(self.tv_session)
                wb['visibility'] = 'private'
            elif slug == 'cognitive-feasibility':
                if slug not in self._ro_cache:
                    self._ro_cache[slug] = compile_cognitive(rebuild_extract=False, include_private=False)
                doc, wb = self._ro_cache[slug], {'editable': False, 'adapter': 'read_only', 'visibility': 'public'}
            elif slug == 'cognitive-feasibility-private':
                if slug not in self._ro_cache:
                    self._ro_cache[slug] = compile_cognitive(rebuild_extract=False, include_private=True)
                doc, wb = self._ro_cache[slug], {'editable': False, 'adapter': 'read_only', 'visibility': 'private'}
            elif slug == 'thinkers':
                if slug not in self._ro_cache:
                    self._ro_cache[slug] = compile_thinkers()
                doc, wb = self._ro_cache[slug], {'editable': False, 'adapter': 'read_only', 'visibility': 'private'}
            elif slug == 'knowledge-products':
                if slug not in self._ro_cache:
                    self._ro_cache[slug] = compile_products()
                doc, wb = self._ro_cache[slug], {'editable': False, 'adapter': 'read_only', 'visibility': 'private'}
            elif slug == 'epistemic-verifier':
                # Compile fresh from disk so newly completed Stage A judgments (e/f/g) appear on reload
                doc = compile_epistemic_verifier()
                wb = {'editable': False, 'adapter': 'epistemic_verifier_ro', 'visibility': 'private'}
            else:
                raise UnknownCorpusError(slug)
            return {'doc': doc, 'workbench': wb, 'corpora': self.list_corpora()}

    def render_page(self, slug: str) -> str:
        payload = self.get_corpus(slug)
        doc = payload['doc']
        defaults_css = (KIT / 'defaults.css').read_text(encoding='utf-8')
        atlas_css = (WEB / 'atlas.css').read_text(encoding='utf-8')
        body = (WEB / 'body.html').read_text(encoding='utf-8')
        data_json = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('<!--', '<\\!--')
        wb_json = json.dumps(
            {'slug': slug, 'workbench': payload['workbench'], 'corpora': payload['corpora']},
            ensure_ascii=False,
        ).replace('</', '<\\/').replace('<!--', '<\\!--')

        js_parts = [
            f'window.__CA_WORKBENCH__ = {wb_json};',
            (WEB / 'shell.js').read_text(encoding='utf-8'),
            (WEB / 'views.js').read_text(encoding='utf-8'),
        ]
        dom_js = WEB / 'dominator.js'
        if dom_js.exists():
            js_parts.append(dom_js.read_text(encoding='utf-8'))
        for p in doc['corpus'].get('plugins', []):
            pp = WEB / 'plugins' / f'{p}.js'
            if pp.exists():
                js_parts.append(pp.read_text(encoding='utf-8'))
        js_parts.append((WEB / 'workbench.js').read_text(encoding='utf-8'))
        js_parts.append('window.__CA_BOOT__ && window.__CA_BOOT__();')
        app_js = '\n\n'.join(js_parts)
        if '</script' in app_js.lower():
            raise ValueError('Workbench JS bundle contains forbidden </script sequence')

        markup = substitute_template(
            body,
            {
                'TITLE': H.escape(doc['corpus']['title']),
                'VERSION': H.escape(doc['corpus'].get('version') or doc['corpus']['kind']),
                'OPENING': H.escape(doc['corpus'].get('subtitle') or doc['corpus']['title']),
                'DATA': data_json,
                'APP': app_js,
            },
        )
        return (
            f'<!doctype html><html lang="en-GB" dir="ltr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<link rel="icon" href="data:,">'
            f'<title>{H.escape(doc["corpus"]["title"])} — Workbench</title>'
            f'<style>\n{defaults_css}\n{atlas_css}\n</style></head>'
            f'<body><main data-plain-web lang="en-GB" dir="ltr">\n{markup}\n</main></body></html>'
        )

    def handle_action(self, slug: str, action: str, body: dict) -> dict:
        if slug not in REGISTRY:
            raise UnknownCorpusError(slug)

        if action == 'export':
            # Compile sandbox snapshot under lock if exporting interest-profile, then release lock during subprocess publish
            doc_override = None
            export_note = ''
            with self.lock:
                if slug == 'interest-profile':
                    pv = self.tv_session.profile_view()
                    paths = pv.get('paths') or {}
                    rec_p = Path(paths['record']) if paths.get('record') else None
                    comp_p = Path(paths['companion']) if paths.get('companion') else None
                    if rec_p and rec_p.exists():
                        doc_override = compile_interests(rec_p, comp_p or rec_p.with_name('interests-taxonomy.md'))
                        export_note = f' ({self.tv_session.mode.upper()})'
            out_html, bundle, doc = publish_one(slug, doc_override=doc_override, rebuild_hub=True)
            rel = out_html.relative_to(ROOT)
            kb = out_html.stat().st_size // 1024
            return {
                'outcome': 'exported', 'path': str(out_html), 'kb': kb,
                'message': f'Exported static HTML atlas{export_note}: {rel} ({kb} KB)',
            }

        if action == 'reload':
            with self.lock:
                self._ro_cache.pop(slug, None)
            return {'outcome': 'reloaded', 'message': f'Cleared cache and recompiled {slug} from disk.'}

        with self.lock:
            if slug == 'interest-profile':
                s = self.tv_session
                if action == 'change':
                    return s.act('change', g=body)
                if action == 'take-back':
                    return s.act('take_back', cid=body['cid'], confirm=bool(body.get('confirm')))
                if action == 'throw-away':
                    return s.act('throw_away')
                if action == 'preview':
                    p = s.preview()
                    if p.get('outcome') == 'none':
                        p['diffs'] = p.pop('diff', {})
                    return p
                if action == 'accept':
                    return s.act('accept', stamp=body.get('stamp'))
                if action == 'undo-accept':
                    return s.undo_accept(body['folder'])
                if action == 'dismiss-undone':
                    return s.act('dismiss', cids=body.get('cids'))
                if action == 'mode':
                    s.open(body['mode'])
                    if s.error:
                        code, msg = s.error if isinstance(s.error, (list, tuple)) else ('error', str(s.error))
                        return {'outcome': code, 'mode': s.mode, 'message': msg}
                    return {'outcome': 'none', 'mode': s.mode, 'message': f'Switched interest profile to {s.mode.upper()}.'}
                if action == 'reset-sandbox':
                    s.reset_sandbox()
                    if s.error:
                        code, msg = s.error if isinstance(s.error, (list, tuple)) else ('error', str(s.error))
                        return {'outcome': code, 'mode': s.mode, 'message': msg}
                    return {'outcome': 'none', 'message': 'Sandbox reset to fresh copies of live interests.yaml & companion.'}
                raise ValueError(f'Unknown action: {action}')
            return {'outcome': 'read-only', 'message': f'{slug} is authored in your editor + git (save & reload to recompile).'}


def make_server(app: WorkbenchApp, host: str = '127.0.0.1', port: int = 5730) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def _send(self, code: int, ctype: str, data: bytes):
            self.send_response(code)
            if ctype:
                self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.end_headers()
            if data:
                self.wfile.write(data)

        def _json(self, obj: dict, code: int = 200):
            self._send(code, 'application/json; charset=utf-8', json.dumps(obj, ensure_ascii=False).encode('utf-8'))

        def _guard_host(self) -> bool:
            if not _is_loopback_host(self.headers.get('Host')):
                self._json({'error': 'Forbidden Host header'}, 403)
                return False
            return True

        def do_GET(self):
            if not self._guard_host():
                return
            u = urlparse(self.path)
            p = u.path
            if p == '/favicon.ico':
                return self._send(204, '', b'')
            if p == '/' or p == '':
                return self._send(200, 'text/html; charset=utf-8', app.render_page('freud').encode('utf-8'))
            if p.startswith('/c/'):
                slug = p[3:].strip('/')
                try:
                    return self._send(200, 'text/html; charset=utf-8', app.render_page(slug).encode('utf-8'))
                except UnknownCorpusError:
                    return self._send(404, 'text/plain; charset=utf-8', b'Unknown corpus')
            if p == '/api/corpora':
                return self._json({'corpora': app.list_corpora()})
            if p.startswith('/api/corpus/'):
                rest = p[len('/api/corpus/'):].strip('/').split('/')
                slug = rest[0]
                if len(rest) == 1:
                    try:
                        return self._json(app.get_corpus(slug))
                    except UnknownCorpusError:
                        return self._json({'error': f'Unknown corpus {slug}'}, 404)
                if len(rest) == 2 and rest[1] == 'preview':
                    try:
                        return self._json(app.handle_action(slug, 'preview', {}))
                    except UnknownCorpusError:
                        return self._json({'error': f'Unknown corpus {slug}'}, 404)
            self._send(404, 'text/plain; charset=utf-8', b'Not found')

        def do_POST(self):
            if not self._guard_host():
                return
            if self.headers.get('X-CA') != '1':
                return self._json({'error': 'Missing X-CA header'}, 403)
            if not _is_loopback_origin(self.headers.get('Origin')):
                return self._json({'error': 'Forbidden Origin header'}, 403)
            sfs = (self.headers.get('Sec-Fetch-Site') or '').lower()
            if sfs and sfs not in ('same-origin', 'none'):
                return self._json({'error': 'Cross-site request blocked'}, 403)
            raw_len = self.headers.get('Content-Length') or '0'
            try:
                length = int(raw_len)
            except ValueError:
                return self._json({'error': 'Invalid Content-Length'}, 400)
            if length < 0 or length > MAX_POST_BYTES:
                return self._json({'error': 'Request body too large'}, 413)
            raw = self.rfile.read(length) if length else b'{}'
            try:
                body = json.loads(raw.decode('utf-8') or '{}')
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                return self._json({'error': f'Invalid JSON body: {exc}'}, 400)
            if not isinstance(body, dict):
                return self._json({'error': 'JSON body must be an object'}, 400)

            p = urlparse(self.path).path
            if p.startswith('/api/corpus/'):
                parts = p[len('/api/corpus/'):].strip('/').split('/')
                if len(parts) == 2:
                    slug, action = parts
                    try:
                        return self._json(app.handle_action(slug, action, body))
                    except UnknownCorpusError:
                        return self._json({'error': f'Unknown corpus {slug}'}, 404)
                    except Exception as exc:
                        return self._json({'error': str(exc)}, 400)
            self._json({'error': 'Unknown endpoint'}, 404)

    class ReusableServer(ThreadingHTTPServer):
        allow_reuse_address = True

    return ReusableServer((host, port), Handler)
