/* Conceptual Atlas — Unified Shell (IR index, modes, URL deep-linking, / combobox search, accessible modal drawer, plugin hooks) */
(() => {
'use strict';

const D = JSON.parse(document.getElementById('ca-data').textContent);
const E = new Map(D.entities.map((e) => [e.id, e]));
const OUT = new Map();
const IN = new Map();
const KIDS = new Map();
const KID_SEEN = new Map();

function addKid(parentId, child) {
  if (!parentId || !child || !E.has(parentId) || parentId === child.id) return;
  if (!KID_SEEN.has(parentId)) { KID_SEEN.set(parentId, new Set()); KIDS.set(parentId, []); }
  const seen = KID_SEEN.get(parentId);
  if (!seen.has(child.id)) { seen.add(child.id); KIDS.get(parentId).push(child); }
}

for (const e of D.entities) {
  OUT.set(e.id, []);
  IN.set(e.id, []);
  if (e.parent) addKid(e.parent, e);
}
for (const r of D.relations) {
  if (OUT.has(r.from)) OUT.get(r.from).push(r);
  if (IN.has(r.to)) IN.get(r.to).push(r);
  // Honor Invariant 3: build hierarchy from part_of edges when parent is omitted
  if (r.rel === 'part_of' && E.has(r.from) && E.has(r.to)) addKid(r.to, E.get(r.from));
}

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

function el(tag, props = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') n.className = v;
    else if (k === 'text') n.textContent = v;
    else if (k === 'html') n.innerHTML = v;
    else if (k === 'style' && typeof v === 'object') {
      for (const [sk, sv] of Object.entries(v)) {
        if (sk.startsWith('--')) n.style.setProperty(sk, sv);
        else n.style[sk] = sv;
      }
    } else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat(Infinity)) {
    if (c != null && c !== false) n.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return n;
}

const SVG = 'http://www.w3.org/2000/svg';
function sv(tag, attrs = {}) {
  const n = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs || {})) n.setAttribute(k, v);
  return n;
}

function ico(name) {
  const s = sv('svg', { class: 'ico' + (name === 'star' ? ' ico-star' : ''), viewBox: '0 0 16 16', 'aria-hidden': 'true', focusable: 'false' });
  const d = {
    close: 'M4 4l8 8M12 4l-8 8',
    'chevron-down': 'M4 6l4 4 4-4',
    'arrow-right': 'M3 8h10M9 4l4 4-4 4',
    'arrow-left': 'M13 8H3M7 4L3 8l4 4',
    star: 'M8 1.5l1.95 4 4.4.65-3.2 3.1.75 4.4L8 11.6l-3.9 2.05.75-4.4-3.2-3.1 4.4-.65L8 1.5z',
  }[name];
  if (d) s.append(sv('path', { d }));
  return s;
}

// Safe tag/entity text stripper — never assigns untrusted markup to innerHTML
const _ENTITY_MAP = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", '#39': "'", '#x27': "'", nbsp: ' ' };
const strip = (h) => String(h || '')
  .replace(/<[^>]*>/g, ' ')
  .replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (m, k) => {
    const lo = k.toLowerCase();
    if (_ENTITY_MAP[lo]) return _ENTITY_MAP[lo];
    if (lo.startsWith('#x')) return String.fromCodePoint(parseInt(lo.slice(2), 16) || 32);
    if (lo.startsWith('#')) return String.fromCodePoint(parseInt(lo.slice(1), 10) || 32);
    return ' ';
  })
  .replace(/\s+/g, ' ')
  .trim();

