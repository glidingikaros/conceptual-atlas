/* Conceptual Atlas — Generic Views (Stratified Atlas, Argumentative Loom, Bifocal Reader, Domain Map, Multi-Dimension, Outline, Archive) */
(() => {
'use strict';
const CA = window.CA;
const {
  D, E, OUT, IN, KIDS, TEXT, $, $$, el, sv, ico, plural, ent, relMeta,
  kindLabel, kindPlural, displayTitle, roleClass, roleLabel,
  renderFacetContent, wireProse, appendWithMore,
} = CA;

// ========================================================================= 1. STRATIFIED ERA ATLAS (MACRO)
CA.views.stratified_atlas = () => {
  const eras = (D.eras || []).slice().sort((a, b) => a.year - b.year);
  const strata = (D.strata || []).slice().sort((a, b) => a.order - b.order);
  const sNodes = D.entities.filter((e) => e.stratum);
  const sNodeIds = new Set(sNodes.map((e) => e.id));
  const extraNodes = D.entities.filter((e) => !e.stratum);
  let eraIdx = Math.max(0, eras.length - 1);
  const firstStratumId = strata[0] && strata[0].id;
  let selId = (sNodes.find((e) => e.stratum === firstStratumId) || sNodes[0] || D.entities[0])?.id;
  let depMode = false;
  let showExtra = false;

  const extraKinds = [...new Set(extraNodes.map((n) => kindPlural(n.kind)))].slice(0, 2);
  const extraBandTitle = extraKinds.length
    ? `${extraKinds.join(' & ')} (${extraNodes.length} entries)`
    : `Additional entries (${extraNodes.length})`;

  const panel = el('section', { class: 'panel atlas-panel' });
  const toolbar = el('div', { class: 'toolbar' });
  const eraSeg = el('div', { class: 'seg', role: 'group', 'aria-label': 'Historical era' });
  const depBtn = el('button', {
    type: 'button', class: 'pill-btn danger', 'aria-pressed': 'false',
    onclick: () => { depMode = !depMode; depBtn.setAttribute('aria-pressed', String(depMode)); render(); },
  }, 'Dependency Check (this reading)');
  if (eras.length) toolbar.append(eraSeg);
  toolbar.append(depBtn);

  const eraNote = el('div', { class: 'era-bar' });
  const wrap = el('div', { class: 'strat-wrap' });
  const wires = sv('svg', { class: 'wires', 'aria-hidden': 'true' });
  const focusStrip = el('div', { class: 'focus-strip is-atlas-focus' });
  const legend = el('div', { class: 'edge-legend' },
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-inf)' } }), 'presupposes / derives'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-ev)' } }), 'explains / evidence'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-anom)', borderTopStyle: 'dashed' } }), 'anomaly / challenges'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-rev)', borderTopStyle: 'dotted' } }), 'revises / supersedes'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-key-box is-sel' }), 'selected'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-key-box is-up' }), 'upstream'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-key-box is-down' }), 'downstream'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-key-box is-blast' }), 'blast'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-key-box is-future' }), 'later era'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-key-box is-sup', text: 'abc' }), 'superseded'),
  );
  panel.append(...[toolbar, eras.length ? eraNote : null, wrap, focusStrip, legend].filter(Boolean));

  const isSupersededAt = (n, yr) => Boolean(n && n.era && n.era.superseded_at && yr >= n.era.superseded_at);
  const isFutureAt = (n, yr) => Boolean(n && n.era && n.era.introduced && n.era.introduced > yr);

  // Era-scoped dependency closure that stops at superseded nodes and ignores future edges
  const depSet = (rootId, yr) => {
    const out = new Set();
    const root = ent(rootId);
    if (!root || isFutureAt(root, yr) || isSupersededAt(root, yr)) return out;
    const q = [rootId];
    while (q.length) {
      const cur = q.shift();
      for (const r of IN.get(cur) || []) {
        if (!relMeta(r.rel).load_bearing) continue;
        if (r.era && r.era > yr) continue;
        const src = ent(r.from);
        if (!src || isFutureAt(src, yr) || isSupersededAt(src, yr)) continue;
        if (!out.has(r.from)) { out.add(r.from); q.push(r.from); }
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
    const deps = depMode && selId ? depSet(selId, yr) : new Set();

    for (const r of D.relations) {
      if (r.era && r.era > yr) continue;
      const ea = wrap.querySelector(`.snode[data-id="${CSS.escape(r.from)}"]`);
      const eb = wrap.querySelector(`.snode[data-id="${CSS.escape(r.to)}"]`);
      if (!ea || !eb) continue;
      const na = ent(r.from), nb = ent(r.to);
      if (isFutureAt(na, yr) || isFutureAt(nb, yr)) continue;
      const ra = ea.getBoundingClientRect(), rb = eb.getBoundingClientRect();
      // Guard collapsed <details> cards whose bounding boxes are 0x0
      if (!ra.width || !rb.width || !ra.height || !rb.height) continue;
      const x1 = ra.left + ra.width / 2 - box.left;
      const x2 = rb.left + rb.width / 2 - box.left;
      let y1, y2;
      if (ra.top > rb.bottom) { y1 = ra.top - box.top; y2 = rb.bottom - box.top; }
      else if (rb.top > ra.bottom) { y1 = ra.bottom - box.top; y2 = rb.top - box.top; }
      else { y1 = ra.top + ra.height / 2 - box.top; y2 = rb.top + rb.height / 2 - box.top; }
      const my = (y1 + y2) / 2;
      const grp = (r.rel === 'revises' || r.rel === 'supersedes' || r.rel === 'rebuts') ? 'revision' : relMeta(r.rel).group;
      const isHot = depMode
        ? (relMeta(r.rel).load_bearing && !isSupersededAt(na, yr) && !isSupersededAt(nb, yr) && (r.to === selId || (deps.has(r.to) && deps.has(r.from))))
        : (r.from === selId || r.to === selId);
      wires.append(sv('path', {
        d: `M ${x1} ${y1} C ${x1} ${my}, ${x2} ${my}, ${x2} ${y2}`,
        class: `g-${grp} ${isHot ? 'hot' : 'dim'}`,
      }));
    }
  }

  function renderCard(n, yr, deps, up, down) {
    const future = isFutureAt(n, yr);
    const sup = isSupersededAt(n, yr);
    const rCls = sup ? 'rev' : roleClass(n.epistemic_role);
    const rTxt = sup ? 'superseded' : (roleLabel(n.epistemic_role) || kindLabel(n.kind));
    const cls = ['snode'];
    if (future) cls.push('is-future');
    if (sup) cls.push('is-sup');
    if (n.id === selId) cls.push('is-sel');
    else if (depMode) cls.push(deps.has(n.id) ? 'is-blast' : 'is-dim');
    else if (up.has(n.id)) cls.push('is-up');
    else if (down.has(n.id)) cls.push('is-down');
    else if (selId) cls.push('is-dim');

    return el('button', {
      type: 'button', class: cls.join(' '), 'data-id': n.id,
      onclick: () => { selId = n.id; CA.state.selectedId = n.id; CA.syncUrl(true); render(); },
    },
      el('div', { class: 'snode-top' },
        el('span', { class: `tag ${rCls}`, text: rTxt }),
        n.era && n.era.introduced ? el('span', { class: 'snode-yr', text: String(n.era.introduced) }) : null),
      el('span', { class: 'snode-title', text: n.title }),
      n.subtitle ? el('span', { class: 'snode-sub', text: n.subtitle }) : null);
  }

  function render() {
    if (eras.length) {
      CA.state.eraYear = eras[eraIdx].year;
      eraSeg.innerHTML = '';
      eras.forEach((er, i) => {
        eraSeg.append(el('button', {
          type: 'button', 'aria-pressed': String(i === eraIdx),
          onclick: () => { eraIdx = i; CA.state.eraYear = er.year; CA.syncUrl(true); render(); },
        }, String(er.year)));
      });
      const er = eras[eraIdx];
      eraNote.replaceChildren(
        el('p', {}, el('strong', { text: er.label + ': ' }), er.summary || ''),
        el('span', { class: 'cap', style: { fontFamily: 'var(--mono)' }, text: `Active era ${er.year}` }),
      );
    }
    const yr = eras.length ? eras[eraIdx].year : 9999;
    const deps = depMode && selId ? depSet(selId, yr) : new Set();
    const up = new Set(), down = new Set();
    if (selId && !depMode) {
      for (const r of OUT.get(selId) || []) { if (!r.era || r.era <= yr) up.add(r.to); }
      for (const r of IN.get(selId) || []) { if (!r.era || r.era <= yr) down.add(r.from); }
    }

    wrap.replaceChildren(wires);
    for (const st of strata) {
      const items = sNodes.filter((n) => n.stratum === st.id);
      const grid = el('div', { class: 'sgrid' });
      for (const n of items) grid.append(renderCard(n, yr, deps, up, down));
      wrap.append(el('div', { class: 'stratum' }, el('span', { class: 'slabel', text: st.title }), grid));
    }

    if (extraNodes.length) {
      const shouldOpen = showExtra || Boolean(selId && !sNodeIds.has(selId));
      const extraDet = el('details', { class: 'stratum stratum-extra', open: shouldOpen },
        el('summary', { class: 'slabel', text: extraBandTitle }));
      extraDet.addEventListener('toggle', () => {
        showExtra = extraDet.open;
        requestAnimationFrame(drawWires);
      });
      const eGrid = el('div', { class: 'sgrid', style: { marginTop: '.5rem' } });
      for (const n of extraNodes) eGrid.append(renderCard(n, yr, deps, up, down));
      extraDet.append(eGrid);
      wrap.append(extraDet);
    }

    const cur = ent(selId);
    if (cur) {
      CA.state.selectedId = cur.id;
      const allDeps = [...depSet(selId, yr)];
      const onCanvasDeps = allDeps.filter((id) => sNodeIds.has(id) || showExtra).length;
      const offCanvasDeps = allDeps.length - onCanvasDeps;
      const relChips = (depMode ? allDeps : [...new Set([...(OUT.get(selId) || []).filter((r) => !r.era || r.era <= yr).map((r) => r.to), ...(IN.get(selId) || []).filter((r) => !r.era || r.era <= yr).map((r) => r.from)])])
        .filter((id) => E.has(id));
      const depHeading = depMode
        ? (allDeps.length
            ? `Dependencies under this reading in ${yr}: ${allDeps.length} (${onCanvasDeps} shown${offCanvasDeps ? `, ${offCanvasDeps} in extra band/Loom` : ''})`
            : `No active dependencies under this reading in ${yr}${isSupersededAt(cur, yr) ? ' (entry superseded)' : ''}`)
        : `Connected entries in ${yr} (${relChips.length})`;
      const chipWrap = el('div', { class: 'chips' });
      appendWithMore(chipWrap, relChips, 24, (id) =>
        el('button', { type: 'button', class: 'chipb', onclick: () => { selId = id; CA.state.selectedId = id; CA.syncUrl(true); render(); } }, displayTitle(ent(id))));

      focusStrip.replaceChildren(...[
        el('div', { class: 'focus-head' },
          el('h3', { text: displayTitle(cur) }),
          el('div', { class: 'chips' },
            el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(cur.id, { push: true }) }, 'Notes & sources'),
            cur.facets && cur.facets.length ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openInReader(cur.id) }, 'Read passage ', ico('arrow-right')) : null,
            CA.canFocusInDominator && CA.canFocusInDominator(cur.id) ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInDominator(cur.id, { push: true }) }, 'Dominator Map ', ico('arrow-right')) : null,
            cur.loom_col ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInLoom && CA.focusInLoom(cur.id) }, 'Open in Loom ', ico('arrow-right')) : null,
            cur.kind === 'subtheory' && CA.openSubtheoryLoom && D.entities.some((x) => x.subtheory === cur.id && x.loom_col)
              ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openSubtheoryLoom(cur.id) }, 'Open subtheory Loom ', ico('arrow-right')) : null)),
        cur.citation ? el('div', { class: 'cap', style: { fontFamily: 'var(--mono)' }, text: cur.citation }) : null,
        cur.subtitle ? el('p', { style: { margin: '0' }, text: cur.subtitle }) : null,
        el('div', {},
          el('div', { class: 'cap', style: { marginBottom: '.3rem', fontWeight: '600' }, text: depHeading }),
          relChips.length ? chipWrap : null),
      ].filter(Boolean));
    }
    requestAnimationFrame(drawWires);
  }

  CA.setAtlasEra = (yr, opts = {}) => {
    const idx = eras.findIndex((e) => e.year === yr);
    if (idx >= 0) { eraIdx = idx; CA.state.eraYear = yr; render(); if (!opts.silent) CA.syncUrl(true); }
  };
  CA.focusInAtlas = (id, opts = {}) => {
    if (!E.has(id)) return;
    selId = id;
    CA.state.selectedId = id;
    if (!sNodeIds.has(id)) showExtra = true;
    CA.showMode('stratified_atlas', opts);
    render();
  };
  render();
  return { id: 'stratified_atlas', label: 'Stratified Atlas', panel, onShow: drawWires };
};

