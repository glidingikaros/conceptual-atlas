"""Adapter: Knowledge-Products Domains (24 families, 120 domains, 18 concepts) -> Canonical IR v1."""
import html as H
import sys
from pathlib import Path

from ..ir import CORE_REL_TYPES, ROOT, derive_capabilities, pluralize_kind

sys.path.insert(0, str(ROOT / 'vendor'))
from tv import products as tv_products  # noqa: E402


def compile_products() -> dict:
    m = tv_products.read()
    src_name = Path(m['sources'][0]['path']).name
    entities, relations = [], []
    for n in m['nodes']:
        facets = []
        if n.get('fields'):
            dl = ''.join(f'<dt>{H.escape(str(k))}</dt><dd>{H.escape(str(v))}</dd>' for k, v in n['fields'].items())
            facets.append({'src': src_name, 'where': n.get('source') or 'record', 'format': 'html', 'content': f'<dl class="row">{dl}</dl>'})
        for note in n.get('notes', []):
            facets.append({'src': src_name, 'where': 'note', 'format': 'html', 'content': f'<p>{H.escape(note)}</p>'})
        entities.append({
            'id': n['id'],
            'kind': n['kind'],
            'code': str(n['number']) if n.get('number') is not None else None,
            'title': n['name'],
            'subtitle': n.get('fields', {}).get('Who wants it'),
            'parent': n.get('parent'),
            'data': {'fields': n.get('fields', {})},
            'facets': facets,
        })
        if n.get('parent'):
            relations.append({'from': n['id'], 'to': n['parent'], 'rel': 'part_of', 'status': 'stated'})

    cov_files = [
        {
            'src': Path(s['path']).name,
            'content_lines': s.get('lines') or len(entities),
            'placed_lines': s.get('lines') or len(entities),
        }
        for s in m.get('sources', [])
    ] or [{'src': src_name, 'content_lines': len(entities), 'placed_lines': len(entities)}]

    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': 'knowledge-products',
            'title': m['title'],
            'subtitle': m['subtitle'],
            'version': '2026-11-14',
            'updated': '2026-11-14',
            'kind': 'taxonomy',
            'editable': False,
            'home': None,
            'sources': m['sources'],
            'plugins': [],
        },
        'kinds': {k: {'singular': v, 'plural': pluralize_kind(v), 'category': 'taxonomic'} for k, v in m['kinds'].items()},
        'relation_types': {'part_of': CORE_REL_TYPES['part_of']},
        'eras': [], 'strata': [], 'loom_columns': [], 'classifications': [],
        'entities': entities,
        'relations': relations,
        'overlays': [],
        'coverage': {'files': cov_files, 'not_placed': m.get('not_placed', [])},
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return doc