const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + 's')}`;
const ent = (id) => E.get(id);
const relMeta = (rel) => (D.relation_types && D.relation_types[rel]) || { group: 'associative', out_label: rel, in_label: `From (${rel})`, load_bearing: false };
const kindLabel = (k) => (D.kinds && D.kinds[k] && D.kinds[k].singular) || k;
function pluralizeWord(s) {
  if (!s) return '';
  if (/[^aeiou]y$/i.test(s)) return s.slice(0, -1) + 'ies';
  if (/(s|x|z|ch|sh)$/i.test(s)) return s + 'es';
  return s + 's';
}
const kindPlural = (k) => (D.kinds && D.kinds[k] && D.kinds[k].plural) || pluralizeWord(kindLabel(k));
const displayTitle = (e) => !e ? '' : (e.code && !e.title.startsWith(e.code) ? `${e.code} · ${e.title}` : e.title);
const roleClass = (r) => {
  if (!r) return '';
  if (['hard_core', 'axiom', 'primitive'].includes(r)) return 'core';
  if (['anomaly'].includes(r)) return 'anom';
  if (['revision', 'superseded', 'rebuttal', 'hypothesis'].includes(r)) return 'rev';
  if (['case_warrant', 'phenomenon', 'approved'].includes(r)) return 'ev';
  if (['criterion'].includes(r)) return 'enf';
  return '';
};
const roleLabel = (r) => r ? r.replace(/_/g, ' ') : '';

const TEXT = new Map(D.entities.map((e) => [
  e.id,
  `${e.id} ${e.code || ''} ${e.title} ${e.subtitle || ''} ${e.citation || ''} ${(e.facets || []).map((f) => strip(f.content)).join(' ')}`.toLowerCase(),
]));

function announce(msg) {
  const lv = $('#live');
  if (!lv || !msg) return;
  lv.textContent = '';
  requestAnimationFrame(() => { lv.textContent = msg; });
}

function renderFacetContent(f) {
  if (!f) return el('div', { class: 'r-prose' });
  if (f.format === 'html') return el('div', { class: 'r-prose', html: f.content || '' });
  return el('div', { class: 'r-prose' }, el('pre', { text: String(f.content || '') }));
}

function wireProse(container, onRef) {
  for (const btn of $$('.ref-chip', container)) {
    btn.addEventListener('click', () => {
      const tid = btn.dataset.ref;
      if (tid && onRef) onRef(tid);
    });
  }
  for (const a of $$('a[data-fn], a[href^="#fn-"]', container)) {
    a.addEventListener('click', (ev) => {
      ev.preventDefault();
      const fnKey = a.getAttribute('data-fn') || (a.getAttribute('href') || '').replace(/^#fn-/, '');
      const tgt = container.querySelector(`[data-fn-id="${CSS.escape(fnKey)}"]`)
        || container.querySelector(`#fn-${CSS.escape(fnKey)}`);
      if (tgt) {
        tgt.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        tgt.classList.add('fn-flash');
        setTimeout(() => tgt.classList.remove('fn-flash'), 1200);
      }
    });
  }
}

function appendWithMore(container, items, cap, renderItem) {
  const isList = container.tagName === 'UL' || container.tagName === 'OL';
  const shown = items.slice(0, cap);
  for (const item of shown) {
    const node = renderItem(item);
    if (node) container.append(node);
  }
  const rest = items.length - shown.length;
  if (rest > 0) {
    const btn = el('button', {
      type: 'button', class: 'chipb more-btn',
      onclick: () => {
        holder.remove();
        for (const item of items.slice(cap)) {
          const node = renderItem(item);
          if (node) container.append(node);
        }
      },
    }, `+${rest} more (show all ${items.length})`);
    const holder = isList ? el('li', { style: { listStyle: 'none', marginTop: '.3rem' } }, btn) : btn;
    container.append(holder);
  }
  return container;
}