// ========================================================================= 2. ARGUMENTATIVE / DEPENDENCY LOOM (MESO)
CA.views.argumentative_loom = () => {
  const cols = (D.loom_columns || []).slice().sort((a, b) => a.order - b.order);
  const allNodes = D.entities.filter((e) => e.loom_col);
  const allNodeIds = new Set(allNodes.map((n) => n.id));
  const allLoomEdges = D.relations.filter((r) => allNodeIds.has(r.from) && allNodeIds.has(r.to));
  const hasLoadBearing = allLoomEdges.some((r) => relMeta(r.rel).load_bearing);
  const subIds = [...new Set(allNodes.map((n) => n.subtheory).filter(Boolean))];
  let subScope = subIds.length > 1 ? subIds[0] : 'all';
  let selId = (allNodes.find((n) => n.kind === 'thesis' || n.kind === 'theorem') || allNodes[0])?.id;
  let filter = 'all';

  const panel = el('section', { class: 'panel atlas-panel' });
  const subToolbar = el('div', { class: 'toolbar' });
  const toolbar = el('div', { class: 'toolbar' });
  const filters = [['all', 'All relations'], ['load_bearing', 'Load-bearing'], ['dialectical', 'Anomalies & revisions'], ['evidential', 'Evidence & criteria']];
  const filtWrap = el('div', { class: 'seg', role: 'group', 'aria-label': 'Filter edge types' });
  toolbar.append(filtWrap);

  const shell = el('div', { class: 'loom-shell' });
  const grid = el('div', { class: `loom-grid c${Math.min(4, Math.max(2, cols.length))}` });
  const emptyMsg = el('p', { class: 'cap', style: { margin: '.65rem 0 0' }, hidden: true });
  const wires = sv('svg', { class: 'wires', 'aria-hidden': 'true' });
  shell.append(grid, emptyMsg);
  const focusStrip = el('div', { class: 'focus-strip is-atlas-focus' });
  const legend = el('div', { class: 'edge-legend' },
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-inf)' } }), 'presupposes / deduced from'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-ev)' } }), 'explains / evidence / enforces'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-anom)', borderTopStyle: 'dashed' } }), 'anomaly / challenges'),
    el('span', { class: 'leg-item' }, el('span', { class: 'leg-sw', style: { borderTopColor: 'var(--c-rev)', borderTopStyle: 'dotted' } }), 'revises / rebuts'),
  );
  panel.append(...[subIds.length > 1 ? subToolbar : null, toolbar, shell, focusStrip, legend].filter(Boolean));

  const scopedNodes = () => {
    if (subScope === 'all') return allNodes;
    const primary = new Set(allNodes.filter((n) => n.subtheory === subScope).map((n) => n.id));
    for (const r of allLoomEdges) {
      if (primary.has(r.from) && !ent(r.to).subtheory) primary.add(r.to);
      if (primary.has(r.to) && !ent(r.from).subtheory) primary.add(r.from);
    }
    return allNodes.filter((n) => primary.has(n.id));
  };

  const matchFilter = (r) => {
    if (filter === 'all') return true;
    const m = relMeta(r.rel);
    if (filter === 'load_bearing') return hasLoadBearing ? Boolean(m.load_bearing) : (m.group === 'inferential' || r.rel === 'warrants');
    return m.group === filter;
  };

  const visibleEdges = () => {
    const ids = new Set(scopedNodes().map((n) => n.id));
    return allLoomEdges.filter((r) => ids.has(r.from) && ids.has(r.to) && matchFilter(r));
  };

  const relTagClass = (rel) => {
    if (rel === 'revises' || rel === 'supersedes' || rel === 'rebuts') return 'rev';
    if (rel === 'challenges' || rel === 'anomaly_for') return 'anom';
    if (rel === 'enforces') return 'enf';
    const grp = relMeta(rel).group;
    if (grp === 'evidential') return 'ev';
    if (grp === 'dialectical') return 'anom';
    return 'core';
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
      if (!ra.width || !rb.width) continue;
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

    emptyMsg.hidden = activeEdges.length > 0;
    if (!activeEdges.length) {
      emptyMsg.textContent = 'No relations match the current filter in this scope — switch filter or select “All relations”.';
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
          onclick: () => { selId = n.id; CA.state.selectedId = n.id; CA.syncUrl(true); render(); },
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
        if (r.from === selId) links.push({ id: r.to, rel: relMeta(r.rel).out_label, cls: relTagClass(r.rel) });
        else if (r.to === selId) links.push({ id: r.from, rel: relMeta(r.rel).in_label, cls: relTagClass(r.rel) });
      }
      focusStrip.replaceChildren(...[
        el('div', { class: 'focus-head' },
          el('h3', { text: displayTitle(cur) }),
          el('div', { class: 'chips' },
            el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(cur.id, { push: true }) }, 'Notes & sources'),
            CA.canFocusInDominator && CA.canFocusInDominator(cur.id) ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInDominator(cur.id, { push: true }) }, 'Dominator Map ', ico('arrow-right')) : null,
            cur.facets && cur.facets.length ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openInReader(cur.id) }, 'Read passage ', ico('arrow-right')) : null)),
        cur.citation ? el('div', { class: 'cap', style: { fontFamily: 'var(--mono)' }, text: cur.citation }) : null,
        cur.subtitle ? el('p', { style: { margin: '0' }, text: cur.subtitle }) : null,
        links.length ? el('div', { class: 'chips' }, ...links.map((lk) =>
          el('button', { type: 'button', class: 'chipb', onclick: () => { selId = lk.id; CA.state.selectedId = lk.id; CA.syncUrl(true); render(); } },
            el('span', { class: `tag ${lk.cls}`, text: lk.rel }),
            displayTitle(ent(lk.id))))) : null,
      ].filter(Boolean));
    }
    requestAnimationFrame(drawWires);
  }

  CA.focusInLoom = (id, opts = {}) => {
    if (!allNodeIds.has(id)) return;
    const e = ent(id);
    if (subIds.length > 1 && e && e.subtheory) subScope = e.subtheory;
    selId = id;
    CA.state.selectedId = id;
    CA.showMode('argumentative_loom', opts);
    render();
  };
  CA.openSubtheoryLoom = (sid) => {
    if (subIds.includes(sid)) {
      subScope = sid;
      const ns = scopedNodes();
      if (ns[0]) selId = ns[0].id;
      CA.showMode('argumentative_loom', { push: true });
      render();
    }
  };
  render();
  const label = (D.corpus.plugins || []).includes('cognitive') ? 'Axioms Loom' : 'Argumentative Loom';
  return { id: 'argumentative_loom', label, panel, onShow: drawWires };
};

