"""Declarative Theory Pack (single .md or multi-chapter directory with manifest.yaml) -> Canonical IR v1.

Enforces Promise P3 across every chapter file: every non-blank content line outside
frontmatter/fences must belong to a declared entity, and every relation endpoint + inline
[[ref]] must resolve cleanly across the entire pack.
"""
import re
from pathlib import Path

from .ir import CORE_REL_TYPES, derive_capabilities, sha256_file
from .mdlite import render_markdown

HEADING_RE = re.compile(r'^(#{1,4})\s+(.*?)(?:\s+\{#([a-z0-9_-]+)\})?\s*$')
REF_RE = re.compile(r'\[\[([a-z0-9_-]+)(?:\|[^\]]+)?\]\]')
CODE_SPAN_RE = re.compile(r'`[^`]+`')


def parse_yaml_block(text: str):
    """Parse YAML frontmatter, manifest, or entity block (PyYAML when available, stdlib fallback)."""
    try:
        import yaml
        return yaml.safe_load(text) or {}
    except ImportError:
        pass

    def parse_scalar(s: str):
        s = s.strip()
        if not s or s in ('null', '~'):
            return None
        if s == 'true':
            return True
        if s == 'false':
            return False
        if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
            return s[1:-1]
        if re.fullmatch(r'-?\d+', s):
            return int(s)
        if s.startswith('[') and s.endswith(']'):
            inner = s[1:-1].strip()
            return [parse_scalar(x) for x in inner.split(',')] if inner else []
        if s.startswith('{') and s.endswith('}'):
            out, inner = {}, s[1:-1].strip()
            parts, buf, depth = [], [], 0
            for ch in inner:
                if ch in '[{':
                    depth += 1
                elif ch in ']}':
                    depth -= 1
                if ch == ',' and depth == 0:
                    parts.append(''.join(buf))
                    buf = []
                else:
                    buf.append(ch)
            if buf:
                parts.append(''.join(buf))
            for p in parts:
                k, _, v = p.partition(':')
                out[k.strip()] = parse_scalar(v)
            return out
        return s

    root, lines, i = {}, text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith('#'):
            i += 1
            continue
        if not line.startswith(' '):
            k, _, v = line.partition(':')
            k, v = k.strip(), v.strip()
            if v:
                root[k] = parse_scalar(v)
                i += 1
            else:
                items = []
                i += 1
                while i < len(lines) and (lines[i].startswith('  ') or not lines[i].strip()):
                    s = lines[i].strip()
                    if not s:
                        i += 1
                        continue
                    if s.startswith('- '):
                        rest = s[2:].strip()
                        if rest.startswith('{'):
                            items.append(parse_scalar(rest))
                        else:
                            obj = {}
                            if ':' in rest:
                                fk, _, fv = rest.partition(':')
                                obj[fk.strip()] = parse_scalar(fv)
                            i += 1
                            while i < len(lines) and lines[i].startswith('    '):
                                ss = lines[i].strip()
                                if ':' in ss:
                                    fk, _, fv = ss.partition(':')
                                    obj[fk.strip()] = parse_scalar(fv)
                                i += 1
                            items.append(obj)
                            continue
                    i += 1
                root[k] = items
        else:
            i += 1
    return root


def _parse_chapter(path: Path, entities: list, entity_by_id: dict, relations: list, raw_prose: list, skip_frontmatter: bool = False):
    raw = path.read_text(encoding='utf-8')
    lines = raw.splitlines()
    consumed = set()
    start_idx = 0
    meta = None
    if lines and lines[0].strip() == '---':
        fm_end = next(i for i in range(1, len(lines)) if lines[i].strip() == '---')
        if not skip_frontmatter:
            meta = parse_yaml_block('\n'.join(lines[1:fm_end]))
        consumed.update(range(0, fm_end + 1))
        start_idx = fm_end + 1

    current_id = None
    prose_buf, prose_lines = [], []

    def flush_prose():
        nonlocal prose_buf, prose_lines
        if current_id and prose_buf:
            text = '\n'.join(prose_buf).strip()
            if text:
                raw_prose.append((path.name, current_id, prose_lines[0] + 1, prose_lines[-1] + 1, text))
                consumed.update(prose_lines)
        prose_buf, prose_lines = [], []

    i = start_idx
    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()
        if not stripped or stripped == '---':
            if prose_buf:
                prose_buf.append('')
            consumed.add(i)
            i += 1
            continue
        mh = HEADING_RE.match(ln)
        if mh:
            flush_prose()
            consumed.add(i)
            current_id = mh.group(3)
            i += 1
            continue
        if stripped == '```entity':
            flush_prose()
            start = i
            i += 1
            block = []
            while i < len(lines) and lines[i].strip() != '```':
                block.append(lines[i])
                i += 1
            consumed.update(range(start, i + 1))
            data = parse_yaml_block('\n'.join(block))
            eid = data['id']
            current_id = eid
            ent = {
                'id': eid,
                'kind': data['kind'],
                'code': data.get('code'),
                'title': data['title'],
                'subtitle': data.get('subtitle'),
                'parent': data.get('parent'),
                'subtheory': data.get('subtheory'),
                'stratum': data.get('stratum'),
                'loom_col': data.get('loom_col'),
                'classifications': data.get('classifications', []),
                'epistemic_role': data.get('epistemic_role'),
                'era': data.get('era'),
                'citation': data.get('citation'),
                'data': {'source_file': path.name, 'source_line': start + 1},
                'facets': [],
            }
            entities.append(ent)
            entity_by_id[eid] = ent
            for r in data.get('relations', []) or []:
                relations.append({
                    'from': eid,
                    'to': r['to'],
                    'rel': r['rel'],
                    'status': r.get('status', 'stated'),
                    'era': r.get('era'),
                    'note': r.get('note'),
                    'source_ref': f'{path.name}:{start + 1}',
                })
            i += 1
            continue
        prose_buf.append(ln)
        prose_lines.append(i)
        i += 1
    flush_prose()

    content_lines = [idx for idx, l in enumerate(lines) if l.strip() and l.strip() != '---']
    unplaced = [idx for idx in content_lines if idx not in consumed]
    not_placed = [{
        'src': path.name, 'line': idx + 1, 'text': lines[idx][:100],
        'why': 'unattached prose line outside entity section',
    } for idx in unplaced]
    cov_entry = {'src': path.name, 'content_lines': len(content_lines), 'placed_lines': len(content_lines) - len(unplaced)}
    src_entry = {'path': str(path), 'sha256': sha256_file(path), 'role': 'theory_pack_chapter', 'lines': len(lines)}
    return meta, cov_entry, not_placed, src_entry


