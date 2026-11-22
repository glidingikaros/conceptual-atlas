"""Non-destructive Changed-Copy Transaction Store for Declarative Theory Packs.

Preserves Promises P1, P2, P3, P5, and P6 for both single-file (.md) and multi-chapter
(directory with manifest.yaml) Theory Packs:
  - Changes collect in store.json apart from the Markdown files (original untouched until accept).
  - Every change has a change id and can be taken back individually, with cascade check ("what stands on it").
  - Preview computes exact in-place Markdown diffs AND re-validates the resulting pack through
    compile_theory_pack + validate_ir(strict_coverage=True) before any write is allowed.
  - Accept backs up every modified file, replaces each file atomically (temp + os.replace), and supports undo.
"""
import copy
import datetime
import difflib
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from ..ir import CORE_REL_TYPES, derive_capabilities, validate_ir
from ..mdlite import render_markdown
from ..theory_pack import compile_theory_pack, parse_yaml_block

VALID_ROLES = {
    'hard_core', 'protective_belt', 'model', 'subtheory', 'mechanism', 'thesis',
    'phenomenon', 'case_warrant', 'anomaly', 'rebuttal', 'revision', 'superseded',
    'axiom', 'theorem', 'criterion', 'primitive',
}


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _replace_whole(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.ca-tmp-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, str(path))
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _chapter_files(pack_path: Path) -> dict[str, Path]:
    if pack_path.is_dir():
        manifest = parse_yaml_block((pack_path / 'manifest.yaml').read_text(encoding='utf-8'))
        names = manifest.get('chapters') or [p.name for p in sorted(pack_path.glob('*.md'))]
        return {name: pack_path / name for name in names}
    return {pack_path.name: pack_path}


def _pack_fingerprint(pack_path: Path) -> str:
    h = hashlib.sha256()
    if pack_path.is_dir() and (pack_path / 'manifest.yaml').exists():
        h.update(b'manifest.yaml\0')
        h.update((pack_path / 'manifest.yaml').read_bytes())
    for name, p in sorted(_chapter_files(pack_path).items()):
        h.update(name.encode('utf-8') + b'\0')
        h.update(p.read_bytes())
    return h.hexdigest()


def _valid_on_ir(doc: dict, c: dict) -> bool:
    by_id = {e['id']: e for e in doc['entities']}
    k = c.get('kind')
    if k == 'rename':
        return c.get('entry') in by_id and bool((c.get('title') or '').strip())
    if k == 'set_role':
        return c.get('entry') in by_id and c.get('role') in VALID_ROLES
    if k == 'retag_era':
        return c.get('entry') in by_id and (c.get('introduced') is None or isinstance(c.get('introduced'), int))
    if k == 'link':
        if c.get('entry') not in by_id or c.get('to') not in by_id or c.get('entry') == c.get('to'):
            return False
        if c.get('rel') not in CORE_REL_TYPES:
            return False
        return not any(r['from'] == c['entry'] and r['to'] == c['to'] and r['rel'] == c['rel'] for r in doc['relations'])
    if k == 'unlink':
        return any(r['from'] == c.get('entry') and r['to'] == c.get('to') and r['rel'] == c.get('rel') for r in doc['relations'])
    if k == 'add_entity':
        eid = c.get('entry') or ''
        return bool(re.fullmatch(r'[a-z0-9][a-z0-9_-]*', eid)) and eid not in by_id and bool((c.get('title') or '').strip())
    return False