const CA = {
  D, E, OUT, IN, KIDS, TEXT,
  $, $$, el, sv, ico, strip, plural, ent, relMeta, kindLabel, kindPlural, displayTitle, roleClass, roleLabel,
  announce, renderFacetContent, wireProse, appendWithMore,
  views: {},
  plugins: [],
  drawerEnhancers: [],
  modes: [],
  state: {
    mode: null,
    drawerId: null,
    readerId: null,
    selectedId: null,
    eraYear: null,
  },
  wireTablist(container, getIds, getCur, onPick) {
    container.addEventListener('keydown', (ev) => {
      const ids = getIds();
      if (!ids.length) return;
      let i = ids.indexOf(getCur());
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') i = (i + 1) % ids.length;
      else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') i = (i - 1 + ids.length) % ids.length;
      else if (ev.key === 'Home') i = 0;
      else if (ev.key === 'End') i = ids.length - 1;
      else return;
      ev.preventDefault();
      onPick(ids[i]);
      const btn = container.querySelector(`[data-tab="${ids[i]}"], #mode-${ids[i]}`);
      if (btn) btn.focus();
    });
  },
  chipBtn(e, cls = 'chipb', labelOverride) {
    if (!e) return null;
    return el('button', { type: 'button', class: cls, onclick: () => CA.openEntity(e.id) }, labelOverride || displayTitle(e));
  },
};

function parseHash() {
  const raw = location.hash.slice(1).trim();
  if (!raw) return {};
  if (!raw.includes('=')) {
    let key = raw;
    try { key = decodeURIComponent(raw); } catch { /* ignore malformed escape */ }
    return E.has(key) ? { node: key, drawer: '1' } : {};
  }
  const out = {};
  for (const part of raw.split('&')) {
    const eq = part.indexOf('=');
    if (eq <= 0) continue;
    try {
      out[decodeURIComponent(part.slice(0, eq))] = decodeURIComponent(part.slice(eq + 1));
    } catch { /* ignore malformed escape */ }
  }
  return out;
}

function syncUrl(push = false) {
  const p = new URLSearchParams();
  if (CA.state.mode) p.set('view', CA.state.mode);
  if (CA.state.eraYear) p.set('era', String(CA.state.eraYear));
  const node = CA.state.drawerId || (CA.state.mode === 'bifocal_studio' ? CA.state.readerId : CA.state.selectedId);
  if (node) p.set('node', node);
  if (CA.state.drawerId) p.set('drawer', '1');
  const next = '#' + p.toString();
  if (location.hash === next) return;
  if (push) history.pushState(null, '', next);
  else history.replaceState(null, '', next);
}

function showMode(id, opts = {}) {
  if (!CA.modes.some((m) => m.id === id)) return;
  const changed = CA.state.mode !== id;
  CA.state.mode = id;
  for (const m of CA.modes) {
    const on = m.id === id;
    const tab = $('#mode-' + m.id);
    const panel = $('#panel-' + m.id);
    if (tab) { tab.setAttribute('aria-selected', String(on)); tab.tabIndex = on ? 0 : -1; }
    if (panel) panel.hidden = !on;
  }
  const active = CA.modes.find((m) => m.id === id);
  if (active && active.onShow) active.onShow();
  if (!opts.silent && changed) syncUrl(Boolean(opts.push));
}

function openInReader(id) {
  if (!E.has(id)) return;
  CA.state.readerId = id;
  if (CA.modes.some((m) => m.id === 'bifocal_studio')) {
    showMode('bifocal_studio', { push: true });
    if (CA.refreshBifocal) CA.refreshBifocal();
    syncUrl(false);
  } else {
    openDrawer(id, { push: true });
  }
}

function openEntity(id) {
  if (!E.has(id)) return;
  openDrawer(id, { push: true });
}

let drawerCloseTimer = null;
let lastFocusedBeforeDrawer = null;