def compile_theory_pack(path: Path) -> dict:
    """Compile either a single .md Theory Pack or a directory containing manifest.yaml + *.md chapters."""
    path = Path(path)
    entities, relations, raw_prose = [], [], []
    entity_by_id = {}
    cov_files, not_placed, sources = [], [], []

    if path.is_dir():
        manifest_path = path / 'manifest.yaml'
        if not manifest_path.exists():
            raise ValueError(f'{path}: multi-file Theory Pack directory requires manifest.yaml')
        meta = parse_yaml_block(manifest_path.read_text(encoding='utf-8'))
        sources.append({'path': str(manifest_path), 'sha256': sha256_file(manifest_path), 'role': 'manifest', 'lines': len(manifest_path.read_text(encoding='utf-8').splitlines())})
        chapters = [path / name for name in meta.get('chapters', [])] if meta.get('chapters') else sorted(path.glob('*.md'))
        for ch in chapters:
            _m, cf, np, se = _parse_chapter(ch, entities, entity_by_id, relations, raw_prose, skip_frontmatter=True)
            cov_files.append(cf)
            not_placed.extend(np)
            sources.append(se)
        home_path = str(path)
    else:
        meta, cf, np, se = _parse_chapter(path, entities, entity_by_id, relations, raw_prose, skip_frontmatter=False)
        if not meta:
            raise ValueError(f'{path}: Theory Pack must start with YAML frontmatter (---)')
        cov_files.append(cf)
        not_placed.extend(np)
        sources.append(se)
        home_path = str(path)

    titles = {e['id']: e['title'] for e in entities}
    roles = {e['id']: e.get('epistemic_role') or '' for e in entities}
    for src_name, eid, lstart, lend, text in raw_prose:
        no_code = CODE_SPAN_RE.sub('', text)
        refs = sorted(set(REF_RE.findall(no_code)))
        entity_by_id[eid]['facets'].append({
            'src': src_name,
            'where': entity_by_id[eid]['title'],
            'line_start': lstart,
            'line_end': lend,
            'format': 'html',
            'content': render_markdown(text, titles=titles, roles=roles),
            'refs': refs,
            'status': entity_by_id[eid].get('epistemic_role'),
        })

    cls_list = meta.get('classifications', [])
    for c in cls_list:
        c['member_ids'] = [e['id'] for e in entities if c['id'] in e.get('classifications', [])]
        c.setdefault('root_entity', None)

    used_rels = sorted({r['rel'] for r in relations})
    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': meta['id'],
            'title': meta['title'],
            'subtitle': meta.get('subtitle', ''),
            'version': str(meta.get('version', '0.1')),
            'updated': str(meta.get('updated', '')),
            'kind': meta.get('kind', 'theory'),
            'editable': bool(meta.get('editable', True)),
            'home': {'adapter': 'theory_pack', 'record_path': home_path},
            'sources': sources,
            'plugins': meta.get('plugins', []),
        },
        'kinds': {
            k: {'singular': k.replace('_', ' ').title(), 'plural': k.replace('_', ' ').title() + 's', 'category': 'theoretical'}
            for k in sorted({e['kind'] for e in entities})
        },
        'relation_types': {r: CORE_REL_TYPES[r] for r in used_rels},
        'eras': meta.get('eras', []),
        'strata': meta.get('strata', []),
        'loom_columns': meta.get('loom_columns', []),
        'classifications': cls_list,
        'entities': entities,
        'relations': relations,
        'overlays': [],
        'coverage': {'files': cov_files, 'not_placed': not_placed},
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return doc
