/* Conceptual Atlas — Generic Views (Stratified Atlas, Argumentative Loom, Bifocal Studio, Domain Map, Multi-Dimension, Outline, Archive) */
(() => {
'use strict';
const CA = window.CA;
const { D, E, OUT, IN, KIDS, TEXT, $, $$, el, sv, ico, strip, plural, ent, relMeta, kindLabel, kindPlural, displayTitle, roleClass, roleLabel } = CA;

// ========================================================================= 1. STRATIFIED ERA ATLAS (MACRO)
CA.views.stratified_atlas = () => {
  const eras = (D.eras || []).slice().sort((a, b) => a.year - b.year);
  const strata = (D.strata || []).slice().sort((a, b) => a.order - b.order);
  const sNodes = D.entities.filter((e) => e.stratum);
  let eraIdx = Math.max(0, eras.length - 1);
  let selId = sNodes.find((e) => e.id === 'hc-pleasure')?.id || (sNodes[0] && sNodes[0].id);
  let blastMode = false;

  const panel = el('section', { class: 'panel' });
  const toolbar = el('div', { class: 'toolbar' });
  const eraSeg = el('div', { class: 'seg', role: 'group', 'aria-label': 'Historical era' });
  const blastBtn = el('button', {
    type: 'button', class: 'pill-btn danger', 'aria-pressed': 'false',
    onclick: () => { blastMode = !blastMode; blastBtn.setAttribute('aria-pressed', String(blastMode)); render(); },
  }, 'Drop-Premise Blast Radius');
  if (eras.length) toolbar.append(eraSeg);
  toolbar.append(blastBtn);

  const eraNote = el('div', { class: 'era-bar' });
  const wrap = el('div', { class: 'strat-wrap' });
  const wires = sv('svg', { class: 'wires', 'aria-hidden': 'true' });
  const focusStrip = el('div', { class: 'focus-strip' });
  const legend = el('div', { class: 'edge-legend' },
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-inf)' } }), 'presupposes / derives'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-ev)' } }), 'explains / warrants'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-anom)', borderTopStyle: 'dashed' } }), 'anomaly / challenges'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-rev)', borderTopStyle: 'dotted' } }), 'revises / supersedes'),
  );
  panel.append(...[toolbar, eras.length ? eraNote : null, wrap, focusStrip, legend].filter(Boolean));

  const blastSet = (rootId) => {
    const out = new Set();
    const q = [rootId];
    while (q.length) {
      const cur = q.shift();
      for (const r of IN.get(cur) || []) {
        if (relMeta(r.rel).load_bearing && !out.has(r.from)) { out.add(r.from); q.push(r.from); }
      }
    }
    return out;
  };

  function drawWires() {
    if (!wrap.offsetParent) return;
    const box = wrap.getBoundingClientRect();
    wires.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`);
    wires.innerHTML = '';
    const yr = eras.length ? eras[eraIdx].year : 9999;
    const blast = blastMode && selId ? blastSet(selId) : new Set();

    for (const r of D.relations) {
      const ea = wrap.querySelector(`.snode[data-id="${CSS.escape(r.from)}"]`);
      const eb = wrap.querySelector(`.snode[data-id="${CSS.escape(r.to)}"]`);
      if (!ea || !eb) continue;
      const na = ent(r.from), nb = ent(r.to);
      if ((na.era && na.era.introduced > yr) || (nb.era && nb.era.introduced > yr)) continue;
      const ra = ea.getBoundingClientRect(), rb = eb.getBoundingClientRect();
      const x1 = ra.left + ra.width / 2 - box.left;
      const x2 = rb.left + rb.width / 2 - box.left;
      let y1, y2;
      if (ra.top > rb.bottom) { y1 = ra.top - box.top; y2 = rb.bottom - box.top; }
      else if (rb.top > ra.bottom) { y1 = ra.bottom - box.top; y2 = rb.top - box.top; }
      else { y1 = ra.top + ra.height / 2 - box.top; y2 = rb.top + rb.height / 2 - box.top; }
      const my = (y1 + y2) / 2;
      const grp = (r.rel === 'revises' || r.rel === 'supersedes' || r.rel === 'rebuts') ? 'revision' : relMeta(r.rel).group;
      const isHot = blastMode
        ? (relMeta(r.rel).load_bearing && (r.to === selId || (blast.has(r.to) && blast.has(r.from))))
        : (r.from === selId || r.to === selId);
      wires.append(sv('path', {
        d: `M ${x1} ${y1} C ${x1} ${my}, ${x2} ${my}, ${x2} ${y2}`,
        class: `g-${grp} ${isHot ? 'hot' : 'dim'}`,
      }));
    }
  }

  function render() {
    if (eras.length) {
      eraSeg.innerHTML = '';
      eras.forEach((er, i) => {
        eraSeg.append(el('button', {
          type: 'button', 'aria-pressed': String(i === eraIdx),
          onclick: () => { eraIdx = i; render(); },
        }, String(er.year)));
      });
      const er = eras[eraIdx];
      eraNote.replaceChildren(
        el('p', {}, el('strong', { text: er.label + ': ' }), er.summary || ''),
        el('span', { class: 'cap', text: `Active era ${er.year}` }),
      );
    }
    const yr = eras.length ? eras[eraIdx].year : 9999;
    const blast = blastMode && selId ? blastSet(selId) : new Set();
    const up = new Set(), down = new Set();
    if (selId && !blastMode) {
      for (const r of OUT.get(selId) || []) up.add(r.to);
      for (const r of IN.get(selId) || []) down.add(r.from);
    }

    wrap.replaceChildren(wires);
    for (const st of strata) {
      const items = sNodes.filter((n) => n.stratum === st.id);
      const grid = el('div', { class: 'sgrid' });
      for (const n of items) {
        const future = n.era && n.era.introduced > yr;
        const sup = n.era && n.era.superseded_at && yr >= n.era.superseded_at;
        const rCls = sup ? 'rev' : roleClass(n.epistemic_role);
        const rTxt = sup ? 'superseded' : (roleLabel(n.epistemic_role) || kindLabel(n.kind));
        const cls = ['snode'];
        if (future) cls.push('is-future');
        if (sup) cls.push('is-sup');
        if (n.id === selId) cls.push('is-sel');
        else if (blastMode) cls.push(blast.has(n.id) ? 'is-blast' : 'is-dim');
        else if (up.has(n.id)) cls.push('is-up');
        else if (down.has(n.id)) cls.push('is-down');
        else if (selId) cls.push('is-dim');

        grid.append(el('button', {
          type: 'button', class: cls.join(' '), 'data-id': n.id,
          onclick: () => { selId = n.id; render(); },
        },
          el('div', { class: 'snode-top' },
            el('span', { class: `tag ${rCls}`, text: rTxt }),
            n.era && n.era.introduced ? el('span', { class: 'snode-yr', text: String(n.era.introduced) }) : null),
          el('span', { class: 'snode-title', text: n.title }),
          n.subtitle ? el('span', { class: 'snode-sub', text: n.subtitle }) : null));
      }
      wrap.append(el('div', { class: 'stratum' }, el('span', { class: 'slabel', text: st.title }), grid));
    }

    const cur = ent(selId);
    if (cur) {
      const bl = [...blastSet(selId)];
      const relChips = (blastMode ? bl : [...new Set([...(OUT.get(selId) || []).map((r) => r.to), ...(IN.get(selId) || []).map((r) => r.from)])])
        .filter((id) => E.has(id));
      focusStrip.replaceChildren(...[
        el('div', { class: 'focus-head' },
          el('h3', { text: displayTitle(cur) }),
          el('div', { class: 'chips' },
            el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(cur.id) }, 'Inspect provenance'),
            cur.facets && cur.facets.length ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openInReader(cur.id) }, 'Read passage ', ico('arrow-right')) : null,
            cur.loom_col ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInLoom && CA.focusInLoom(cur.id) }, 'Open in Loom ', ico('arrow-right')) : null,
            cur.kind === 'subtheory' && CA.openSubtheoryLoom && D.entities.some((x) => x.subtheory === cur.id && x.loom_col)
              ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openSubtheoryLoom(cur.id) }, 'Open subtheory Loom ', ico('arrow-right')) : null)),
        cur.citation ? el('div', { class: 'cap', style: { fontFamily: 'var(--mono)' }, text: cur.citation }) : null,
        cur.subtitle ? el('p', { style: { margin: '0' }, text: cur.subtitle }) : null,
        relChips.length ? el('div', {},
          el('div', { class: 'cap', style: { marginBottom: '.3rem', fontWeight: '600' }, text: blastMode ? `Blast radius if dropped (${bl.length} dependent nodes)` : `Connected nodes (${relChips.length})` }),
          el('div', { class: 'chips' }, ...relChips.map((id) => el('button', { type: 'button', class: 'chipb', onclick: () => { selId = id; render(); } }, displayTitle(ent(id)))))) : null,
      ].filter(Boolean));
    }
    requestAnimationFrame(drawWires);
  }

  CA.focusInAtlas = (id) => { if (E.has(id)) { selId = id; CA.showMode('stratified_atlas'); render(); } };
  render();
  return { id: 'stratified_atlas', label: 'Stratified Atlas', panel, onShow: drawWires };
};

// ========================================================================= 2. ARGUMENTATIVE / DEPENDENCY LOOM (MESO)
CA.views.argumentative_loom = () => {
  const cols = (D.loom_columns || []).slice().sort((a, b) => a.order - b.order);
  const allNodes = D.entities.filter((e) => e.loom_col);
  const allNodeIds = new Set(allNodes.map((n) => n.id));
  const allLoomEdges = D.relations.filter((r) => allNodeIds.has(r.from) && allNodeIds.has(r.to));
  const subIds = [...new Set(allNodes.map((n) => n.subtheory).filter(Boolean))];
  let subScope = subIds.length > 1 ? subIds[0] : 'all';
  let selId = allNodes.find((n) => n.id === 't-wish' || n.id === 'thm-3')?.id || (allNodes[0] && allNodes[0].id);
  let filter = 'all';

  const panel = el('section', { class: 'panel' });
  const subToolbar = el('div', { class: 'toolbar' });
  const toolbar = el('div', { class: 'toolbar' });
  const filters = [['all', 'All relations'], ['inferential', 'Load-bearing'], ['dialectical', 'Anomalies & revisions'], ['evidential', 'Warrants & criteria']];
  const filtWrap = el('div', { class: 'seg', role: 'group', 'aria-label': 'Filter edge types' });
  toolbar.append(filtWrap);

  const shell = el('div', { class: 'loom-shell' });
  const grid = el('div', { class: `loom-grid c${Math.min(4, Math.max(2, cols.length))}` });
  const wires = sv('svg', { class: 'wires', 'aria-hidden': 'true' });
  shell.append(grid);
  const focusStrip = el('div', { class: 'focus-strip' });
  const legend = el('div', { class: 'edge-legend' },
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-inf)' } }), 'presupposes / deduced from'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-ev)' } }), 'explains / warrants / enforces'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-anom)', borderTopStyle: 'dashed' } }), 'anomaly / challenges'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-rev)', borderTopStyle: 'dotted' } }), 'revises / rebuts'),
  );
  panel.append(...[subIds.length > 1 ? subToolbar : null, toolbar, shell, focusStrip, legend].filter(Boolean));

  const scopedNodes = () => {
    if (subScope === 'all') return allNodes;
    const primary = new Set(allNodes.filter((n) => n.subtheory === subScope).map((n) => n.id));
    // Include shared Hard Core premises (subtheory == null) directly connected to this subtheory
    for (const r of allLoomEdges) {
      if (primary.has(r.from) && !ent(r.to).subtheory) primary.add(r.to);
      if (primary.has(r.to) && !ent(r.from).subtheory) primary.add(r.from);
    }
    return allNodes.filter((n) => primary.has(n.id));
  };

  const visibleEdges = () => {
    const ids = new Set(scopedNodes().map((n) => n.id));
    return allLoomEdges.filter((r) => ids.has(r.from) && ids.has(r.to) && (filter === 'all' || relMeta(r.rel).group === filter));
  };

  function drawWires() {
    if (!grid.offsetParent) return;
    const box = grid.getBoundingClientRect();
    wires.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`);
    wires.innerHTML = '';
    for (const r of visibleEdges()) {
      const ea = grid.querySelector(`.lcard[data-id="${CSS.escape(r.from)}"]`);
      const eb = grid.querySelector(`.lcard[data-id="${CSS.escape(r.to)}"]`);
      if (!ea || !eb) continue;
      const ra = ea.getBoundingClientRect(), rb = eb.getBoundingClientRect();
      let d;
      if (Math.abs(ra.left - rb.left) < 12) {
        const x1 = ra.right - box.left, y1 = ra.top + ra.height / 2 - box.top;
        const x2 = rb.right - box.left, y2 = rb.top + rb.height / 2 - box.top;
        d = `M ${x1} ${y1} C ${x1 + 18} ${y1}, ${x2 + 18} ${y2}, ${x2} ${y2}`;
      } else {
        const [L, R] = ra.left < rb.left ? [ra, rb] : [rb, ra];
        const x1 = L.right - box.left, y1 = L.top + L.height / 2 - box.top;
        const x2 = R.left - box.left, y2 = R.top + R.height / 2 - box.top;
        const mx = (x1 + x2) / 2;
        d = `M ${x1} ${y1} C ${mx} ${y1}, ${mx} ${y2}, ${x2} ${y2}`;
      }
      const grp = (r.rel === 'revises' || r.rel === 'supersedes' || r.rel === 'rebuts') ? 'revision' : relMeta(r.rel).group;
      const isHot = r.from === selId || r.to === selId;
      wires.append(sv('path', { d, class: `g-${grp} ${isHot ? 'hot' : 'dim'}` }));
    }
  }

  function render() {
    if (subIds.length > 1) {
      subToolbar.innerHTML = '';
      for (const sid of subIds) {
        const subEnt = ent(sid);
        subToolbar.append(el('button', {
          type: 'button', class: 'pill-btn', 'aria-pressed': String(subScope === sid),
          onclick: () => { subScope = sid; const ns = scopedNodes(); if (!ns.some((x) => x.id === selId) && ns[0]) selId = ns[0].id; render(); },
        }, subEnt ? subEnt.title : sid));
      }
      subToolbar.append(el('button', {
        type: 'button', class: 'pill-btn', 'aria-pressed': String(subScope === 'all'),
        onclick: () => { subScope = 'all'; render(); },
      }, `All (${allNodes.length})`));
    }

    filtWrap.innerHTML = '';
    for (const [k, lab] of filters) {
      filtWrap.append(el('button', {
        type: 'button', 'aria-pressed': String(filter === k),
        onclick: () => { filter = k; render(); },
      }, lab));
    }

    const nodes = scopedNodes();
    if (!nodes.some((n) => n.id === selId) && nodes[0]) selId = nodes[0].id;
    const activeEdges = visibleEdges();
    const hot = new Set([selId]);
    for (const r of activeEdges) {
      if (r.from === selId || r.to === selId) { hot.add(r.from); hot.add(r.to); }
    }

    grid.replaceChildren(wires);
    for (const col of cols) {
      const colEl = el('div', { class: 'loom-col' }, el('h3', { text: col.title }));
      for (const n of nodes.filter((x) => x.loom_col === col.id)) {
        const rc = roleClass(n.epistemic_role);
        const cls = ['lcard'];
        if (rc) cls.push('r-' + rc);
        if (n.id === selId) cls.push('is-sel');
        else if (hot.has(n.id)) cls.push('is-hot');
        else cls.push('is-dim');

        colEl.append(el('button', {
          type: 'button', class: cls.join(' '), 'data-id': n.id,
          onclick: () => { selId = n.id; render(); },
        },
          el('span', { class: 'lcode', text: n.code || n.id }),
          el('span', { class: 'ltitle', text: n.title }),
          n.subtitle ? el('span', { class: 'lsub', text: n.subtitle.slice(0, 72) + (n.subtitle.length > 72 ? '…' : '') }) : null));
      }
      grid.append(colEl);
    }

    const cur = ent(selId);
    if (cur) {
      const links = [];
      for (const r of activeEdges) {
        if (r.from === selId) links.push({ id: r.to, rel: relMeta(r.rel).out_label, grp: relMeta(r.rel).group });
        else if (r.to === selId) links.push({ id: r.from, rel: relMeta(r.rel).in_label, grp: relMeta(r.rel).group });
      }
      focusStrip.replaceChildren(...[
        el('div', { class: 'focus-head' },
          el('h3', { text: displayTitle(cur) }),
          el('div', { class: 'chips' },
            el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(cur.id) }, 'Open full inspector'),
            cur.facets && cur.facets.length ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openInReader(cur.id) }, 'Read passage ', ico('arrow-right')) : null)),
        cur.citation ? el('div', { class: 'cap', style: { fontFamily: 'var(--mono)' }, text: cur.citation }) : null,
        cur.subtitle ? el('p', { style: { margin: '0' }, text: cur.subtitle }) : null,
        links.length ? el('div', { class: 'chips' }, ...links.map((lk) =>
          el('button', { type: 'button', class: 'chipb', onclick: () => { selId = lk.id; render(); } },
            el('span', { class: `tag ${lk.grp === 'dialectical' ? 'anom' : lk.grp === 'evidential' ? 'ev' : 'core'}`, text: lk.rel }),
            displayTitle(ent(lk.id))))) : null,
      ].filter(Boolean));
    }
    requestAnimationFrame(drawWires);
  }

  CA.focusInLoom = (id) => {
    if (!allNodeIds.has(id)) return;
    const e = ent(id);
    if (subIds.length > 1 && e && e.subtheory) subScope = e.subtheory;
    selId = id;
    CA.showMode('argumentative_loom');
    render();
  };
  CA.openSubtheoryLoom = (sid) => {
    if (subIds.includes(sid)) {
      subScope = sid;
      const ns = scopedNodes();
      if (ns[0]) selId = ns[0].id;
      CA.showMode('argumentative_loom');
      render();
    }
  };
  render();
  const label = (D.corpus.plugins || []).includes('cognitive') ? 'Axioms Loom' : 'Argumentative Loom';
  return { id: 'argumentative_loom', label, panel, onShow: drawWires };
};

