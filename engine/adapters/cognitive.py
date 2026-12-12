"""Adapter: Promoted Cognitive Task-Feasibility corpus (13 files + overlay) -> Canonical IR v1."""
import json
import re
import subprocess
import sys
from pathlib import Path

from ..ir import CORE_REL_TYPES, ROOT, derive_capabilities, repo_rel_path, sha256_file

CORPUS_DIR = ROOT / 'corpora' / 'cognitive-feasibility'
EXTRACT_PY = CORPUS_DIR / 'visualiser' / 'extract.py'
TAXONOMY_JSON = CORPUS_DIR / 'visualiser' / 'taxonomy.json'

_LOCAL_LINK_RE = re.compile(
    r'<a\s+href="(?:file://)?(?:/Users/|/home/|[^"]*\.t3/scratch/)[^"]*">(.*?)</a>',
    re.IGNORECASE | re.DOTALL,
)
_LOCAL_RAW_RE = re.compile(r'(?:file://)?(?:/Users/[^\s"<>&]+|/home/[^\s"<>&]+|[^\s"<>&]*\.t3/scratch/[^\s"<>&]+)')


def _scrub_public_html(text: str) -> str:
    """Strip local machine file hrefs from public facet HTML while keeping visible labels readable."""
    cleaned = _LOCAL_LINK_RE.sub(r'<code>\1</code>', text)
    cleaned = _LOCAL_RAW_RE.sub(lambda m: Path(m.group(0)).name, cleaned)
    return cleaned