function openDrawer(id, opts = {}) {
  const e = E.get(id);
  if (!e) return;
  const wasClosed = !CA.state.drawerId;
  if (wasClosed && document.activeElement && !$('#drawer').contains(document.activeElement)) {
    lastFocusedBeforeDrawer = document.activeElement;
  }
  clearTimeout(drawerCloseTimer);
  CA.state.drawerId = id;
  if (!opts.silent) syncUrl(Boolean(opts.push));
  const dr = $('#drawer');
  const bd = $('#drawer-backdrop');
  const mainContent = $('#ca-main-content');
  dr.innerHTML = '';
  dr.scrollTop = 0;

  const kLab = kindLabel(e.kind);
  const tags = [el('span', { class: 'tag', text: kLab })];
  if (e.epistemic_role && roleLabel(e.epistemic_role).toLowerCase() !== kLab.toLowerCase()) {
    tags.push(el('span', { class: `tag ${roleClass(e.epistemic_role)}`, text: roleLabel(e.epistemic_role) }));
  }
  if (e.era && e.era.introduced) {
    const eraTxt = e.era.superseded_at ? `${e.era.introduced} → superseded ${e.era.superseded_at}` :
      (e.era.revised && e.era.revised.length ? `${e.era.introduced} (rev. ${e.era.revised.join(', ')})` : String(e.era.introduced));
    tags.push(el('span', { class: 'tag', text: eraTxt }));
  }

  dr.append(
    el('div', { class: 'd-top' },
      el('div', {},
        el('div', { class: 'chips', style: { marginBottom: '.4rem' } }, ...tags),
        el('h2', { id: 'drawer-title', class: 'd-title', text: displayTitle(e) }),
        e.citation ? el('p', { class: 'cap', style: { margin: '.28rem 0 0', fontFamily: 'var(--mono)' }, text: e.citation }) : null),
      el('button', { type: 'button', class: 'd-close', 'aria-label': 'Close inspector', onclick: () => closeDrawer() }, ico('close'))),
  );

  // Quick cross-zoom jump actions
  const jumps = [];
  if (CA.modes.some((m) => m.id === 'bifocal_studio') && e.facets && e.facets.length) {
    jumps.push(el('button', { type: 'button', class: 'chipb', onclick: () => { closeDrawer({ silent: true }); openInReader(e.id); } }, 'Open in Reader ', ico('arrow-right')));
  }
  if (CA.modes.some((m) => m.id === 'argumentative_loom') && e.loom_col) {
    jumps.push(el('button', { type: 'button', class: 'chipb', onclick: () => { closeDrawer({ silent: true }); CA.focusInLoom && CA.focusInLoom(e.id); } }, 'Focus in Loom ', ico('arrow-right')));
  }
  if (CA.modes.some((m) => m.id === 'stratified_atlas')) {
    jumps.push(el('button', { type: 'button', class: 'chipb', onclick: () => { closeDrawer({ silent: true }); CA.focusInAtlas && CA.focusInAtlas(e.id); } }, 'Focus on Atlas ', ico('arrow-right')));
  }
  if (CA.modes.some((m) => m.id === 'dominator_map') && CA.canFocusInDominator && CA.canFocusInDominator(e.id)) {
    jumps.push(el('button', { type: 'button', class: 'chipb', onclick: () => { closeDrawer({ silent: true }); CA.focusInDominator(e.id, { push: true }); } }, 'Dominator Map ', ico('arrow-right')));
  }
  if (jumps.length) dr.append(el('div', { class: 'chips', style: { marginBottom: '.75rem' } }, ...jumps));

  // Plugin & Workbench enhancers
  for (const fn of CA.drawerEnhancers) {
    const node = fn(e);
    if (node) dr.append(node);
  }

  // Facets (prose + sources)
  if (e.facets && e.facets.length) {
    const sec = el('div', { class: 'd-sec' }, el('h3', { text: `Notes & sources (${e.facets.length})` }));
    e.facets.forEach((f, idx) => {
      const contentEl = renderFacetContent(f);
      contentEl.style.marginTop = '.55rem';
      const box = el('details', { class: 'facet-box', open: idx === 0 },
        el('summary', { text: `${f.src} · ${f.where}` }),
        contentEl);
      wireProse(box, (refId) => openDrawer(refId, { push: true }));
      sec.append(box);
    });
    dr.append(sec);
  }

  // Typed outgoing & incoming relations (with +N more expansion)
  const groups = new Map();
  const addG = (label, targetId) => {
    if (!E.has(targetId)) return;
    if (!groups.has(label)) groups.set(label, []);
    if (!groups.get(label).includes(targetId)) groups.get(label).push(targetId);
  };
  for (const r of OUT.get(e.id) || []) addG(relMeta(r.rel).out_label, r.to);
  for (const r of IN.get(e.id) || []) addG(relMeta(r.rel).in_label, r.from);

  if (groups.size) {
    const sec = el('div', { class: 'd-sec' }, el('h3', { text: 'Typed relations' }));
    for (const [label, ids] of groups) {
      const chips = el('div', { class: 'chips' });
      appendWithMore(chips, ids, 24, (tid) =>
        el('button', { type: 'button', class: 'chipb', onclick: () => openDrawer(tid, { push: true }) }, displayTitle(ent(tid))));
      sec.append(
        el('div', { class: 'cap', style: { marginTop: '.48rem', marginBottom: '.25rem', fontWeight: '600' }, text: `${label} (${ids.length})` }),
        chips,
      );
    }
    dr.append(sec);
  }

  bd.hidden = false;
  dr.hidden = false;
  if (mainContent) mainContent.inert = true;
  document.documentElement.classList.add('drawer-open');
  requestAnimationFrame(() => dr.classList.add('is-open'));
  dr.focus();
  announce(`Opened inspector for ${displayTitle(e)}`);
}

