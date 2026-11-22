"""Canonical IR v1 vocabulary, capability derivation, strict validation, and structural linting."""
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / 'schema' / 'ir-v1.schema.json'
PAGE_LOCATOR_RE = re.compile(r'\b(pp?\.\s*\d+|§\s*\d+|ch\.\s*\d+|sec\.\s*\d+|L\d+|:\d+)\b', re.IGNORECASE)

CORE_REL_TYPES = {
    'part_of':       {'group': 'taxonomic',   'out_label': 'Part of',          'in_label': 'Contains',             'load_bearing': False},
    'in_cluster':    {'group': 'taxonomic',   'out_label': 'In cluster',       'in_label': 'Cluster members',      'load_bearing': False},
    'belongs_to':    {'group': 'taxonomic',   'out_label': 'Belongs to',       'in_label': 'Members',              'load_bearing': False},
    'has_layer':     {'group': 'taxonomic',   'out_label': 'Has layer',        'in_label': 'Layer of',             'load_bearing': False},
    'see_also':      {'group': 'associative', 'out_label': 'See also',         'in_label': 'Referenced by',        'load_bearing': False},
    'mentions':      {'group': 'associative', 'out_label': 'Mentions',         'in_label': 'Mentioned in',         'load_bearing': False},
    'applies':       {'group': 'associative', 'out_label': 'Applies',          'in_label': 'Applied by',           'load_bearing': False},
    'pairs_with':    {'group': 'associative', 'out_label': 'Pairs with',       'in_label': 'Pairs with',           'load_bearing': False},
    'presupposes':   {'group': 'inferential', 'out_label': 'Presupposes',      'in_label': 'Depended on by',       'load_bearing': True},
    'deduced_from':  {'group': 'inferential', 'out_label': 'Deduced from',     'in_label': 'Grounds theorem',      'load_bearing': True},
    'derives':       {'group': 'inferential', 'out_label': 'Derives from',     'in_label': 'Yields',               'load_bearing': True},
    'derived_from':  {'group': 'inferential', 'out_label': 'Derived from',     'in_label': 'Grounds',              'load_bearing': True},
    'mechanism_for': {'group': 'inferential', 'out_label': 'Mechanism for',    'in_label': 'Mechanized by',        'load_bearing': False},
    'explains':      {'group': 'evidential',  'out_label': 'Explains',         'in_label': 'Explained by',         'load_bearing': False},
    'evidenced_by':  {'group': 'evidential',  'out_label': 'Evidenced by',     'in_label': 'Evidence for',         'load_bearing': False},
    'warrants':      {'group': 'evidential',  'out_label': 'Warrants',         'in_label': 'Warranted by',         'load_bearing': False},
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


def lint_theory_pack(doc: dict) -> list[dict]:
    """Return non-fatal structural & epistemic lints for authoring diagnostics (Workbench / CLI).

    Checks:
      - anachronistic_edge: edge era precedes an endpoint's introduction, or revises/supersedes goes backward in time
      - superseded_dependency: load-bearing edge pointing to a superseded entity without an era ceiling
      - unbacked_prose_ref: inline [[id]] in prose without any graph relation between the two entities
      - role_edge_mismatch: revision with no revises/supersedes edge, or anomaly with no challenges/anomaly_for edge
      - load_bearing_cycle: cycle in load_bearing relations
      - missing_page_citation: citation absent or missing a page/section locator
    """
    lints: list[dict] = []
    by_id = {e['id']: e for e in doc.get('entities', [])}
    rel_types = doc.get('relation_types', {})
    rels = doc.get('relations', [])

    pair_edges = set()
    out_by_ent = defaultdict(list)
    lb_adj = defaultdict(list)
    for r in rels:
        pair_edges.add((r['from'], r['to']))
        pair_edges.add((r['to'], r['from']))
        out_by_ent[r['from']].append(r)
        if rel_types.get(r['rel'], {}).get('load_bearing'):
            lb_adj[r['from']].append(r['to'])

    # 1. Anachronistic edges & superseded load-bearing dependencies
    for r in rels:
        ea, eb = by_id.get(r['from']), by_id.get(r['to'])
        if not ea or not eb:
            continue
        ya = (ea.get('era') or {}).get('introduced')
        yb = (eb.get('era') or {}).get('introduced')
        re_yr = r.get('era')
        if re_yr is not None:
            if ya and ya > re_yr:
                lints.append({'code': 'anachronistic_edge', 'severity': 'warn', 'entity': ea['id'],
                              'message': f"{ea['id']} ({ya}) -> {r['rel']} -> {eb['id']} tagged era {re_yr} before source existed"})
            if yb and yb > re_yr:
                lints.append({'code': 'anachronistic_edge', 'severity': 'warn', 'entity': ea['id'],
                              'message': f"{ea['id']} -> {r['rel']} -> {eb['id']} ({yb}) tagged era {re_yr} before target existed"})
        if r['rel'] in ('revises', 'supersedes') and ya and yb and ya < yb:
            lints.append({'code': 'anachronistic_edge', 'severity': 'warn', 'entity': ea['id'],
                          'message': f"{ea['id']} ({ya}) {r['rel']} later entity {eb['id']} ({yb})"})
        sup_b = (eb.get('era') or {}).get('superseded_at')
        if rel_types.get(r['rel'], {}).get('load_bearing') and sup_b:
            if ya and ya >= sup_b:
                lints.append({'code': 'superseded_dependency', 'severity': 'warn', 'entity': ea['id'],
                              'message': f"{ea['id']} ({ya}) has load-bearing {r['rel']} into {eb['id']} (superseded {sup_b})"})

    # 2. Prose [[refs]] without backing relations & role/citation checks
    for e in doc.get('entities', []):
        eid = e['id']
        role = e.get('epistemic_role')
        out_rels = {r['rel'] for r in out_by_ent.get(eid, [])}
        if role == 'revision' and not (out_rels & {'revises', 'supersedes'}):
            lints.append({'code': 'role_edge_mismatch', 'severity': 'warn', 'entity': eid,
                          'message': f"{eid} has role 'revision' but no outgoing revises/supersedes edge"})
        if role == 'anomaly' and not (out_rels & {'challenges', 'anomaly_for'}):
            lints.append({'code': 'role_edge_mismatch', 'severity': 'warn', 'entity': eid,
                          'message': f"{eid} has role 'anomaly' but no outgoing challenges/anomaly_for edge"})

        for f in e.get('facets', []):
            for ref in f.get('refs', []):
                if ref != eid and (eid, ref) not in pair_edges:
                    lints.append({'code': 'unbacked_prose_ref', 'severity': 'info', 'entity': eid,
                                  'message': f"{eid} mentions [[{ref}]] in prose without a graph relation"})

        cite = (e.get('citation') or '').strip()
        if not cite:
            lints.append({'code': 'missing_citation', 'severity': 'info', 'entity': eid,
                          'message': f"{eid} has no citation"})
        elif not PAGE_LOCATOR_RE.search(cite):
            lints.append({'code': 'missing_page_locator', 'severity': 'info', 'entity': eid,
                          'message': f"{eid} citation lacks a page/section locator ({cite[:50]})"})

    # 3. Load-bearing dependency cycles (DFS)
    color = {}
    reported = set()
    def dfs(u: str, path: list[str]):
        color[u] = 1
        for v in lb_adj.get(u, []):
            if color.get(v) == 1:
                cyc = tuple(sorted(path[path.index(v):]))
                if cyc not in reported:
                    reported.add(cyc)
                    lints.append({'code': 'load_bearing_cycle', 'severity': 'warn', 'entity': v,
                                  'message': f"Cycle in load-bearing relations: {' -> '.join(path[path.index(v):] + [v])}"})
            elif color.get(v, 0) == 0:
                dfs(v, path + [v])
        color[u] = 2

    for eid in by_id:
        if color.get(eid, 0) == 0:
            dfs(eid, [eid])

    return lints