def compile_cognitive(rebuild_extract: bool = True, include_private: bool = False) -> dict:
    if rebuild_extract or not TAXONOMY_JSON.exists():
        subprocess.run([sys.executable, '-B', str(EXTRACT_PY)], check=True, timeout=60, capture_output=True)
    raw = json.loads(TAXONOMY_JSON.read_text(encoding='utf-8'))

    def norm_rel(r: str) -> str:
        return re.sub(r'[^a-z0-9]+', '_', r.lower()).strip('_')

    def is_personal_entity(ent: dict) -> bool:
        return ent.get('id') == 'prof-6' or bool((ent.get('data') or {}).get('is_personal'))

    raw_entities = [e for e in raw['entities'] if include_private or not is_personal_entity(e)]

    role_map = {'axiom': 'axiom', 'theorem': 'theorem', 'criterion': 'criterion', 'primitive': 'primitive'}
    loom_map = {'theorem': 'c0-theorems', 'axiom': 'c1-axioms', 'criterion': 'c2-criteria'}
    kind_labels = {
        'domain': ('Skill domain', 'Skill domains', 'taxonomic'),
        'cluster': ('Cluster', 'Clusters', 'taxonomic'),
        'tier': ('Tier', 'Tiers', 'taxonomic'),
        'rung': ('Access rung', 'Access rungs', 'taxonomic'),
        'op': ('Operation', 'Operations', 'taxonomic'),
        'regime': ('Performance regime', 'Performance regimes', 'taxonomic'),
        'archetype': ('Curve archetype', 'Curve archetypes', 'theoretical'),
        'primitive': ('Primitive', 'Primitives', 'theoretical'),
        'axiom': ('Axiom', 'Axioms', 'theoretical'),
        'theorem': ('Theorem', 'Theorems', 'theoretical'),
        'criterion': ('Meta-criterion', 'Meta-criteria', 'evidential'),
        'law': ('Law', 'Laws', 'theoretical'),
        'quadrant': ('Quadrant', 'Quadrants', 'taxonomic'),
        'collapse': ('Audited collapse', 'Audited collapses', 'evidential'),
        'stage': ('Probe stage', 'Probe stages', 'evidential'),
        'flag': ('Diagnostic flag', 'Diagnostic flags', 'evidential'),
        'item': ('Test item', 'Test items', 'evidential'),
        'profile': ('Profile', 'Profiles', 'evidential'),
        'typology': ('Typology', 'Typologies', 'taxonomic'),
        'card': ('Traversal & task card', 'Traversals & task cards', 'meta'),
        'note': ('Lexicon & note', 'Lexicon & notes', 'meta'),
        'group': ('Layer', 'Layers', 'structural'),
    }

    entities, relations, rel_types = [], [], {}
    known_ids = {e['id'] for e in raw_entities}
    for e in raw_entities:
        data = dict(e.get('data') or {})
        if e.get('excerpt'):
            data['excerpt'] = e['excerpt']
        facets = []
        for f in e.get('facets', []):
            if not include_private and 'personal_leverage' in f.get('src', ''):
                continue
            html_content = f['html'] if include_private else _scrub_public_html(f['html'])
            facets.append({
                'src': f['src'], 'where': f['where'], 'format': 'html', 'content': html_content,
            })
        entities.append({
            'id': e['id'],
            'kind': e['kind'],
            'code': e.get('code'),
            'title': e['title'],
            'subtitle': e.get('excerpt'),
            'parent': None,
            'loom_col': loom_map.get(e['kind']),
            'epistemic_role': role_map.get(e['kind']),
            'data': data,
            'facets': facets,
        })
        for l in e.get('links', []):
            if l['to'] not in known_ids:
                continue
            rk = norm_rel(l['rel'])
            relations.append({'from': e['id'], 'to': l['to'], 'rel': rk, 'status': 'stated'})
            if rk not in rel_types:
                if rk in CORE_REL_TYPES:
                    rel_types[rk] = CORE_REL_TYPES[rk]
                else:
                    grp = 'dialectical' if 'supersed' in rk else ('evidential' if rk in ('targets', 'probes', 'qualifies') else 'associative')
                    rel_types[rk] = {
                        'group': grp,
                        'out_label': l['rel'].capitalize(),
                        'in_label': f"From ({l['rel']})",
                        'load_bearing': False,
                    }

    cov_files = [{'src': s, 'content_lines': c['content_lines'], 'placed_lines': c['placed']} for s, c in raw.get('coverage', {}).items()]
    overlays = []
    if include_private and raw.get('personal_leverage'):
        overlays.append({
            'id': 'personal-leverage-v2',
            'title': 'Personal Leverage Allocation (Profile v2.0)',
            'source': 'corpora/cognitive-feasibility/visualiser/src/personal_leverage.json',
            'payload': raw['personal_leverage'],
        })
    if raw.get('outline'):
        overlays.append({
            'id': 'source-outline',
            'title': 'Section-by-section Markdown outline',
            'source': 'extract.py',
            'payload': {'outline': raw['outline']},
        })

    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': 'cognitive-feasibility-private' if include_private else 'cognitive-feasibility',
            'title': 'Cognitive Taxonomy & Manual' + (' (Private)' if include_private else ''),
            'subtitle': 'The taxonomy rates a task by its skill domain (24) and its tier (7, each tied to an IQ band), then shifts that demand by access rung, operation, conditions, and tools.',
            'version': '2.2',
            'updated': '2026-11-21',
            'kind': 'hybrid',
            'editable': False,
            'home': None,
            'sources': [{'path': repo_rel_path(TAXONOMY_JSON), 'sha256': sha256_file(TAXONOMY_JSON), 'role': 'compiled_taxonomy'}],
            'plugins': ['cognitive'],
        },
        'kinds': {
            k: {'singular': kind_labels.get(k, (k.title(), k.title() + 's', 'taxonomic'))[0],
                'plural': kind_labels.get(k, (k.title(), k.title() + 's', 'taxonomic'))[1],
                'category': kind_labels.get(k, (k.title(), k.title() + 's', 'taxonomic'))[2]}
            for k in sorted({e['kind'] for e in raw_entities})
        },
        'relation_types': rel_types,
        'eras': [], 'strata': [],
        'loom_columns': [
            {'id': 'c0-theorems', 'order': 0, 'title': '1 · Derived Theorems (T1–T7)'},
            {'id': 'c1-axioms',   'order': 1, 'title': '2 · Axioms (A1–A10)'},
            {'id': 'c2-criteria', 'order': 2, 'title': '3 · Meta-Criteria (MC1–MC12)'},
        ],
        'classifications': [],
        'entities': entities,
        'relations': relations,
        'overlays': overlays,
        'coverage': {'files': cov_files, 'not_placed': []},
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return doc