def _apply_on_ir(doc: dict, c: dict):
    by_id = {e['id']: e for e in doc['entities']}
    k = c['kind']
    if k == 'rename':
        by_id[c['entry']]['title'] = c['title'].strip()
    elif k == 'set_role':
        by_id[c['entry']]['epistemic_role'] = c['role']
    elif k == 'retag_era':
        era = dict(by_id[c['entry']].get('era') or {})
        if c.get('introduced') is not None:
            era['introduced'] = int(c['introduced'])
        if 'superseded_at' in c:
            era['superseded_at'] = int(c['superseded_at']) if c['superseded_at'] is not None else None
        by_id[c['entry']]['era'] = era
    elif k == 'link':
        rel = c['rel']
        doc['relations'].append({'from': c['entry'], 'to': c['to'], 'rel': rel, 'status': 'drawn', 'era': c.get('era')})
        if rel not in doc['relation_types']:
            doc['relation_types'][rel] = CORE_REL_TYPES[rel]
    elif k == 'unlink':
        doc['relations'] = [r for r in doc['relations'] if not (r['from'] == c['entry'] and r['to'] == c['to'] and r['rel'] == c['rel'])]
    elif k == 'add_entity':
        prose = (c.get('prose') or f"Draft entry for {c['title'].strip()}.").strip()
        ent = {
            'id': c['entry'],
            'kind': c.get('entity_kind') or 'thesis',
            'code': c.get('code') or c['entry'].upper()[:6],
            'title': c['title'].strip(),
            'subtitle': (c.get('subtitle') or '').strip() or None,
            'parent': None,
            'subtheory': c.get('subtheory') or None,
            'stratum': c.get('stratum') or None,
            'loom_col': c.get('loom_col') or None,
            'classifications': [],
            'epistemic_role': c.get('role') if c.get('role') in VALID_ROLES else 'thesis',
            'era': {'introduced': int(c['introduced'])} if c.get('introduced') else None,
            'citation': (c.get('citation') or '').strip() or None,
            'data': {'new': True, 'source_file': c.get('chapter')},
            'facets': [{
                'src': c.get('chapter') or 'staged',
                'where': c['title'].strip(),
                'format': 'html',
                'content': render_markdown(prose),
                'refs': [],
                'status': c.get('role'),
            }],
        }
        doc['entities'].append(ent)
        if ent['kind'] not in doc['kinds']:
            doc['kinds'][ent['kind']] = {'singular': ent['kind'].replace('_', ' ').title(), 'plural': ent['kind'].replace('_', ' ').title() + 's', 'category': 'theoretical'}


def _edit_entity_block_in_text(text: str, eid: str, transform) -> tuple[str, bool]:
    """Locate the fenced ```entity block with `id: <eid>` and edit only its lines in place."""
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].strip() == '```entity':
            start = i
            j = i + 1
            while j < len(lines) and lines[j].strip() != '```':
                j += 1
            block = lines[start + 1:j]
            if any(re.match(rf'^id:\s*{re.escape(eid)}\s*$', b.strip()) for b in block):
                new_block = transform(list(block))
                lines[start + 1:j] = new_block
                # Also update the immediately preceding ## Heading {#eid} if title changed
                return '\n'.join(lines), True
            i = j + 1
            continue
        i += 1
    return text, False


def _format_era_inline(era: dict) -> str:
    parts = []
    if era.get('introduced') is not None:
        parts.append(f"introduced: {int(era['introduced'])}")
    if era.get('revised'):
        parts.append(f"revised: [{', '.join(str(int(x)) for x in era['revised'])}]")
    if era.get('superseded_at') is not None:
        parts.append(f"superseded_at: {int(era['superseded_at'])}")
    return '{ ' + ', '.join(parts) + ' }'