// ========================================================================= 3. BIFOCAL STUDIO (SYNCED READER)
CA.views.bifocal_studio = () => {
  const isCog = (D.corpus.plugins || []).includes('cognitive');
  const plOverlay = (D.overlays || []).find((o) => o.id === 'personal-leverage-v2')?.payload;
  const levByEnt = new Map();
  if (plOverlay) {
    for (const lane of plOverlay.lanes || []) {
      for (const item of lane.items || []) {
        if (!levByEnt.has(item.entity)) levByEnt.set(item.entity, []);
        levByEnt.get(item.entity).push({ lane, item });
      }
    }
  }

  // Build ordered reader list
  let readable;
  if (isCog) {
    const manualOrder = ['manual-epistemic', ...Array.from({ length: 24 }, (_, i) => `dom-${String(i + 1).padStart(2, '0')}`), 'trav-a', 'trav-b', 'lex-1', 'lex-2', 'lex-3', 'lex-4', 'lex-5', 'lex-6'];
    readable = manualOrder.map((id) => ent(id)).filter(Boolean);
  } else {
    readable = D.entities.filter((e) => e.facets && e.facets.some((f) => (f.format === 'html' || f.format === 'markdown') && f.content.length > 25));
    if (!readable.length) readable = D.entities.slice(0, 60);
  }
  const readableIds = readable.map((e) => e.id);
  CA.state.readerId = isCog && E.has('dom-04') ? 'dom-04' : (readable.find((e) => e.id === 't-wish')?.id || readableIds[0]);

  let tocFilter = 'all';
  const panel = el('section', { class: 'panel' });
  const shell = el('div', { class: 'bifocal-shell' });
  const tocWrap = el('aside', { class: 'toc-wrap is-collapsed', 'aria-label': 'Corpus contents' });
  const mobBtn = el('button', {
    type: 'button', class: 'toc-mob-toggle', 'aria-expanded': 'false',
    onclick: () => {
      const c = tocWrap.classList.toggle('is-collapsed');
      mobBtn.setAttribute('aria-expanded', String(!c));
    },
  }, el('span', { text: `Contents (${readable.length} entries)` }), ico('chevron-down'));
  const tocInner = el('div', { class: 'toc-inner' });
  tocWrap.append(mobBtn, tocInner);
  const reader = el('article', { class: 'reader' });
  shell.append(tocWrap, reader);
  panel.append(shell);

  function render() {
    const cur = ent(CA.state.readerId) || readable[0];
    if (!cur) return;
    const linked = new Set([...(OUT.get(cur.id) || []).map((r) => r.to), ...(IN.get(cur.id) || []).map((r) => r.from)]);

    tocInner.innerHTML = '';
    if (isCog) {
      const flt = el('div', { class: 'seg', style: { marginBottom: '.45rem' } },
        ...[['all', 'All 24'], ['deep', 'Deep (8)'], ['lev', 'Leverage']].map(([k, lab]) =>
          el('button', { type: 'button', 'aria-pressed': String(tocFilter === k), onclick: () => { tocFilter = k; render(); } }, lab)));
      tocInner.append(flt);
    }

    // Group TOC cleanly
    const groups = new Map();
    for (const e of readable) {
      if (isCog && e.kind === 'domain') {
        if (tocFilter === 'deep' && !e.data.deep_voce) continue;
        if (tocFilter === 'lev' && !levByEnt.has(e.id)) continue;
      }
      let gName;
      if (isCog) {
        if (e.id === 'manual-epistemic') gName = 'Orientation';
        else if (e.kind === 'domain') gName = `Cluster ${e.data.cluster}`;
        else if (e.id.startsWith('trav-')) gName = 'Book II · Full Traversals';
        else gName = 'Book III · Cross-Cutting Lexicon';
      } else if (e.stratum) {
        gName = (D.strata.find((s) => s.id === e.stratum) || { title: e.stratum }).title;
      } else {
        gName = kindPlural(e.kind);
      }
      if (!groups.has(gName)) groups.set(gName, []);
      groups.get(gName).push(e);
    }

    for (const [gName, items] of groups) {
      tocInner.append(el('div', { class: 'toc-grp', text: gName }));
      for (const item of items) {
        const isCur = item.id === cur.id;
        tocInner.append(el('button', {
          type: 'button',
          class: `toc-item${!isCur && linked.has(item.id) ? ' is-linked' : ''}`,
          'aria-current': String(isCur),
          onclick: () => {
            CA.state.readerId = item.id;
            tocWrap.classList.add('is-collapsed');
            mobBtn.setAttribute('aria-expanded', 'false');
            render();
          },
        },
          item.code ? el('span', { class: 'toc-code', text: item.code }) : null,
          el('span', { text: (isCog && item.data.name_v2) || item.title }),
          isCog && item.data.deep_voce ? ico('star') : null));
      }
    }

    // Render reading canvas
    reader.innerHTML = '';
    const inner = el('div', { class: 'reader-inner' });
    const acts = el('div', { class: 'chips' },
      cur.loom_col ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInLoom && CA.focusInLoom(cur.id) }, 'View in Loom ', ico('arrow-right')) : null,
      cur.stratum ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInAtlas && CA.focusInAtlas(cur.id) }, 'View on Atlas ', ico('arrow-right')) : null,
      el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(cur.id) }, 'Inspector drawer'));

    const badges = [el('span', { class: 'tag', text: kindLabel(cur.kind) })];
    if (cur.epistemic_role) badges.push(el('span', { class: `tag ${roleClass(cur.epistemic_role)}`, text: roleLabel(cur.epistemic_role) }));

    inner.append(...[
      el('div', { class: 'r-kicker' }, el('div', { class: 'chips' }, ...badges), acts),
      el('h2', { class: 'r-title', text: displayTitle(cur) }),
      cur.citation ? el('div', { class: 'r-cite', text: cur.citation }) : null,
    ].filter(Boolean));

    const primaryFacets = isCog
      ? cur.facets.filter((f) => f.src === 'encyclopedia_manual_v2.md')
      : cur.facets.slice(0, 1);
    const extraFacets = isCog
      ? cur.facets.filter((f) => f.src !== 'encyclopedia_manual_v2.md' && !f.src.includes('personal_leverage'))
      : cur.facets.slice(1);

    const prose = el('div', { class: 'r-prose' });
    for (const f of (primaryFacets.length ? primaryFacets : cur.facets.slice(0, 1))) {
      prose.append(el('div', { html: f.format === 'html' ? f.content : `<p>${f.content}</p>` }));
    }
    for (const btn of $$('.ref-chip', prose)) {
      btn.addEventListener('click', () => {
        const tid = btn.dataset.ref;
        if (readableIds.includes(tid)) { CA.state.readerId = tid; render(); }
        else CA.openDrawer(tid);
      });
    }
    inner.append(prose);

    // Personal leverage callout if present
    const levs = levByEnt.get(cur.id);
    if (levs && levs.length) {
      for (const { lane, item } of levs) {
        inner.append(el('section', { class: 'facet-box', style: { borderLeft: '3px solid var(--p6)' } },
          el('h3', { style: { margin: '0 0 .35rem', fontSize: '1rem' }, text: `Personal leverage · ${item.target}` }),
          el('p', { class: 'cap', style: { margin: '0 0 .5rem' }, text: `${lane.title} · Nodes: ${item.nodes.join(', ')}` }),
          el('dl', { class: 'row' },
            el('dt', { text: 'Why' }), el('dd', { text: item.why }),
            el('dt', { text: 'AI boundary' }), el('dd', { text: item.ai_boundary }),
            el('dt', { text: 'Drill' }), el('dd', { text: item.drill }))));
      }
    }

    // Related typed links
    const rels = [...(OUT.get(cur.id) || []).map((r) => [relMeta(r.rel).out_label, r.to]),
                  ...(IN.get(cur.id) || []).map((r) => [relMeta(r.rel).in_label, r.from])]
      .filter(([l, id]) => E.has(id) && !l.startsWith('Mention'));
    if (rels.length) {
      const byLbl = new Map();
      for (const [l, id] of rels) {
        if (!byLbl.has(l)) byLbl.set(l, []);
        if (!byLbl.get(l).includes(id)) byLbl.get(l).push(id);
      }
      const rbox = el('div', { class: 'd-sec' }, el('h3', { text: 'Related entries' }));
      for (const [l, ids] of byLbl) {
        rbox.append(
          el('div', { class: 'cap', style: { marginTop: '.4rem', marginBottom: '.2rem', fontWeight: '600' }, text: l }),
          el('div', { class: 'chips' }, ...ids.slice(0, 12).map((id) =>
            el('button', { type: 'button', class: 'chipb', onclick: () => {
              if (readableIds.includes(id)) { CA.state.readerId = id; render(); }
              else CA.openDrawer(id);
            } }, displayTitle(ent(id))))),
        );
      }
      inner.append(rbox);
    }

    if (extraFacets.length) {
      const det = el('details', { class: 'prov-fold' },
        el('summary', { text: `Additional provenance (${plural(extraFacets.length, 'passage')})` }));
      for (const f of extraFacets) {
        det.append(el('details', { class: 'facet-box' },
          el('summary', { text: `${f.src} · ${f.where}` }),
          el('div', { class: 'r-prose', style: { marginTop: '.5rem' }, html: f.format === 'html' ? f.content : `<pre>${f.content}</pre>` })));
      }
      inner.append(det);
    }

    const idx = readableIds.indexOf(cur.id);
    inner.append(el('div', { class: 'r-nav' },
      idx > 0 ? el('button', { type: 'button', class: 'chipb', onclick: () => { CA.state.readerId = readableIds[idx - 1]; render(); } }, ico('arrow-left'), ' ', displayTitle(ent(readableIds[idx - 1]))) : el('span'),
      idx >= 0 && idx < readableIds.length - 1 ? el('button', { type: 'button', class: 'chipb', onclick: () => { CA.state.readerId = readableIds[idx + 1]; render(); } }, displayTitle(ent(readableIds[idx + 1])), ' ', ico('arrow-right')) : el('span')));

    reader.append(inner);
  }

  CA.refreshBifocal = render;
  render();
  return { id: 'bifocal_studio', label: isCog ? 'Manual' : 'Bifocal Reader', panel };
};

