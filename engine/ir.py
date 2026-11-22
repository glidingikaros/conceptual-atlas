"""Canonical IR v1 vocabulary, capability derivation, and strict validation."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / 'schema' / 'ir-v1.schema.json'

CORE_REL_TYPES = {
    'part_of':       {'group': 'taxonomic',   'out_label': 'Part of',          'in_label': 'Contains',             'load_bearing': False},
    'in_cluster':    {'group': 'taxonomic',   'out_label': 'In cluster',       'in_label': 'Cluster members',      'load_bearing': False},
    'belongs_to':    {'group': 'taxonomic',   'out_label': 'Belongs to',       'in_label': 'Members',              'load_bearing': False},
    'has_layer':     {'group': 'taxonomic',   'out_label': 'Has layer',        'in_label': 'Layer of',             'load_bearing': False},
    'see_also':      {'group': 'associative', 'out_label': 'See also',         'in_label': 'Referenced by',        'load_bearing': False},
    'mentions':      {'group': 'associative', 'out_label': 'Mentions',         'in_label': 'Mentioned in',         'load_bearing': False},
    'applies':       {'group': 'associative', 'out_label': 'Applies',          'in_label': 'Applied by',           'load_bearing': False},
    'pairs_with':    {'group': 'associative', 'out_label': 'Pairs with',       'in_label': 'Pairs with',           'load_bearing': False},
    'presupposes':   {'group': 'inferential', 'out_label': 'Presupposes',      'in_label': 'Load-bearing for',     'load_bearing': True},
    'deduced_from':  {'group': 'inferential', 'out_label': 'Deduced from',     'in_label': 'Grounds theorem',      'load_bearing': True},
    'derives':       {'group': 'inferential', 'out_label': 'Derives from',     'in_label': 'Yields',               'load_bearing': True},
    'derived_from':  {'group': 'inferential', 'out_label': 'Derived from',     'in_label': 'Grounds',              'load_bearing': True},
    'mechanism_for': {'group': 'inferential', 'out_label': 'Mechanism for',    'in_label': 'Mechanized by',        'load_bearing': True},
    'explains':      {'group': 'evidential',  'out_label': 'Explains',         'in_label': 'Explained by',         'load_bearing': False},
    'evidenced_by':  {'group': 'evidential',  'out_label': 'Warrants',         'in_label': 'Warranted by',         'load_bearing': False},
    'enforces':      {'group': 'evidential',  'out_label': 'Enforces',         'in_label': 'Enforced by',          'load_bearing': False},
    'measured_by':   {'group': 'evidential',  'out_label': 'Measured by',      'in_label': 'Measures',             'load_bearing': False},
    'challenges':    {'group': 'dialectical', 'out_label': 'Challenges',       'in_label': 'Challenged by',        'load_bearing': False},
    'anomaly_for':   {'group': 'dialectical', 'out_label': 'Anomaly for',      'in_label': 'Challenged by',        'load_bearing': False},
    'rebuts':        {'group': 'dialectical', 'out_label': 'Rebuts',           'in_label': 'Rebutted by',          'load_bearing': False},
    'revises':       {'group': 'dialectical', 'out_label': 'Revises',          'in_label': 'Revised by',           'load_bearing': False},
    'supersedes':    {'group': 'dialectical', 'out_label': 'Supersedes',       'in_label': 'Superseded by',        'load_bearing': False},
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def derive_capabilities(doc: dict) -> dict:
    """Deterministically derive which UI views and delivery modes activate for a corpus."""
    views = []
    if doc.get('strata'):
        views.append('stratified_atlas')
    has_parent = any(e.get('parent') for e in doc['entities'])
    if has_parent and not doc.get('strata'):
        views.append('domain_map')
    if len(doc.get('classifications', [])) > 1:
        views.append('multi_dimension')
    if doc.get('loom_columns') or any(
        doc['relation_types'].get(r['rel'], {}).get('group') in ('inferential', 'dialectical')
        for r in doc['relations']
    ):
        views.append('argumentative_loom')
    if any(
        f.get('format') in ('markdown', 'html') and len(f.get('content', '')) > 40
        for e in doc['entities'] for f in e.get('facets', [])
    ):
        views.append('bifocal_studio')
    if has_parent or any(r['rel'] == 'part_of' for r in doc['relations']):
        views.append('outline')
    views.append('archive')
    modes = ['static_html']
    if doc['corpus'].get('editable'):
        modes.append('local_workbench')
    return {'activated_views': views, 'delivery_modes': modes}


def validate_ir(doc: dict, strict_coverage: bool = False, check_jsonschema: bool = False) -> list:
    """Return a list of validation errors (empty list == valid)."""
    errors = []
    if doc.get('ir_version') != '1.0':
        errors.append('ir_version must be "1.0"')
    ids = [e['id'] for e in doc.get('entities', [])]
    if not ids:
        errors.append('entities must be non-empty')
    if len(ids) != len(set(ids)):
        dups = [k for k, v in Counter(ids).items() if v > 1]
        errors.append(f'Duplicate entity IDs: {dups}')
    id_set = set(ids)
    for e in doc.get('entities', []):
        if e.get('parent') and e['parent'] not in id_set:
            errors.append(f"Entity {e['id']} parent '{e['parent']}' not found")
        for f in e.get('facets', []):
            for ref in f.get('refs', []):
                if ref not in id_set:
                    errors.append(f"Dangling inline [[{ref}]] in {e['id']}")
    rel_types = doc.get('relation_types', {})
    for r in doc.get('relations', []):
        if r['from'] not in id_set:
            errors.append(f"Relation from '{r['from']}' not found")
        if r['to'] not in id_set:
            errors.append(f"Relation to '{r['to']}' not found")
        if r['rel'] not in rel_types:
            errors.append(f"Relation type '{r['rel']}' missing from relation_types")
    if strict_coverage:
        cov = doc.get('coverage', {})
        for cf in cov.get('files', []):
            if cf['placed_lines'] != cf['content_lines']:
                errors.append(f"P3 coverage gap in {cf['src']}: {cf['placed_lines']}/{cf['content_lines']}")
        if cov.get('not_placed'):
            errors.append(f"P3 not_placed non-empty: {len(cov['not_placed'])} items")
    if check_jsonschema:
        try:
            import jsonschema
            schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
            validator = jsonschema.Draft202012Validator(schema)
            for err in validator.iter_errors(doc):
                errors.append(f"Schema {list(err.path)}: {err.message}")
        except ImportError:
            pass
    return errors