// ========================================================================= 3. BIFOCAL READER (CONTENTS + PASSAGES)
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

  let readable;
  if (isCog) {
    const manualOrder = ['manual-epistemic', ...Array.from({ length: 24 }, (_, i) => `dom-${String(i + 1).padStart(2, '0')}`), 'trav-a', 'trav-b', 'lex-1', 'lex-2', 'lex-3', 'lex-4', 'lex-5', 'lex-6'];
    readable = manualOrder.map((id) => ent(id)).filter(Boolean);
  } else {
    readable = D.entities.filter((e) => e.facets && e.facets.some((f) => (f.format === 'html' || f.format === 'markdown') && f.content.length > 25));
    if (!readable.length) readable = D.entities.slice(0, 60);
  }
  const readableIds = readable.map((e) => e.id);
  CA.state.readerId = (readable.find((e) => e.kind === 'domain' && e.data && e.data.deep_voce) || readable[0])?.id;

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

  function goToEntry(id, scrollReader = true) {
    CA.state.readerId = id;
    tocWrap.classList.add('is-collapsed');
    mobBtn.setAttribute('aria-expanded', 'false');
    CA.syncUrl(true);
    render();
    if (scrollReader && reader.getBoundingClientRect().top < 0) {
      reader.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function render() {
    const visibleItems = readable.filter((e) => {
      if (isCog && e.kind === 'domain') {
        if (tocFilter === 'deep' && !e.data.deep_voce) return false;
        if (tocFilter === 'lev' && !levByEnt.has(e.id)) return false;
      }
      return true;
    });
    const visibleIds = visibleItems.map((e) => e.id);
    const cur = ent(CA.state.readerId) || visibleItems[0] || readable[0];
    if (!cur) return;
    const linked = new Set([...(OUT.get(cur.id) || []).map((r) => r.to), ...(IN.get(cur.id) || []).map((r) => r.from)]);

    tocInner.innerHTML = '';
    if (isCog) {
      const opts = [['all', 'All 24'], ['deep', 'Deep (8)']];
      if (levByEnt.size) opts.push(['lev', 'Leverage']);
      const flt = el('div', { class: 'seg', style: { marginBottom: '.45rem' } },
        ...opts.map(([k, lab]) =>
          el('button', { type: 'button', 'aria-pressed': String(tocFilter === k), onclick: () => { tocFilter = k; render(); } }, lab)));
      tocInner.append(flt);
    }

    const groups = new Map();
    for (const e of visibleItems) {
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
          onclick: () => goToEntry(item.id),
        },
          item.code ? el('span', { class: 'toc-code', text: item.code }) : null,
          el('span', { text: (isCog && item.data.name_v2) || item.title }),
          isCog && item.data.deep_voce ? ico('star') : null));
      }
    }

    reader.innerHTML = '';
    const inner = el('div', { class: 'reader-inner' });
    const acts = el('div', { class: 'chips' },
      cur.loom_col ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInLoom && CA.focusInLoom(cur.id, { push: true }) }, 'View in Loom ', ico('arrow-right')) : null,
      CA.canFocusInDominator && CA.canFocusInDominator(cur.id) ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInDominator(cur.id, { push: true }) }, 'Dominator Map ', ico('arrow-right')) : null,
      CA.focusInAtlas ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.focusInAtlas(cur.id, { push: true }) }, 'View on Atlas ', ico('arrow-right')) : null,
      el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(cur.id, { push: true }) }, 'Notes & sources'));

    const kLab = kindLabel(cur.kind);
    const badges = [el('span', { class: 'tag', text: kLab })];
    if (cur.epistemic_role && roleLabel(cur.epistemic_role).toLowerCase() !== kLab.toLowerCase()) {
      badges.push(el('span', { class: `tag ${roleClass(cur.epistemic_role)}`, text: roleLabel(cur.epistemic_role) }));
    }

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

    const handleRef = (tid) => {
      if (readableIds.includes(tid)) goToEntry(tid);
      else CA.openDrawer(tid, { push: true });
    };

    const prose = el('div', { class: 'r-prose' });
    for (const f of (primaryFacets.length ? primaryFacets : cur.facets.slice(0, 1))) {
      prose.append(renderFacetContent(f));
    }
    wireProse(prose, handleRef);
    inner.append(prose);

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
        const chips = el('div', { class: 'chips' });
        appendWithMore(chips, ids, 12, (id) =>
          el('button', { type: 'button', class: 'chipb', onclick: () => handleRef(id) }, displayTitle(ent(id))));
        rbox.append(
          el('div', { class: 'cap', style: { marginTop: '.42rem', marginBottom: '.2rem', fontWeight: '600' }, text: `${l} (${ids.length})` }),
          chips,
        );
      }
      inner.append(rbox);
    }

    if (extraFacets.length) {
      const det = el('details', { class: 'prov-fold' },
        el('summary', { text: `Additional passages (${plural(extraFacets.length, 'passage')})` }));
      for (const f of extraFacets) {
        const contentEl = renderFacetContent(f);
        contentEl.style.marginTop = '.5rem';
        const box = el('details', { class: 'facet-box' },
          el('summary', { text: `${f.src} · ${f.where}` }),
          contentEl);
        wireProse(box, handleRef);
        det.append(box);
      }
      inner.append(det);
    }

    const navIds = visibleIds.includes(cur.id) ? visibleIds : readableIds;
    const idx = navIds.indexOf(cur.id);
    inner.append(el('div', { class: 'r-nav' },
      idx > 0 ? el('button', { type: 'button', class: 'chipb', onclick: () => goToEntry(navIds[idx - 1]) }, ico('arrow-left'), ' ', displayTitle(ent(navIds[idx - 1]))) : el('span'),
      idx >= 0 && idx < navIds.length - 1 ? el('button', { type: 'button', class: 'chipb', onclick: () => goToEntry(navIds[idx + 1]) }, displayTitle(ent(navIds[idx + 1])), ' ', ico('arrow-right')) : el('span')));

    reader.append(inner);
  }

  CA.refreshBifocal = render;
  render();
  return { id: 'bifocal_studio', label: isCog ? 'Manual' : 'Reader', panel };
};