def _apply_change_to_texts(texts: dict[str, str], c: dict, default_chapter: str):
    k = c['kind']
    if k == 'add_entity':
        ch = c.get('chapter') if c.get('chapter') in texts else default_chapter
        eid = c['entry']
        title = c['title'].strip()
        prose = (c.get('prose') or f'Draft passage for {title}.').strip()
        yml = [
            f'id: {eid}',
            f"kind: {c.get('entity_kind') or 'thesis'}",
            f"code: {c.get('code') or eid.upper()[:6]}",
            f'title: {title}',
        ]
        if (c.get('subtitle') or '').strip():
            yml.append(f"subtitle: {c['subtitle'].strip()}")
        if c.get('subtheory'):
            yml.append(f"subtheory: {c['subtheory']}")
        if c.get('stratum'):
            yml.append(f"stratum: {c['stratum']}")
        if c.get('loom_col'):
            yml.append(f"loom_col: {c['loom_col']}")
        if c.get('role') in VALID_ROLES:
            yml.append(f"epistemic_role: {c['role']}")
        if c.get('introduced'):
            yml.append(f"era: {{ introduced: {int(c['introduced'])} }}")
        if (c.get('citation') or '').strip():
            yml.append(f'citation: "{c["citation"].strip()}"')
        snippet = f"\n\n## {title} {{#{eid}}}\n\n```entity\n" + '\n'.join(yml) + f"\n```\n\n{prose}\n"
        texts[ch] = texts[ch].rstrip('\n') + snippet
        return

    eid = c['entry']
    for name in list(texts.keys()):
        if k == 'rename':
            new_title = c['title'].strip()
            def tx(blk):
                for idx, ln in enumerate(blk):
                    if ln.startswith('title:'):
                        blk[idx] = f'title: {new_title}'
                        return blk
                blk.append(f'title: {new_title}')
                return blk
            updated, hit = _edit_entity_block_in_text(texts[name], eid, tx)
            if hit:
                updated = re.sub(rf'^(#{{1,4}})\s+.*?\s+\{{#{re.escape(eid)}\}}\s*$', rf'\1 {new_title} {{#{eid}}}', updated, flags=re.M)
                texts[name] = updated
                return
        elif k == 'set_role':
            role = c['role']
            def tx(blk):
                for idx, ln in enumerate(blk):
                    if ln.startswith('epistemic_role:'):
                        blk[idx] = f'epistemic_role: {role}'
                        return blk
                blk.append(f'epistemic_role: {role}')
                return blk
            updated, hit = _edit_entity_block_in_text(texts[name], eid, tx)
            if hit:
                texts[name] = updated
                return
        elif k == 'retag_era':
            def tx(blk):
                for idx, ln in enumerate(blk):
                    if ln.startswith('era:'):
                        cur = parse_yaml_block(ln).get('era') or {}
                        if c.get('introduced') is not None:
                            cur['introduced'] = int(c['introduced'])
                        if 'superseded_at' in c:
                            if c['superseded_at'] is None:
                                cur.pop('superseded_at', None)
                            else:
                                cur['superseded_at'] = int(c['superseded_at'])
                        blk[idx] = f'era: {_format_era_inline(cur)}'
                        return blk
                cur = {}
                if c.get('introduced') is not None:
                    cur['introduced'] = int(c['introduced'])
                if c.get('superseded_at') is not None:
                    cur['superseded_at'] = int(c['superseded_at'])
                blk.append(f'era: {_format_era_inline(cur)}')
                return blk
            updated, hit = _edit_entity_block_in_text(texts[name], eid, tx)
            if hit:
                texts[name] = updated
                return
        elif k == 'link':
            entry_line = f"  - {{ rel: {c['rel']}, to: {c['to']}" + (f", era: {int(c['era'])}" if c.get('era') else '') + ' }'
            def tx(blk):
                r_idx = next((idx for idx, ln in enumerate(blk) if ln.strip() == 'relations:'), None)
                if r_idx is not None:
                    ins = r_idx + 1
                    while ins < len(blk) and blk[ins].startswith('  '):
                        ins += 1
                    blk.insert(ins, entry_line)
                else:
                    blk.extend(['relations:', entry_line])
                return blk
            updated, hit = _edit_entity_block_in_text(texts[name], eid, tx)
            if hit:
                texts[name] = updated
                return
        elif k == 'unlink':
            def tx(blk):
                out = []
                for ln in blk:
                    if ln.strip().startswith('- {') and re.search(rf'\brel:\s*{re.escape(c["rel"])}\b', ln) and re.search(rf'\bto:\s*{re.escape(c["to"])}\b', ln):
                        continue
                    out.append(ln)
                # Drop dangling empty `relations:` header
                r_idx = next((idx for idx, ln in enumerate(out) if ln.strip() == 'relations:'), None)
                if r_idx is not None and (r_idx + 1 == len(out) or not out[r_idx + 1].startswith('  ')):
                    del out[r_idx]
                return out
            updated, hit = _edit_entity_block_in_text(texts[name], eid, tx)
            if hit:
                texts[name] = updated
                return


