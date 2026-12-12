/* Conceptual Atlas — Generic First-Class Epistemic Dominator Map (Canonical IR v1)
 * Computes Cooper-Harvey-Kennedy dominator trees from any epistemic conclusion endpoint,
 * supports dual-endpoint comparison (independent DOM_A / DOM_B), counterfactual ablation,
 * greedy collision-free landmark labels, guided Audit Walk, and cursor-anchored zoom.
 */
(() => {
'use strict';
const CA = window.CA;
const { D, E, $, el, sv, ico, strip, ent, relMeta, kindLabel, displayTitle, roleLabel } = CA;

const FORWARD_RELS = new Set([
  'presupposes', 'deduced_from', 'derives', 'derived_from',
  'revises', 'supersedes', 'explains', 'evidenced_by', 'measured_by',
]);
const INBOUND_RELS = new Set([
  'warrants', 'enforces', 'challenges', 'anomaly_for', 'rebuts', 'mechanism_for',
]);
const DIALECTICAL_RELS = new Set(['challenges', 'anomaly_for', 'rebuts', 'supersedes']);
const REVISION_RELS = new Set(['revises', 'supersedes', 'rebuts']);

const PALETTE = [
  'var(--c-inf)', 'var(--c-rev)', 'var(--c-enf)', 'var(--p2)', 'var(--c-anom)', 'var(--p5)', 'var(--p4)',
];

const CURATED_SHORT = {
  't-civ-guilt': 'Civilization (1930)',
  't-signal-anxiety': 'Signal Anxiety (1926)',
  'm-drv2': 'Death Drive (1920)',
  'm-top2': '2nd Topography (1923)',
  'm-top1': '1st Topography',
  't-repetition': 'Repetition Compulsion',
  't-wish': 'Wish-Fulfillment',
  't-oedipus': 'Oedipus Complex',
  't-narcissism': 'Narcissism (1914)',
  'p-war': 'War Dreams',
  'p-guilt': 'Unconscious Guilt',
  'm-seduction': 'Seduction (1895)',
  'm-repression': 'Repression',
  'm-first-anxiety': '1st Anxiety Theory',
  'm-dreamwork': 'Dream-Work',
  't-free-assoc': 'Free Association',
  'm-catharsis': 'Cathartic Method',
  't-melancholia': 'Melancholia (1917)',
  't-phantasy': 'Psychic Reality',
};

const CURATED_WALKS = {
  't-civ-guilt': [
    { id: 't-civ-guilt', note: 'Endpoint conclusion: civilization contains aggression by turning it inward via the Superego, trading safety for chronic cultural guilt.' },
    { id: 'm-drv2', note: 'Primary bottleneck: without Eros vs. Death Drive (1920), the repetition and dream-revision lineage detaches from the 1930 synthesis.' },
    { id: 't-repetition', note: 'Bridge bottleneck: clinical repetition compulsion forces the Pleasure Principle to be bounded, pulling dream theory into the 1930 thesis.' },
    { id: 't-wish', note: 'Classic 1900 thesis — challenged by Anxiety Dreams & War Dreams, yet structurally dominated by the 1920 drive revision from 1930’s vantage.' },
  ],
  't-signal-anxiety': [
    { id: 't-signal-anxiety', note: '1926 reversal: anxiety triggers repression (not vice versa), overturning the 1895 transformed-libido model.' },
    { id: 'm-top2', note: 'Primary bottleneck: Second Topography dominates almost the entire developmental, defensive, and clinical lineage here.' },
    { id: 't-oedipus', note: 'Oedipal castration threat supplies the prototypical danger situation making Signal Anxiety operative.' },
    { id: 't-phantasy', note: 'Supersedes literal Seduction Etiology (1895) — showing how a superseded predecessor remains archived inside the lineage.' },
  ],
};

function shortTitle(e, maxLen = 24) {
  if (!e) return '';
  if (CURATED_SHORT[e.id]) return CURATED_SHORT[e.id];
  let t = e.title || e.id;
  t = t.replace(/^Case\s*[—–-]\s*/i, '').replace(/^Defense\s*[—–-]\s*/i, '');
  if (t.length <= maxLen) return t;
  return t.slice(0, maxLen - 1).trimEnd() + '…';
}

function buildEpistemicGraph() {
  const out = new Map();
  const edges = [];
  for (const e of D.entities) out.set(e.id, []);

  for (const r of D.relations || []) {
    if (!E.has(r.from) || !E.has(r.to) || r.from === r.to) continue;
    const meta = relMeta(r.rel);
    const isEpistemic = FORWARD_RELS.has(r.rel) || INBOUND_RELS.has(r.rel)
      || ['inferential', 'evidential', 'dialectical'].includes(meta.group);
    if (!isEpistemic) continue;

    if (INBOUND_RELS.has(r.rel)) {
      // r.from warrants/challenges/enforces r.to -> from r.to's endpoint vantage, traverse r.to -> r.from
      out.get(r.to).push({ to: r.from, rel: r.rel, era: r.era, dir: 'in' });
      edges.push({ u: r.to, v: r.from, rawFrom: r.from, rawTo: r.to, rel: r.rel, group: meta.group });
    } else {
      out.get(r.from).push({ to: r.to, rel: r.rel, era: r.era, dir: 'out' });
      edges.push({ u: r.from, v: r.to, rawFrom: r.from, rawTo: r.to, rel: r.rel, group: meta.group });
    }
  }
  return { out, edges };
}

function computeDominators(root, out, excluded = new Set()) {
  if (!root || excluded.has(root) || !out.has(root)) {
    return { root, vis: new Set(), idom: {}, children: {}, subtree: {}, depth: {}, preds: {} };
  }
  const vis = new Set([root]);
  const order = [root];
  const q = [root];
  while (q.length) {
    const u = q.shift();
    for (const edge of out.get(u) || []) {
      const v = edge.to;
      if (excluded.has(v)) continue;
      if (!vis.has(v)) {
        vis.add(v);
        order.push(v);
        q.push(v);
      }
    }
  }
  const preds = {};
  for (const u of vis) preds[u] = [];
  for (const u of vis) {
    for (const edge of out.get(u) || []) {
      if (vis.has(edge.to) && edge.to !== u && !preds[edge.to].includes(u)) {
        preds[edge.to].push(u);
      }
    }
  }
  const dom = {};
  for (const n of vis) dom[n] = new Set(vis);
  dom[root] = new Set([root]);
  let changed = true;
  while (changed) {
    changed = false;
    for (const n of order) {
      if (n === root) continue;
      const ps = preds[n];
      if (!ps.length) continue;
      const inter = new Set(dom[ps[0]]);
      for (let i = 1; i < ps.length; i++) {
        for (const x of [...inter]) {
          if (!dom[ps[i]].has(x)) inter.delete(x);
        }
      }
      inter.add(n);
      if (inter.size !== dom[n].size || [...inter].some((x) => !dom[n].has(x))) {
        dom[n] = inter;
        changed = true;
      }
    }
  }
  const idom = {};
  const children = {};
  for (const n of vis) children[n] = [];
  for (const n of vis) {
    if (n === root) continue;
    const targetSize = dom[n].size - 1;
    for (const c of dom[n]) {
      if (c !== n && dom[c].size === targetSize) {
        idom[n] = c;
        children[c].push(n);
        break;
      }
    }
  }
  const depth = { [root]: 0 };
  const subtree = {};
  function dfs(u) {
    let sz = 1;
    for (const c of children[u]) {
      depth[c] = depth[u] + 1;
      sz += dfs(c);
    }
    subtree[u] = sz;
    return sz;
  }
  dfs(root);
  return { root, vis, idom, children, subtree, depth, preds };
}

CA.views.dominator_map = () => {
  const G = buildEpistemicGraph();
  if (G.edges.length < 4) return null;

  // Discover candidate endpoints ranked by reachability & conclusion salience
  const prefKinds = new Set(['thesis', 'theorem', 'move', 'model']);
  const prefRoles = new Set(['protective_belt', 'revision', 'theorem', 'thesis', 'hard_core']);
  const domCache = new Map();
  const getDom = (root) => {
    if (!domCache.has(root)) domCache.set(root, computeDominators(root, G.out));
    return domCache.get(root);
  };

  const candidates = [];
  for (const e of D.entities) {
    if (!(G.out.get(e.id) || []).length) continue;
    const dm = getDom(e.id);
    if (dm.vis.size >= 3) {
      const bonus = (prefKinds.has(e.kind) ? 2 : 0) + (prefRoles.has(e.epistemic_role) ? 1 : 0) + ((e.data && e.data.main) ? 3 : 0);
      candidates.push({ id: e.id, size: dm.vis.size, bonus, year: (e.era && e.era.introduced) || 0 });
    }
  }
  candidates.sort((a, b) => (b.size - a.size) || (b.bonus - a.bonus) || (b.year - a.year) || a.id.localeCompare(b.id));
  const topCandidates = candidates.slice(0, 14);
  if (!topCandidates.length) return null;

  // Choose Endpoint A and complementary Endpoint B
  let rootA = topCandidates[0].id;
  let rootB = null;
  if (E.has('t-civ-guilt') && getDom('t-civ-guilt').vis.size >= 4) rootA = 't-civ-guilt';
  if (rootA === 't-civ-guilt' && E.has('t-signal-anxiety') && getDom('t-signal-anxiety').vis.size >= 4) {
    rootB = 't-signal-anxiety';
  } else {
    const domA0 = getDom(rootA);
    let bestScore = -1;
    for (const c of topCandidates) {
      if (c.id === rootA) continue;
      const dB = getDom(c.id);
      let shared = 0, shifted = 0, excl = 0;
      for (const id of dB.vis) {
        if (domA0.vis.has(id)) {
          shared++;
          if (domA0.idom[id] !== dB.idom[id]) shifted++;
        } else excl++;
      }
      // Prefer endpoints with both meaningful overlap (for dominator shifts) and distinct structure
      const score = shifted * 3 + excl * 2 + Math.min(shared, 10) + (dB.vis.size >= 5 ? 4 : 0);
      if (score > bestScore) { bestScore = score; rootB = c.id; }
    }
  }

  // Group lens (subtheory -> stratum -> kind)
  const hasSubtheory = D.entities.some((e) => e.subtheory);
  const hasStratum = D.entities.some((e) => e.stratum);
  const groupMode = hasSubtheory ? 'subtheory' : (hasStratum ? 'stratum' : 'kind');
  const groupKeys = [];
  const groupMap = new Map();
  const groupKeyOf = (e) => {
    if (groupMode === 'subtheory') return e.subtheory || 'core';
    if (groupMode === 'stratum') return e.stratum || 'other';
    return e.kind;
  };
  const groupLabelOf = (k) => {
    if (groupMode === 'subtheory') {
      if (k === 'core') return 'Hard Core / Models';
      const se = ent(k);
      return se ? shortTitle(se, 20) : k;
    }
    if (groupMode === 'stratum') {
      const st = (D.strata || []).find((s) => s.id === k);
      return st ? st.title.replace(/^\d+\s*·\s*/, '') : 'Other';
    }
    return kindLabel(k);
  };
  for (const e of D.entities) {
    const gk = groupKeyOf(e);
    if (!groupMap.has(gk)) {
      groupKeys.push(gk);
      groupMap.set(gk, { key: gk, label: groupLabelOf(gk), color: PALETTE[(groupKeys.length - 1) % PALETTE.length] });
    }
  }

  const ROLE_INFO = {
    core: { label: 'Axiom / Core', color: 'var(--c-inf)', shape: 'dot' },
    model: { label: 'Model / Mech.', color: 'var(--p2)', shape: 'dot' },
    thesis: { label: 'Thesis / Claim', color: 'var(--p6)', shape: 'dot' },
    anomaly: { label: 'Anomaly / Chal.', color: 'var(--c-anom)', shape: 'dia' },
    revision: { label: 'Revision / Rebut.', color: 'var(--c-rev)', shape: 'dia' },
    evidence: { label: 'Evidence / Case', color: 'var(--c-enf)', shape: 'sq' },
  };
  const roleKeyOf = (e) => {
    const r = e.epistemic_role || '';
    if (e.kind === 'anomaly' || r === 'anomaly') return 'anomaly';
    if (e.kind === 'rebuttal' || r === 'rebuttal' || r === 'revision' || r === 'superseded') return 'revision';
    if (e.kind === 'case_warrant' || e.kind === 'criterion' || r === 'case_warrant' || r === 'criterion') return 'evidence';
    if (e.kind === 'axiom' || r === 'hard_core' || r === 'axiom' || r === 'primitive') return 'core';
    if (e.kind === 'model' || e.kind === 'mechanism' || r === 'model' || r === 'mechanism') return 'model';
    return 'thesis';
  };

  function computeLayout(domA, domB) {
    const pos = {};
    const sectors = [];
    const cx = 8, cy = -2;
    const scaleX = 1.56, scaleY = 0.88;
    const maxDepth = Math.max(1, ...Object.values(domA.depth || { _: 1 }));
    const radii = [0];
    for (let d = 1; d <= Math.max(4, maxDepth); d++) {
      radii.push(72 + (d - 1) * (138 / Math.max(3, maxDepth)));
    }

    pos[domA.root] = { x: cx, y: cy, angle: 0, r: 0 };
    const weight = (u, dm) => {
      const ch = dm.children[u] || [];
      if (!ch.length) return 1.05;
      return ch.reduce((s, c) => s + weight(c, dm), 0) + 0.3;
    };

    const d1 = (domA.children[domA.root] || []).slice().sort((a, b) => weight(b, domA) - weight(a, domA));
    const exclB = domB ? [...domB.vis].filter((id) => !domA.vis.has(id)) : [];
    const exclWeight = exclB.length ? Math.min(4.2, Math.max(1.8, exclB.length * 0.9)) : 0;
    const totalW = Math.max(1, d1.reduce((s, id) => s + weight(id, domA), 0) + exclWeight);
    let cursor = -Math.PI * 0.44;

    const place = (u, a0, a1, d) => {
      const mid = (a0 + a1) / 2;
      const r = radii[Math.min(d, radii.length - 1)];
      pos[u] = { x: cx + Math.cos(mid) * r * scaleX, y: cy + Math.sin(mid) * r * scaleY, angle: mid, r };
      const ch = (domA.children[u] || []).slice().sort((a, b) => weight(b, domA) - weight(a, domA));
      if (!ch.length) return;
      const sumW = ch.reduce((s, c) => s + weight(c, domA), 0);
      let cur = a0;
      for (const c of ch) {
        const span = ((a1 - a0) * weight(c, domA)) / sumW;
        place(c, cur, cur + span, d + 1);
        cur += span;
      }
    };

    d1.forEach((id, idx) => {
      const w = weight(id, domA);
      const span = (Math.PI * 2 * w) / totalW;
      const a0 = cursor, a1 = cursor + span;
      if ((domA.subtree[id] || 1) >= 3) {
        sectors.push({ id, a0, a1, color: PALETTE[idx % PALETTE.length] });
      }
      place(id, a0, a1, 1);
      cursor = a1;
    });

    if (exclB.length && domB) {
      const spanB = (Math.PI * 2 * exclWeight) / totalW;
      // Order exclusive B nodes by depth in DOM_B
      exclB.sort((a, b) => (domB.depth[a] ?? 9) - (domB.depth[b] ?? 9));
      exclB.forEach((id, i) => {
        const frac = (i + 0.5) / exclB.length;
        const ang = cursor + spanB * frac;
        const d = Math.min(radii.length - 1, Math.max(1, (domB.depth[id] || 0) + 1));
        const r = radii[d];
        pos[id] = { x: cx + Math.cos(ang) * r * scaleX, y: cy + Math.sin(ang) * r * scaleY, angle: ang, r };
      });
    }

    return { pos, sectors, radii, scaleX, scaleY, cx, cy };
  }

  function buildAuditWalk(rootId, dom) {
    if (CURATED_WALKS[rootId] && CURATED_WALKS[rootId].every((s) => dom.vis.has(s.id))) {
      return CURATED_WALKS[rootId];
    }
    const steps = [];
    const rootEnt = ent(rootId);
    steps.push({
      id: rootId,
      note: `Conclusion endpoint (${dom.vis.size} reachable claims in its epistemic support graph): every node below connects into this claim.`,
    });
    const nonRoot = [...dom.vis].filter((id) => id !== rootId);
    const bySub = nonRoot.slice().sort((a, b) => (dom.subtree[b] || 1) - (dom.subtree[a] || 1));
    if (bySub[0] && (dom.subtree[bySub[0]] || 1) > 1) {
      const b1 = bySub[0];
      steps.push({
        id: b1,
        note: `Primary bottleneck (${(dom.subtree[b1] || 1) - 1} strictly dominated claims): removing this node severs its entire branch from ${shortTitle(rootEnt, 24)}.`,
      });
    }
    const bridge = bySub.find((id) => id !== bySub[0] && (dom.depth[id] || 0) >= 2 && (dom.subtree[id] || 1) >= 2);
    if (bridge) {
      steps.push({
        id: bridge,
        note: `Mid-depth bridge (depth ${dom.depth[bridge]}, dominates ${(dom.subtree[bridge] || 1) - 1} claims): mediates between foundational premises and upper-level conclusions.`,
      });
    }
    const challenged = nonRoot.find((id) => !steps.some((s) => s.id === id) && G.edges.some((e) => e.rawTo === id && DIALECTICAL_RELS.has(e.rel)));
    const deepest = nonRoot.slice().sort((a, b) => (dom.depth[b] || 0) - (dom.depth[a] || 0)).find((id) => !steps.some((s) => s.id === id));
    if (challenged) {
      steps.push({
        id: challenged,
        note: 'Dialectical pressure point: carries direct anomaly, challenge, or revision wires inside this conclusion’s lineage.',
      });
    } else if (deepest) {
      steps.push({
        id: deepest,
        note: `Deepest foundation (dominator depth ${dom.depth[deepest]}): sits at the outer inferential rim of the tree.`,
      });
    }
    return steps;
  }

  // State
  const state = {
    mode: 'A', // 'A' | 'B' | 'compare'
    rootA,
    rootB,
    lens: 'group', // 'group' | 'role' | 'blast'
    selected: null,
    refuted: null,
    showBypass: true,
    filterKey: null,
    walkActive: false,
    walkStep: 0,
    tx: 0, ty: 0, scale: 1,
  };

  let DOM_A = getDom(state.rootA);
  let DOM_B = state.rootB ? getDom(state.rootB) : null;
  let LAYOUT = computeLayout(DOM_A, DOM_B);

  const defaultSelected = (dm) => {
    const best = [...dm.vis].filter((id) => id !== dm.root).sort((a, b) => (dm.subtree[b] || 1) - (dm.subtree[a] || 1))[0];
    return best || dm.root;
  };
  state.selected = defaultSelected(DOM_A);

  const panel = el('section', { class: 'panel dom-panel' });
  const toolbar = el('div', { class: 'dom-toolbar' });
  const walkDock = el('div', { class: 'dom-walk-dock', hidden: true });
  const stage = el('div', { class: 'dom-stage' });
  const insp = el('div', { class: 'dom-insp' });

  const svg = sv('svg', { class: 'dom-svg', viewBox: '-340 -198 680 404', 'aria-label': 'Epistemic Dominator Map' });
  const defs = sv('defs');
  const marker = sv('marker', {
    id: 'dom-arr-attack', viewBox: '0 0 10 10', refX: '8', refY: '5',
    markerWidth: '5', markerHeight: '5', orient: 'auto-start-reverse',
  });
  marker.append(sv('path', { d: 'M 1 1 L 9 5 L 1 9 z', fill: 'var(--c-anom)' }));
  defs.append(marker);
  svg.append(defs);

  const vp = sv('g', { class: 'dom-vp' });
  const L = {
    sectors: sv('g'),
    rings: sv('g'),
    bypass: sv('g'),
    treeB: sv('g'),
    tree: sv('g'),
    nodes: sv('g'),
    labels: sv('g'),
  };
  vp.append(L.sectors, L.rings, L.bypass, L.treeB, L.tree, L.nodes, L.labels);
  svg.append(vp);

  const hudKicker = el('div', { class: 'dom-hud-kicker' });
  const hudTitle = el('div', { class: 'dom-hud-title' });
  const hudSub = el('div', { class: 'dom-hud-sub' });
  const hud = el('div', { class: 'dom-hud' }, hudKicker, hudTitle, hudSub);
  const legendBox = el('div', { class: 'dom-legend' });
  const tipTitle = el('div', { class: 'dom-tip-title' });
  const tipMeta = el('div', { class: 'dom-tip-meta' });
  const tip = el('div', { class: 'dom-tip' }, tipTitle, tipMeta);

  const btnUp = el('button', { type: 'button', class: 'dom-ctrl', title: 'Step up to immediate dominator (u)' }, '↑ dom');
  const btnZIn = el('button', { type: 'button', class: 'dom-ctrl', title: 'Zoom in', 'aria-label': 'Zoom in' }, '+');
  const btnZOut = el('button', { type: 'button', class: 'dom-ctrl', title: 'Zoom out', 'aria-label': 'Zoom out' }, '−');
  const btnFit = el('button', { type: 'button', class: 'dom-ctrl', title: 'Reset zoom and pan' }, 'Fit');
  const ctrls = el('div', { class: 'dom-ctrls' }, btnUp, btnZIn, btnZOut, btnFit);

  stage.append(svg, hud, legendBox, ctrls, tip);
  panel.append(toolbar, walkDock, stage, insp);

  const activePrimaryDom = () => (state.mode === 'B' && DOM_B) ? DOM_B : DOM_A;
  const domForNode = (id) => {
    if (state.mode === 'B' && DOM_B) return DOM_B;
    if (state.mode === 'compare' && DOM_B) {
      if (DOM_A.vis.has(id)) return DOM_A;
      if (DOM_B.vis.has(id)) return DOM_B;
    }
    return DOM_A;
  };
  const isShifted = (id) => Boolean(DOM_B && DOM_A.vis.has(id) && DOM_B.vis.has(id) && DOM_A.idom[id] !== DOM_B.idom[id]);

  function getChain(id, dm) {
    const chain = [];
    let cur = id;
    const seen = new Set();
    while (cur && !seen.has(cur) && dm.vis.has(cur)) {
      chain.push(cur);
      seen.add(cur);
      cur = dm.idom[cur];
    }
    return chain.reverse();
  }

  function getDominated(id, dm) {
    const set = new Set();
    if (!dm || !dm.vis.has(id)) return set;
    const walk = (u) => {
      set.add(u);
      for (const c of dm.children[u] || []) walk(c);
    };
    walk(id);
    return set;
  }

  function computeAblationFor(refutedId, dm) {
    if (!refutedId || !dm || !dm.vis.has(refutedId) || refutedId === dm.root) {
      return { collapsed: new Set(), weakened: new Set() };
    }
    const after = computeDominators(dm.root, G.out, new Set([refutedId]));
    const collapsed = new Set();
    const weakened = new Set();
    for (const id of dm.vis) {
      if (id === refutedId) continue;
      if (!after.vis.has(id)) {
        collapsed.add(id);
      } else {
        const touched = (G.out.get(refutedId) || []).some((e) => e.to === id)
          || (G.out.get(id) || []).some((e) => e.to === refutedId);
        if (touched) weakened.add(id);
      }
    }
    return { collapsed, weakened };
  }

  function nodeColor(id, dm) {
    const e = ent(id);
    if (state.mode === 'compare' && DOM_B) {
      const inA = DOM_A.vis.has(id), inB = DOM_B.vis.has(id);
      if (inA && inB) return 'var(--c-inf)';
      if (inA) return 'var(--p2)';
      return 'var(--c-enf)';
    }
    if (state.lens === 'group') return groupMap.get(groupKeyOf(e))?.color || 'var(--c-inf)';
    if (state.lens === 'role') return ROLE_INFO[roleKeyOf(e)].color;
    const sz = dm.subtree[id] || 1;
    if (sz >= 8) return 'var(--c-anom)';
    if (sz >= 4) return 'var(--c-rev)';
    if (sz >= 2) return 'var(--c-inf)';
    return 'var(--web-muted)';
  }

  function nodeRadius(id, dm) {
    if (id === dm.root) return 10.5;
    if (state.mode === 'compare' && DOM_B && (id === DOM_A.root || id === DOM_B.root)) return 10;
    const sz = dm.subtree[id] || 1;
    return Math.min(9.5, 4.6 + Math.sqrt(sz) * 1.28);
  }

  function curvePath(p1, p2, bend = 0.12) {
    const dx = p2.x - p1.x, dy = p2.y - p1.y;
    const mx = (p1.x + p2.x) / 2 - dy * bend;
    const my = (p1.y + p2.y) / 2 + dx * bend;
    return `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
  }

  function sectorPath(a0, a1, rIn, rOut) {
    const steps = 16;
    let d = '';
    for (let i = 0; i <= steps; i++) {
      const a = a0 + ((a1 - a0) * i) / steps;
      const x = LAYOUT.cx + Math.cos(a) * rOut * LAYOUT.scaleX;
      const y = LAYOUT.cy + Math.sin(a) * rOut * LAYOUT.scaleY;
      d += (i === 0 ? 'M ' : 'L ') + `${x.toFixed(1)} ${y.toFixed(1)} `;
    }
    for (let i = steps; i >= 0; i--) {
      const a = a0 + ((a1 - a0) * i) / steps;
      const x = LAYOUT.cx + Math.cos(a) * rIn * LAYOUT.scaleX;
      const y = LAYOUT.cy + Math.sin(a) * rIn * LAYOUT.scaleY;
      d += `L ${x.toFixed(1)} ${y.toFixed(1)} `;
    }
    return d + 'Z';
  }

  function applyTransform() {
    vp.setAttribute('transform', `translate(${state.tx.toFixed(1)}, ${state.ty.toFixed(1)}) scale(${state.scale.toFixed(3)})`);
  }

  function showTip(ev, id) {
    const e = ent(id);
    const dm = domForNode(id);
    const blast = Math.max(0, (dm.subtree[id] || 1) - 1);
    const idomId = dm.idom[id];
    const idomTxt = idomId ? shortTitle(ent(idomId), 18) : (id === dm.root ? 'Conclusion Root' : '—');
    const yr = (e.era && e.era.introduced) ? ` · ${e.era.introduced}` : '';
    tipTitle.textContent = displayTitle(e);
    tipMeta.textContent = `${kindLabel(e.kind)}${yr} · Dom: ${idomTxt} · Blast: ${blast}`;
    tip.classList.add('is-show');
    moveTip(ev);
  }

  function moveTip(ev) {
    const rect = stage.getBoundingClientRect();
    let x = ev.clientX - rect.left + 12;
    let y = ev.clientY - rect.top - 12;
    if (x + 250 > rect.width) x = ev.clientX - rect.left - 256;
    if (y + 66 > rect.height) y = rect.height - 70;
    tip.style.left = Math.max(8, x) + 'px';
    tip.style.top = Math.max(8, y) + 'px';
  }

  function hideTip() { tip.classList.remove('is-show'); }

  function renderToolbar() {
    toolbar.innerHTML = '';
    const epSeg = el('div', { class: 'seg', role: 'group', 'aria-label': 'Conclusion endpoint' },
      el('button', {
        type: 'button', 'aria-pressed': String(state.mode === 'A'),
        onclick: () => switchMode('A'),
      }, shortTitle(ent(state.rootA), 20)),
      DOM_B ? el('button', {
        type: 'button', 'aria-pressed': String(state.mode === 'B'),
        onclick: () => switchMode('B'),
      }, shortTitle(ent(state.rootB), 20)) : null,
      DOM_B ? el('button', {
        type: 'button', 'aria-pressed': String(state.mode === 'compare'),
        onclick: () => switchMode('compare'),
      }, 'Compare Both') : null,
    );

    const epSel = topCandidates.length > 2 ? el('select', {
      class: 'ca-select', 'aria-label': 'Choose primary conclusion endpoint',
      onchange: (ev) => {
        state.rootA = ev.target.value;
        DOM_A = getDom(state.rootA);
        if (state.rootB === state.rootA) {
          const alt = topCandidates.find((c) => c.id !== state.rootA);
          state.rootB = alt ? alt.id : null;
          DOM_B = state.rootB ? getDom(state.rootB) : null;
        }
        LAYOUT = computeLayout(DOM_A, DOM_B);
        state.mode = 'A';
        state.refuted = null;
        state.filterKey = null;
        state.walkActive = false;
        state.selected = defaultSelected(DOM_A);
        render();
      },
    }, ...topCandidates.map((c) => el('option', { value: c.id, selected: c.id === state.rootA }, `${shortTitle(ent(c.id), 28)} (${c.size})`))) : null;

    const lensLabels = [
      ['group', groupMode === 'subtheory' ? 'Province' : (groupMode === 'stratum' ? 'Stratum' : 'Kind')],
      ['role', 'Role'],
      ['blast', 'Blast'],
    ];
    const lensSeg = el('div', { class: 'seg', role: 'group', 'aria-label': 'Colour lens' },
      ...lensLabels.map(([k, lab]) => el('button', {
        type: 'button', 'aria-pressed': String(state.lens === k),
        onclick: () => { state.lens = k; state.filterKey = null; render(); },
      }, lab)));

    const walkBtn = el('button', {
      type: 'button', class: 'pill-btn', 'aria-pressed': String(state.walkActive),
      onclick: () => {
        state.walkActive = !state.walkActive;
        if (state.walkActive) {
          if (state.mode === 'compare') state.mode = 'A';
          state.walkStep = 0;
          state.refuted = null;
          const dm = activePrimaryDom();
          const steps = buildAuditWalk(dm.root, dm);
          if (steps[0]) state.selected = steps[0].id;
        }
        render();
      },
    }, 'Audit Walk');

    const bypassBtn = el('button', {
      type: 'button', class: 'pill-btn', 'aria-pressed': String(state.showBypass),
      onclick: () => { state.showBypass = !state.showBypass; render(); },
    }, 'Bypasses');

    toolbar.append(
      el('div', { class: 'dom-tb-group' }, epSeg, epSel, lensSeg),
      el('div', { class: 'dom-tb-group' }, walkBtn, bypassBtn),
    );
  }

  function switchMode(nextMode) {
    state.mode = nextMode;
    state.refuted = null;
    state.filterKey = null;
    state.walkActive = false;
    const dm = activePrimaryDom();
    if (nextMode === 'compare' && DOM_B) {
      const shiftedFirst = [...DOM_A.vis].find((id) => isShifted(id));
      state.selected = shiftedFirst || defaultSelected(DOM_A);
    } else {
      state.selected = defaultSelected(dm);
    }
    render();
  }

  function renderWalkDock(dm) {
    if (!state.walkActive) {
      walkDock.hidden = true;
      return;
    }
    const steps = buildAuditWalk(dm.root, dm);
    const step = steps[state.walkStep] || steps[0];
    if (!step) { walkDock.hidden = true; return; }
    walkDock.hidden = false;
    walkDock.replaceChildren(
      el('div', { class: 'dom-walk-copy' },
        el('div', { class: 'dom-walk-kicker', text: `Audit Walk · Step ${state.walkStep + 1} of ${steps.length}` }),
        el('h3', { class: 'dom-walk-title', text: displayTitle(ent(step.id)) }),
        el('p', { class: 'dom-walk-body', text: step.note })),
      el('div', { class: 'dom-walk-nav' },
        el('button', {
          type: 'button', class: 'chipb', disabled: state.walkStep === 0,
          onclick: () => {
            if (state.walkStep > 0) {
              state.walkStep--;
              state.selected = steps[state.walkStep].id;
              render();
            }
          },
        }, '← Prev'),
        el('button', {
          type: 'button', class: 'chipb',
          onclick: () => {
            if (state.walkStep < steps.length - 1) {
              state.walkStep++;
              state.selected = steps[state.walkStep].id;
            } else {
              state.walkActive = false;
            }
            render();
          },
        }, state.walkStep === steps.length - 1 ? 'Finish' : 'Next →'),
        el('button', {
          type: 'button', class: 'chipb', 'aria-label': 'Close Audit Walk',
          onclick: () => { state.walkActive = false; render(); },
        }, '×')),
    );
  }

  function render() {
    renderToolbar();
    const isCompare = state.mode === 'compare' && Boolean(DOM_B);
    const primaryDom = activePrimaryDom();
    const visibleIds = isCompare ? new Set([...DOM_A.vis, ...DOM_B.vis]) : primaryDom.vis;

    if (!visibleIds.has(state.selected)) state.selected = defaultSelected(primaryDom);
    if (state.refuted && !visibleIds.has(state.refuted)) state.refuted = null;

    const selDom = domForNode(state.selected);
    const chain = getChain(state.selected, selDom);
    const chainSet = new Set(chain);
    const domSubtree = getDominated(state.selected, selDom);
    const ablA = computeAblationFor(state.refuted, isCompare ? DOM_A : primaryDom);
    const ablB = isCompare ? computeAblationFor(state.refuted, DOM_B) : { collapsed: new Set(), weakened: new Set() };
    const collapsedUnion = new Set([...ablA.collapsed, ...ablB.collapsed]);
    const weakenedUnion = new Set([...ablA.weakened, ...ablB.weakened]);

    // HUD
    if (isCompare) {
      const shared = [...DOM_A.vis].filter((id) => DOM_B.vis.has(id));
      const shifted = shared.filter(isShifted);
      hudKicker.textContent = `DUAL DIFF · ${shared.length} SHARED · ${shifted.length} SHIFTS`;
      hudTitle.textContent = `${shortTitle(ent(DOM_A.root), 18)} vs. ${shortTitle(ent(DOM_B.root), 18)}`;
      hudSub.textContent = 'Amber dashed ring = bottleneck shifts between endpoints';
    } else {
      const topBottleneck = [...primaryDom.vis].filter((id) => id !== primaryDom.root)
        .sort((a, b) => (primaryDom.subtree[b] || 1) - (primaryDom.subtree[a] || 1))[0];
      const bnSub = topBottleneck ? Math.max(0, (primaryDom.subtree[topBottleneck] || 1) - 1) : 0;
      hudKicker.textContent = `DOMINATOR TREE · ${primaryDom.vis.size} CLAIMS`;
      hudTitle.textContent = shortTitle(ent(primaryDom.root), 34);
      hudSub.textContent = bnSub > 0
        ? `Largest bottleneck: ${shortTitle(ent(topBottleneck), 20)} (${bnSub} dominated)`
        : 'Node size = dominated blast radius · Inner ring = overdetermined';
    }

    Object.values(L).forEach((g) => { g.innerHTML = ''; });

    // 1. Sectors
    for (const s of LAYOUT.sectors) {
      L.sectors.append(sv('path', {
        d: sectorPath(s.a0 + 0.03, s.a1 - 0.03, 46, 208),
        fill: s.color,
        opacity: isCompare ? '0.035' : '0.065',
        stroke: s.color,
        'stroke-opacity': '0.16',
        'stroke-width': '0.8',
      }));
    }

    // 2. Depth rings
    LAYOUT.radii.slice(1, 4).forEach((r, idx) => {
      L.rings.append(sv('ellipse', {
        cx: LAYOUT.cx, cy: LAYOUT.cy,
        rx: (r * LAYOUT.scaleX).toFixed(1),
        ry: (r * LAYOUT.scaleY).toFixed(1),
        fill: 'none', stroke: 'var(--line-soft)',
        'stroke-dasharray': idx === 0 ? '3 4' : '1.5 5',
        'stroke-width': '0.85', opacity: '0.85',
      }));
    });

    // 3. Bypass & dialectical cross-edges
    const treeEdgeKeys = new Set();
    for (const [child, parent] of Object.entries(primaryDom.idom)) treeEdgeKeys.add(`${parent}->${child}`);
    if (isCompare && DOM_B) {
      for (const [child, parent] of Object.entries(DOM_B.idom)) treeEdgeKeys.add(`${parent}->${child}`);
    }

    for (const edge of G.edges) {
      if (!visibleIds.has(edge.u) || !visibleIds.has(edge.v)) continue;
      if (treeEdgeKeys.has(`${edge.u}->${edge.v}`)) continue;
      const isDia = DIALECTICAL_RELS.has(edge.rel);
      const isRev = REVISION_RELS.has(edge.rel);
      const touchesSel = edge.u === state.selected || edge.v === state.selected;
      if (!state.showBypass && !touchesSel && !isDia) continue;
      const p1 = LAYOUT.pos[edge.u], p2 = LAYOUT.pos[edge.v];
      if (!p1 || !p2) continue;
      const attrs = {
        d: curvePath(p1, p2, isDia ? -0.2 : 0.14),
        fill: 'none',
        stroke: isDia ? 'var(--c-anom)' : (isRev ? 'var(--c-rev)' : 'var(--web-muted)'),
        'stroke-width': touchesSel ? (isDia ? '1.8' : '1.25') : (isDia ? '1.05' : '0.68'),
        'stroke-dasharray': isDia ? '4 3' : '2 3',
        opacity: touchesSel ? '0.92' : (isDia ? '0.42' : '0.18'),
      };
      if (isDia && touchesSel) attrs['marker-end'] = 'url(#dom-arr-attack)';
      L.bypass.append(sv('path', attrs));
    }

    // 4a. Compare Mode secondary tree (DOM_B exclusive or shifted edges)
    if (isCompare && DOM_B) {
      for (const [child, parent] of Object.entries(DOM_B.idom)) {
        if (!visibleIds.has(child) || !visibleIds.has(parent)) continue;
        if (DOM_A.idom[child] === parent) continue; // Already drawn by DOM_A
        const p1 = LAYOUT.pos[parent], p2 = LAYOUT.pos[child];
        if (!p1 || !p2) continue;
        const isExcl = !DOM_A.vis.has(child) || !DOM_A.vis.has(parent);
        L.treeB.append(sv('path', {
          d: curvePath(p1, p2, -0.11),
          fill: 'none',
          stroke: isExcl ? 'var(--c-enf)' : 'var(--c-rev)',
          'stroke-width': (child === state.selected || parent === state.selected) ? '2.2' : '1.45',
          'stroke-dasharray': '4 3',
          opacity: (child === state.selected || parent === state.selected) ? '0.95' : '0.62',
        }));
      }
    }

    // 4b. Primary Dominator Tree spines
    const drawDom = isCompare ? DOM_A : primaryDom;
    for (const [child, parent] of Object.entries(drawDom.idom)) {
      if (!visibleIds.has(child) || !visibleIds.has(parent)) continue;
      const p1 = LAYOUT.pos[parent], p2 = LAYOUT.pos[child];
      if (!p1 || !p2) continue;
      const onChain = chainSet.has(child) && chainSet.has(parent);
      const inSub = domSubtree.has(child) && domSubtree.has(parent);
      const severed = Boolean(state.refuted && (collapsedUnion.has(child) || child === state.refuted));
      const sz = drawDom.subtree[child] || 1;
      const w = Math.min(3.8, 1.0 + Math.sqrt(sz) * 0.5);

      let stroke = nodeColor(child, drawDom);
      let opacity = 0.56;
      if (severed) { stroke = 'var(--c-anom)'; opacity = 0.85; }
      else if (onChain) { stroke = 'var(--web-ink)'; opacity = 0.96; }
      else if (inSub) { opacity = 0.9; }
      else if (state.selected) { opacity = 0.26; }

      L.tree.append(sv('path', {
        d: curvePath(p1, p2, 0.06),
        fill: 'none', stroke,
        'stroke-width': onChain ? Math.max(w, 2.5) : w,
        'stroke-linecap': 'round',
        'stroke-dasharray': severed ? '3 3' : 'none',
        opacity: opacity.toFixed(2),
      }));
    }

    // 5. Nodes (keyboard-focusable SVG groups)
    for (const id of visibleIds) {
      const e = ent(id);
      const p = LAYOUT.pos[id];
      if (!p || !e) continue;
      const nDom = domForNode(id);
      const r = nodeRadius(id, nDom);
      const col = nodeColor(id, nDom);
      const isSel = id === state.selected;
      const isRef = id === state.refuted;
      const isCol = collapsedUnion.has(id);
      const isWeak = weakenedUnion.has(id);
      const shifted = isCompare && isShifted(id);
      const related = isSel || chainSet.has(id) || domSubtree.has(id);

      let filterDim = false;
      if (state.filterKey) {
        if (isCompare && DOM_B) {
          const tag = (DOM_A.vis.has(id) && DOM_B.vis.has(id)) ? 'shared' : (DOM_A.vis.has(id) ? 'only-a' : 'only-b');
          filterDim = state.filterKey === 'shifted' ? !shifted : (tag !== state.filterKey);
        } else if (state.lens === 'group') {
          filterDim = groupKeyOf(e) !== state.filterKey;
        } else if (state.lens === 'role') {
          filterDim = roleKeyOf(e) !== state.filterKey;
        }
      }

      const op = filterDim ? '0.16' : (state.refuted && !isRef && !isCol && !isWeak ? '0.42' : (!related && !isCompare && !state.refuted ? '0.8' : '1'));
      const g = sv('g', {
        class: 'dom-node',
        tabindex: '0',
        role: 'button',
        'aria-label': `${displayTitle(e)} (${kindLabel(e.kind)}, dominates ${Math.max(0, (nDom.subtree[id] || 1) - 1)} claims)`,
        transform: `translate(${p.x.toFixed(1)}, ${p.y.toFixed(1)})`,
        opacity: op,
      });

      g.append(sv('circle', { class: 'dom-focus-halo', r: (r + 7).toFixed(1) }));

      if (isSel || isRef || isCol || isWeak || shifted) {
        g.append(sv('circle', {
          r: (r + 4.8).toFixed(1),
          fill: (isRef || isCol) ? 'var(--c-anom-bg)' : (isWeak ? 'var(--c-rev-bg)' : 'none'),
          stroke: (isRef || isCol) ? 'var(--c-anom)' : ((isWeak || shifted) ? 'var(--c-rev)' : 'var(--web-ink)'),
          'stroke-width': isSel ? '2' : '1.45',
          'stroke-dasharray': ((shifted && !isSel) || isCol) ? '3 2' : 'none',
        }));
      }

      const rk = roleKeyOf(e);
      const fillCol = (isRef || isCol) ? 'var(--c-anom)' : col;
      if (rk === 'anomaly' || rk === 'revision') {
        const s = r * 1.15;
        g.append(sv('polygon', { points: `0,${-s} ${s},0 0,${s} ${-s},0`, fill: fillCol, stroke: 'var(--panel)', 'stroke-width': '1.4' }));
      } else if (rk === 'evidence') {
        const s = r * 0.94;
        g.append(sv('rect', { x: -s, y: -s, width: s * 2, height: s * 2, rx: 2, fill: fillCol, stroke: 'var(--panel)', 'stroke-width': '1.4' }));
      } else {
        g.append(sv('circle', { r: r.toFixed(1), fill: fillCol, stroke: 'var(--panel)', 'stroke-width': '1.5' }));
        if (rk === 'core') {
          g.append(sv('circle', { r: (r + 2.4).toFixed(1), fill: 'none', stroke: fillCol, 'stroke-width': '1' }));
        }
      }

      if (id === primaryDom.root || (isCompare && DOM_B && (id === DOM_A.root || id === DOM_B.root))) {
        g.append(sv('circle', { r: '3.2', fill: 'var(--panel)' }));
      }

      const selectNode = (ev) => {
        ev.stopPropagation();
        state.selected = id;
        CA.state.selectedId = id;
        render();
      };
      g.addEventListener('click', selectNode);
      g.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); selectNode(ev); }
      });
      g.addEventListener('mouseenter', (ev) => showTip(ev, id));
      g.addEventListener('mousemove', moveTip);
      g.addEventListener('mouseleave', hideTip);
      L.nodes.append(g);
    }

    // 6. Greedy collision-free landmark labels
    const labelPriority = [state.selected, state.refuted, primaryDom.root, isCompare && DOM_B ? DOM_B.root : null]
      .filter((id) => id && visibleIds.has(id));
    const rankedLandmarks = [...visibleIds]
      .filter((id) => !labelPriority.includes(id))
      .sort((a, b) => ((domForNode(b).subtree[b] || 1) - (domForNode(a).subtree[a] || 1)))
      .slice(0, 11);
    const placedBoxes = [];
    const overlaps = (b) => placedBoxes.some((a) => !(b.x2 < a.x1 || b.x1 > a.x2 || b.y2 < a.y1 || b.y1 > a.y2));

    for (const id of [...new Set([...labelPriority, ...rankedLandmarks])]) {
      const p = LAYOUT.pos[id];
      const e = ent(id);
      if (!p || !e) continue;
      const isPriority = id === state.selected || id === state.refuted || id === primaryDom.root;
      const txt = shortTitle(e, 20);
      const r = nodeRadius(id, domForNode(id));
      const w = txt.length * 6.0 + 14;
      const h = 17;
      const candidatesOff = [
        { dx: 0, dy: p.y < -60 ? -(r + 14) : (r + 15) },
        { dx: 0, dy: p.y < -60 ? (r + 15) : -(r + 14) },
        { dx: r + w / 2 + 5, dy: 0 },
        { dx: -(r + w / 2 + 5), dy: 0 },
      ];
      let chosen = null;
      for (const off of candidatesOff) {
        const cxL = p.x + off.dx, cyL = p.y + off.dy;
        const box = { x1: cxL - w / 2 - 2, x2: cxL + w / 2 + 2, y1: cyL - h / 2 - 2, y2: cyL + h / 2 + 2 };
        if (!overlaps(box)) { chosen = { cxL, cyL, box }; break; }
      }
      if (!chosen && isPriority) {
        const off = candidatesOff[0];
        const cxL = p.x + off.dx, cyL = p.y + off.dy;
        chosen = { cxL, cyL, box: { x1: cxL - w / 2, x2: cxL + w / 2, y1: cyL - h / 2, y2: cyL + h / 2 } };
      }
      if (!chosen) continue;
      placedBoxes.push(chosen.box);
      const isSel = id === state.selected;
      const lg = sv('g', { transform: `translate(${chosen.cxL.toFixed(1)}, ${chosen.cyL.toFixed(1)})`, opacity: isSel ? '1' : '0.92' });
      lg.append(sv('rect', {
        class: 'dom-label-bg',
        x: (-w / 2).toFixed(1), y: (-h / 2).toFixed(1),
        width: w.toFixed(1), height: String(h), rx: '4',
        stroke: isSel ? 'var(--web-accent)' : 'var(--line-soft)',
        'stroke-width': isSel ? '1.35' : '0.9',
      }));
      const t = sv('text', { class: 'dom-label', 'text-anchor': 'middle', y: '3.5' });
      t.textContent = txt;
      lg.append(t);
      L.labels.append(lg);
    }

    applyTransform();
    renderLegend(visibleIds, isCompare);
    renderWalkDock(primaryDom);
    renderInspector(selDom, isCompare, chain, ablA, ablB);
  }

  function renderLegend(visibleIds, isCompare) {
    legendBox.innerHTML = '';
    let items = [];
    if (isCompare && DOM_B) {
      const sharedN = [...DOM_A.vis].filter((id) => DOM_B.vis.has(id)).length;
      const onlyAN = [...DOM_A.vis].filter((id) => !DOM_B.vis.has(id)).length;
      const onlyBN = [...DOM_B.vis].filter((id) => !DOM_A.vis.has(id)).length;
      const shiftN = [...DOM_A.vis].filter((id) => isShifted(id)).length;
      items = [
        { key: 'shared', label: `Shared (${sharedN})`, color: 'var(--c-inf)', shape: 'dot' },
        { key: 'only-a', label: `Only A (${onlyAN})`, color: 'var(--p2)', shape: 'dot' },
        { key: 'only-b', label: `Only B (${onlyBN})`, color: 'var(--c-enf)', shape: 'dot' },
        { key: 'shifted', label: `Shifted (${shiftN})`, color: 'var(--c-rev)', shape: 'dot' },
      ];
    } else if (state.lens === 'group') {
      const used = new Set([...visibleIds].map((id) => groupKeyOf(ent(id))));
      items = [...used].map((k) => {
        const gm = groupMap.get(k);
        return { key: k, label: gm.label, color: gm.color, shape: 'dot' };
      });
    } else if (state.lens === 'role') {
      const used = new Set([...visibleIds].map((id) => roleKeyOf(ent(id))));
      items = [...used].map((k) => ({ key: k, label: ROLE_INFO[k].label, color: ROLE_INFO[k].color, shape: ROLE_INFO[k].shape }));
    } else {
      items = [
        { key: null, label: '8+ claims', color: 'var(--c-anom)', shape: 'dot' },
        { key: null, label: '4–7', color: 'var(--c-rev)', shape: 'dot' },
        { key: null, label: '2–3', color: 'var(--c-inf)', shape: 'dot' },
        { key: null, label: 'Leaf (1)', color: 'var(--web-muted)', shape: 'dot' },
      ];
    }

    for (const it of items) {
      const cls = 'dom-leg-btn' + (state.filterKey && state.filterKey !== it.key ? ' is-dim' : '');
      const swCls = 'dom-leg-sw' + (it.shape === 'dia' ? ' is-dia' : it.shape === 'sq' ? ' is-sq' : '');
      const btn = el('button', {
        type: 'button', class: cls, 'aria-pressed': String(Boolean(it.key && state.filterKey === it.key)),
        disabled: !it.key,
        onclick: it.key ? () => { state.filterKey = state.filterKey === it.key ? null : it.key; render(); } : null,
      }, el('span', { class: swCls, style: { background: it.color } }), el('span', { text: it.label }));
      legendBox.append(btn);
    }
  }

  function renderInspector(selDom, isCompare, chain, ablA, ablB) {
    const id = state.selected;
    const e = ent(id);
    if (!e) return;

    const badges = [el('span', { class: 'tag', text: e.code || kindLabel(e.kind) })];
    const yr = (e.era && e.era.introduced) ? ` · ${e.era.introduced}` : '';
    badges.push(el('span', { class: 'tag', text: `${kindLabel(e.kind)}${yr}` }));
    if (e.epistemic_role && roleLabel(e.epistemic_role).toLowerCase() !== kindLabel(e.kind).toLowerCase()) {
      badges.push(el('span', { class: `tag ${CA.roleClass(e.epistemic_role)}`, text: roleLabel(e.epistemic_role) }));
    }
    if (isCompare && isShifted(id)) {
      const dA = DOM_A.idom[id] ? shortTitle(ent(DOM_A.idom[id]), 15) : 'Root A';
      const dB = DOM_B.idom[id] ? shortTitle(ent(DOM_B.idom[id]), 15) : 'Root B';
      badges.push(el('span', { class: 'tag rev', text: `Dom shift: ${dA} → ${dB}` }));
    }
    const attacks = G.edges.filter((x) => x.rawTo === id && DIALECTICAL_RELS.has(x.rel));
    if (attacks.length) {
      badges.push(el('span', { class: 'tag anom', text: `${attacks.length} dialectical ${attacks.length === 1 ? 'challenge' : 'challenges'}` }));
    }

    const isRoot = id === selDom.root && (!isCompare || (id === DOM_A.root && (!DOM_B || id === DOM_B.root)));
    const isRefuted = state.refuted === id;
    const refBtn = el('button', {
      type: 'button',
      class: `pill-btn danger`,
      'aria-pressed': String(isRefuted),
      disabled: isRoot,
      onclick: () => { state.refuted = isRefuted ? null : id; render(); },
    }, isRefuted ? 'Restore Refuted Claim' : (isRoot ? 'Endpoint Root' : 'Refute / Ablate Claim'));

    // Safe counterfactual ablation banner (zero innerHTML)
    let ablBanner = null;
    if (state.refuted) {
      const refEnt = ent(state.refuted);
      const colNamesA = [...ablA.collapsed].slice(0, 5).map((k) => shortTitle(ent(k), 18));
      const moreA = ablA.collapsed.size > 5 ? ` +${ablA.collapsed.size - 5} more` : '';
      const parts = [
        el('strong', { text: `Counterfactual Ablation (${displayTitle(refEnt)}): ` }),
        el('strong', { text: String(ablA.collapsed.size) }),
        ` strictly dominated claim${ablA.collapsed.size === 1 ? '' : 's'} collapse`,
        colNamesA.length ? ` (${colNamesA.join(', ')}${moreA})` : '',
        ' · ',
        el('strong', { text: String(ablA.weakened.size) }),
        ' weakened but survive via redundant bypass paths.',
      ];
      if (isCompare && DOM_B) {
        parts.push(
          ` On Endpoint B: `,
          el('strong', { text: String(ablB.collapsed.size) }),
          ' collapse · ',
          el('strong', { text: String(ablB.weakened.size) }),
          ' weakened.',
        );
      }
      ablBanner = el('div', { class: 'dom-ablation', role: 'status' }, ...parts);
    }

    const buildChainRow = (labelTxt, dm) => {
      const ch = getChain(id, dm);
      if (!ch.length) return null;
      const row = el('div', { class: 'dom-chain' });
      if (labelTxt) row.append(el('span', { class: 'tag', text: labelTxt }));
      ch.forEach((cid, i) => {
        if (i > 0) row.append(el('span', { class: 'dom-chain-arr', text: '→' }));
        row.append(el('button', {
          type: 'button', class: `dom-chain-btn${cid === id ? ' is-cur' : ''}`,
          onclick: () => { state.selected = cid; render(); },
        }, shortTitle(ent(cid), 20)));
      });
      return row;
    };

    const chainEls = [];
    if (isCompare && DOM_B) {
      const rA = buildChainRow('A', DOM_A);
      const rB = buildChainRow('B', DOM_B);
      if (rA) chainEls.push(rA);
      if (rB) chainEls.push(rB);
    } else {
      const r1 = buildChainRow('', selDom);
      if (r1) chainEls.push(r1);
    }

    btnUp.disabled = !selDom.idom[id];

    const rawSnippet = e.facets && e.facets[0] ? strip(e.facets[0].content) : '';
    const snippet = rawSnippet.length > 260 ? rawSnippet.slice(0, 260).trimEnd() + '…' : (rawSnippet || e.subtitle || 'No prose excerpt recorded.');

    const predsCount = (selDom.preds[id] || []).length;
    const blast = Math.max(0, (selDom.subtree[id] || 1) - 1);
    const depthVal = selDom.depth[id] ?? '—';

    const directEdges = G.edges.filter((x) => x.rawFrom === id || x.rawTo === id).slice(0, 6);
    const wireList = el('div', { class: 'dom-wire-list' },
      ...(directEdges.length ? directEdges.map((r) => {
        const other = r.rawFrom === id ? r.rawTo : r.rawFrom;
        const dirTxt = r.rawFrom === id ? r.rel : `${r.rel} ←`;
        const tagCls = DIALECTICAL_RELS.has(r.rel) ? 'anom' : (REVISION_RELS.has(r.rel) ? 'rev' : (r.group === 'evidential' ? 'ev' : 'core'));
        return el('button', {
          type: 'button', class: 'dom-wire-btn',
          onclick: () => {
            if (selDom.vis.has(other) || (DOM_B && DOM_B.vis.has(other))) { state.selected = other; render(); }
            else CA.openDrawer(other, { push: true });
          },
        }, el('span', { text: shortTitle(ent(other), 30) }), el('span', { class: `tag ${tagCls}`, text: dirTxt }));
      }) : [el('p', { class: 'cap', style: { margin: '0' }, text: 'No direct epistemic wires.' })]));

    insp.replaceChildren(...[
      el('div', { class: 'dom-insp-head' },
        el('div', { style: { flex: '1 1 16rem', minInlineSize: '0' } },
          el('div', { class: 'chips' }, ...badges),
          el('h3', { class: 'dom-insp-title', text: displayTitle(e) }),
          e.subtitle ? el('p', { class: 'cap', style: { margin: '0' }, text: e.subtitle }) : null),
        el('div', { class: 'chips' },
          refBtn,
          el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(e.id, { push: true }) }, 'Notes & sources'),
          e.facets && e.facets.length ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openInReader(e.id) }, 'Read passage ', ico('arrow-right')) : null)),
      ablBanner,
      el('div', { class: 'dom-insp-grid' },
        el('div', {},
          el('div', { class: 'dom-sec-lbl', text: 'Dominator Chain to Conclusion (click to step · u = up)' }),
          ...chainEls,
          el('div', { class: 'dom-sec-lbl', text: 'Primary Source & Grounding Excerpt' }),
          el('div', { class: 'dom-quote' },
            el('div', { text: snippet }),
            e.citation ? el('div', { class: 'cap', style: { fontFamily: 'var(--mono)', marginTop: '.38rem' }, text: e.citation }) : null)),
        el('div', {},
          el('div', { class: 'dom-sec-lbl', text: 'Epistemic Load Metrics' }),
          el('div', { class: 'dom-metrics' },
            el('div', { class: 'dom-metric' }, el('div', { class: 'dom-metric-val', text: String(blast) }), el('div', { class: 'dom-metric-lbl', text: 'Dominated claims' })),
            el('div', { class: 'dom-metric' }, el('div', { class: 'dom-metric-val', text: String(predsCount) }), el('div', { class: 'dom-metric-lbl', text: `Inbound paths${predsCount > 1 ? ' (overdet.)' : ''}` })),
            el('div', { class: 'dom-metric' }, el('div', { class: 'dom-metric-val', text: String(depthVal) }), el('div', { class: 'dom-metric-lbl', text: 'Dominator depth' }))),
          el('div', { class: 'dom-sec-lbl', text: 'Direct Epistemic Wires' }),
          wireList)),
    ].filter(Boolean));
  }

  // Pan & cursor-anchored wheel zoom
  let drag = null;
  svg.addEventListener('pointerdown', (ev) => {
    if (ev.target.closest('.dom-node')) return;
    drag = { x: ev.clientX, y: ev.clientY, tx: state.tx, ty: state.ty };
    svg.classList.add('is-dragging');
    try { svg.setPointerCapture(ev.pointerId); } catch { /* ignore */ }
  });
  svg.addEventListener('pointermove', (ev) => {
    if (!drag) return;
    const rect = svg.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    state.tx = drag.tx + (ev.clientX - drag.x) * (680 / rect.width);
    state.ty = drag.ty + (ev.clientY - drag.y) * (404 / rect.height);
    applyTransform();
  });
  const endDrag = () => { drag = null; svg.classList.remove('is-dragging'); };
  svg.addEventListener('pointerup', endDrag);
  svg.addEventListener('pointercancel', endDrag);

  svg.addEventListener('wheel', (ev) => {
    ev.preventDefault();
    const rect = svg.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const vx = -340 + ((ev.clientX - rect.left) / rect.width) * 680;
    const vy = -198 + ((ev.clientY - rect.top) / rect.height) * 404;
    const factor = ev.deltaY < 0 ? 1.14 : 1 / 1.14;
    const nextScale = Math.max(0.6, Math.min(3.0, state.scale * factor));
    const ratio = nextScale / state.scale;
    state.tx = vx - (vx - state.tx) * ratio;
    state.ty = vy - (vy - state.ty) * ratio;
    state.scale = nextScale;
    applyTransform();
  }, { passive: false });

  btnUp.addEventListener('click', () => {
    const dm = domForNode(state.selected);
    if (dm.idom[state.selected]) { state.selected = dm.idom[state.selected]; render(); }
  });
  btnZIn.addEventListener('click', () => { state.scale = Math.min(3.0, state.scale * 1.2); applyTransform(); });
  btnZOut.addEventListener('click', () => { state.scale = Math.max(0.6, state.scale / 1.2); applyTransform(); });
  btnFit.addEventListener('click', () => { state.tx = 0; state.ty = 0; state.scale = 1; applyTransform(); });

  document.addEventListener('keydown', (ev) => {
    if (CA.state.mode !== 'dominator_map') return;
    if (CA.state.drawerId || document.querySelector('dialog[open]')) return;
    const ae = document.activeElement;
    if (ae && (/^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName) || ae.isContentEditable)) return;
    if ((ev.key === 'u' || ev.key === 'U') && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
      const dm = domForNode(state.selected);
      if (dm.idom[state.selected]) { ev.preventDefault(); state.selected = dm.idom[state.selected]; render(); }
    } else if (ev.key === 'Escape') {
      if (state.refuted || state.filterKey || state.walkActive) {
        state.refuted = null; state.filterKey = null; state.walkActive = false; render();
      }
    }
  });

  // Expose cross-zoom hooks
  const allReachable = new Set([...DOM_A.vis, ...(DOM_B ? DOM_B.vis : [])]);
  CA.canFocusInDominator = (id) => allReachable.has(id) || topCandidates.some((c) => c.id === id);
  CA.focusInDominator = (id, opts = {}) => {
    if (!E.has(id)) return;
    if (!DOM_A.vis.has(id) && DOM_B && DOM_B.vis.has(id)) {
      state.mode = 'B';
    } else if (!DOM_A.vis.has(id) && topCandidates.some((c) => c.id === id)) {
      state.rootA = id;
      DOM_A = getDom(state.rootA);
      LAYOUT = computeLayout(DOM_A, DOM_B);
      state.mode = 'A';
    } else if (DOM_A.vis.has(id) && state.mode === 'B' && (!DOM_B || !DOM_B.vis.has(id))) {
      state.mode = 'A';
    }
    state.selected = id;
    CA.state.selectedId = id;
    CA.showMode('dominator_map', opts);
    render();
  };

  render();
  return { id: 'dominator_map', label: 'Dominator Map', panel, onShow: () => applyTransform() };
};
})();
