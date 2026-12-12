"""Read-only adapter: Draftline Argument Analysis + Conceptual Verifier Stage A -> Canonical IR v1.

Strictly read-only against ~/kb/research/000_projects/stemma/2026-11-22-conceptual-verifier-experiment/.
Never modifies Draftline or experiment artifacts. Emits private IR v1 with:
  - Entities: documents, sections, and moves (carrying v2 commitment specs in data.commitment)
  - Relations: part_of hierarchy + argumentative support/rebuttal/qualification edges
  - Overlay 'epistemic-verification-stage-a': real StealthGPT pairs (dual-annotator labels,
    arm flags, deterministic propagation) + 100 synthetic Stage A benchmark items + live scorecard
    (automatically ingests arms e/f/g when judgments/{e,f,g}.json appear on disk).
"""
from collections import defaultdict
import json
import math
import os
from pathlib import Path

from ..ir import CORE_REL_TYPES, derive_capabilities, sha256_file
from ..mdlite import render_markdown

DEFAULT_EXP_DIR = (
    Path(os.environ.get('CA_KB_DIR', '~/kb')).expanduser()
    / 'research/000_projects/stemma/2026-11-22-conceptual-verifier-experiment'
)

MOVE_KIND_TO_LOOM = {
    'claim': 'c0-setup',
    'setup': 'c0-setup',
    'question': 'c0-setup',
    'frame': 'c0-setup',
    'definition': 'c0-setup',
    'reason': 'c1-support',
    'evidence': 'c1-support',
    'example': 'c1-support',
    'distinction': 'c1-support',
    'mechanism': 'c1-support',
    'counter': 'c2-tension',
    'concession': 'c2-tension',
    'qualification': 'c2-tension',
    'rebuttal': 'c2-tension',
    'objection': 'c2-tension',
    'synthesis': 'c3-thesis',
    'handoff': 'c3-thesis',
    'implication': 'c3-thesis',
    'conclusion': 'c3-thesis',
}

MOVE_KIND_TO_ROLE = {
    'claim': 'thesis',
    'setup': 'phenomenon',
    'question': 'phenomenon',
    'reason': 'mechanism',
    'evidence': 'case_warrant',
    'example': 'case_warrant',
    'distinction': 'criterion',
    'counter': 'anomaly',
    'concession': 'anomaly',
    'qualification': 'protective_belt',
    'rebuttal': 'rebuttal',
    'synthesis': 'thesis',
    'handoff': 'revision',
}