// ========================================================================= 4. DOMAIN MAP + CROSS-WIRES
CA.views.domain_map = () => {
  const hasParent = new Set();
  for (const [, list] of KIDS) for (const ch of list) hasParent.add(ch.id);
  const roots = D.entities.filter((e) => !hasParent.has(e.id) && e.kind !== 'through-line');
  const tls = D.entities.filter((e) => e.kind === 'through-line');
  const crossEdges = D.relations.filter((r) => r.rel !== 'part_of');
  const tiers = [...new Set(roots.map((r) => (r.data && r.data.tier) || '').filter(Boolean))];
  const tierOff = new Set();
  let showWires = crossEdges.length > 0;
  let selId = null;

  const tierVar = (t) => ({
    core: 'var(--t-core)',
    bridge: 'var(--t-bridge)',
    transversal: 'var(--t-transversal)',
    speculative: 'var(--t-speculative)',
    explore: 'var(--t-explore)',
    historical: 'var(--t-historical)',
    muted: 'var(--t-muted)',
  }[t] || 'var(--web-accent)');

  const countDescendants = (id, seen = new Set()) => {
    let n = 0;
    for (const ch of KIDS.get(id) || []) {
      if (seen.has(ch.id)) continue;
      seen.add(ch.id);
      n += 1 + countDescendants(ch.id, seen);
    }
    return n;
  };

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
    if (!vis.length && roots.length) {
      mapShell.replaceChildren(el('div', { class: 'empty-state' },
        el('p', { style: { margin: '0' }, text: 'All attention tiers are currently filtered out.' }),
        el('button', { type: 'button', class: 'pill-btn', onclick: () => { tierOff.clear(); render(); } }, 'Show all tiers')));
      return;
    }

    const maxK = Math.max(1, ...vis.map((r) => (KIDS.get(r.id) || []).length));
    const grid = el('div', { class: 'dgrid' });

    for (const r of vis) {
      const kids = KIDS.get(r.id) || [];
      const tier = (r.data && r.data.tier) || '';
      const listEl = el('ul', { class: 'dnodes' });
      appendWithMore(listEl, kids, 30, (k) => {
        const subCount = countDescendants(k.id);
        return el('li', {}, el('button', {
          type: 'button', class: `nchip${selId === k.id ? ' is-sel' : ''}`, 'data-id': k.id,
          onclick: () => { selId = k.id; render(); CA.openDrawer(k.id, { push: true }); },
        },
          el('span', { class: 'nchip-main' },
            k.code ? el('span', { class: 'code', text: k.code }) : null,
            el('span', { text: k.title })),
          subCount ? el('span', { class: 'nchip-badge', text: `+${subCount}` }) : null));
      });
      const card = el('article', { class: 'dcard', style: { '--t-c': tierVar(tier) } },
        el('button', {
          type: 'button', class: 'dcard-head', 'data-id': r.id,
          onclick: () => { selId = r.id; render(); CA.openDrawer(r.id, { push: true }); },
        },
          el('div', { class: 'dcard-top' },
            el('span', { class: 'dcard-title', text: displayTitle(r) }),
            el('span', { class: 'cap', text: plural(kids.length, 'entry', 'entries') })),
          tier ? el('span', { class: 'cap', text: tier }) : null,
          el('div', { class: 'sizebar', 'aria-hidden': 'true' }, el('i', { style: { width: `${Math.max(4, (100 * kids.length) / maxK)}%` } }))),
        listEl);
      grid.append(card);
    }

    mapShell.replaceChildren(wires, grid);
    if (tls.length) {
      mapShell.append(el('section', { class: 'tl-band' },
        el('h3', { text: `Through-lines (${tls.length})` }),
        el('div', { class: 'tl-grid' }, ...tls.map((t) =>
          el('button', {
            type: 'button', class: `nchip${selId === t.id ? ' is-sel' : ''}`, 'data-id': t.id,
            onclick: () => { selId = t.id; render(); CA.openDrawer(t.id, { push: true }); },
          }, el('span', { class: 'nchip-main' }, el('span', { class: 'code', text: t.code || t.id }), el('span', { text: t.title })))))));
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
    if (!d) return [];
    if (d.member_ids && d.member_ids.length) return d.member_ids.map((id) => ent(id)).filter(Boolean);
    if (d.root_entity && E.has(d.root_entity)) return KIDS.get(d.root_entity) || [];
    return [];
  };

  function render() {
    toolbar.innerHTML = '';
    if (!dims.length) {
      content.replaceChildren(el('div', { class: 'empty-state' }, el('p', { style: { margin: '0' }, text: 'No classification dimensions defined in this corpus.' })));
      return;
    }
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
            el('button', { type: 'button', class: 'chipb', onclick: () => { curDim = d.id; sub = 'one'; render(); } }, 'Open section ', ico('arrow-right')))));
      }
      content.append(g);
    } else if (sub === 'one') {
      const picker = el('div', { class: 'chips', style: { marginBottom: '.85rem' } }, ...dims.map((d) =>
        el('button', { type: 'button', class: 'pill-btn', 'aria-pressed': String(d.id === curDim), onclick: () => { curDim = d.id; render(); } }, d.title)));
      const d = dims.find((x) => x.id === curDim) || dims[0];
      const mems = membersOf(d).filter((x) => x.id !== d.root_entity);
      const list = el('div', { class: 'dim-grid' });
      appendWithMore(list, mems, 60, (m) => {
        const kids = KIDS.get(m.id) || [];
        const kidWrap = kids.length ? appendWithMore(el('div', { class: 'chips' }), kids, 12, (k) => CA.chipBtn(k)) : null;
        return el('article', { class: 'dim-card' },
          el('button', { type: 'button', class: 'linkbtn', onclick: () => CA.openDrawer(m.id, { push: true }) }, displayTitle(m)),
          m.subtitle ? el('p', { class: 'cap', style: { margin: '0' }, text: m.subtitle }) : null,
          kidWrap);
      });
      content.append(...[picker, d.question ? el('p', { class: 'note', text: d.question }) : null, list].filter(Boolean));
    } else if (sub === 'side') {
      const g = el('div', { class: 'dim-side', tabindex: '0' });
      for (const d of dims) {
        const mems = membersOf(d).filter((x) => x.id !== d.root_entity && (!d.root_entity || x.parent === d.root_entity));
        const show = mems.length ? mems : membersOf(d);
        const chips = appendWithMore(el('div', { class: 'chips' }), show, 28, (m) => CA.chipBtn(m));
        g.append(el('article', { class: 'dim-card' },
          el('h3', { text: `${d.title} (${show.length})` }),
          chips));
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
  return { id: 'multi_dimension', label: D.corpus.kind === 'theory' ? 'Viewpoints' : 'Sections', panel };
};

// ========================================================================= 6. OUTLINE
CA.views.outline = () => {
  const panel = el('section', { class: 'panel' });
  const hasParent = new Set();
  for (const [, list] of KIDS) for (const ch of list) hasParent.add(ch.id);
  const roots = D.entities.filter((e) => !hasParent.has(e.id));

  const nav = el('nav', { class: 'outline', 'aria-label': 'Corpus outline' });
  const controls = el('div', { class: 'toolbar' },
    el('button', { type: 'button', class: 'chipb', onclick: () => $$('details', nav).forEach((d) => { d.open = true; }) }, 'Expand all'),
    el('button', { type: 'button', class: 'chipb', onclick: () => $$('details', nav).forEach((d) => { d.open = false; }) }, 'Collapse all'));

  const openChip = (e) => el('button', {
    type: 'button', class: 'chipb',
    onclick: (ev) => { ev.stopPropagation(); CA.openEntity(e.id); },
  }, displayTitle(e));

  const branch = (e, depth, seen) => {
    const kids = (KIDS.get(e.id) || []).filter((k) => !seen.has(k.id));
    if (!kids.length) return el('li', {}, openChip(e));
    const nextSeen = new Set(seen);
    nextSeen.add(e.id);
    return el('li', {}, el('details', { open: depth < 1 },
      el('summary', {}, openChip(e), el('span', { class: 'cap', style: { marginLeft: '.45rem' }, text: `(${kids.length})` })),
      el('ul', {}, ...kids.map((k) => branch(k, depth + 1, nextSeen)))));
  };
  nav.append(el('ul', {}, ...roots.map((r) => branch(r, 0, new Set()))));
  panel.append(controls, nav);
  return { id: 'outline', label: 'Outline', panel };
};

// ========================================================================= 7. ARCHIVE & SOURCE AUDIT
CA.views.archive = () => {
  const panel = el('section', { class: 'panel' });
  let q = '';
  const inp = el('input', {
    type: 'search', id: 'archive-q', placeholder: 'Filter all entries…',
    style: { padding: '.42rem .72rem', border: '1px solid var(--line-soft)', borderRadius: 'var(--r-sm)', background: 'var(--panel)', color: 'var(--web-ink)', minInlineSize: '15rem', maxInlineSize: '100%' },
    oninput: (ev) => { q = ev.target.value.trim().toLowerCase(); renderList(); },
  });
  const listBox = el('div');

  const cov = D.coverage || { files: [], not_placed: [] };
  const covFiles = cov.files || [];
  const covSec = el('section', { style: { marginTop: '1.6rem' } },
    el('h2', { text: 'Source files & line accounting' }),
    el('p', { class: 'note', text: 'Every compiled source file accounts for its content lines; anything left unplaced is explicitly listed below.' }),
    covFiles.length
      ? el('div', { class: 'cov-list' }, ...covFiles.map((f) => {
          const complete = f.content_lines > 0 && f.placed_lines === f.content_lines;
          return el('div', { class: 'cov-row' },
            el('span', { class: 'code', text: f.src }),
            el('span', { class: `tag ${complete ? 'ev' : 'rev'}`, text: `${f.placed_lines}/${f.content_lines} placed` }));
        }))
      : el('p', { class: 'cap', text: 'No source-file line accounting recorded for this corpus.' }));

  if (cov.not_placed && cov.not_placed.length) {
    const npList = el('ul');
    appendWithMore(npList, cov.not_placed, 80, (x) =>
      el('li', {}, el('strong', { text: x.text }), ' — ', el('span', { class: 'cap', text: x.why })));
    covSec.append(el('details', { class: 'prov-fold', open: false },
      el('summary', { text: `Not placed / non-drawn (${cov.not_placed.length} items)` }),
      npList));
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
      const chips = appendWithMore(el('div', { class: 'chips' }), items, 120, (e) => CA.chipBtn(e));
      listBox.append(el('div', { class: 'kgroup' },
        el('h3', { text: `${kindPlural(k)} (${items.length})` }),
        chips));
    }
  }

  panel.append(
    el('h2', { text: `All ${D.entities.length} entries & sources` }),
    el('div', { class: 'toolbar' }, el('label', { for: 'archive-q', class: 'sr', text: 'Filter entries' }), inp),
    listBox,
    covSec,
  );
  renderList();
  return { id: 'archive', label: 'Archive', panel };
};
})();
