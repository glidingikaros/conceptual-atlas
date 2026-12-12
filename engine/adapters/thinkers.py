"""Adapter: Taxonomy of Thinkers (8 orthogonal classification dimensions) -> Canonical IR v1."""
import html as H
import re
import sys
from pathlib import Path

from ..ir import CORE_REL_TYPES, ROOT, derive_capabilities, pluralize_kind

sys.path.insert(0, str(ROOT / 'vendor'))
from tv import thinkers as tv_thinkers  # noqa: E402


def compile_thinkers(path: str | None = None) -> dict:
    m = tv_thinkers.read(path or tv_thinkers.DEFAULT)
    src_name = Path(m['sources'][0]['path']).name
    entities, relations = [], []
    by_id = {n['id']: n for n in m['nodes']}

    # Map each node to its top-level section's dimension classification
    def root_section(n):
        cur = n
        while cur.get('parent') and cur['parent'] in by_id:
            cur = by_id[cur['parent']]
        return cur

    dim_id_by_sec = {}
    classifications = []
    for d in m['dimensions']:
        cid = 'dim-' + re.sub(r'[^a-z0-9]+', '-', d['name'].lower()).strip('-')
        if d.get('section'):
            dim_id_by_sec[d['section']] = cid
        classifications.append({
            'id': cid,
            'title': d['name'],
            'question': d.get('question', ''),
            'root_entity': d.get('section'),
            'member_ids': [],
        })
    cls_by_id = {c['id']: c for c in classifications}

    for n in m['nodes']:
        facets = []
        if n.get('fields'):
            dl = ''.join(f'<dt>{H.escape(str(k))}</dt><dd>{H.escape(str(v))}</dd>' for k, v in n['fields'].items())
            facets.append({
                'src': src_name, 'where': f"line {n.get('line')}",
                'line_start': n.get('line'), 'line_end': n.get('line'),
                'format': 'html', 'content': f'<dl class="row">{dl}</dl>',
            })
        for note in n.get('notes', []):
            facets.append({
                'src': src_name, 'where': f"Notes (line {n.get('line')})",
                'line_start': n.get('line'), 'line_end': n.get('line'),
                'format': 'html', 'content': f'<p>{H.escape(note)}</p>',
            })
        sec = root_section(n)
        cids = [dim_id_by_sec[sec['id']]] if sec['id'] in dim_id_by_sec else []
        for cid in cids:
            cls_by_id[cid]['member_ids'].append(n['id'])

        code = str(n['number']) if n.get('number') is not None else (n.get('letter') or None)
        entities.append({
            'id': n['id'],
            'kind': n['kind'],
            'code': code,
            'title': n['name'],
            'subtitle': n.get('fields', {}).get('Central concern') or n.get('fields', {}).get('Definition'),
            'parent': n.get('parent'),
            'classifications': cids,
            'data': {
                'dimension': n.get('dimension'),
                'is_profile': n['id'] in m.get('profiles', []),
                'fields': n.get('fields', {}),
                'children_count': n.get('children', 0),
            },
            'facets': facets,
        })
        if n.get('parent'):
            relations.append({'from': n['id'], 'to': n['parent'], 'rel': 'part_of', 'status': 'stated'})

    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': 'thinkers',
            'title': m['title'],
            'subtitle': m['subtitle'],
            'version': '2026-11-19',
            'updated': '2026-11-19',
            'kind': 'taxonomy',
            'editable': False,
            'home': None,
            'sources': m['sources'],
            'plugins': [],
        },
        'kinds': {k: {'singular': v, 'plural': pluralize_kind(v), 'category': 'taxonomic'} for k, v in m['kinds'].items()},
        'relation_types': {'part_of': CORE_REL_TYPES['part_of']},
        'eras': [], 'strata': [], 'loom_columns': [],
        'classifications': classifications,
        'entities': entities,
        'relations': relations,
        'overlays': [],
        'coverage': {
            'files': [{'src': src_name, 'content_lines': m['sources'][0].get('lines', 0), 'placed_lines': m['sources'][0].get('lines', 0)}],
            'not_placed': m.get('not_placed', []),
        },
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return doc