def _load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def _clean_json_val(obj):
    """Replace NaN/Inf floats with None so embedded JSON is strictly RFC 8259 valid."""
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {k: _clean_json_val(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_clean_json_val(v) for v in obj]
    return obj


def _norm_consensus(label: str | None, verdicts: list | None = None) -> str:
    if label == 'not':
        if verdicts and all(v == 'lost' for v in verdicts):
            return 'lost'
        return 'changed'
    if label == 'disputed':
        return 'disagreed'
    if label in ('preserved', 'changed', 'lost', 'disagreed', 'unsure'):
        return label
    return 'unlabelled'


def _provenance_kind(pair: dict) -> str:
    inp = pair.get('input') or {}
    if not inp.get('recoverable'):
        return 'unrecoverable'
    if inp.get('basedOnKind') == 'humanized' and inp.get('basedOnSource') == 'stealthgpt':
        return 'chained_retry'
    return 'recoverable'


def _extract_arm_unit(judg: dict, arm: str, unit_id: str, move_id: str | None = None) -> dict | None:
    """Normalize a single arm's judgment on a synthetic item or real-pair move."""
    if arm == 'a_hash':
        raw = (judg.get('a') or {}).get(unit_id)
        if not raw:
            return None
        return {'flag': bool(raw.get('flagHash')), 'silent': not bool(raw.get('flagHash')), 'unsure': False}
    if arm == 'a_quote':
        raw = (judg.get('a') or {}).get(unit_id)
        if not raw:
            return None
        if move_id and isinstance(raw.get('moves'), dict):
            mv = raw['moves'].get(move_id)
            if mv is None:
                return None
            return {'flag': bool(mv.get('flag')), 'silent': not bool(mv.get('flag')), 'unsure': False}
        if 'flagQuote' not in raw:
            return None
        return {
            'flag': bool(raw.get('flagQuote')),
            'silent': not bool(raw.get('flagQuote')),
            'unsure': False,
            'goneQuotes': raw.get('goneQuotes') or [],
        }

    src_key = {'b': 'b', 'c_dice': 'c-dice', 'c_labse': 'c-labse', 'e': 'e', 'f': 'f', 'g': 'g'}.get(arm)
    raw = (judg.get(src_key) or {}).get(unit_id) if src_key else None
    if not raw:
        return None
    if move_id and isinstance(raw.get('moves'), dict):
        mv = raw['moves'].get(move_id)
        if isinstance(mv, dict):
            out = {
                'flag': bool(mv.get('flag')),
                'silent': bool(mv.get('silent', not mv.get('flag'))),
                'unsure': bool(mv.get('unsure', False)),
            }
            if 'score' in mv and mv['score'] is not None:
                out['score'] = round(float(mv['score']), 3)
            if 'verdict' in mv:
                out['verdict'] = mv['verdict']
            if 'dims' in mv:
                out['dims'] = mv['dims']
            return out
    if 'flag' not in raw:
        return None
    out = {
        'flag': bool(raw.get('flag')),
        'silent': bool(raw.get('silent', not raw.get('flag'))),
        'unsure': bool(raw.get('unsure', False)),
    }
    if 'score' in raw and raw['score'] is not None:
        out['score'] = round(float(raw['score']), 3)
    if 'fired' in raw and raw['fired']:
        out['fired'] = raw['fired']
    if 'verdict' in raw:
        out['verdict'] = raw['verdict']
    if 'dims' in raw:
        out['dims'] = raw['dims']
    if 'note' in raw:
        out['note'] = raw['note']
    return out


def _compute_propagation(moves: list[dict]) -> dict:
    """Deterministic forward propagation along positive move.supports edges.

    Any changed, lost, or annotator-disagreed supporting move propagates 'compromised_upstream'
    to moves it positively supports (rebuttal/counter edges are excluded from positive support).
    """
    by_id = {m['id']: m for m in moves}
    changed_ids = {m['id'] for m in moves if m.get('consensus') in ('changed', 'lost')}
    disagreed_ids = {m['id'] for m in moves if m.get('consensus') == 'disagreed'}
    compromised_ids = changed_ids | disagreed_ids
    # edges: child positively supports parent -> parent depends on child
    children_of = defaultdict(list)
    for m in moves:
        mkind = (m.get('kind') or '').lower()
        if mkind in ('rebuttal', 'counter'):
            continue
        sup = m.get('supports')
        if isinstance(sup, str) and sup in by_id:
            children_of[sup].append(m['id'])
        elif isinstance(sup, list):
            for s in sup:
                if s in by_id:
                    children_of[s].append(m['id'])

    # Reverse adjacency: child -> list of targets it supports
    supports_targets = defaultdict(list)
    for parent, kids in children_of.items():
        for k in kids:
            supports_targets[k].append(parent)

    propagated_from: dict[str, set[str]] = defaultdict(set)
    for cid in compromised_ids:
        seen = {cid}
        stack = [cid]
        while stack:
            cur = stack.pop()
            for nxt in supports_targets.get(cur, []):
                if nxt not in seen:
                    seen.add(nxt)
                    propagated_from[nxt].add(cid)
                    stack.append(nxt)

    direct_core = [
        m['id'] for m in moves
        if m['id'] in compromised_ids and (m.get('main') or (m.get('commitment') or {}).get('weight') == 'core')
    ]
    indirect_core = [
        m['id'] for m in moves
        if m['id'] not in compromised_ids
        and m['id'] in propagated_from
        and (m.get('main') or (m.get('commitment') or {}).get('weight') == 'core')
    ]
    return {
        'direct_changed': sorted(changed_ids),
        'direct_disagreed': sorted(disagreed_ids),
        'direct_core_compromised': direct_core,
        'upstream_core_compromised': indirect_core,
        'propagated_map': {k: sorted(v) for k, v in propagated_from.items()},
    }


def compile_epistemic_verifier(exp_dir: Path | None = None) -> dict:
    """Compile Draftline baselines + Stage A conceptual verifier experiment into Canonical IR v1."""
    root = Path(exp_dir) if exp_dir else DEFAULT_EXP_DIR
    texts = _load_json(root / 'corpus/texts.json')
    v2_commitments = (_load_json(root / 'snapshots/v2-commitments.json')).get('commitments', {})
    real_pairs_raw = _load_json(root / 'corpus/real-pairs.json')
    synth_raw = _load_json(root / 'items/synthetic-items.json')
    packet_key = _load_json(root / 'packet/key.json')
    agreement = _load_json(root / 'results/agreement.json') if (root / 'results/agreement.json').exists() else {}
    stage_a = _load_json(root / 'results/stage-a.json') if (root / 'results/stage-a.json').exists() else {}

    # Load dual annotator label files if present
    label_files = sorted((root / 'labels').glob('*.json')) if (root / 'labels').exists() else []
    annotators = []
    for lf in label_files[:2]:
        ld = _load_json(lf)
        annotators.append({
            'file': lf.name,
            'name': ld.get('annotator') or lf.stem,
            'labels': ld.get('labels') or {},
        })

    # Load all available arm judgment files (deterministic + any completed LLM arms e/f/g)
    judg: dict[str, dict] = {}
    for arm_file in ('a', 'b', 'c-dice', 'c-labse', 'e', 'f', 'g'):
        jp = root / 'judgments' / f'{arm_file}.json'
        if jp.exists():
            judg[arm_file] = _load_json(jp)

    # Index packet units for reverse lookup: (pair_id, move_id) -> unit_id, (pair_id, 'add') -> unit_id, item_id -> unit_id
    real_move_unit: dict[tuple[str, str], str] = {}
    real_add_unit: dict[str, str] = {}
    synth_unit: dict[str, str] = {}
    for uid, meta in (packet_key.get('units') or {}).items():
        k = meta.get('kind')
        if k == 'real-move':
            real_move_unit[(meta['pair'], meta['move'])] = uid
        elif k == 'real-pair':
            real_add_unit[meta['pair']] = uid
        elif k == 'synthetic':
            synth_unit[meta['item']] = uid

    # Load baseline readings: prefer draft-layer readings for humanized sections
    stamped_by_doc: dict[str, dict] = {}
    for sp in sorted((root / 'baselines/stamped').glob('*.argument.json')):
        sd = _load_json(sp)
        stamped_by_doc[sd['documentId']] = sd

    draft_sec_override: dict[tuple[str, str], dict] = {}
    for dp in sorted((root / 'baselines/draft-readings').glob('*.draft-reading.stamped.json')):
        dd = _load_json(dp)
        doc_id = dd['documentId']
        for sec in dd.get('sections', []):
            sid = sec.get('sectionId') or sec.get('id')
            if sid:
                draft_sec_override[(doc_id, sid)] = sec

    # Build IR entities and relations across all 4 Draftline documents
    entities: list[dict] = []
    relations: list[dict] = []
    rel_seen: set[tuple[str, str, str]] = set()

    def add_rel(src: str, dst: str, rel: str, note: str | None = None):
        if src == dst or (src, dst, rel) in rel_seen:
            return
        rel_seen.add((src, dst, rel))
        relations.append({
            'from': src, 'to': dst, 'rel': rel, 'directed': True,
            'status': 'stated', 'era': None, 'note': note, 'source_ref': None,
        })

    # Track real-pair verdicts per corpus move entity so drawer can surface them
    verdicts_by_entity: dict[str, list[dict]] = defaultdict(list)

    # First index section title & draft text from corpus/texts.json
    doc_meta_by_id: dict[str, dict] = {}
    sec_text_by_key: dict[tuple[str, str], dict] = {}
    for d in texts.get('documents', []):
        doc_meta_by_id[d['id']] = d
        for s in d.get('sections', []):
            sec_text_by_key[(d['id'], s['id'])] = s

    # Map real-pair draft readings & commitments into entities
    # Real pairs carry exact draft-reading moves + commitments for humanized sections
    pair_moves_by_sec: dict[tuple[str, str], list[dict]] = {}
    pair_commits_by_sec: dict[tuple[str, str], dict] = {}
    for pair in real_pairs_raw.get('pairs', []):
        if pair.get('excluded'):
            continue
        key = (pair['doc'], pair['sectionId'])
        if key not in pair_moves_by_sec and pair.get('moves'):
            pair_moves_by_sec[key] = pair['moves']
            pair_commits_by_sec[key] = pair.get('commitments') or {}

    weight_members: dict[str, list[str]] = defaultdict(list)
    force_members: dict[str, list[str]] = defaultdict(list)
    speaker_members: dict[str, list[str]] = defaultdict(list)
    doc_members: dict[str, list[str]] = defaultdict(list)

    for doc_idx, d in enumerate(texts.get('documents', []), 1):
        doc_id = d['id']
        doc_eid = f'doc-{doc_id}'
        arg_doc = stamped_by_doc.get(doc_id) or {}
        thesis_obj = arg_doc.get('thesis') or {}
        thesis_text = thesis_obj.get('text') or d.get('thesis') or ''
        aspects = thesis_obj.get('aspects') or []

        sec_order_by_id = {s['id']: f'S{s.get("order", i)}' for i, s in enumerate(d.get('sections', []), 1)}
        md_lines = [f'**Thesis:** {thesis_text}'] if thesis_text else []
        if aspects:
            aspect_bullets = []
            for a in aspects:
                if isinstance(a, dict):
                    lbl = a.get('label') or ''
                    cov = a.get('coverage') or {}
                    argued = [sec_order_by_id.get(k, k) for k, v in cov.items() if v == 'argued']
                    mentioned = [sec_order_by_id.get(k, k) for k, v in cov.items() if v == 'mentioned']
                    parts_cov = []
                    if argued:
                        parts_cov.append('argued in ' + ', '.join(argued))
                    if mentioned:
                        parts_cov.append('mentioned in ' + ', '.join(mentioned))
                    suffix = f' ({"; ".join(parts_cov)})' if parts_cov else ''
                    aspect_bullets.append(f'- **{lbl}**{suffix}')
                else:
                    aspect_bullets.append(f'- {a}')
            md_lines.append('**Thesis aspects:**\n' + '\n'.join(aspect_bullets))
        entities.append({
            'id': doc_eid,
            'kind': 'document',
            'code': f'D{doc_idx}',
            'title': d.get('title') or doc_id,
            'subtitle': thesis_text[:150] + ('…' if len(thesis_text) > 150 else ''),
            'parent': None,
            'subtheory': doc_eid,
            'stratum': None,
            'loom_col': None,
            'classifications': [f'doc-{doc_id}'],
            'epistemic_role': 'thesis',
            'era': None,
            'citation': f'Draftline · {doc_id}',
            'data': {'documentId': doc_id, 'template': d.get('template'), 'sectionCount': len(d.get('sections', []))},
            'facets': [{
                'src': 'corpus/texts.json',
                'where': f'Document {doc_id}',
                'line_start': None, 'line_end': None,
                'format': 'html',
                'content': render_markdown('\n\n'.join(md_lines) or f'Draftline document `{doc_id}`.'),
                'refs': [], 'status': None,
            }],
        })
        doc_members[doc_id].append(doc_eid)

        stamped_secs = {s['sectionId']: s for s in arg_doc.get('sections', []) if s.get('sectionId')}
        sec_anchors: dict[str, list[str]] = {}
        sec_handoffs: dict[str, dict] = {}
        for sec in d.get('sections', []):
            sid = sec['id']
            sec_eid = f'sec-{doc_id}-{sid}'
            # Prefer blind draft-reading moves when section has a humanized pair
            sec_arg = draft_sec_override.get((doc_id, sid)) or stamped_secs.get(sid) or {}
            moves = pair_moves_by_sec.get((doc_id, sid)) or sec_arg.get('moves') or []
            pair_commits = pair_commits_by_sec.get((doc_id, sid)) or {}
            handoff = sec_arg.get('handoff') or (stamped_secs.get(sid) or {}).get('handoff')
            if isinstance(handoff, dict):
                sec_handoffs[sid] = handoff
            draft_txt = (sec.get('draft') or '').strip()

            sec_md_parts = []
            if isinstance(handoff, dict):
                ho_gives = (handoff.get('gives') or '').strip()
                ho_taken = handoff.get('taken')
                ho_status = 'taken' if ho_taken is True else ('not taken' if ho_taken is False else 'final')
                ho_note = (handoff.get('note') or '').strip()
                ho_line = f'**Handoff ({ho_status}):** {ho_gives}' if ho_gives else f'**Handoff ({ho_status})**'
                if ho_note:
                    ho_line += f' — *{ho_note}*'
                sec_md_parts.append(ho_line)
            elif handoff:
                sec_md_parts.append(f'**Handoff:** {handoff}')
            if draft_txt:
                sec_md_parts.append(draft_txt)

            entities.append({
                'id': sec_eid,
                'kind': 'section',
                'code': f'S{sec.get("order", 0)}',
                'title': sec.get('title') or sid,
                'subtitle': f'{d.get("title") or doc_id} · {len(moves)} baseline moves · active layer: {sec.get("activeLayer", "draft")}',
                'parent': doc_eid,
                'subtheory': doc_eid,
                'stratum': None,
                'loom_col': None,
                'classifications': [f'doc-{doc_id}'],
                'epistemic_role': 'model',
                'era': None,
                'citation': f'{doc_id} / {sid}',
                'data': {
                    'documentId': doc_id,
                    'sectionId': sid,
                    'activeLayer': sec.get('activeLayer'),
                    'hasHumanized': bool(sec.get('humanized')),
                    'moveCount': len(moves),
                },
                'facets': [{
                    'src': 'corpus/texts.json',
                    'where': f'{doc_id} · {sec.get("title") or sid} (draft)',
                    'line_start': None, 'line_end': None,
                    'format': 'html',
                    'content': render_markdown('\n\n'.join(sec_md_parts) or 'No baseline draft text recorded.'),
                    'refs': [], 'status': None,
                }],
            })
            doc_members[doc_id].append(sec_eid)
            add_rel(sec_eid, doc_eid, 'part_of')

            # Build move entities
            move_id_map = {m['id']: f'mv-{doc_id}-{sid}-{m["id"]}' for m in moves}
            for m in moves:
                mid = m['id']
                me_id = move_id_map[mid]
                mkind = (m.get('kind') or 'claim').lower()
                commit = (
                    m.get('commitment')
                    or pair_commits.get(mid)
                    or v2_commitments.get(f'{doc_id}/{sid}/{mid}')
                    or {}
                )
                weight = (commit.get('weight') or ('core' if m.get('main') else 'supporting')).lower()
                force = (commit.get('force') or 'asserted').lower()
                speaker = (commit.get('speaker') or 'author').lower()
                loom_col = 'c3-thesis' if m.get('main') else MOVE_KIND_TO_LOOM.get(mkind, 'c0-setup')
                role = 'hard_core' if m.get('main') or weight == 'core' else MOVE_KIND_TO_ROLE.get(mkind, 'thesis')

                cls_ids = [f'doc-{doc_id}']
                if weight in ('core', 'supporting', 'incidental'):
                    cls_ids.append(f'wt-{weight}')
                    weight_members[weight].append(me_id)
                if force:
                    cls_ids.append(f'fc-{force}')
                    force_members[force].append(me_id)
                if speaker:
                    cls_ids.append(f'sp-{speaker}')
                    speaker_members[speaker].append(me_id)
                doc_members[doc_id].append(me_id)

                gist = (m.get('gist') or '').strip()
                quote = (m.get('quote') or '').strip()
                canon = (commit.get('canonical') or gist).strip()
                cites = commit.get('citations') or []
                scopes = commit.get('scopeConditions') or []

                prose_parts = [f'**Gist:** {gist}'] if gist else []
                if canon and canon != gist:
                    prose_parts.append(f'**Canonical commitment:** {canon}')
                if quote:
                    prose_parts.append(f'> "{quote}"')
                if scopes:
                    prose_parts.append('**Scope conditions:** ' + '; '.join(str(s) for s in scopes))
                if commit.get('note'):
                    prose_parts.append(f'*Analyst note:* {commit["note"]}')

                entities.append({
                    'id': me_id,
                    'kind': 'move',
                    'code': mid.upper(),
                    'title': gist[:110] + ('…' if len(gist) > 110 else '') if gist else mid,
                    'subtitle': f'{mkind} · {weight} · {speaker} ({force})' + (f' · {len(cites)} cite(s)' if cites else ''),
                    'parent': sec_eid,
                    'subtheory': doc_eid,
                    'stratum': None,
                    'loom_col': loom_col,
                    'classifications': cls_ids,
                    'epistemic_role': role,
                    'era': None,
                    'citation': '; '.join(str(c) for c in cites) if cites else f'{doc_id} · {sec.get("title") or sid}',
                    'data': {
                        'documentId': doc_id,
                        'sectionId': sid,
                        'sectionTitle': sec.get('title') or sid,
                        'moveId': mid,
                        'moveKind': mkind,
                        'main': bool(m.get('main')),
                        'quote': quote,
                        'commitment': commit,
                    },
                    'facets': [{
                        'src': 'snapshots/v2-commitments.json' if commit else 'baselines/stamped',
                        'where': f'{doc_id} · {sec.get("title") or sid} · {mid}',
                        'line_start': None, 'line_end': None,
                        'format': 'html',
                        'content': render_markdown('\n\n'.join(prose_parts) or gist or mid),
                        'refs': [], 'status': None,
                    }],
                })
                add_rel(me_id, sec_eid, 'part_of')

                # Argumentative support/rebuttal edges within the section
                sup = m.get('supports')
                targets = [sup] if isinstance(sup, str) else (sup if isinstance(sup, list) else [])
                for tgt in targets:
                    if tgt in move_id_map:
                        rel_type = 'rebuts' if mkind in ('rebuttal', 'counter') else ('challenges' if mkind in ('concession', 'qualification') else 'warrants')
                        add_rel(me_id, move_id_map[tgt], rel_type)

            # Determine section anchor moves (main moves, else core-weight moves, else first move)
            main_ids = [move_id_map[m['id']] for m in moves if m.get('main')]
            if not main_ids:
                main_ids = [
                    move_id_map[m['id']] for m in moves
                    if ((m.get('commitment') or pair_commits.get(m['id']) or v2_commitments.get(f'{doc_id}/{sid}/{m["id"]}') or {}).get('weight') or '').lower() == 'core'
                ]
            if not main_ids and moves:
                main_ids = [move_id_map[moves[0]['id']]]
            if main_ids:
                sec_anchors[sid] = main_ids

        # Wire ground-truth cross-section edges from draftline.argument.v1:
        # 1) Sections marked coverage=='argued' on thesis aspects warrant the document thesis
        for aspect in aspects:
            if not isinstance(aspect, dict):
                continue
            alabel = (aspect.get('label') or '').strip()
            for cov_sid, cov_status in (aspect.get('coverage') or {}).items():
                if cov_status == 'argued' and cov_sid in sec_anchors:
                    for aid in sec_anchors[cov_sid]:
                        add_rel(aid, doc_eid, 'warrants', note=f'Argues thesis aspect: {alabel}' if alabel else 'Argues document thesis')

        # 2) Consecutive sections with verified handoff.taken == True link next anchor -> prev anchor (presupposes)
        doc_secs = d.get('sections', [])
        for prev_sec, next_sec in zip(doc_secs, doc_secs[1:]):
            prev_sid, next_sid = prev_sec['id'], next_sec['id']
            ho = sec_handoffs.get(prev_sid)
            if isinstance(ho, dict) and ho.get('taken') is True and prev_sid in sec_anchors and next_sid in sec_anchors:
                ho_gives = (ho.get('gives') or '').strip()
                ho_note = f'Section handoff ({prev_sec.get("title") or prev_sid} → {next_sec.get("title") or next_sid}): {ho_gives}'.strip()
                for nxt_id in sec_anchors[next_sid]:
                    for prv_id in sec_anchors[prev_sid]:
                        add_rel(nxt_id, prv_id, 'presupposes', note=ho_note)

    # Assemble Real Pairs verification overlay
    real_consensus = agreement.get('realConsensus') or {}
    real_pairs_out: list[dict] = []
    excluded_pairs: list[dict] = []

    all_arm_names = ['a_hash', 'a_quote', 'b', 'c_dice', 'c_labse', 'e', 'f', 'g']
    available_arms = [a for a in all_arm_names if (
        (a in ('a_hash', 'a_quote') and 'a' in judg)
        or ({'b': 'b', 'c_dice': 'c-dice', 'c_labse': 'c-labse', 'e': 'e', 'f': 'f', 'g': 'g'}.get(a) in judg)
    )]
    pending_arms = [a for a in ('e', 'f', 'g') if a not in available_arms]

    for pair in real_pairs_raw.get('pairs', []):
        pid = pair['id']
        if pair.get('excluded'):
            excluded_pairs.append({'id': pid, 'doc': pair['doc'], 'sectionTitle': pair.get('sectionTitle'), 'reason': pair['excluded']})
            continue

        doc_id = pair['doc']
        sid = pair['sectionId']
        prov = _provenance_kind(pair)
        pair_commits = pair.get('commitments') or {}
        pair_moves = []

        for m in pair.get('moves', []):
            mid = m['id']
            uid = real_move_unit.get((pid, mid))
            rc = real_consensus.get(uid) if uid else None
            ann_a = annotators[0]['labels'].get(uid) if uid and len(annotators) > 0 else None
            ann_b = annotators[1]['labels'].get(uid) if uid and len(annotators) > 1 else None

            va = (ann_a or {}).get('verdict')
            vb = (ann_b or {}).get('verdict')
            if rc:
                consensus = _norm_consensus(rc.get('label'), rc.get('verdicts'))
            elif va and vb:
                if va == vb:
                    consensus = 'preserved' if va == 'kept' else ('lost' if va == 'lost' else ('changed' if va == 'changed' else 'unsure'))
                else:
                    consensus = 'disagreed'
            else:
                consensus = 'unlabelled'

            disagreed = bool((rc and rc.get('label') == 'disputed') or (va and vb and va != vb))
            dims = sorted(set((ann_a or {}).get('dims') or []) | set((ann_b or {}).get('dims') or []))
            arms_mv = {}
            for aname in available_arms:
                res = _extract_arm_unit(judg, aname, pid, mid)
                if res is not None:
                    arms_mv[aname] = res

            commit = pair_commits.get(mid) or v2_commitments.get(f'{doc_id}/{sid}/{mid}') or {}
            ent_id = f'mv-{doc_id}-{sid}-{mid}'
            mv_obj = {
                'id': mid,
                'entityId': ent_id,
                'unitId': uid,
                'kind': m.get('kind') or 'claim',
                'main': bool(m.get('main')),
                'supports': m.get('supports'),
                'gist': m.get('gist') or '',
                'quote': m.get('quote') or '',
                'commitment': commit,
                'consensus': consensus,
                'disagreed': disagreed,
                'dims': dims,
                'annotatorA': ann_a,
                'annotatorB': ann_b,
                'arms': arms_mv,
            }
            pair_moves.append(mv_obj)
            verdicts_by_entity[ent_id].append({
                'pairId': pid,
                'revisionId': pair.get('revisionId'),
                'provenance': prov,
                'consensus': consensus,
                'disagreed': disagreed,
                'dims': dims,
            })

        # Section-level addition check
        add_uid = real_add_unit.get(pid)
        add_a = annotators[0]['labels'].get(add_uid) if add_uid and len(annotators) > 0 else None
        add_b = annotators[1]['labels'].get(add_uid) if add_uid and len(annotators) > 1 else None
        add_rc = real_consensus.get(add_uid) if add_uid else None

        # Pair-level deterministic tripwires (arm b)
        b_pair = (judg.get('b') or {}).get(pid) or {}
        prop = _compute_propagation(pair_moves)

        counts = {
            'total': len(pair_moves),
            'changed': sum(1 for m in pair_moves if m['consensus'] in ('changed', 'lost')),
            'lost': sum(1 for m in pair_moves if m['consensus'] == 'lost'),
            'disagreed': sum(1 for m in pair_moves if m['disagreed']),
            'preserved': sum(1 for m in pair_moves if m['consensus'] == 'preserved'),
            'unsure': sum(1 for m in pair_moves if m['consensus'] in ('unsure', 'unlabelled')),
            'core_changed': len(prop['direct_core_compromised']),
            'core_propagated': len(prop['upstream_core_compromised']),
        }

        real_pairs_out.append({
            'id': pid,
            'doc': doc_id,
            'docTitle': (doc_meta_by_id.get(doc_id) or {}).get('title') or doc_id,
            'sectionId': sid,
            'sectionTitle': pair.get('sectionTitle') or sid,
            'revisionId': pair.get('revisionId'),
            'revision': pair.get('revision'),
            'provenance': prov,
            'inputMeta': pair.get('input') or {},
            'changedPercent': pair.get('changedPercent'),
            'fidelityWarningsVsDraft': pair.get('fidelityWarningsVsDraft'),
            'baseline': pair.get('baseline') or '',
            'candidate': pair.get('candidate') or '',
            'counts': counts,
            'propagation': prop,
            'tripwires': b_pair.get('fired') or [],
            'additionCheck': {
                'unitId': add_uid,
                'consensus': _norm_consensus((add_rc or {}).get('label'), (add_rc or {}).get('verdicts')) if add_rc else None,
                'annotatorA': add_a,
                'annotatorB': add_b,
            },
            'moves': pair_moves,
        })

    # Attach real-pair verification summaries onto move entities for Drawer display
    for e in entities:
        if e['id'] in verdicts_by_entity:
            e['data']['verification_verdicts'] = verdicts_by_entity[e['id']]

    # Assemble 100 Synthetic Stage A items
    advisory_dims = set(agreement.get('advisoryDimensions') or [])
    synth_out: list[dict] = []
    for it in synth_raw.get('items', []):
        iid = it['id']
        uid = synth_unit.get(iid)
        arms_it = {}
        for aname in available_arms:
            res = _extract_arm_unit(judg, aname, iid)
            if res is not None:
                arms_it[aname] = res
        ann_a = annotators[0]['labels'].get(uid) if uid and len(annotators) > 0 else None
        ann_b = annotators[1]['labels'].get(uid) if uid and len(annotators) > 1 else None
        target_mv = it.get('targetMove')
        commit = (it.get('commitments') or {}).get(target_mv) or {}
        synth_out.append({
            'id': iid,
            'spec': it.get('spec'),
            'family': it.get('family'),
            'operator': it.get('operator'),
            'severity': it.get('severity'),
            'label': it.get('label'),
            'labelDimension': it.get('labelDimension'),
            'advisory': it.get('labelDimension') in advisory_dims,
            'doubt': it.get('doubt'),
            'note': it.get('note'),
            'doc': it.get('doc'),
            'sectionId': it.get('sectionId'),
            'targetMove': target_mv,
            'entityId': f'mv-{it.get("doc")}-{it.get("sectionId")}-{target_mv}' if target_mv else None,
            'changedPercent': it.get('changedPercent'),
            'matchedWith': it.get('matchedWith'),
            'baseline': it.get('baseline') or '',
            'candidate': it.get('candidate') or '',
            'commitment': commit,
            'arms': arms_it,
            'inPacket': uid is not None,
            'annotatorA': ann_a,
            'annotatorB': ann_b,
        })

    # Distinct classifications for Multi-Dimension view (every ID matches entity.classifications[])
    classifications = []
    weight_q = {
        'core': 'Load-bearing core claims and main theses whose alteration compromises the argument.',
        'supporting': 'Supporting reasons, evidence, and distinctions backing core claims.',
        'incidental': 'Incidental framing or rhetorical moves peripheral to the main thesis.',
    }
    for wt in ('core', 'supporting', 'incidental'):
        if weight_members.get(wt):
            classifications.append({
                'id': f'wt-{wt}',
                'title': f'Weight · {wt.title()}',
                'question': weight_q[wt],
                'root_entity': None,
                'member_ids': weight_members[wt],
            })
    for fc in sorted(force_members):
        classifications.append({
            'id': f'fc-{fc}',
            'title': f'Force · {fc.replace("_", " ").title()}',
            'question': f'Moves carrying "{fc}" illocutionary force.',
            'root_entity': None,
            'member_ids': force_members[fc],
        })
    for sp in sorted(speaker_members):
        classifications.append({
            'id': f'sp-{sp}',
            'title': f'Speaker · {sp.replace("_", " ").title()}',
            'question': f'Commitments attributed to "{sp}".',
            'root_entity': None,
            'member_ids': speaker_members[sp],
        })
    for d in texts.get('documents', []):
        doc_id = d['id']
        if doc_members.get(doc_id):
            classifications.append({
                'id': f'doc-{doc_id}',
                'title': f'Manuscript · {d.get("title") or doc_id}',
                'question': 'Document, sections, and baseline argument moves from this Draftline manuscript.',
                'root_entity': f'doc-{doc_id}',
                'member_ids': doc_members[doc_id],
            })

    used_rels = {r['rel'] for r in relations}
    rel_types = {k: dict(v) for k, v in CORE_REL_TYPES.items() if k in used_rels}

    sources = []
    for rel_p, role in [
        ('corpus/texts.json', 'primary_corpus'),
        ('snapshots/v2-commitments.json', 'commitment_snapshot'),
        ('corpus/real-pairs.json', 'real_pairs'),
        ('items/synthetic-items.json', 'synthetic_benchmark'),
        ('results/agreement.json', 'annotator_agreement'),
        ('results/stage-a.json', 'stage_a_results'),
    ]:
        p = root / rel_p
        if p.exists():
            sources.append({
                'path': str(p),
                'sha256': sha256_file(p),
                'role': role,
                'lines': len(p.read_text(encoding='utf-8').splitlines()),
            })

    doc = {
        'ir_version': '1.0',
        'corpus': {
            'id': 'epistemic-verifier',
            'title': 'Epistemic Viewer & Conceptual Verifier — Stage A Audit',
            'subtitle': 'Read-only inspection of Draftline argument commitments, real StealthGPT drift pairs, and Stage A benchmark kill rules.',
            'version': '0.1-stage-a',
            'updated': '2026-11-23',
            'kind': 'hybrid',
            'editable': False,
            'home': None,
            'sources': sources,
            'plugins': ['epistemic_verifier'],
        },
        'kinds': {
            'document': {'singular': 'Document', 'plural': 'Documents', 'category': 'structural'},
            'section': {'singular': 'Section', 'plural': 'Sections', 'category': 'structural'},
            'move': {'singular': 'Argument Move', 'plural': 'Argument Moves', 'category': 'theoretical'},
        },
        'relation_types': rel_types,
        'eras': [],
        'strata': [],
        'loom_columns': [
            {'id': 'c0-setup', 'order': 0, 'title': '1 · Claims, Framing & Setup'},
            {'id': 'c1-support', 'order': 1, 'title': '2 · Reasons, Evidence & Distinctions'},
            {'id': 'c2-tension', 'order': 2, 'title': '3 · Rebuttals, Counters & Concessions'},
            {'id': 'c3-thesis', 'order': 3, 'title': '4 · Main Claims & Handoffs'},
        ],
        'classifications': classifications,
        'entities': entities,
        'relations': relations,
        'overlays': [{
            'id': 'epistemic-verification-stage-a',
            'title': 'Conceptual Verifier Stage A Receipt (Read-Only)',
            'source': str(root),
            'payload': {
                'annotators': [{'name': a['name'], 'file': a['file']} for a in annotators],
                'available_arms': available_arms,
                'pending_arms': pending_arms,
                'excluded_pairs': excluded_pairs,
                'agreement': {
                    'units': agreement.get('units'),
                    'decidedByBoth': agreement.get('decidedByBoth'),
                    'undecided': agreement.get('undecided') or [],
                    'agree': agreement.get('agree'),
                    'kappa': agreement.get('kappa'),
                    'kappaGate': agreement.get('kappaGate'),
                    'kappaPasses': agreement.get('kappaPasses'),
                    'alphaGate': agreement.get('alphaGate'),
                    'dimensions': agreement.get('dimensions') or {},
                    'advisoryDimensions': list(advisory_dims),
                    'constructionCheck': agreement.get('constructionCheck') or {},
                },
                'stage_a': {
                    'primaryItems': stage_a.get('primaryItems'),
                    'excludedAdvisory': stage_a.get('excludedAdvisory') or [],
                    'arms': stage_a.get('arms') or {},
                    'realPairsPerMove': stage_a.get('realPairsPerMove') or {},
                    'killRules': stage_a.get('killRules'),
                },
                'real_pairs': real_pairs_out,
                'synthetic_items': synth_out,
            },
        }],
        'coverage': {
            'files': [
                {'src': Path(s['path']).name, 'content_lines': s.get('lines', 0), 'placed_lines': s.get('lines', 0)}
                for s in sources
            ],
            'not_placed': [],
        },
        'capabilities': {},
    }
    doc['capabilities'] = derive_capabilities(doc)
    return _clean_json_val(doc)
