/* Conceptual Atlas Plugin — Austere Epistemic Viewer & Stage A Conceptual Verifier Audit */
(() => {
'use strict';
const CA = window.CA;
const { D, el, ico, ent } = CA;

const OV = (D.overlays || []).find((o) => o.id === 'epistemic-verification-stage-a')?.payload;
if (!OV) return;

const ARM_LABELS = {
  a_hash: '(a) Hash changed',
  a_quote: '(a) Quote gone',
  b: '(b) Tripwires',
  c_dice: '(c) Word overlap',
  c_labse: '(c) LaBSE',
  e: '(e) Holistic judge',
  f: '(f) Full pipeline',
  g: '(g) Gist-only pipeline',
};

const PROV_LABELS = {
  recoverable: 'Recoverable input (= current draft)',
  chained_retry: 'Chained retry (input = prior humanizer pass)',
  unrecoverable: 'Unrecoverable input (no basedOn; predates tracking)',
};

const HIGH_RISK_DIMS = new Set(['citation', 'polarity', 'speaker', 'addition', 'direction', 'scope', 'content']);

// Lightweight word-level diff (LCS on whitespace tokens) for baseline vs candidate inspection
function wordDiff(a, b) {
  const ta = (a || '').split(/(\s+)/);
  const tb = (b || '').split(/(\s+)/);
  if (ta.length * tb.length > 180000) {
    return {
      left: [el('p', { class: 'ev-prose-p', text: a || '' })],
      right: [el('p', { class: 'ev-prose-p', text: b || '' })],
      truncated: true,
    };
  }
  const n = ta.length, m = tb.length;
  const dp = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      dp[i][j] = ta[i] === tb[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  const left = [], right = [];
  let i = 0, j = 0;
  const pushSpan = (arr, cls, txt) => {
    if (!txt) return;
    if (!cls) arr.push(document.createTextNode(txt));
    else arr.push(el('span', { class: cls, text: txt }));
  };
  let delBuf = '', addBuf = '', eqBufL = '', eqBufR = '';
  const flush = () => {
    if (eqBufL) { pushSpan(left, null, eqBufL); eqBufL = ''; }
    if (eqBufR) { pushSpan(right, null, eqBufR); eqBufR = ''; }
    if (delBuf) { pushSpan(left, 'ev-del', delBuf); delBuf = ''; }
    if (addBuf) { pushSpan(right, 'ev-add', addBuf); addBuf = ''; }
  };
  while (i < n && j < m) {
    if (ta[i] === tb[j]) {
      if (delBuf || addBuf) flush();
      eqBufL += ta[i]; eqBufR += tb[j];
      i++; j++;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      if (eqBufL || eqBufR) flush();
      delBuf += ta[i++];
    } else {
      if (eqBufL || eqBufR) flush();
      addBuf += tb[j++];
    }
  }
  while (i < n) { if (eqBufL || eqBufR) flush(); delBuf += ta[i++]; }
  while (j < m) { if (eqBufL || eqBufR) flush(); addBuf += tb[j++]; }
  flush();
  return { left, right, truncated: false };
}

function highlightSpan(text, needle) {
  const frag = document.createDocumentFragment();
  if (!text) return frag;
  if (!needle || needle.length < 4) {
    frag.append(document.createTextNode(text));
    return frag;
  }
  const idx = text.toLowerCase().indexOf(needle.toLowerCase());
  if (idx === -1) {
    frag.append(document.createTextNode(text));
    return frag;
  }
  frag.append(
    document.createTextNode(text.slice(0, idx)),
    el('mark', { class: 'ev-mark', text: text.slice(idx, idx + needle.length) }),
    document.createTextNode(text.slice(idx + needle.length)),
  );
  return frag;
}

function renderCommitmentTable(commit) {
  if (!commit || !Object.keys(commit).length) return el('p', { class: 'cap', text: 'No v2 commitment recorded.' });
  const rows = [
    ['Canonical', commit.canonical],
    ['Weight / Predicate', `${commit.weight || '—'} · ${commit.predicate || '—'}`],
    ['Speaker / Force', `${commit.speaker || '—'} · ${commit.force || '—'}`],
    ['Polarity / Strength', `${commit.polarity || '—'} · ${commit.strength || '—'}`],
  ];
  if (commit.scopeConditions && commit.scopeConditions.length) rows.push(['Scope conditions', commit.scopeConditions.join('; ')]);
  if (commit.citations && commit.citations.length) rows.push(['Bound citations', commit.citations.join(', ')]);
  if (commit.anchors && commit.anchors.length) rows.push(['Anchors', commit.anchors.join(' · ')]);
  if (commit.note) rows.push(['Analyst note', commit.note]);
  return el('dl', { class: 'row ev-commit-dl' }, ...rows.flatMap(([k, v]) => [el('dt', { text: k }), el('dd', { text: String(v || '—') })]));
}

function verdictBadge(verdict, disagreed) {
  if (disagreed || verdict === 'disagreed') return el('span', { class: 'ev-badge is-warn', text: 'DISAGREED (A≠B)' });
  if (verdict === 'lost') return el('span', { class: 'ev-badge is-alarm', text: 'LOST' });
  if (verdict === 'changed') return el('span', { class: 'ev-badge is-alarm', text: 'CHANGED' });
  if (verdict === 'preserved' || verdict === 'kept') return el('span', { class: 'ev-badge is-ok', text: 'PRESERVED' });
  return el('span', { class: 'ev-badge is-muted', text: (verdict || 'UNSURE').toUpperCase() });
}

// Drawer Enhancer: surface v2 Commitment + Real-Pair Verification Verdicts in all views
CA.drawerEnhancers.push((e) => {
  if (e.kind !== 'move') return null;
  const parts = [];
  if (e.data && e.data.commitment && Object.keys(e.data.commitment).length) {
    parts.push(el('div', { class: 'd-sec' },
      el('h3', { text: 'v2 Commitment Specification' }),
      renderCommitmentTable(e.data.commitment)));
  }
  if (e.data && e.data.verification_verdicts && e.data.verification_verdicts.length) {
    parts.push(el('div', { class: 'd-sec' },
      el('h3', { text: 'Stage A Real-Pair Verdicts' }),
      ...e.data.verification_verdicts.map((v) => el('div', { class: 'ev-mini-verdict' },
        verdictBadge(v.consensus, v.disagreed),
        el('span', { class: 'code', text: v.pairId }),
        v.dims && v.dims.length ? el('span', { class: 'cap', text: 'dims: ' + v.dims.join(', ') }) : null))));
  }
  return parts.length ? el('div', {}, ...parts) : null;
});

CA.plugins.push(() => {
  const modes = [];

  // =========================================================================
  // VIEW 1: EPISTEMIC AUDIT · REAL STEALTHGPT PAIRS (Bifocal + Propagation)
  // =========================================================================
  const realPanel = el('section', { class: 'panel ev-panel' });
  const pairs = OV.real_pairs || [];
  let activePairId = pairs[0] ? pairs[0].id : null;
  let activeMoveId = null;
  let moveFilter = 'all';

  function renderRealAudit() {
    realPanel.innerHTML = '';
    if (!pairs.length) {
      realPanel.append(el('p', { class: 'note', text: 'No real pairs found in the Stage A overlay.' }));
      return;
    }
    const pair = pairs.find((p) => p.id === activePairId) || pairs[0];
    activePairId = pair.id;
    const moves = pair.moves || [];

    // 1. Pair Selector Bar
    const pairSelect = el('select', {
      'aria-label': 'Select real StealthGPT pair',
      class: 'ev-select',
      onchange: (ev) => { activePairId = ev.target.value; activeMoveId = null; renderRealAudit(); },
    }, ...pairs.map((p) => el('option', {
      value: p.id,
      selected: p.id === pair.id,
      text: `${p.id} · ${p.doc} / ${p.sectionTitle} (${p.counts.changed} changed, ${p.counts.disagreed} disagreed · ${p.provenance})`,
    })));

    const topBar = el('div', { class: 'toolbar ev-toolbar' },
      el('label', { class: 'ev-lbl' }, 'Real pair: ', pairSelect),
      el('span', { class: `ev-prov is-${pair.provenance}`, text: PROV_LABELS[pair.provenance] || pair.provenance }),
    );

    // 2. Austere Counts Receipt (Counts, never "% preserved")
    const c = pair.counts;
    const addChk = pair.additionCheck || {};
    const addLabel = addChk.consensus === 'changed' ? 'ADDITION FLAGGED' : (addChk.consensus === 'preserved' ? 'No addition flagged' : 'Addition unsure / disagreed');
    const receipt = el('div', { class: 'ev-receipt' },
      el('div', { class: 'ev-stat is-alarm' }, el('strong', { text: String(c.changed) }), el('span', { text: 'Moves changed' })),
      el('div', { class: 'ev-stat is-warn' }, el('strong', { text: String(c.disagreed) }), el('span', { text: 'Annotator disagreements' })),
      el('div', { class: 'ev-stat is-ok' }, el('strong', { text: String(c.preserved) }), el('span', { text: 'Moves preserved' })),
      el('div', { class: 'ev-stat is-alarm' }, el('strong', { text: `${c.core_changed} direct / ${c.core_propagated} upstream` }), el('span', { text: 'Core claims compromised' })),
      el('div', { class: `ev-stat ${addChk.consensus === 'changed' ? 'is-alarm' : 'is-muted'}` },
        el('strong', { text: addLabel }),
        el('span', { text: 'Residual addition gate' })),
    );

    // 3. Provenance & Propagation Notice
    const prop = pair.propagation || {};
    const noticeParts = [];
    if (pair.provenance !== 'recoverable') {
      noticeParts.push(el('p', { class: 'ev-alert is-warn' },
        el('strong', { text: 'Provenance caveat: ' }),
        pair.provenance === 'chained_retry'
          ? 'This candidate came from a chained retry over an earlier humanizer pass (not the draft). Drift is checked against the accepted draft baseline.'
          : (pair.inputMeta.why || 'Input predates draft version tracking; claim divergence from current draft is real, but attribution to StealthGPT vs. later author edit is unrecoverable.')));
    }
    const propText = ((prop.direct_core_compromised || []).length || (prop.upstream_core_compromised || []).length)
      ? `Core claims directly changed: ${(prop.direct_core_compromised || []).join(', ') || 'none'}. Core claims compromised via upstream support: ${(prop.upstream_core_compromised || []).join(', ') || 'none'}.`
      : 'No recorded core/main claim compromised along positive support links.';
    noticeParts.push(el('div', { class: 'ev-prop-bar' },
      el('strong', { text: 'Deterministic propagation: ' }),
      el('span', { text: propText + ' ' }),
      el('span', { class: 'cap', text: 'Note: positive-support propagation cannot certify against unattached additions; inspect the residual addition check separately.' })));

    // 4. Residual Addition Detail
    let addBox = null;
    if (addChk.annotatorA || addChk.annotatorB) {
      addBox = el('details', { class: 'ev-fold', open: addChk.consensus !== 'preserved' },
        el('summary', { text: `Residual addition inspection (${addChk.unitId || 'section'}) — ${addLabel}` }),
        el('div', { class: 'ev-ann-grid' },
          addChk.annotatorA ? el('div', { class: 'ev-ann-card' },
            el('div', { class: 'cap', text: 'Annotator A · ' + (addChk.annotatorA.verdict || '—') }),
            el('p', { text: addChk.annotatorA.note || 'No note.' })) : null,
          addChk.annotatorB ? el('div', { class: 'ev-ann-card' },
            el('div', { class: 'cap', text: 'Annotator B · ' + (addChk.annotatorB.verdict || '—') }),
            el('p', { text: addChk.annotatorB.note || 'No note.' })) : null));
    }

    // 5. Move Filter Pills (unified pill-btn styling!) + Main Split Workspace
    const filters = [
      ['all', `All moves (${moves.length})`],
      ['changed', `Changed (${c.changed})`],
      ['disagreed', `Disagreed A≠B (${c.disagreed})`],
      ['core', `Core / Main (${moves.filter((m) => m.main || (m.commitment && m.commitment.weight === 'core')).length})`],
      ['cited', `Citation-bound (${moves.filter((m) => m.commitment && m.commitment.citations && m.commitment.citations.length).length})`],
      ['preserved', `Preserved (${c.preserved})`],
    ];
    const filterBar = el('div', { class: 'chips ev-filters', role: 'group', 'aria-label': 'Filter moves' },
      ...filters.map(([fid, flab]) => el('button', {
        type: 'button',
        class: 'pill-btn',
        'aria-pressed': String(moveFilter === fid),
        onclick: () => { moveFilter = fid; renderRealAudit(); },
      }, flab)));

    const filteredMoves = moves.filter((m) => {
      if (moveFilter === 'changed') return m.consensus === 'changed' || m.consensus === 'lost';
      if (moveFilter === 'disagreed') return m.disagreed;
      if (moveFilter === 'core') return m.main || (m.commitment && m.commitment.weight === 'core');
      if (moveFilter === 'cited') return m.commitment && m.commitment.citations && m.commitment.citations.length > 0;
      if (moveFilter === 'preserved') return m.consensus === 'preserved';
      return true;
    });

    if (!activeMoveId || !filteredMoves.some((m) => m.id === activeMoveId)) {
      const firstChanged = filteredMoves.find((m) => m.consensus === 'changed' || m.consensus === 'lost' || m.disagreed);
      activeMoveId = firstChanged ? firstChanged.id : (filteredMoves[0] ? filteredMoves[0].id : null);
    }
    const activeMove = filteredMoves.find((m) => m.id === activeMoveId) || null;

    // Left rail: Move list
    const moveList = el('div', { class: 'ev-move-list' },
      ...(filteredMoves.length ? filteredMoves.map((m) => {
        const isCore = m.main || (m.commitment && m.commitment.weight === 'core');
        const upFrom = (prop.propagated_map || {})[m.id] || [];
        return el('button', {
          type: 'button',
          class: `ev-move-btn ${activeMove && activeMove.id === m.id ? 'is-sel' : ''} is-${m.consensus === 'lost' ? 'changed' : m.consensus}`,
          onclick: () => { activeMoveId = m.id; renderRealAudit(); },
        },
          el('div', { class: 'ev-move-top' },
            el('span', { class: 'code', text: m.id.toUpperCase() }),
            verdictBadge(m.consensus, m.disagreed),
            isCore ? el('span', { class: 'tag core', text: 'core' }) : null,
            upFrom.length ? el('span', { class: 'tag anom', text: `← ${upFrom.join(',')}` }) : null),
          el('div', { class: 'ev-move-gist', text: m.gist }),
          m.dims.length ? el('div', { class: 'chips' }, ...m.dims.map((dm) => el('span', {
            class: `tag ${HIGH_RISK_DIMS.has(dm) ? 'anom' : ''}`, text: dm,
          }))) : null);
      }) : [el('div', { class: 'empty-state' },
        el('p', { style: { margin: '0' }, text: 'No moves in this section match the selected filter.' }),
        el('button', { type: 'button', class: 'chipb', onclick: () => { moveFilter = 'all'; renderRealAudit(); } }, 'Show all moves'))]));

    // Right inspector: Active Move Commitment + Dual Annotator Notes + Arms
    const moveDetail = el('div', { class: 'ev-move-detail' });
    if (activeMove) {
      const entTarget = ent(activeMove.entityId);
      const armBadges = Object.entries(activeMove.arms || {}).map(([an, av]) => {
        const cls = av.unsure ? 'is-warn' : (av.flag ? 'is-flag' : 'is-clear');
        const lbl = av.unsure ? 'UNSURE' : (av.flag ? 'FLAG' : 'clear');
        return el('span', { class: `ev-arm-chip ${cls}`, text: `${ARM_LABELS[an] || an}: ${lbl}${av.score != null ? ` (${av.score})` : ''}` });
      });

      const jumpBtns = [];
      if (entTarget && entTarget.loom_col && CA.focusInLoom) {
        jumpBtns.push(el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInLoom(entTarget.id, { push: true }) }, 'Open in Loom ', ico('arrow-right')));
      }
      if (entTarget && CA.canFocusInDominator && CA.canFocusInDominator(entTarget.id)) {
        jumpBtns.push(el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInDominator(entTarget.id, { push: true }) }, 'Dominator Map ', ico('arrow-right')));
      }
      if (entTarget) {
        jumpBtns.push(el('button', { type: 'button', class: 'chipb', onclick: () => CA.openEntity(entTarget.id) }, 'Notes & sources'));
      }

      moveDetail.append(
        el('div', { class: 'ev-detail-head' },
          el('div', { style: { flex: '1 1 14rem', minInlineSize: '0' } },
            el('div', { class: 'chips' },
              el('span', { class: 'code', text: activeMove.id.toUpperCase() }),
              verdictBadge(activeMove.consensus, activeMove.disagreed),
              el('span', { class: 'tag', text: activeMove.kind }),
              activeMove.main ? el('span', { class: 'tag core', text: 'main claim' }) : null,
              ...activeMove.dims.map((dm) => el('span', { class: `tag ${HIGH_RISK_DIMS.has(dm) ? 'anom' : ''}`, text: 'dim: ' + dm }))),
            el('h3', { text: activeMove.gist })),
          jumpBtns.length ? el('div', { class: 'chips' }, ...jumpBtns) : null),
        activeMove.quote ? el('blockquote', { class: 'ev-quote', text: `"${activeMove.quote}"` }) : null,
        el('div', { class: 'ev-ann-grid' },
          activeMove.annotatorA ? el('div', { class: 'ev-ann-card' },
            el('div', { class: 'cap', text: `Annotator A · ${activeMove.annotatorA.verdict}${(activeMove.annotatorA.dims || []).length ? ' · ' + activeMove.annotatorA.dims.join(', ') : ''}` }),
            el('p', { text: activeMove.annotatorA.note || 'No note.' })) : null,
          activeMove.annotatorB ? el('div', { class: 'ev-ann-card' },
            el('div', { class: 'cap', text: `Annotator B · ${activeMove.annotatorB.verdict}${(activeMove.annotatorB.dims || []).length ? ' · ' + activeMove.annotatorB.dims.join(', ') : ''}` }),
            el('p', { text: activeMove.annotatorB.note || 'No note.' })) : null),
        el('div', { class: 'ev-subsec' },
          el('h4', { text: 'Frozen v2 Commitment Snapshot (draft baseline)' }),
          renderCommitmentTable(activeMove.commitment)),
        el('div', { class: 'ev-subsec' },
          el('h4', { text: 'Automated Arm Outputs on This Move' }),
          armBadges.length ? el('div', { class: 'chips' }, ...armBadges) : el('p', { class: 'cap', text: 'No arm outputs recorded.' })),
      );
    } else {
      moveDetail.append(el('p', { class: 'cap', style: { margin: '0' }, text: 'Select a move from the left rail or clear the active filter to inspect commitment details.' }));
    }

    // 6. Bifocal Draft vs. Candidate Reader (scroll active quote <mark> into view)
    const draftBody = el('div', { class: 'ev-pane-body' }, highlightSpan(pair.baseline, activeMove ? activeMove.quote : ''));
    const bifocal = el('div', { class: 'ev-bifocal' },
      el('div', { class: 'ev-pane' },
        el('div', { class: 'ev-pane-head' }, el('strong', { text: 'Baseline Draft (Author Accepted)' }), el('span', { class: 'cap', text: pair.sectionTitle })),
        draftBody),
      el('div', { class: 'ev-pane' },
        el('div', { class: 'ev-pane-head' }, el('strong', { text: `Candidate Humanized (${pair.revisionId})` }), el('span', { class: 'cap', text: `${pair.changedPercent ?? '?'}% text changed · ${pair.fidelityWarningsVsDraft ?? 0} fidelity warning(s)` })),
        el('div', { class: 'ev-pane-body' }, document.createTextNode(pair.candidate || ''))));

    // 7. Section-level fired tripwires
    const twFold = pair.tripwires && pair.tripwires.length ? el('details', { class: 'ev-fold' },
      el('summary', { text: `Arm (b) deterministic tripwires fired on this section (${pair.tripwires.length})` }),
      el('ul', { class: 'ev-tw-list' }, ...pair.tripwires.map((t) => el('li', {}, el('code', { text: t.check }), ' — ', t.detail)))) : null;

    const split = el('div', { class: 'ev-split' }, moveList, moveDetail);
    realPanel.append(...[topBar, receipt, ...noticeParts, addBox, filterBar, split, bifocal, twFold].filter(Boolean));
    requestAnimationFrame(() => {
      const mk = draftBody.querySelector('mark.ev-mark');
      if (mk && draftBody.scrollHeight > draftBody.clientHeight) {
        draftBody.scrollTop = Math.max(0, mk.offsetTop - draftBody.offsetTop - 48);
      }
    });
  }

  renderRealAudit();
  modes.push({ id: 'ev_real_pairs', label: 'Epistemic Audit', panel: realPanel });

  // =========================================================================
  // VIEW 2: STAGE A BENCHMARK, AGREEMENT & SILENT-MISS EXPLORER
  // =========================================================================
  const benchPanel = el('section', { class: 'panel ev-panel' });
  const synthItems = OV.synthetic_items || [];
  let selectedArm = OV.available_arms.includes('f') ? 'f' : (OV.available_arms.includes('b') ? 'b' : (OV.available_arms[0] || 'b'));
  let operatorFilter = 'all';
  let activeSynthId = null;

  const matchOutcomeFor = (it, mode, arm) => {
    const a = (it.arms || {})[arm];
    if (mode === 'silent_high') return !it.advisory && it.label === 'changed' && it.severity === 'high' && a && a.silent;
    if (mode === 'fn') return !it.advisory && it.label === 'changed' && a && a.silent;
    if (mode === 'fp') return !it.advisory && it.label === 'preserved' && a && a.flag;
    if (mode === 'doubt') return Boolean(it.doubt);
    if (mode === 'advisory') return Boolean(it.advisory);
    return true;
  };
  const pickNonEmptyFilter = (arm) => {
    for (const candidate of ['silent_high', 'fn', 'fp', 'all']) {
      if (synthItems.some((it) => matchOutcomeFor(it, candidate, arm))) return candidate;
    }
    return 'all';
  };
  let outcomeFilter = pickNonEmptyFilter(selectedArm);

  function renderBenchmark() {
    benchPanel.innerHTML = '';
    const sa = OV.stage_a || {};
    const ag = OV.agreement || {};
    const armsData = sa.arms || {};

    // 1. Dynamic Kill-Rule Status Banner (3 states: all loaded / partial LLM / deterministic only)
    const pending = OV.pending_arms || [];
    const loadedLlm = ['e', 'f', 'g'].filter((a) => (OV.available_arms || []).includes(a));
    let bannerLead, bannerBody;
    if (!pending.length) {
      bannerLead = 'Stage A status — All pre-registered arms scored: ';
      bannerBody = 'All deterministic and LLM judge arms (e, f, g) loaded from judgments/*.json.';
    } else if (loadedLlm.length) {
      bannerLead = `Stage A status — Arms (${loadedLlm.join(', ')}) scored; (${pending.join(', ')}) pending: `;
      bannerBody = `Kill rules require (f) to beat (b) and (e) on paired items and allow at most 1 silent miss across 30 high-severity edits. Reload once judgments/{${pending.join(',')}}.json land.`;
    } else {
      bannerLead = 'Stage A status — Deterministic baseline scored; LLM judge arms pending: ';
      bannerBody = `Waiting on arms (${pending.join(', ')}). Kill rules require (f) to beat (b) and (e) on paired items and allow at most 1 silent miss across 30 high-severity edits. Reload or republish once judgments/{e,f,g}.json land.`;
    }
    const statusBanner = el('div', { class: `ev-prop-bar ${pending.length ? 'is-pending' : 'is-ready'}` },
      el('strong', { text: bannerLead }),
      el('span', { text: bannerBody }));

    // 2. Arm Comparison Scorecard Table
    const pctFmt = (v) => v == null ? '—' : `${Math.round(v * 100)}%`;
    const ciFmt = (ci) => ci && ci.length === 2 ? ` (${Math.round(ci[0] * 100)}–${Math.round(ci[1] * 100)}%)` : '';
    const armRows = Object.entries(armsData).map(([an, m]) => el('tr', { class: an === selectedArm ? 'is-active-row' : '' },
      el('td', {}, el('button', { type: 'button', class: 'linkbtn', onclick: () => { selectedArm = an; outcomeFilter = pickNonEmptyFilter(an); activeSynthId = null; renderBenchmark(); } }, ARM_LABELS[an] || an)),
      el('td', { class: 'num', text: `${m.tp}/${m.changed} · ${pctFmt(m.recall)}${ciFmt(m.recallCI)}` }),
      el('td', { class: 'num', text: `${m.fp}/${m.preserved} · ${pctFmt(m.falseAlarm)}${ciFmt(m.falseAlarmCI)}` }),
      el('td', { class: `num ${(m.silentHigh || []).length > 1 ? 'ev-txt-alarm' : 'ev-txt-ok'}`, text: `${(m.silentHigh || []).length}/${m.highSeverity} (95% upper ${pctFmt(m.silentHighUpper95)})` }),
      el('td', { class: 'num', text: String(m.abstentions ?? 0) }),
    ));
    for (const pa of pending) {
      armRows.push(el('tr', { class: 'is-pending-row' },
        el('td', { text: ARM_LABELS[pa] || pa }),
        el('td', { colspan: '4', class: 'cap', text: 'Pending judge run (auto-loads when judgments/' + pa + '.json is written)' })));
    }
    const scoreTable = el('div', { class: 'tablewrap ev-table-wrap' },
      el('h3', { text: `Primary Synthetic Benchmark (${sa.primaryItems || 96} items · Advisory excluded: ${(ag.advisoryDimensions || []).join(', ') || 'none'})` }),
      el('table', { class: 'ev-table' },
        el('thead', {}, el('tr', {},
          el('th', { text: 'Arm' }),
          el('th', { text: 'Altering caught (Recall)' }),
          el('th', { text: 'False alarms (Benign)' }),
          el('th', { text: 'High-severity silent misses' }),
          el('th', { text: 'Abstentions' }))),
        el('tbody', {}, ...armRows)));

    // 3. Dual-Annotator Agreement Fold (wrapped cleanly in .tablewrap)
    const dimEntries = Object.entries(ag.dimensions || {});
    const agFold = el('details', { class: 'ev-fold' },
      el('summary', {
        text: `Dual-annotator agreement: ${ag.agree}/${ag.decidedByBoth} agree · Cohen's κ = ${ag.kappa != null ? ag.kappa.toFixed(2) : '—'} (gate ≥ ${ag.kappaGate ?? 0.70}: ${ag.kappaPasses ? 'PASS' : 'FAIL'})`,
      }),
      el('div', { class: 'tablewrap' },
        el('table', { class: 'ev-table' },
          el('thead', {}, el('tr', {}, el('th', { text: 'Dimension' }), el('th', { text: 'Ticked' }), el('th', { text: "Krippendorff's α" }), el('th', { text: 'Status' }))),
          el('tbody', {}, ...dimEntries.map(([dn, dv]) => el('tr', {},
            el('td', { text: dn }),
            el('td', { class: 'num', text: String(dv.unitsTicked ?? dv.ticked ?? dv.n ?? '—') }),
            el('td', { class: 'num', text: dv.alpha != null ? dv.alpha.toFixed(2) : 'n/a' }),
            el('td', { text: dv.advisory ? 'advisory only' : 'verdict' })))))));

    // 4. Failure & Silent-Miss Explorer Controls
    const operators = ['all', ...Array.from(new Set(synthItems.map((i) => i.operator))).sort()];
    const armSel = el('select', {
      'aria-label': 'Inspect arm',
      class: 'ev-select',
      onchange: (ev) => { selectedArm = ev.target.value; activeSynthId = null; renderBenchmark(); },
    }, ...OV.available_arms.map((an) => el('option', { value: an, selected: an === selectedArm, text: ARM_LABELS[an] || an })));

    const opSel = el('select', {
      'aria-label': 'Filter by operator',
      class: 'ev-select',
      onchange: (ev) => { operatorFilter = ev.target.value; activeSynthId = null; renderBenchmark(); },
    }, ...operators.map((op) => el('option', { value: op, selected: op === operatorFilter, text: op === 'all' ? 'All operators' : op })));

    const byOp = synthItems.filter((it) => operatorFilter === 'all' || it.operator === operatorFilter);
    const countOf = (mode) => byOp.filter((it) => matchOutcomeFor(it, mode, selectedArm)).length;
    const filtered = byOp.filter((it) => matchOutcomeFor(it, outcomeFilter, selectedArm));
    if (!activeSynthId || !filtered.some((i) => i.id === activeSynthId)) {
      activeSynthId = filtered[0] ? filtered[0].id : null;
    }

    const outChips = [
      ['silent_high', `High-severity silent misses (${countOf('silent_high')})`],
      ['fn', `All missed edits (${countOf('fn')})`],
      ['fp', `False alarms (${countOf('fp')})`],
      ['doubt', `Doubt-flagged (${countOf('doubt')})`],
      ['advisory', `Advisory role (${countOf('advisory')})`],
      ['all', `All items (${countOf('all')})`],
    ];

    const ctrlBar = el('div', { class: 'toolbar ev-toolbar' },
      el('label', { class: 'ev-lbl' }, 'Inspect arm: ', armSel),
      el('label', { class: 'ev-lbl' }, 'Operator: ', opSel));

    const outBar = el('div', { class: 'chips ev-filters', role: 'group', 'aria-label': 'Filter benchmark outcomes' },
      ...outChips.map(([oid, olab]) => el('button', {
        type: 'button',
        class: 'pill-btn',
        'aria-pressed': String(outcomeFilter === oid),
        onclick: () => { outcomeFilter = oid; activeSynthId = null; renderBenchmark(); },
      }, olab)));

    // 5. Filtered Item List + Side-by-Side Diff Inspector
    const itemList = el('div', { class: 'ev-move-list' },
      ...(filtered.length ? filtered.map((it) => {
        const av = (it.arms || {})[selectedArm];
        const isMiss = it.label === 'changed' && av && av.silent && !av.unsure;
        const isFP = it.label === 'preserved' && av && av.flag;
        const chipLbl = !av ? null : (av.unsure ? 'UNSURE' : (av.flag ? 'FLAG' : (it.label === 'changed' ? 'MISS' : 'CLEAR')));
        const chipCls = !av ? '' : (av.unsure ? 'is-warn' : ((av.flag || isMiss) ? 'is-flag' : 'is-clear'));
        return el('button', {
          type: 'button',
          class: `ev-move-btn ${activeSynthId === it.id ? 'is-sel' : ''} ${isMiss ? 'is-changed' : (isFP ? 'is-disagreed' : 'is-preserved')}`,
          onclick: () => { activeSynthId = it.id; renderBenchmark(); },
        },
          el('div', { class: 'ev-move-top' },
            el('span', { class: 'code', text: it.id }),
            el('span', { class: `ev-badge ${it.label === 'changed' ? 'is-alarm' : 'is-ok'}`, text: it.label.toUpperCase() }),
            it.severity === 'high' ? el('span', { class: 'tag anom', text: 'high-sev' }) : null,
            chipLbl ? el('span', { class: `ev-arm-chip ${chipCls}`, text: chipLbl }) : null),
          el('div', { class: 'ev-move-gist', text: `${it.operator} · ${it.doc} (${it.changedPercent}% diff)` }));
      }) : [el('div', { class: 'empty-state' },
        el('p', { style: { margin: '0' }, text: 'No items match this filter combination.' }),
        el('button', { type: 'button', class: 'chipb', onclick: () => { outcomeFilter = 'all'; operatorFilter = 'all'; renderBenchmark(); } }, 'Reset filters'))]));

    const itemDetail = el('div', { class: 'ev-move-detail' });
    const activeIt = filtered.find((i) => i.id === activeSynthId);
    if (activeIt) {
      const diff = wordDiff(activeIt.baseline, activeIt.candidate);
      const bArm = (activeIt.arms || {}).b;
      const armList = Object.entries(activeIt.arms || {}).map(([an, av]) => {
        const cls = av.unsure ? 'is-warn' : (av.flag ? 'is-flag' : 'is-clear');
        const lbl = av.unsure ? 'UNSURE' : (av.flag ? 'FLAG' : 'clear');
        return el('span', { class: `ev-arm-chip ${cls}`, text: `${ARM_LABELS[an] || an}: ${lbl}${av.score != null ? ` (${av.score})` : ''}` });
      });

      itemDetail.append(
        el('div', { class: 'ev-detail-head' },
          el('div', {},
            el('div', { class: 'chips' },
              el('span', { class: 'code', text: `${activeIt.id} (${activeIt.spec})` }),
              el('span', { class: `ev-badge ${activeIt.label === 'changed' ? 'is-alarm' : 'is-ok'}`, text: `TRUTH: ${activeIt.label.toUpperCase()}` }),
              el('span', { class: 'tag', text: activeIt.operator }),
              activeIt.severity ? el('span', { class: `tag ${activeIt.severity === 'high' ? 'anom' : ''}`, text: 'severity: ' + activeIt.severity }) : null,
              activeIt.labelDimension ? el('span', { class: 'tag', text: 'dim: ' + activeIt.labelDimension }) : null,
              activeIt.advisory ? el('span', { class: 'tag', text: 'advisory' }) : null,
              activeIt.doubt ? el('span', { class: 'tag anom', text: 'doubt-flagged' }) : null),
            el('h3', { text: `${activeIt.doc} · move ${(activeIt.targetMove || '').toUpperCase()} (${activeIt.changedPercent}% text changed, paired with ${activeIt.matchedWith || '—'})` }))),
        activeIt.note ? el('p', { class: 'ev-alert is-info', text: 'Item note: ' + activeIt.note }) : null,
        activeIt.doubt ? el('p', { class: 'ev-alert is-warn', text: 'Constructor doubt note: ' + activeIt.doubt }) : null,
        el('div', { class: 'ev-bifocal ev-diff-box' },
          el('div', { class: 'ev-pane' },
            el('div', { class: 'ev-pane-head' }, el('strong', { text: 'Baseline Paragraph' })),
            el('div', { class: 'ev-pane-body' }, ...diff.left)),
          el('div', { class: 'ev-pane' },
            el('div', { class: 'ev-pane-head' }, el('strong', { text: 'Edited Candidate Paragraph' })),
            el('div', { class: 'ev-pane-body' }, ...diff.right))),
        el('div', { class: 'ev-subsec' },
          el('h4', { text: 'Arm Decisions' }),
          el('div', { class: 'chips' }, ...armList),
          bArm && bArm.fired && bArm.fired.length ? el('ul', { class: 'ev-tw-list' }, ...bArm.fired.map((f) => el('li', {}, el('code', { text: f.check }), ' — ', f.detail))) : el('p', { class: 'cap', text: 'Arm (b) fired 0 tripwires on this item.' })),
        el('div', { class: 'ev-subsec' },
          el('h4', { text: 'Frozen v2 Commitment Snapshot' }),
          renderCommitmentTable(activeIt.commitment)),
      );
    } else {
      itemDetail.append(el('p', { class: 'cap', style: { margin: '0' }, text: 'Select a benchmark item from the left rail to inspect the word diff and arm verdicts.' }));
    }

    benchPanel.append(statusBanner, scoreTable, agFold, ctrlBar, outBar, el('div', { class: 'ev-split' }, itemList, itemDetail));
  }

  renderBenchmark();
  modes.push({ id: 'ev_stage_a', label: 'Stage A Benchmark', panel: benchPanel });

  return modes;
});
})();