def describe_change(c: dict) -> str:
    k = c['kind']
    if k == 'rename':
        return f"Rename {c['entry']} → “{c['title']}”"
    if k == 'set_role':
        return f"Set role of {c['entry']} → {c['role']}"
    if k == 'retag_era':
        parts = []
        if c.get('introduced') is not None:
            parts.append(f"introduced {c['introduced']}")
        if 'superseded_at' in c:
            parts.append(f"superseded {c['superseded_at']}" if c['superseded_at'] else 'not superseded')
        return f"Retag era of {c['entry']} ({', '.join(parts)})"
    if k == 'link':
        return f"Link {c['entry']} —[{c['rel']}]→ {c['to']}"
    if k == 'unlink':
        return f"Remove link {c['entry']} —[{c['rel']}]→ {c['to']}"
    if k == 'add_entity':
        return f"Add {c.get('entity_kind', 'thesis')} {c['entry']} “{c['title']}”"
    return str(c)


class TheoryPackStore:
    def __init__(self, pack_path: Path, data_dir: Path):
        self.pack_path = Path(pack_path)
        self.data_dir = Path(data_dir)
        self.store_file = self.data_dir / 'store.json'
        self.backup_dir = self.data_dir / 'backups'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.store = self._load_store()

    def _load_store(self) -> dict:
        if self.store_file.exists():
            return json.loads(self.store_file.read_text(encoding='utf-8'))
        return {'next_cid': 0, 'copy': None}

    def _save_store(self):
        _replace_whole(self.store_file, json.dumps(self.store, ensure_ascii=False, indent=2) + '\n')

    def _replay(self, base_doc: dict, changes: list) -> tuple[dict, list]:
        doc = copy.deepcopy(base_doc)
        bad = []
        for c in changes:
            if _valid_on_ir(doc, c):
                _apply_on_ir(doc, c)
            else:
                bad.append(c['id'])
        doc['capabilities'] = derive_capabilities(doc)
        return doc, bad

    def picture(self) -> tuple[dict, dict]:
        base_doc = compile_theory_pack(self.pack_path)
        cp = self.store.get('copy')
        if not cp:
            return base_doc, {
                'editable': True,
                'adapter': 'theory_pack',
                'copy': None,
                'chapters': list(_chapter_files(self.pack_path).keys()),
                'undo': self.undo_candidate(),
                'fingerprint': _pack_fingerprint(self.pack_path),
            }
        doc, bad = self._replay(base_doc, cp['changes'])
        bad_set = set(bad)
        copy_view = {
            'cid': cp['cid'],
            'rev': cp['rev'],
            'changes': [dict(c, text=describe_change(c), bad=(c['id'] in bad_set)) for c in cp['changes']],
        }
        return doc, {
            'editable': True,
            'adapter': 'theory_pack',
            'copy': copy_view,
            'chapters': list(_chapter_files(self.pack_path).keys()),
            'undo': self.undo_candidate(),
            'fingerprint': _pack_fingerprint(self.pack_path),
        }

    def change(self, g: dict) -> dict:
        base_doc = compile_theory_pack(self.pack_path)
        cp = self.store.get('copy')
        if cp and g.get('id') in cp.get('known', []):
            return {'outcome': 'repeat', 'message': ''}
        cur_doc, _ = self._replay(base_doc, cp['changes'] if cp else [])
        if not _valid_on_ir(cur_doc, g):
            return {'outcome': 'does-not-apply', 'message': 'That change does not apply to the Theory Pack as it stands.'}
        if cp is None:
            self.store['next_cid'] += 1
            cp = {'cid': self.store['next_cid'], 'base': _pack_fingerprint(self.pack_path), 'rev': 0, 'changes': [], 'known': []}
            self.store['copy'] = cp
        cp['changes'].append(g)
        cp['known'].append(g['id'])
        cp['rev'] += 1
        self._save_store()
        return {'outcome': 'none', 'message': f'Staged in changed copy: {describe_change(g)}'}

    def take_back(self, cid: str, confirm: bool = False) -> dict:
        cp = self.store.get('copy')
        if not cp:
            return {'outcome': 'no-copy', 'message': 'There is no changed copy.'}
        if not any(c['id'] == cid for c in cp['changes']):
            return {'outcome': 'gone', 'message': 'That change is no longer in the copy.'}
        base_doc = compile_theory_pack(self.pack_path)
        _, bad_before = self._replay(base_doc, cp['changes'])
        without = [c for c in cp['changes'] if c['id'] != cid]
        _, bad_after = self._replay(base_doc, without)
        stands = [x for x in bad_after if x not in set(bad_before)]
        if stands and not confirm:
            return {'outcome': 'stands-on', 'detail': stands, 'message': 'Other staged changes stand on this one.'}
        drop = set(stands) | {cid}
        cp['changes'] = [c for c in cp['changes'] if c['id'] not in drop]
        cp['rev'] += 1
        self._save_store()
        return {'outcome': 'none', 'message': 'Taken back from the changed copy.'}

    def throw_away(self) -> dict:
        self.store['copy'] = None
        self._save_store()
        return {'outcome': 'none', 'message': 'Changed copy thrown away. Source files untouched.'}

    def _prepare_texts(self) -> tuple[str, dict[str, str], dict[str, str], list]:
        cp = self.store.get('copy')
        if not cp or not cp['changes']:
            return 'refusedEmpty', {}, {}, ['The changed copy holds no change to accept.']
        base_doc = compile_theory_pack(self.pack_path)
        _, bad = self._replay(base_doc, cp['changes'])
        if bad:
            return 'refusedBad', {}, {}, ['Some staged changes no longer apply; take them back first.']

        files = _chapter_files(self.pack_path)
        orig = {name: p.read_text(encoding='utf-8') for name, p in files.items()}
        new = dict(orig)
        default_ch = list(files.keys())[-1]
        for c in cp['changes']:
            _apply_change_to_texts(new, c, default_ch)

        # Fail-closed validation on a temporary materialization before touching real files!
        with tempfile.TemporaryDirectory(prefix='ca-tp-validate-') as td:
            tdp = Path(td)
            if self.pack_path.is_dir():
                (tdp / 'manifest.yaml').write_text((self.pack_path / 'manifest.yaml').read_text(encoding='utf-8'), encoding='utf-8')
                for name, txt in new.items():
                    (tdp / name).write_text(txt, encoding='utf-8')
                compiled = compile_theory_pack(tdp)
            else:
                only = next(iter(new.keys()))
                (tdp / only).write_text(new[only], encoding='utf-8')
                compiled = compile_theory_pack(tdp / only)
            errs = validate_ir(compiled, strict_coverage=True, check_jsonschema=True)
            if errs:
                return 'refusedInvalid', orig, new, errs
        return 'none', orig, new, []

    def preview(self) -> dict:
        outcome, orig, new, errs = self._prepare_texts()
        if outcome != 'none':
            return {'outcome': outcome, 'message': '; '.join(errs)}
        diffs = {}
        for name in orig:
            if orig[name] != new[name]:
                diffs[name] = ''.join(difflib.unified_diff(
                    orig[name].splitlines(keepends=True),
                    new[name].splitlines(keepends=True),
                    fromfile=f'{name} (on disk)',
                    tofile=f'{name} (after accept)',
                    n=3,
                ))
        return {
            'outcome': 'none',
            'fingerprint': _pack_fingerprint(self.pack_path),
            'cid': self.store['copy']['cid'],
            'changes': [describe_change(c) for c in self.store['copy']['changes']],
            'diffs': diffs,
        }

    def accept(self, expected_fingerprint: str | None = None) -> dict:
        cur_fp = _pack_fingerprint(self.pack_path)
        if expected_fingerprint and expected_fingerprint != cur_fp:
            return {'outcome': 'stale', 'message': 'Source files changed on disk since preview. Review again before accepting.'}
        outcome, orig, new, errs = self._prepare_texts()
        if outcome != 'none':
            return {'outcome': outcome, 'message': '; '.join(errs)}
        cp = self.store['copy']
        files = _chapter_files(self.pack_path)
        changed_names = [n for n in orig if orig[n] != new[n]]
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        bdir = self.backup_dir / f"{stamp}-copy{cp['cid']}"
        bdir.mkdir(parents=True, exist_ok=True)
        meta = {'cid': cp['cid'], 'date': stamp, 'changes': cp['changes'], 'files': {}}
        for name in changed_names:
            (bdir / name).write_text(orig[name], encoding='utf-8')
            meta['files'][name] = {'path': str(files[name]), 'sha256_before': _sha(orig[name]), 'sha256_written': _sha(new[name])}
        _replace_whole(bdir / 'backup.json', json.dumps(meta, ensure_ascii=False, indent=2) + '\n')
        for name in changed_names:
            _replace_whole(files[name], new[name])
        self.store['copy'] = None
        self._save_store()
        return {'outcome': 'accepted', 'message': f"Accepted copy {cp['cid']}: updated {len(changed_names)} chapter file(s) with backup."}

    def undo_candidate(self) -> dict | None:
        if not self.backup_dir.is_dir():
            return None
        best = None
        for entry in self.backup_dir.iterdir():
            mp = entry / 'backup.json'
            if not mp.exists():
                continue
            meta = json.loads(mp.read_text(encoding='utf-8'))
            ok = True
            for name, info in meta.get('files', {}).items():
                p = Path(info['path'])
                if not p.exists() or _sha(p.read_text(encoding='utf-8')) != info['sha256_written']:
                    ok = False
                    break
            if ok:
                mt = mp.stat().st_mtime
                if best is None or mt > best[0]:
                    best = (mt, entry.name, meta)
        if not best:
            return None
        _, folder, meta = best
        return {'folder': folder, 'cid': meta['cid'], 'date': meta['date'], 'changes': len(meta.get('changes', []))}

    def undo_accept(self, folder: str) -> dict:
        cand = self.undo_candidate()
        if not cand or cand['folder'] != folder:
            return {'outcome': 'undo-unavailable', 'message': 'Cannot undo: a file changed since that accept.'}
        bdir = self.backup_dir / folder
        meta = json.loads((bdir / 'backup.json').read_text(encoding='utf-8'))
        for name, info in meta['files'].items():
            _replace_whole(Path(info['path']), (bdir / name).read_text(encoding='utf-8'))
        # Put changes back into a fresh changed copy if none open
        if self.store.get('copy') is None:
            self.store['next_cid'] += 1
            self.store['copy'] = {
                'cid': self.store['next_cid'],
                'base': _pack_fingerprint(self.pack_path),
                'rev': 1,
                'changes': meta.get('changes', []),
                'known': [c['id'] for c in meta.get('changes', [])],
            }
            self._save_store()
        return {'outcome': 'undo-done', 'message': f"Undone accept of copy {meta['cid']}; changes restored into the changed copy."}
