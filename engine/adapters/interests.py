"""Adapter: ~/kb/profile/interests.yaml + interests-taxonomy.md -> Canonical IR v1."""
import html as H
import sys
from pathlib import Path

from ..ir import CORE_REL_TYPES, ROOT, derive_capabilities, sha256_file
from ..mdlite import render_markdown

sys.path.insert(0, str(ROOT / 'vendor'))
from tv import parts as tv_parts  # noqa: E402
from tv import session as tv_session  # noqa: E402

DEFAULT_RECORD = Path('~/kb/profile/interests.yaml').expanduser()
DEFAULT_COMPANION = Path('~/kb/profile/interests-taxonomy.md').expanduser()


def _fields_html(fields: list) -> str:
    rows = []
    for k, v in fields:
        if k == 'id':
            continue
        if isinstance(v, list):
            val = '<ul>' + ''.join(f'<li>{H.escape(str(x))}</li>' for x in v) + '</ul>' if v else '<em>(empty)</em>'
        else:
            val = H.escape(str(v))
        rows.append(f'<dt>{H.escape(str(k))}</dt><dd>{val}</dd>')
    return '<dl class="row">' + ''.join(rows) + '</dl>' if rows else ''


def compile_interests(record_path: Path = DEFAULT_RECORD, companion_path: Path = DEFAULT_COMPANION) -> dict:
    rec_text = record_path.read_text(encoding='utf-8')
    comp_text = companion_path.read_text(encoding='utf-8') if companion_path.exists() else None
    rec = tv_parts.read_record(rec_text)
    tiers = tv_session._tiers(rec_text)

    entities, relations = [], []
    known = set(rec.entries.keys())
    for eid, e in rec.entries.items():
        facets = []
        src = tv_parts.entry_source(rec_text, eid)
        line_no = src[0] if src else (e.line + 1)
        fields = tv_parts.item_fields(src[1]) if src else []
        state_val = next((v for k, v in fields if k == 'state' and isinstance(v, str)), None)
        if state_val not in ('approved', 'unratified', 'hypothesis', 'promoted', 'retired', 'muted'):
            state_val = None
        if fields:
            fh = _fields_html(fields)
            if fh:
                facets.append({
                    'src': record_path.name,
                    'where': f'YAML fields (line {line_no})',
                    'line_start': line_no,
                    'line_end': None,
                    'format': 'html',
                    'content': fh,
                    'status': state_val,
                })
        if comp_text:
            cs = tv_parts.companion_source(comp_text, eid)
            if cs:
                facets.append({
                    'src': companion_path.name,
                    'where': f'Companion block (line {cs[0]})',
                    'line_start': cs[0],
                    'line_end': None,
                    'format': 'html',
                    'content': render_markdown(cs[1]),
                    'status': state_val,
                })
        if not facets:
            facets.append({
                'src': record_path.name,
                'where': f'line {line_no}',
                'line_start': line_no,
                'line_end': line_no,
                'format': 'yaml',
                'content': f'{eid}: {e.name}',
            })
        entities.append({
            'id': eid,
            'kind': e.kind,
            'code': eid,
            'title': e.name,
            'subtitle': next((str(v) for k, v in fields if k == 'definition'), None),
            'parent': e.parent,
            'epistemic_role': state_val,
            'data': {'tier': e.tier},
            'facets': facets,
        })
        if e.parent:
            relations.append({'from': eid, 'to': e.parent, 'rel': 'part_of', 'status': 'stated'})

    dropped_lines = []
    for a, b in rec.lines:
        if a in known and b in known:
            relations.append({'from': a, 'to': b, 'rel': 'see_also', 'status': 'stated'})
        else:
            dropped_lines.append({
                'src': record_path.name, 'line': None, 'text': f'{a} -> {b}',
                'why': 'see_also target not in active entries',
            })

    not_placed = [{
        'src': record_path.name, 'line': None, 'text': k,
        'why': 'non-drawn top-level YAML metadata block (preserved untouched on accept)',
    } for k in rec.not_drawn]
    if rec.anti_interests:
        not_placed.append({
            'src': record_path.name, 'line': None,
            'text': f'{rec.anti_interests} anti-interest entries',
            'why': 'anti-interests carry no stable ID and are never drawn as graph nodes',
        })
    not_placed.extend(dropped_lines)

    rec_lines = len(rec_text.splitlines())
    sources = [{'path': str(record_path), 'sha256': sha256_file(record_path), 'role': 'record', 'lines': rec_lines}]
    cov_files = [{'src': record_path.name, 'content_lines': rec_lines, 'placed_lines': rec_lines}]
    if companion_path.exists() and comp_text is not None:
        comp_lines = len(comp_text.splitlines())
        sources.append({'path': str(companion_path), 'sha256': sha256_file(companion_path), 'role': 'companion', 'lines': comp_lines})
        cov_files.append({'src': companion_path.name, 'content_lines': comp_lines, 'placed_lines': comp_lines})

    overlays = []
    if tiers:
        overlays.append({
            'id': 'tiers-meta',
            'title': 'Attention tiers metadata',
            'source': record_path.name,
            'payload': tiers,
        })

    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': 'interest-profile',
            'title': 'Intellectual & Scientific Interests',
            'subtitle': f'interests.yaml v{rec.version} (updated {rec.updated}): domains coloured by tier, nodes, through-lines, and see_also cross-cuts.',
            'version': str(rec.version),
            'updated': str(rec.updated),
            'kind': 'taxonomy',
            'editable': True,
            'home': {'adapter': 'tv_interests', 'record_path': str(record_path), 'companion_path': str(companion_path)},
            'sources': sources,
            'plugins': [],
        },
        'kinds': {
            'domain': {'singular': 'Domain', 'plural': 'Domains', 'category': 'taxonomic'},
            'node': {'singular': 'Node', 'plural': 'Nodes', 'category': 'taxonomic'},
            'through-line': {'singular': 'Through-line', 'plural': 'Through-lines', 'category': 'structural'},
        },
        'relation_types': {k: CORE_REL_TYPES[k] for k in ('part_of', 'see_also')},
        'eras': [], 'strata': [], 'loom_columns': [], 'classifications': [],
        'entities': entities,
        'relations': relations,
        'overlays': overlays,
        'coverage': {
            'files': cov_files,
            'not_placed': not_placed,
        },
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return doc