function closeDrawer(opts = {}) {
  if (!CA.state.drawerId) return;
  CA.state.drawerId = null;
  if (!opts.silent) syncUrl(false);
  const dr = $('#drawer');
  const bd = $('#drawer-backdrop');
  const mainContent = $('#ca-main-content');
  dr.classList.remove('is-open');
  document.documentElement.classList.remove('drawer-open');
  if (mainContent) mainContent.inert = false;
  clearTimeout(drawerCloseTimer);
  drawerCloseTimer = setTimeout(() => {
    if (!CA.state.drawerId) {
      dr.hidden = true;
      bd.hidden = true;
    }
  }, 250);
  if (lastFocusedBeforeDrawer && document.contains(lastFocusedBeforeDrawer)) {
    try { lastFocusedBeforeDrawer.focus({ preventScroll: true }); } catch { /* ignore */ }
  }
  lastFocusedBeforeDrawer = null;
}

function applyHashState() {
  const h = parseHash();
  if (h.era && CA.setAtlasEra) CA.setAtlasEra(parseInt(h.era, 10), { silent: true });
  if (h.view && CA.modes.some((m) => m.id === h.view)) {
    showMode(h.view, { silent: true });
  } else if (!location.hash && CA.modes[0]) {
    showMode(CA.modes[0].id, { silent: true });
  }
  if (h.node && E.has(h.node)) {
    if (h.drawer === '1') {
      openDrawer(h.node, { silent: true });
    } else {
      closeDrawer({ silent: true });
      if (CA.state.mode === 'bifocal_studio') {
        CA.state.readerId = h.node;
        if (CA.refreshBifocal) CA.refreshBifocal();
      } else if (CA.state.mode === 'argumentative_loom' && CA.focusInLoom) {
        CA.focusInLoom(h.node, { silent: true });
      } else if (CA.state.mode === 'stratified_atlas' && CA.focusInAtlas) {
        CA.focusInAtlas(h.node, { silent: true });
      } else if (CA.state.mode === 'dominator_map' && CA.focusInDominator) {
        CA.focusInDominator(h.node, { silent: true });
      }
    }
  } else if (!h.drawer) {
    closeDrawer({ silent: true });
  }
}