// ========================================================================= 4. DOMAIN MAP + CROSS-WIRES
CA.views.domain_map = () => {
  const roots = D.entities.filter((e) => !e.parent && e.kind !== 'through-line');
  const tls = D.entities.filter((e) => e.kind === 'through-line');
  const crossEdges = D.relations.filter((r) => r.rel !== 'part_of');
  const tiers = [...new Set(roots.map((r) => (r.data && r.data.tier) || '').filter(Boolean))];
  const tierOff = new Set();
  let showWires = crossEdges.length > 0;
  let selId = null;

  const tierVar = (t) => ({ core: 'var(--t-core)', bridge: 'var(--t-bridge)', transversal: 'var(--t-transversal)', speculative: 'var(--t-speculative)', explore: 'var(--t-explore)' }[t] || 'var(--web-accent)');

  const panel = el('section', { class: 'panel' });
  const toolbar = el('div', { class: 'toolbar' });
  const mapShell = el('div', { class: 'map-shell' });
  const wires = sv('svg', { class: 'wires', 'aria-hidden': 'true' });
  panel.append(toolbar, mapShell);

  function drawWires() {
    if (!mapShell.offsetParent || !showWires) { wires.innerHTML = ''; return; }
    const box = mapShell.getBoundingClientRect();
    wires.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`);
    wires.innerHTML = '';
    for (const r of crossEdges) {
      const a = mapShell.querySelector(`[data-id="${CSS.escape(r.from)}"]`);
      const b = mapShell.querySelector(`[data-id="${CSS.escape(r.to)}"]`);
      if (!a || !b) continue;
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      if (!ra.width || !rb.width) continue;
      const [L, R] = ra.left < rb.left ? [ra, rb] : [rb, ra];
      const x1 = L.right - box.left, y1 = L.top + L.height / 2 - box.top;
      const x2 = R.left - box.left, y2 = R.top + R.height / 2 - box.top;
      const mx = (x1 + x2) / 2;
      const hot = selId && (r.from === selId || r.to === selId);
      wires.append(sv('path', {
        d: `M ${x1} ${y1} C ${mx} ${y1}, ${mx} ${y2}, ${x2} ${y2}`,
        class: `g-inferential ${hot ? 'hot' : (selId ? 'dim' : '')}`,
      }));
    }
  }

  function render() {
    toolbar.innerHTML = '';
    for (const t of tiers) {
      toolbar.append(el('button', {
        type: 'button', class: 'pill-btn', 'aria-pressed': String(!tierOff.has(t)),
        onclick: () => { tierOff.has(t) ? tierOff.delete(t) : tierOff.add(t); render(); },
      }, el('span', { class: 'sw', style: { background: tierVar(t) } }), t));
    }
    if (crossEdges.length) {
      toolbar.append(el('button', {
        type: 'button', class: 'pill-btn', 'aria-pressed': String(showWires),
        onclick: () => { showWires = !showWires; render(); },
      }, `Cross-wires (${crossEdges.length})`));
    }

    const vis = roots.filter((r) => !tierOff.has((r.data && r.data.tier) || ''));
    const maxK = Math.max(1, ...vis.map((r) => (KIDS.get(r.id) || []).length));
    const grid = el('div', { class: 'dgrid' });

    for (const r of vis) {
      const kids = KIDS.get(r.id) || [];
      const tier = (r.data && r.data.tier) || '';
      const card = el('article', { class: 'dcard', style: { '--t-c': tierVar(tier) } },
        el('button', {
          type: 'button', class: 'dcard-head', 'data-id': r.id,
          onclick: () => { selId = r.id; render(); CA.openDrawer(r.id); },
        },
          el('div', { class: 'dcard-top' },
            el('span', { class: 'dcard-title', text: displayTitle(r) }),
            el('span', { class: 'cap', text: plural(kids.length, 'entry', 'entries') })),
          tier ? el('span', { class: 'cap', text: tier }) : null,
          el('div', { class: 'sizebar', 'aria-hidden': 'true' }, el('i', { style: { width: `${Math.max(4, (100 * kids.length) / maxK)}%` } }))),
        el('ul', { class: 'dnodes' }, ...kids.slice(0, 30).map((k) =>
          el('li', {}, el('button', {
            type: 'button', class: `nchip${selId === k.id ? ' is-sel' : ''}`, 'data-id': k.id,
            onclick: () => { selId = k.id; render(); CA.openDrawer(k.id); },
          }, k.code ? el('span', { class: 'code', text: k.code }) : null, el('span', { text: k.title }))))));
      grid.append(card);
    }

    mapShell.replaceChildren(wires, grid);
    if (tls.length) {
      mapShell.append(el('section', { class: 'tl-band' },
        el('h3', { text: `Through-lines (${tls.length})` }),
        el('div', { class: 'tl-grid' }, ...tls.map((t) =>
          el('button', {
            type: 'button', class: `nchip${selId === t.id ? ' is-sel' : ''}`, 'data-id': t.id,
            onclick: () => { selId = t.id; render(); CA.openDrawer(t.id); },
          }, el('span', { class: 'code', text: t.code || t.id }), el('span', { text: t.title }))))));
    }
    requestAnimationFrame(drawWires);
  }

  render();
  return { id: 'domain_map', label: 'Map', panel, onShow: drawWires };
};

// ========================================================================= 5. MULTI-DIMENSION SWITCHER
CA.views.multi_dimension = () => {
  const dims = D.classifications || [];
  const profiles = D.entities.filter((e) => e.data && e.data.is_profile);
  let sub = 'overview';
  let curDim = dims[0] && dims[0].id;
  let curProf = profiles[0] && profiles[0].id;

  const panel = el('section', { class: 'panel' });
  const toolbar = el('div', { class: 'toolbar' });
  const content = el('div');
  panel.append(toolbar, content);

  const membersOf = (d) => {
    if (d.member_ids && d.member_ids.length) return d.member_ids.map((id) => ent(id)).filter(Boolean);
    if (d.root_entity && E.has(d.root_entity)) return KIDS.get(d.root_entity) || [];
    return [];
  };

  function render() {
    toolbar.innerHTML = '';
    const opts = [['overview', 'Overview'], ['one', 'One at a time'], ['side', 'Side by side']];
    if (profiles.length) opts.push(['profile', 'One profile across all']);
    const seg = el('div', { class: 'seg' }, ...opts.map(([k, lab]) =>
      el('button', { type: 'button', 'aria-pressed': String(sub === k), onclick: () => { sub = k; render(); } }, lab)));
    toolbar.append(seg);

    content.innerHTML = '';
    if (sub === 'overview') {
      const g = el('div', { class: 'dim-grid' });
      for (const d of dims) {
        const mems = membersOf(d);
        g.append(el('article', { class: 'dim-card' },
          el('h3', { text: d.title }),
          d.question ? el('p', { class: 'note', style: { margin: '0' }, text: d.question }) : null,
          el('div', { class: 'cap', text: plural(mems.length, 'entry', 'entries') }),
          el('div', { style: { marginTop: 'auto' } },
            el('button', { type: 'button', class: 'chipb', onclick: () => { curDim = d.id; sub = 'one'; render(); } }, 'Open dimension ', ico('arrow-right')))));
      }
      content.append(g);
    } else if (sub === 'one') {
      const picker = el('div', { class: 'chips', style: { marginBottom: '.85rem' } }, ...dims.map((d) =>
        el('button', { type: 'button', class: 'pill-btn', 'aria-pressed': String(d.id === curDim), onclick: () => { curDim = d.id; render(); } }, d.title)));
      const d = dims.find((x) => x.id === curDim) || dims[0];
      const mems = membersOf(d).filter((x) => x.id !== d.root_entity);
      const list = el('div', { class: 'dim-grid' });
      for (const m of mems.slice(0, 60)) {
        const kids = KIDS.get(m.id) || [];
        list.append(el('article', { class: 'dim-card' },
          el('button', { type: 'button', class: 'linkbtn', onclick: () => CA.openDrawer(m.id) }, displayTitle(m)),
          m.subtitle ? el('p', { class: 'cap', style: { margin: '0' }, text: m.subtitle }) : null,
          kids.length ? el('div', { class: 'chips' }, ...kids.slice(0, 12).map((k) => CA.chipBtn(k))) : null));
      }
      content.append(...[picker, d.question ? el('p', { class: 'note', text: d.question }) : null, list].filter(Boolean));
    } else if (sub === 'side') {
      const g = el('div', { class: 'dim-side', tabindex: '0' });
      for (const d of dims) {
        const mems = membersOf(d).filter((x) => x.id !== d.root_entity && (!d.root_entity || x.parent === d.root_entity));
        const show = mems.length ? mems : membersOf(d);
        g.append(el('article', { class: 'dim-card' },
          el('h3', { text: d.title }),
          el('div', { class: 'chips' }, ...show.slice(0, 28).map((m) => CA.chipBtn(m)))));
      }
      content.append(g);
    } else if (sub === 'profile' && profiles.length) {
      const picker = el('div', { class: 'chips', style: { marginBottom: '.85rem' } }, ...profiles.map((p) =>
        el('button', { type: 'button', class: 'pill-btn', 'aria-pressed': String(p.id === curProf), onclick: () => { curProf = p.id; render(); } }, p.title)));
      const cur = profiles.find((p) => p.id === curProf) || profiles[0];
      const fields = Object.entries((cur.data && cur.data.fields) || {});
      content.append(picker, el('div', { class: 'dim-grid' }, ...fields.map(([k, v]) =>
        el('article', { class: 'dim-card' }, el('h3', { text: k }), el('p', { style: { margin: '0' }, text: String(v) })))));
    }
  }

  render();
  return { id: 'multi_dimension', label: D.corpus.kind === 'theory' ? 'Viewpoints' : 'Dimensions', panel };
};

// ========================================================================= 6. OUTLINE
CA.views.outline = () => {
  const panel = el('section', { class: 'panel' });
  const roots = D.entities.filter((e) => !e.parent);
  const branch = (e, depth) => {
    const kids = KIDS.get(e.id) || [];
    if (!kids.length) return el('li', {}, CA.chipBtn(e));
    return el('li', {}, el('details', { open: depth < 1 },
      el('summary', {}, CA.chipBtn(e), el('span', { class: 'cap', style: { marginLeft: '.45rem' }, text: `(${kids.length})` })),
      el('ul', {}, ...kids.map((k) => branch(k, depth + 1)))));
  };
  panel.append(el('nav', { class: 'outline', 'aria-label': 'Corpus outline' }, el('ul', {}, ...roots.map((r) => branch(r, 0)))));
  return { id: 'outline', label: 'Outline', panel };
};

// ========================================================================= 7. ARCHIVE & P3 COVERAGE AUDIT
CA.views.archive = () => {
  const panel = el('section', { class: 'panel' });
  let q = '';
  const inp = el('input', {
    type: 'search', id: 'archive-q', placeholder: 'Filter all entries…',
    style: { padding: '.42rem .7rem', border: '1px solid var(--line-soft)', borderRadius: 'var(--r-sm)', background: 'var(--panel)', color: 'var(--web-ink)', minInlineSize: '16rem', maxInlineSize: '100%' },
    oninput: (ev) => { q = ev.target.value.trim().toLowerCase(); renderList(); },
  });
  const listBox = el('div');

  const cov = D.coverage || { files: [], not_placed: [] };
  const covSec = el('section', { style: { marginTop: '1.5rem' } },
    el('h2', { text: 'Source coverage audit (Promise P3)' }),
    el('p', { class: 'note', text: 'Every compiled source file accounts for all content lines; anything left unplaced is explicitly listed below.' }),
    el('div', { class: 'cov-list' }, ...(cov.files || []).map((f) =>
      el('div', { class: 'cov-row' },
        el('span', { class: 'code', text: f.src }),
        el('span', { class: 'tag ev', text: `${f.placed_lines}/${f.content_lines} placed` })))));

  if (cov.not_placed && cov.not_placed.length) {
    const det = el('details', { class: 'prov-fold', open: false },
      el('summary', { text: `Not placed / non-drawn (${cov.not_placed.length} items)` }),
      el('ul', {}, ...cov.not_placed.slice(0, 80).map((x) =>
        el('li', {}, el('strong', { text: x.text }), ' — ', el('span', { class: 'cap', text: x.why })))));
    covSec.append(det);
  }

  function renderList() {
    listBox.innerHTML = '';
    const hits = D.entities.filter((e) => !q || TEXT.get(e.id).includes(q));
    if (q) listBox.append(el('p', { class: 'note', text: hits.length ? `${plural(hits.length, 'match', 'matches')}.` : `No matches for “${q}”.` }));
    const byKind = new Map();
    for (const e of hits) {
      if (!byKind.has(e.kind)) byKind.set(e.kind, []);
      byKind.get(e.kind).push(e);
    }
    for (const [k, items] of byKind) {
      listBox.append(el('div', { class: 'kgroup' },
        el('h3', { text: `${kindPlural(k)} (${items.length})` }),
        el('div', { class: 'chips' }, ...items.slice(0, 120).map((e) => CA.chipBtn(e)))));
    }
  }

  panel.append(
    el('h2', { text: `All ${D.entities.length} entries & provenance` }),
    el('div', { class: 'toolbar' }, el('label', { for: 'archive-q', class: 'sr', text: 'Filter entries' }), inp),
    listBox,
    covSec,
  );
  renderList();
  return { id: 'archive', label: 'Archive', panel };
};
})();
