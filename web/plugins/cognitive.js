/* Conceptual Atlas Plugin — Cognitive Feasibility Analytical Lenses (Atlas + My Leverage) */
(() => {
'use strict';
const CA = window.CA;
const { D, $, $$, el, sv, ico, ent, displayTitle } = CA;

const pad = (n) => String(n).padStart(2, '0');
const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
const DOMS = range(1, 24).map((n) => ent('dom-' + pad(n))).filter(Boolean);
const TIERS = range(0, 6).map((t) => ent('tier-' + t)).filter(Boolean);
const RUNGS = range(1, 6).map((n) => ent('rung-' + n)).filter(Boolean);
const OPS = range(1, 10).map((n) => ent('op-' + n)).filter(Boolean);
const PRS = range(1, 8).map((n) => ent('pr-' + n)).filter(Boolean);
const PROFS = range(1, 6).map((n) => ent('prof-' + n)).filter(Boolean);
const CLUSTERS = 'ABCDEFGH'.split('').map((c) => ent('clu-' + c)).filter(Boolean);
const COLS = range(1, 24).map((n) => ent('col-' + pad(n))).filter(Boolean);
const PL = (D.overlays || []).find((o) => o.id === 'personal-leverage-v2')?.payload;

function erf(x) {
  const s = x >= 0 ? 1 : -1; x = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * x);
  const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
  return s * y;
}
const share = (iq) => 0.5 * (1 - erf((iq - 100) / (15 * Math.SQRT2)));
const pct = (p) => { const v = p * 100; return v >= 99.5 ? 'over 99%' : v >= 10 ? `${Math.round(v)}%` : v >= 1 ? `${v.toFixed(1)}%` : v >= 0.1 ? `${v.toFixed(2)}%` : 'under 0.1%'; };
const sgn = (v) => (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(Math.round(v * 10) / 10);
const fmtIQ = (v) => String(Math.round(v * 10) / 10);

// Exact tier-aligned piecewise x-mapping: maps the 7 tier IQ spans onto 7 equal columns (0..100%)
const X0 = 55, X1 = 155;
const TIER_BREAKS = [55, 70, 85, 97, 111, 125, 139, 155];
function xp(iq) {
  const v = Math.max(X0, Math.min(X1, iq));
  for (let i = 0; i < 7; i++) {
    const lo = TIER_BREAKS[i], hi = TIER_BREAKS[i + 1];
    if (v <= hi || i === 6) {
      const frac = (v - lo) / (hi - lo);
      return ((i + frac) / 7) * 100;
    }
  }
  return 100;
}
const pdf = (x) => Math.exp(-0.5 * ((x - 100) / 15) ** 2);
const tierOf = (iq) => (iq <= 70 ? 0 : iq <= 85 ? 1 : iq <= 97 ? 2 : iq <= 111 ? 3 : iq <= 125 ? 4 : iq <= 139 ? 5 : 6);

const defaultProfs = ent('prof-6') ? ['prof-4', 'prof-6'] : PROFS.slice(0, 2).map((p) => p.id);
if (!ent('prof-6') && ent('prof-4') && !defaultProfs.includes('prof-4')) defaultProfs[1] = 'prof-4';

const state = {
  atlasSub: 'ladder',
  levLane: PL ? PL.lanes[0].id : 'master',
  cell: { d: '04', t: 4 },
  rung: 3,
  op: 5,
  prs: new Set(),
  profiles: new Set(defaultProfs),
};

// Drawer summary enhancer for cognitive entity kinds
CA.drawerEnhancers.push((e) => {
  if (e.kind === 'domain' && e.data.milestones) {
    return el('div', { class: 'd-sec' },
      el('h3', { text: 'Tier milestones' }),
      el('dl', { class: 'row' }, ...e.data.milestones.flatMap((m, i) => [
        el('dt', { text: TIERS[i + 1].code }),
        el('dd', { html: `${m} <span class="cap">· IQ ${TIERS[i + 1].data.range}</span>` }),
      ])));
  }
  if (e.kind === 'collapse' && e.data.quadrant) {
    return el('div', { class: 'd-sec' },
      el('div', { class: 'chips' },
        el('span', { class: 'tag', text: e.data.quadrant }),
        el('span', { class: 'tag', text: e.data.tier }),
        el('span', { class: 'tag', text: `Train τ ${e.data.train.toFixed(1)}` }),
        el('span', { class: 'tag', text: `Tool ΔE ${e.data.tool.toFixed(1)}` })));
  }
  return null;
});

CA.plugins.push(() => {
  if (!DOMS.length || !TIERS.length) return [];

  // -------------------- MODE A: ATLAS (Ladder, Profiles, Collapses 2x2, Shifts)
  const atlasPanel = el('section', { class: 'panel' });
  const subBar = el('div', { class: 'subtabs', role: 'tablist', 'aria-label': 'Atlas lenses' });
  const subs = [['ladder', 'Ladder & Demand'], ['profiles', `Profiles (${PROFS.length})`], ['collapses', 'Collapses 2×2'], ['shifts', 'Shifts']];
  let ladderRoot, calcSummary, calcOut, bellSvg, pchart, scatter;

  function showSub(id) {
    state.atlasSub = id;
    for (const [sid] of subs) {
      const on = sid === id;
      const b = $('#cog-sub-' + sid, atlasPanel);
      const v = $('#cog-view-' + sid, atlasPanel);
      if (b) { b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; }
      if (v) v.hidden = !on;
    }
    if (id === 'profiles') drawProfileChart();
    if (id === 'collapses') requestAnimationFrame(drawScatter);
  }
  for (const [id, lab] of subs) {
    subBar.append(el('button', {
      type: 'button', class: 'subtab', role: 'tab', id: 'cog-sub-' + id, 'data-tab': id,
      'aria-selected': String(state.atlasSub === id), tabindex: state.atlasSub === id ? '0' : '-1',
      onclick: () => showSub(id),
    }, lab));
  }
  CA.wireTablist(subBar, () => subs.map((s) => s[0]), () => state.atlasSub, showSub);

  // 1. Ladder & Demand Calculator
  const bellPath = (fromIQ) => {
    const H = 34, top = 3, max = pdf(100);
    const y = (x) => H - ((pdf(x) / max) * (H - top));
    let d = '';
    const start = fromIQ ?? X0;
    for (let x = start; x <= X1 + 1e-9; x += 0.75) d += (d ? ' L ' : 'M ') + xp(x).toFixed(2) + ' ' + y(x).toFixed(2);
    if (fromIQ != null) d += ` L 100 ${H} L ${xp(start).toFixed(2)} ${H} Z`;
    return d;
  };
  const vLadder = el('div', { id: 'cog-view-ladder' });
  const calc = el('details', { class: 'calc-fold' });
  calcSummary = el('summary');
  calc.append(calcSummary);
  const cbody = el('div', { class: 'calc-body' });
  const rungFs = el('fieldset', {}, el('legend', { text: 'Access rung (θ₁–θ₆)' }), ...RUNGS.map((r) => {
    const n = +r.code.slice(1);
    return el('label', {}, el('input', { type: 'radio', name: 'ca-rung', value: n, checked: n === state.rung, onchange: () => { state.rung = n; updateCalc(); } }), ` ${r.code} ${r.data.short} (${sgn(r.data.iq.point)})`);
  }));
  const opSel = el('select', { class: 'ca-select', onchange: (ev) => { state.op = +ev.target.value; updateCalc(); } },
    ...OPS.map((o) => el('option', { value: +o.code.slice(2), selected: +o.code.slice(2) === state.op }, `${o.code} ${o.title} (${sgn(o.data.iq.point)})`)));
  const prFs = el('fieldset', {}, el('legend', { text: 'Performance regimes (PR1–PR8)' }), ...PRS.map((prItem) => {
    const n = +prItem.code.slice(2);
    return el('label', {}, el('input', { type: 'checkbox', value: n, onchange: (ev) => { ev.target.checked ? state.prs.add(n) : state.prs.delete(n); updateCalc(); } }), ` ${prItem.code} ${prItem.title.replace(/\s*\(.*?\)/g, '')} (${sgn(prItem.data.iq.point)})`);
  }));
  calcOut = el('output', { class: 'calc-out', 'aria-live': 'polite' });
  cbody.append(rungFs, el('label', { class: 'calc-op-row' }, 'Operation:', opSel), prFs, calcOut);
  calc.append(cbody);

  const toggleProfile = (id, on) => {
    on ? state.profiles.add(id) : state.profiles.delete(id);
    for (const cb of $$(`input[data-prof="${id}"]`, atlasPanel)) cb.checked = on;
    drawMarks();
    drawProfileChart();
  };
  const ptog = el('fieldset', { class: 'ptog' }, el('legend', { class: 'sr', text: 'Overlay profiles' }),
    ...PROFS.map((pf, i) => el('label', {}, el('input', { type: 'checkbox', 'data-prof': pf.id, checked: state.profiles.has(pf.id), onchange: (ev) => toggleProfile(pf.id, ev.target.checked) }), ' ', el('span', { class: `sw s${i + 1}` }), pf.data.short || pf.title)));

  ladderRoot = el('div', { class: 'ladder' });
  bellSvg = sv('svg', { class: 'bell', viewBox: '0 0 100 36', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
  bellSvg.append(sv('path', { class: 'tail', d: '' }));
  for (let i = 1; i < 7; i++) {
    const xPos = ((i / 7) * 100).toFixed(3);
    bellSvg.append(sv('line', { class: 'bound', x1: xPos, x2: xPos, y1: 0, y2: 36, 'vector-effect': 'non-scaling-stroke' }));
  }
  bellSvg.append(sv('path', { class: 'curve', d: bellPath(), 'vector-effect': 'non-scaling-stroke' }));
  bellSvg.append(sv('line', { class: 'dline', x1: 0, x2: 0, y1: 0, y2: 36, 'vector-effect': 'non-scaling-stroke' }));

  const ths = el('div', { class: 'track' }, ...TIERS.map((t) => el('button', { type: 'button', class: 'th', onclick: () => CA.openDrawer(t.id) }, el('strong', { text: t.code }), el('div', { class: 'cap', text: t.data.range }))));
  ladderRoot.append(el('div', { class: 'lrow lhead' }, el('div', { class: 'lab', text: 'Domain / Tier' }), el('div', { class: 'bellwrap' }, bellSvg, ths)));
  for (const c of CLUSTERS) {
    ladderRoot.append(el('div', { class: 'lrow clurow' }, el('button', { type: 'button', class: 'clu', onclick: () => CA.openDrawer(c.id) }, c.title)));
    for (const d of DOMS.filter((x) => x.data.cluster === c.code)) {
      const tr = el('div', { class: 'track' }, el('span', { class: 'void', text: '·' }),
        ...d.data.milestones.map((m, i) => el('button', {
          type: 'button', class: 'cell', 'data-cell': `${d.code}-${i + 1}`, 'aria-pressed': 'false',
          title: 'Select cell for Demand Calculator (click domain name on left to open notes)',
          onclick: () => { state.cell = { d: d.code, t: i + 1 }; updateCalc(); }, html: m,
        })),
        el('div', { class: 'marks', 'aria-hidden': 'true' }), el('div', { class: 'demand', 'aria-hidden': 'true' }));
      ladderRoot.append(el('div', { class: 'lrow', 'data-row': d.code },
        el('button', { type: 'button', class: 'lab', onclick: () => CA.openDrawer(d.id) }, el('span', { class: 'code', text: d.code }), el('span', { text: d.data.name_v2 })), tr));
    }
  }
  vLadder.append(calc, ptog, el('div', { class: 'scroller ladder-scroller', tabindex: '0' }, ladderRoot));

  function updateCalc() {
    const d = ent('dom-' + state.cell.d), t = TIERS[state.cell.t];
    if (!d || !t) return;
    const r = RUNGS[state.rung - 1], o = OPS[state.op - 1], prs = [...state.prs].map((n) => PRS[n - 1]);
    const base = t.data.base, parts = [r, o, ...prs];
    const pt = base + parts.reduce((a, x) => a + x.data.iq.point, 0);
    const lo = base + parts.reduce((a, x) => a + x.data.iq.lo, 0);
    const hi = base + parts.reduce((a, x) => a + x.data.iq.hi, 0);
    const inspectBtn = el('button', {
      type: 'button', class: 'chipb',
      onclick: (ev) => { ev.preventDefault(); ev.stopPropagation(); CA.openDrawer(d.id, { push: true }); },
    }, `Inspect ${d.code} `, ico('arrow-right'));
    calcSummary.replaceChildren(
      el('span', {}, 'Demand calculator · ', el('strong', { text: `${d.code} ${d.data.name_v2} (${t.code})` }), ` → IQ ${fmtIQ(pt)} (${TIERS[tierOf(pt)].code}, ~${pct(share(pt))} ≥)`),
      el('span', { class: 'calc-summary-actions' }, inspectBtn, el('span', { class: 'cap', text: 'Modifiers ▾' })),
    );
    calcOut.textContent = `Effective demand: IQ ${fmtIQ(pt)} (${TIERS[tierOf(pt)].code} · ~${pct(share(pt))} of normal curve; range ${fmtIQ(lo)}–${fmtIQ(hi)})`;
    $('.tail', bellSvg).setAttribute('d', bellPath(Math.max(X0, Math.min(X1, pt))));
    const dl = $('.dline', bellSvg);
    dl.setAttribute('x1', xp(pt)); dl.setAttribute('x2', xp(pt));
    for (const c of $$('.cell', ladderRoot)) c.setAttribute('aria-pressed', String(c.dataset.cell === `${d.code}-${state.cell.t}`));
    for (const dm of $$('.demand', ladderRoot)) dm.innerHTML = '';
    const dm = $(`.lrow[data-row="${d.code}"] .demand`, ladderRoot);
    if (dm) {
      if (Math.abs(lo - hi) > 1e-9) dm.append(el('span', { class: 'band', style: { left: `${xp(lo)}%`, width: `${xp(hi) - xp(lo)}%` } }));
      dm.append(el('span', { class: 'line', style: { left: `${xp(pt)}%` } }));
    }
  }
  function drawMarks() {
    for (const r of $$('.lrow[data-row]', ladderRoot)) {
      const m = $('.marks', r); m.innerHTML = '';
      const i = +r.dataset.row - 1;
      PROFS.forEach((p, k) => {
        if (state.profiles.has(p.id) && p.data.scores) {
          m.append(el('span', { class: `mk s${k + 1}`, style: { left: `${xp(p.data.scores[i])}%` }, title: `${p.data.short || p.title}: IQ ${p.data.scores[i]}` }));
        }
      });
    }
  }

  // 2. Profiles (5 public / 6 private)
  const vProfiles = el('div', { id: 'cog-view-profiles', hidden: true });
  pchart = el('div', { class: 'pchart' });
  const pxl = el('div', { class: 'pxl' }, ...DOMS.map((d, i) => el('button', { type: 'button', style: { left: `${((i + 0.5) / 24) * 100}%` }, title: d.data.name_v2, onclick: () => CA.openDrawer(d.id), text: d.code })));
  const ptog2 = el('fieldset', { class: 'ptog' }, ...PROFS.map((pf, i) => el('label', {}, el('input', { type: 'checkbox', 'data-prof': pf.id, checked: state.profiles.has(pf.id), onchange: (ev) => toggleProfile(pf.id, ev.target.checked) }), ' ', el('span', { class: `sw s${i + 1}` }), pf.title)));
  vProfiles.append(el('h2', { text: 'Profiles: 24-domain vectors vs. scalar IQ' }), el('p', { class: 'note', text: 'Select any dot or domain code below to inspect that domain’s tier milestones.' }), ptog2, el('div', { class: 'scroller', tabindex: '0' }, el('div', { class: 'pchart-wrap' }, pchart, pxl)));

  function drawProfileChart() {
    if (!pchart) return;
    pchart.innerHTML = '';
    const yp = (iq) => 100 - xp(iq);
    TIERS.forEach((t, idx) => {
      const topPct = 100 - ((idx + 1) / 7) * 100;
      const hPct = 100 / 7;
      pchart.append(
        el('div', { class: 'band', style: { top: `${topPct}%`, height: `${hPct}%` } }),
        el('span', { class: 'yt', style: { top: `${topPct + hPct / 2}%` }, text: t.code }),
      );
    });
    const svg = sv('svg', { viewBox: '0 0 100 100', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
    PROFS.forEach((p, k) => {
      if (!state.profiles.has(p.id) || !p.data.scores) return;
      svg.append(sv('polyline', { class: `pc${k + 1}`, points: p.data.scores.map((v, i) => `${((i + 0.5) / 24) * 100},${yp(v)}`).join(' ') }));
    });
    pchart.append(svg);
    PROFS.forEach((p, k) => {
      if (!state.profiles.has(p.id) || !p.data.scores) return;
      p.data.scores.forEach((v, i) => {
        const d = DOMS[i];
        if (!d) return;
        pchart.append(el('button', {
          type: 'button',
          class: `pdot s${k + 1}`,
          style: { left: `${((i + 0.5) / 24) * 100}%`, top: `${yp(v)}%` },
          title: `${p.data.short || p.title} · ${d.code} ${d.data.name_v2}: IQ ${v} (${TIERS[tierOf(v)].code})`,
          'aria-label': `${p.data.short || p.title}, ${d.data.name_v2}, IQ ${v}`,
          onclick: () => CA.openDrawer(d.id, { push: true }),
        }));
      });
    });
  }

  // 3. Collapses 2x2
  const vCollapses = el('div', { id: 'cog-view-collapses', hidden: true });
  scatter = el('div', { class: 'scatter' });
  const qLegend = el('div', { class: 'edge-legend', style: { marginBottom: '.65rem' } },
    el('span', { class: 'leg-item' }, el('span', { class: 'sw qs1' }), 'Q1 · Pure Mindware Gap'),
    el('span', { class: 'leg-item' }, el('span', { class: 'sw qs2' }), 'Q2 · WM / O-Ring Hardware Cliff'),
    el('span', { class: 'leg-item' }, el('span', { class: 'sw qs3' }), 'Q3 · Disposition & Contaminated Mindware'),
    el('span', { class: 'leg-item' }, el('span', { class: 'sw qs4' }), 'Q4 · Irreducible Fluid / Recursive Cliff'),
  );
  const ctbl = el('table', { class: 'list' }, el('thead', {}, el('tr', {}, ...['ID', 'Collapse', 'Tier', 'Train τ', 'Tool ΔE', 'Quadrant'].map((h) => el('th', { text: h })))),
    el('tbody', {}, ...COLS.map((c) => el('tr', {},
      el('td', { class: 'num', text: c.code.slice(1) }),
      el('td', {}, el('button', { type: 'button', class: 'linkbtn', onclick: () => CA.openDrawer(c.id) }, c.title)),
      el('td', { text: c.data.tier }),
      el('td', { class: 'num', text: c.data.train.toFixed(1) }),
      el('td', { class: 'num', text: c.data.tool.toFixed(1) }),
      el('td', { text: c.data.quadrant })))));
  vCollapses.append(el('h2', { text: 'Collapses 2×2: Mindware vs. Hardware triage' }),
    el('p', { class: 'note', text: '24 audited collapses plotted by training elasticity τ (horizontal, 0–10) vs. tool/scaffold elasticity ΔE (vertical, 0–10).' }),
    scatter, qLegend, el('div', { class: 'tablewrap' }, ctbl));

  function drawScatter() {
    if (!scatter || !scatter.offsetParent) return;
    const W = scatter.clientWidth, Hh = scatter.clientHeight;
    const ml = 42, mr = 22, mt = 24, mb = 36;
    scatter.innerHTML = '';
    const svg = sv('svg', { viewBox: `0 0 ${W} ${Hh}`, 'aria-hidden': 'true' });
    const px = (x) => ml + (x / 10) * (W - ml - mr);
    const py = (y) => Hh - mb - (y / 10) * (Hh - mt - mb);
    for (const v of [0, 2, 4, 6, 8, 10]) {
      svg.append(
        sv('line', { class: 'g', x1: px(v), x2: px(v), y1: py(0), y2: py(10) }),
        sv('line', { class: 'g', x1: px(0), x2: px(10), y1: py(v), y2: py(v) }),
      );
      const xt = sv('text', { class: 'ax-lbl', x: px(v), y: Hh - 18, 'text-anchor': 'middle' });
      xt.textContent = String(v);
      svg.append(xt);
      const yt = sv('text', { class: 'ax-lbl', x: ml - 8, y: py(v) + 3.5, 'text-anchor': 'end' });
      yt.textContent = String(v);
      svg.append(yt);
    }
    svg.append(
      sv('line', { class: 'mid', x1: px(5), x2: px(5), y1: py(0), y2: py(10) }),
      sv('line', { class: 'mid', x1: px(0), x2: px(10), y1: py(5), y2: py(5) }),
    );
    const addLbl = (cls, x, y, txt, anchor = 'start') => {
      const t = sv('text', { class: cls, x, y, 'text-anchor': anchor });
      t.textContent = txt;
      svg.append(t);
    };
    addLbl('ax-lbl', (ml + W - mr) / 2, Hh - 4, 'Training elasticity τ →', 'middle');
    addLbl('ax-lbl', ml, 14, '↑ Tool elasticity ΔE', 'start');
    addLbl('q-lbl', px(0.25), py(9.55), 'Q2 WM / Hardware Cliff');
    addLbl('q-lbl', px(9.75), py(9.55), 'Q1 Pure Mindware Gap', 'end');
    addLbl('q-lbl', px(0.25), py(0.45), 'Q4 Irreducible Fluid Cliff');
    addLbl('q-lbl', px(9.75), py(0.45), 'High τ / Low ΔE', 'end');
    scatter.append(svg);

    // 2D pixel collision nudger so adjacent collapse pills never overlap
    const placed = [];
    for (const c of COLS) {
      let x = px(c.data.train), y = py(c.data.tool);
      for (let tries = 0; tries < 12; tries++) {
        const hit = placed.find((p) => Math.abs(p.x - x) < 46 && Math.abs(p.y - y) < 23);
        if (!hit) break;
        const dy = (y <= hit.y ? -1 : 1) * 14;
        const dx = (x <= hit.x ? -1 : 1) * 10;
        x = Math.max(ml + 20, Math.min(W - mr - 20, x + dx));
        y = Math.max(mt + 12, Math.min(Hh - mb - 12, y + dy));
      }
      placed.push({ x, y });
      const q = +(c.data.quadrant.match(/Q(\d)/) || [0, 1])[1];
      scatter.append(el('button', {
        type: 'button', class: 'dot',
        style: { left: `${x.toFixed(1)}px`, top: `${y.toFixed(1)}px` },
        onclick: () => CA.openDrawer(c.id),
        title: `${c.code} ${c.title} (${c.data.quadrant} · τ=${c.data.train.toFixed(1)}, ΔE=${c.data.tool.toFixed(1)})`,
      }, el('span', { class: `sw qs${q}` }), c.code.slice(1)));
    }
  }

  // 4. Shifts table
  const vShifts = el('div', { id: 'cog-view-shifts', hidden: true });
  const shiftRows = [...RUNGS, ...OPS, ...PRS].map((e) => el('tr', {},
    el('td', { class: 'code', text: e.code }),
    el('td', {}, el('button', { type: 'button', class: 'linkbtn', onclick: () => CA.openDrawer(e.id) }, e.title)),
    el('td', { class: 'num', text: `${sgn(e.data.iq.point)} IQ pts` }),
    el('td', { class: 'num', text: e.data.iq.lo !== e.data.iq.hi ? `${sgn(e.data.iq.lo)}..${sgn(e.data.iq.hi)}` : '—' })));
  vShifts.append(el('h2', { text: 'Demand modifiers: rungs, operations & performance regimes' }),
    el('div', { class: 'tablewrap' }, el('table', { class: 'list' }, el('thead', {}, el('tr', {}, ...['Code', 'Modifier', 'Point shift', 'Range'].map((h) => el('th', { text: h })))), el('tbody', {}, ...shiftRows))));

  atlasPanel.append(subBar, vLadder, vProfiles, vCollapses, vShifts);
  updateCalc();
  drawMarks();

  const modes = [{ id: 'cog_atlas', label: 'Atlas', panel: atlasPanel, onShow: () => { if (state.atlasSub === 'profiles') drawProfileChart(); if (state.atlasSub === 'collapses') drawScatter(); } }];

  // -------------------- MODE B: MY LEVERAGE (Human-AI Seam Map + Private Lanes)
  if (PL) {
    const levPanel = el('section', { class: 'panel' });
    const p4 = ent('prof-4'), p6 = ent('prof-6');
    const sgrid = el('div', { class: 'seam-grid' });
    if (p4 && p6) {
      DOMS.forEach((d, i) => {
        const v4 = p4.data.scores[i], v6 = p6.data.scores[i];
        const y4 = ((v4 - 75) / 80) * 100, y6 = ((v6 - 75) / 80) * 100;
        const lo = Math.max(0, Math.min(y4, y6)), hi = Math.min(100, Math.max(y4, y6));
        sgrid.append(el('button', { type: 'button', class: 'seam-col', title: `${d.code} ${d.data.name_v2} · Target ${v6}, LLM ${v4}`, onclick: () => CA.openInReader(d.id) },
          el('div', { class: 'seam-track', 'aria-hidden': 'true' },
            el('span', { class: `seam-gap ${v6 >= v4 ? 'human-lead' : 'ai-lead'}`, style: { bottom: `${lo}%`, height: `${Math.max(4, hi - lo)}%` } }),
            el('span', { class: 'seam-pt sw s4', style: { bottom: `${Math.max(5, Math.min(95, y4))}%` } }),
            el('span', { class: 'seam-pt sw s6', style: { bottom: `${Math.max(5, Math.min(95, y6))}%` } })),
          el('span', { class: 'seam-code', text: d.code })));
      });
    }
    const seamBox = el('div', { class: 'seam-box' },
      el('h2', { style: { fontSize: '1.15rem', marginBottom: '.35rem' }, text: 'Human–AI Seam Map · Personal Target (P6) vs. Frontier LLM (P4)' }),
      el('p', { class: 'cap', text: 'Cyan = human target lead; orange = LLM lead. Select any column to open its Manual entry.' }),
      el('div', { class: 'scroller', tabindex: '0' }, sgrid));

    const ltabs = el('div', { class: 'subtabs', role: 'tablist', 'aria-label': 'Leverage allocation lanes' });
    const lbody = el('div');
    const laneIds = () => [...PL.lanes.map((l) => l.id), 'all'];
    function drawLane() {
      ltabs.innerHTML = '';
      for (const lane of PL.lanes) {
        const on = state.levLane === lane.id;
        ltabs.append(el('button', {
          type: 'button', class: 'subtab', role: 'tab', 'data-tab': lane.id,
          'aria-selected': String(on), tabindex: on ? '0' : '-1',
          onclick: () => { state.levLane = lane.id; drawLane(); },
        }, `${lane.title.split('·')[0].trim()} (${lane.items.length})`));
      }
      const allOn = state.levLane === 'all';
      ltabs.append(el('button', {
        type: 'button', class: 'subtab', role: 'tab', 'data-tab': 'all',
        'aria-selected': String(allOn), tabindex: allOn ? '0' : '-1',
        onclick: () => { state.levLane = 'all'; drawLane(); },
      }, `All ${PL.lanes.length}`));
      lbody.innerHTML = '';
      const lanes = state.levLane === 'all' ? PL.lanes : PL.lanes.filter((l) => l.id === state.levLane);
      for (const lane of lanes) {
        lbody.append(el('h3', { text: lane.title }), el('p', { class: 'note', text: lane.subtitle }),
          el('div', { class: 'lev-grid', style: { marginBottom: '1.1rem' } }, ...lane.items.map((it) => {
            const target = ent(it.entity);
            return el('article', { class: 'lev-card' },
              el('div', { class: 'chips' }, el('span', { class: 'tag core', text: it.target }), target ? el('span', { class: 'cap', text: displayTitle(target) }) : null),
              el('h4', { style: { margin: '0', fontSize: '1rem' }, text: it.title }),
              el('div', { class: 'cap', style: { fontFamily: 'var(--mono)' }, text: it.nodes.join(' · ') }),
              el('dl', { class: 'row' }, el('dt', { text: 'Why' }), el('dd', { text: it.why }), el('dt', { text: 'AI boundary' }), el('dd', { text: it.ai_boundary }), el('dt', { text: 'Drill' }), el('dd', { text: it.drill })),
              target ? el('button', { type: 'button', class: 'linkbtn', onclick: () => CA.openInReader(target.id) }, 'Open in Manual ', ico('arrow-right')) : null);
          })));
      }
    }
    CA.wireTablist(ltabs, laneIds, () => state.levLane, (id) => { state.levLane = id; drawLane(); });
    drawLane();
    levPanel.append(seamBox, ltabs, lbody);
    modes.push({ id: 'cog_leverage', label: 'My leverage', panel: levPanel });
  }

  return modes;
});
})();