function initSearch() {
  const qwrap = $('.qsearch-wrap'), qin = $('#quick-q'), qdrop = $('#quick-res'), qempty = $('#quick-empty');
  let hits = [], idx = -1;

  const setIdx = (n) => {
    idx = n;
    const opts = $$('.qitem', qdrop);
    opts.forEach((b, i) => {
      const on = i === n;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-selected', String(on));
      if (on) {
        qin.setAttribute('aria-activedescendant', b.id);
        b.scrollIntoView({ block: 'nearest' });
      }
    });
    if (n < 0 || !opts.length) qin.removeAttribute('aria-activedescendant');
  };
  const close = () => {
    qdrop.hidden = true;
    if (qempty) qempty.hidden = true;
    qin.setAttribute('aria-expanded', 'false');
    qin.removeAttribute('aria-activedescendant');
    idx = -1;
  };
  const pick = (e) => { close(); qin.value = ''; qwrap.classList.remove('has-val'); openEntity(e.id); };

  const renderDrop = () => {
    const raw = qin.value.trim(), q = raw.toLowerCase();
    qwrap.classList.toggle('has-val', raw.length > 0);
    if (!q) { hits = []; close(); return; }
    hits = D.entities
      .filter((e) => TEXT.get(e.id).includes(q))
      .sort((a, b) => {
        const at = displayTitle(a).toLowerCase(), bt = displayTitle(b).toLowerCase();
        const as = (a.id.toLowerCase() === q ? 0 : at.startsWith(q) ? 1 : at.includes(q) ? 2 : 3);
        const bs = (b.id.toLowerCase() === q ? 0 : bt.startsWith(q) ? 1 : bt.includes(q) ? 2 : 3);
        return as - bs || at.length - bt.length;
      })
      .slice(0, 14);
    qdrop.innerHTML = '';
    if (!hits.length) {
      qdrop.hidden = true;
      if (qempty) {
        qempty.textContent = `No matches for “${raw}”`;
        qempty.hidden = false;
      }
      setIdx(-1);
    } else {
      if (qempty) qempty.hidden = true;
      hits.forEach((h, i) => {
        qdrop.append(el('button', {
          type: 'button', class: 'qitem', role: 'option', id: `qopt-${i}`, 'aria-selected': String(i === 0),
          onclick: () => pick(h),
        }, el('span', { text: displayTitle(h) }), el('span', { class: 'qk', text: kindLabel(h.kind) })));
      });
      qdrop.hidden = false;
      setIdx(0);
    }
    qin.setAttribute('aria-expanded', String(hits.length > 0));
  };

  qin.addEventListener('input', renderDrop);
  qin.addEventListener('focus', () => { if (qin.value.trim()) renderDrop(); });
  qin.addEventListener('keydown', (ev) => {
    if (ev.key === 'ArrowDown' && hits.length) { ev.preventDefault(); setIdx((idx + 1) % hits.length); }
    else if (ev.key === 'ArrowUp' && hits.length) { ev.preventDefault(); setIdx((idx - 1 + hits.length) % hits.length); }
    else if (ev.key === 'Enter' && !qdrop.hidden && hits.length) { ev.preventDefault(); pick(hits[Math.max(0, idx)]); }
    else if (ev.key === 'Escape') { ev.preventDefault(); close(); qin.blur(); }
  });
  document.addEventListener('click', (ev) => { if (!ev.target.closest('.qsearch-wrap')) close(); });
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') { close(); closeDrawer(); return; }
    if (ev.key === '/' && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
      const ae = document.activeElement;
      if (CA.state.drawerId || document.querySelector('dialog[open]')) return;
      if (ae && (/^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName) || ae.isContentEditable)) return;
      ev.preventDefault();
      qin.focus();
      qin.select();
    }
  });
}

function initTheme() {
  const btn = $('#btn-theme');
  const order = ['system', 'light', 'dark'];
  const labels = { system: ['Auto', 'Theme: Auto (follows system)'], light: ['Light', 'Theme: Light'], dark: ['Dark', 'Theme: Dark'] };
  const readStored = () => {
    try { const v = localStorage.getItem('ca-theme'); return order.includes(v) ? v : 'system'; } catch { return 'system'; }
  };
  const writeStored = (v) => {
    try { if (v === 'system') localStorage.removeItem('ca-theme'); else localStorage.setItem('ca-theme', v); } catch { /* ignore */ }
  };
  let cur = readStored();
  const apply = (mode) => {
    cur = mode;
    if (mode === 'light' || mode === 'dark') document.documentElement.setAttribute('data-theme', mode);
    else document.documentElement.removeAttribute('data-theme');
    const [txt, aria] = labels[mode] || labels.system;
    btn.textContent = txt;
    btn.setAttribute('aria-label', aria);
  };
  apply(cur);
  btn.addEventListener('click', () => {
    const next = order[(order.indexOf(cur) + 1) % order.length];
    writeStored(next);
    apply(next);
  });
}

CA.showMode = showMode;
CA.openDrawer = openDrawer;
CA.closeDrawer = closeDrawer;
CA.openEntity = openEntity;
CA.openInReader = openInReader;
CA.syncUrl = syncUrl;
window.CA = CA;

window.__CA_BOOT__ = function boot() {
  const metaParts = [plural(D.entities.length, 'entry', 'entries'), plural(D.relations.length, 'relation')];
  if (D.eras && D.eras.length) {
    const yrs = D.eras.map((e) => e.year).sort((a, b) => a - b);
    metaParts.push(`${D.eras.length} eras (${yrs[0]}–${yrs[yrs.length - 1]})`);
  }
  $('#intro-meta').textContent = metaParts.join(' · ');

  // Collect active workspace modes (views + plugins)
  const viewOrder = ['stratified_atlas', 'dominator_map', 'domain_map', 'multi_dimension', 'argumentative_loom', 'bifocal_studio', 'outline'];
  const activeSet = new Set(D.capabilities.activated_views || []);
  const modes = [];

  for (const vid of viewOrder) {
    if (activeSet.has(vid) && CA.views[vid]) {
      const built = CA.views[vid]();
      if (built) modes.push(built);
    }
  }
  for (const plugin of CA.plugins) {
    const pm = plugin();
    if (Array.isArray(pm)) modes.push(...pm);
    else if (pm) modes.push(pm);
  }
  if (CA.views.archive) modes.push(CA.views.archive());

  if ((D.corpus.plugins || []).includes('cognitive')) {
    // Order: Manual, Atlas, Dominator Map, Axioms Loom, Outline, My leverage, Archive
    for (const pid of ['cog_atlas', 'bifocal_studio']) {
      const idx = modes.findIndex((m) => m.id === pid);
      if (idx > 0) modes.unshift(...modes.splice(idx, 1));
    }
  }
  if ((D.corpus.plugins || []).includes('epistemic_verifier')) {
    for (const pid of ['ev_stage_a', 'ev_real_pairs']) {
      const idx = modes.findIndex((m) => m.id === pid);
      if (idx > 0) modes.unshift(...modes.splice(idx, 1));
    }
  }

  CA.modes = modes;
  const nav = $('#modes');
  const stage = $('#stage');
  for (const m of modes) {
    nav.append(el('button', {
      type: 'button', role: 'tab', class: 'mode-tab', id: 'mode-' + m.id, 'data-tab': m.id,
      'aria-controls': 'panel-' + m.id, 'aria-selected': 'false', tabindex: '-1',
      onclick: () => showMode(m.id, { push: true }),
    }, m.label));
    m.panel.id = 'panel-' + m.id;
    m.panel.setAttribute('role', 'tabpanel');
    m.panel.setAttribute('aria-labelledby', 'mode-' + m.id);
    m.panel.hidden = true;
    stage.append(m.panel);
  }
  CA.wireTablist(nav, () => modes.map((m) => m.id), () => CA.state.mode, (id) => showMode(id, { push: true }));

  $('#brand-home').addEventListener('click', () => { if (modes[0]) showMode(modes[0].id, { push: true }); });
  $('#drawer-backdrop').addEventListener('click', () => closeDrawer());

  initSearch();
  initTheme();
  if (modes[0]) showMode(modes[0].id, { silent: true });

  applyHashState();
  window.addEventListener('popstate', applyHashState);
  let resizeRaf = 0;
  window.addEventListener('resize', () => {
    if (resizeRaf) return;
    resizeRaf = requestAnimationFrame(() => {
      resizeRaf = 0;
      const active = CA.modes.find((m) => m.id === CA.state.mode);
      if (active && active.onShow) active.onShow();
    });
  });
};
})();
