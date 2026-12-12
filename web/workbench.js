/* Conceptual Atlas — Local Workbench Layer (loaded only by run.py, never in static exports)
 * - interest-profile: formalised vendor/tv Sandbox/Live atomic 6-op editing (rename, move, draw, unlink, addNode, addDomain)
 * - theory packs: editor + git authoring workflow with live-reload + validation errors + structural compiler lints
 * - read-only corpora: live reload + export
 */
(() => {
'use strict';
const WB_BOOT = window.__CA_WORKBENCH__;
if (!WB_BOOT) return;
const CA = window.CA;
const { D, OUT, IN, $, el, ent, displayTitle } = CA;
const SLUG = WB_BOOT.slug;
const WB = WB_BOOT.workbench;
const CORPORA = WB_BOOT.corpora || [];
const uid = () => 'c' + Math.random().toString(36).slice(2, 9) + Date.now().toString(36).slice(-4);
const TOAST_KEY = 'ca-wb-toast';

const api = {
  async get(path) {
    try {
      const r = await fetch(path, { cache: 'no-store' });
      const data = await r.json().catch(() => ({}));
      if (!r.ok) return { error: data.error || `Request failed (${r.status})` };
      return data;
    } catch (err) {
      return { error: `Network error: ${err.message || err}` };
    }
  },
  async post(path, body) {
    try {
      const r = await fetch(path, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CA': '1' },
        body: JSON.stringify(body || {}),
      });
      const data = await r.json().catch(() => ({}));
      if (!r.ok) return { error: data.error || `Request failed (${r.status})` };
      return data;
    } catch (err) {
      return { error: `Network error: ${err.message || err}` };
    }
  },
};

function stashToast(msg) {
  if (!msg) return;
  try { sessionStorage.setItem(TOAST_KEY, msg); } catch { /* ignore */ }
}

function flushStashedToast() {
  try {
    const msg = sessionStorage.getItem(TOAST_KEY);
    if (msg) {
      sessionStorage.removeItem(TOAST_KEY);
      notify(msg);
    }
  } catch { /* ignore */ }
}

function notify(msg) {
  if (!msg) return;
  let t = $('#wb-toast');
  if (!t) {
    t = el('div', { id: 'wb-toast', class: 'wb-toast', role: 'status', 'aria-live': 'polite' });
    document.body.append(t);
  }
  t.textContent = msg;
  t.hidden = false;
  clearTimeout(t._tm);
  t._tm = setTimeout(() => { t.hidden = true; }, 5200);
}

function stripDrawerHash() {
  const raw = location.hash.slice(1);
  if (!raw) return;
  if (!raw.includes('=')) {
    history.replaceState(null, '', location.pathname + location.search);
    return;
  }
  const p = new URLSearchParams(raw);
  p.delete('drawer');
  const next = p.toString();
  history.replaceState(null, '', location.pathname + location.search + (next ? '#' + next : ''));
}

async function runAction(action, body, btnEl) {
  if (btnEl) { btnEl.disabled = true; btnEl.dataset.origLabel = btnEl.textContent; btnEl.textContent = 'Working…'; }
  const res = await api.post(`/api/corpus/${SLUG}/${action}`, body || {});
  if (btnEl) { btnEl.disabled = false; if (btnEl.dataset.origLabel) btnEl.textContent = btnEl.dataset.origLabel; }
  if (res.error) { notify(res.error); return res; }
  if (res.outcome === 'stands-on') {
    const ok = confirm(`Other staged changes depend on this one (${(res.detail || []).length} change(s)). Take them all back?`);
    if (ok) return runAction(action, Object.assign({}, body, { confirm: true }), btnEl);
    return res;
  }
  const msg = res.message || (res.outcome === 'accepted' ? 'Accepted changes and wrote files.' : (res.outcome === 'undo-done' ? 'Restored files from backup.' : ''));
  if (action === 'export') {
    if (msg) notify(msg);
    return res;
  }
  if (msg) stashToast(msg);
  stripDrawerHash();
  location.reload();
  return res;
}

function openDiffModal(preview) {
  let dlg = $('#wb-diff-dlg');
  if (dlg) dlg.remove();
  const diffs = preview.diffs || {};
  const blocks = Object.entries(diffs).map(([name, text]) =>
    el('details', { open: true, class: 'wb-diff-block' },
      el('summary', { text: name }),
      el('pre', { class: 'wb-diff' }, ...(text || '').split('\n').map((ln) =>
        el('div', { class: ln.startsWith('+') && !ln.startsWith('+++') ? 'add' : (ln.startsWith('-') && !ln.startsWith('---') ? 'del' : (ln.startsWith('@@') ? 'hunk' : '')) }, ln || ' ')))));

  const acceptBtn = el('button', {
    type: 'button', class: 'pill-btn', 'aria-pressed': 'true',
    onclick: async () => {
      acceptBtn.disabled = true;
      acceptBtn.textContent = 'Writing…';
      dlg.close();
      await runAction('accept', { stamp: preview.stamp });
    },
  }, 'Accept & Write Files');

  dlg = el('dialog', { id: 'wb-diff-dlg', class: 'wb-dlg' },
    el('h3', { style: { margin: '0 0 .5rem' }, text: `Preview & Accept Changed Copy ${preview.cid || ''}` }),
    preview.version ? el('p', { class: 'cap', text: `Version → ${preview.version} (${preview.date || ''})` }) : null,
    el('div', { class: 'wb-diff-list' }, ...(blocks.length ? blocks : [el('p', { text: 'No file changes.' })])),
    el('div', { class: 'chips', style: { marginTop: '1rem', justifyContent: 'flex-end' } },
      el('button', { type: 'button', class: 'chipb', onclick: () => dlg.close() }, 'Cancel'),
      acceptBtn));
  document.body.append(dlg);
  dlg.showModal();
}

// 1. Inject inline Workbench edit controls into Inspector Drawer (interests.yaml: all 6 vendor/tv ops)
CA.drawerEnhancers.push((e) => {
  if (!WB.editable || WB.adapter !== 'tv_interests') return null;
  const box = el('div', { class: 'd-sec wb-edit-box' }, el('h3', { text: 'Edit (in changed copy)' }));

  // Op 1: Rename
  const nameInp = el('input', { type: 'text', value: e.title, 'aria-label': 'New title' });
  const renBtn = el('button', {
    type: 'button', class: 'chipb',
    onclick: () => {
      const v = nameInp.value.trim();
      if (!v || v === e.title) return;
      runAction('change', { id: uid(), kind: 'rename', entry: e.id, name: v }, renBtn);
    },
  }, 'Rename');
  box.append(el('div', { class: 'wb-row' }, nameInp, renBtn));

  // Op 2: Move (nodes only)
  const domains = D.entities.filter((x) => x.kind === 'domain');
  if (e.kind === 'node') {
    const domSel = el('select', { 'aria-label': 'Move to domain' },
      ...domains.map((dm) => el('option', { value: dm.id, selected: dm.id === e.parent }, `${dm.code}: ${dm.title}`)));
    const mvBtn = el('button', {
      type: 'button', class: 'chipb',
      onclick: () => { if (domSel.value !== e.parent) runAction('change', { id: uid(), kind: 'move', entry: e.id, to: domSel.value }, mvBtn); },
    }, 'Move');
    box.append(el('div', { class: 'wb-row' }, domSel, mvBtn));
  }

  // Op 3: Add Node (domains only)
  if (e.kind === 'domain') {
    const nodeInp = el('input', { type: 'text', placeholder: 'New node title in this domain…', 'aria-label': 'New node title' });
    const addNodeBtn = el('button', {
      type: 'button', class: 'chipb',
      onclick: () => {
        const name = nodeInp.value.trim();
        if (!name) return;
        runAction('change', { id: uid(), kind: 'addNode', entry: '+' + uid(), to: e.id, name }, addNodeBtn);
      },
    }, '+ Add node');
    box.append(el('div', { class: 'wb-row' }, nodeInp, addNodeBtn));
  }

  // Op 4: Draw see_also
  const tgtSel = el('select', { 'aria-label': 'Draw see_also to' },
    el('option', { value: '' }, 'Draw see_also line to…'),
    ...D.entities.filter((x) => x.id !== e.id).map((x) => el('option', { value: x.id }, displayTitle(x))));
  const drawBtn = el('button', {
    type: 'button', class: 'chipb',
    onclick: () => { if (tgtSel.value) runAction('change', { id: uid(), kind: 'draw', entry: e.id, to: tgtSel.value }, drawBtn); },
  }, 'Draw line');
  box.append(el('div', { class: 'wb-row' }, tgtSel, drawBtn));

  // Op 5: Unlink existing see_also lines
  const seeLines = [
    ...(OUT.get(e.id) || []).filter((r) => r.rel === 'see_also').map((r) => ({ from: r.from, to: r.to, label: `→ ${displayTitle(ent(r.to))}` })),
    ...(IN.get(e.id) || []).filter((r) => r.rel === 'see_also').map((r) => ({ from: r.from, to: r.to, label: `← ${displayTitle(ent(r.from))}` })),
  ];
  if (seeLines.length) {
    box.append(
      el('div', { class: 'cap', style: { marginTop: '.6rem', fontWeight: '600' }, text: `Remove see_also line (${seeLines.length})` }),
      el('div', { class: 'chips', style: { marginTop: '.28rem' } }, ...seeLines.map((ln) => {
        const uBtn = el('button', {
          type: 'button', class: 'chipb',
          title: `Unlink ${ln.from} → ${ln.to}`,
          onclick: () => runAction('change', { id: uid(), kind: 'unlink', entry: ln.from, to: ln.to }, uBtn),
        }, `× ${ln.label}`);
        return uBtn;
      })),
    );
  }

  return box;
});

// 2. Mount Workbench bar + Alerts + Lint panel (Theory Packs) or Changed-Copy tray (Interests)
const origBoot = window.__CA_BOOT__;
window.__CA_BOOT__ = function wbBoot() {
  origBoot();
  flushStashedToast();

  const switcher = el('select', {
    'aria-label': 'Switch corpus', class: 'wb-select',
    onchange: (ev) => { location.href = `/c/${ev.target.value}`; },
  }, ...CORPORA.map((c) => el('option', { value: c.id, selected: c.id === SLUG }, `${c.title} [${c.visibility === 'public' ? 'Public' : 'Private'}]`)));

  const exportBtn = el('button', {
    type: 'button', class: 'chipb',
    onclick: () => runAction('export', {}, exportBtn),
  }, `Export ${WB.visibility === 'public' ? 'Public' : 'Private'} HTML`);

  const reloadBtn = (WB.adapter === 'theory_editor_git' || WB.adapter === 'epistemic_verifier_ro')
    ? el('button', { type: 'button', class: 'chipb', onclick: () => { stashToast('Recompiled from disk.'); location.reload(); } }, 'Recompile from Disk')
    : (WB.adapter === 'read_only'
      ? el('button', { type: 'button', class: 'chipb', onclick: () => runAction('reload', {}, reloadBtn) }, 'Reload from Disk')
      : null);

  const bar = el('div', { class: 'wb-bar' },
    el('div', { class: 'wb-bar-left' },
      el('span', { class: 'tag core', text: 'WORKBENCH' }),
      switcher,
      WB.adapter === 'tv_interests' ? el('span', { class: `tag ${WB.mode === 'live' ? 'anom' : 'ev'}`, text: WB.mode === 'live' ? 'LIVE FILES' : 'SANDBOX COPY' }) : null,
      WB.adapter === 'tv_interests' ? el('button', {
        type: 'button', class: 'chipb',
        onclick: () => {
          const next = WB.mode === 'live' ? 'sandbox' : 'live';
          if (next === 'live' && !confirm('Switch to your LIVE ~/kb/profile/interests.yaml files? Nothing is written until you preview and accept.')) return;
          runAction('mode', { mode: next });
        },
      }, WB.mode === 'live' ? 'Back to Sandbox' : 'Open Live Files…') : null,
      WB.adapter === 'tv_interests' && WB.mode === 'sandbox' ? el('button', {
        type: 'button', class: 'chipb',
        onclick: () => { if (confirm('Reset Sandbox to fresh copies of live interests.yaml & companion? Any unaccepted sandbox edits will be lost.')) runAction('reset-sandbox', {}); },
      }, 'Reset Sandbox') : null,
      WB.adapter === 'theory_editor_git' ? el('span', { class: 'cap', text: 'Author in editor + git' }) : null),
    el('div', { class: 'wb-bar-right' }, reloadBtn, exportBtn));

  const topbar = $('.topbar');
  topbar.parentElement.insertBefore(bar, topbar);

  // Surface critical Workbench errors, warnings, held/unreadable states, and undone notices
  const alertAnchor = topbar;
  const insertAlert = (node) => alertAnchor.parentElement.insertBefore(node, alertAnchor);

  if (WB.error || WB.held || WB.unreadable) {
    const msg = WB.error || (WB.held ? 'An accept operation is currently held.' : 'Profile file is currently unreadable.');
    insertAlert(el('div', { class: 'wb-alert is-err', role: 'alert' },
      el('span', {}, el('strong', { text: 'Workbench notice: ' }), msg)));
  }
  if (WB.errors && WB.errors.length) {
    insertAlert(el('div', { class: 'wb-alert is-err', role: 'alert' },
      el('div', {},
        el('strong', { text: `IR Validation Errors (${WB.errors.length}) — export blocked until resolved:` }),
        el('ul', { style: { margin: '.35rem 0 0', paddingLeft: '1.2rem' } }, ...WB.errors.map((err) => el('li', { text: err }))))));
  }
  if (WB.warnings && WB.warnings.length) {
    insertAlert(el('div', { class: 'wb-alert is-warn', role: 'status' },
      el('span', {}, el('strong', { text: 'Warnings: ' }), WB.warnings.map((w) => (typeof w === 'string' ? w : (w.message || JSON.stringify(w)))).join(' · '))));
  }
  if (WB.undone && WB.undone.length) {
    const cids = WB.undone.map((u) => u.cid).filter(Boolean);
    const dismBtn = el('button', {
      type: 'button', class: 'chipb',
      onclick: () => runAction('dismiss-undone', { cids: cids.length ? cids : null }, dismBtn),
    }, 'Dismiss');
    insertAlert(el('div', { class: 'wb-alert is-warn', role: 'status' },
      el('span', {}, el('strong', { text: 'Previously accepted edits overwritten outside Workbench: ' }), WB.undone.map((u) => u.text || u.cid || String(u)).join('; ')),
      dismBtn));
  }

  // Theory Pack authoring diagnostics (compiler lints — never shown in static exports)
  if (WB.adapter === 'theory_editor_git') {
    const lints = WB.lints || [];
    const warns = lints.filter((l) => l.severity === 'warn');
    const infos = lints.filter((l) => l.severity !== 'warn');
    const byCode = new Map();
    for (const l of lints) {
      if (!byCode.has(l.code)) byCode.set(l.code, []);
      byCode.get(l.code).push(l);
    }
    const det = el('details', { class: 'wb-tray', open: warns.length > 0 },
      el('summary', { class: 'wb-tray-head' },
        el('strong', { text: `Authoring Lints · ${warns.length} warnings, ${infos.length} advisories (editor + git workflow)` }),
        el('span', { class: 'cap', text: WB.source_path || '' })));
    for (const [code, items] of byCode) {
      det.append(el('details', { class: 'wb-diff-block' },
        el('summary', { text: `${code} (${items.length})` }),
        el('ul', { class: 'wb-chlist', style: { marginTop: '.4rem' } }, ...items.map((it) =>
          el('li', { class: it.severity === 'warn' ? 'is-bad' : '' },
            el('span', { text: it.message }),
            it.entity ? el('button', { type: 'button', class: 'chipb', onclick: () => CA.openDrawer(it.entity) }, it.entity) : null)))));
    }
    $('#stage').after(det);
  }

  // Changed-copy tray at bottom of stage (interests.yaml) — includes Op 6: + Add Domain
  if (WB.editable && WB.adapter === 'tv_interests') {
    const cp = WB.copy;
    const chs = (cp && cp.changes) || [];
    const domNameInp = el('input', { type: 'text', placeholder: 'New domain title…', 'aria-label': 'New domain title' });
    const domPrefInp = el('input', { type: 'text', placeholder: 'Uppercase prefix (e.g. BIO)', 'aria-label': 'New domain uppercase prefix', style: { maxInlineSize: '13rem', fontFamily: 'var(--mono)' } });
    const addDomBtn = el('button', {
      type: 'button', class: 'chipb',
      onclick: () => {
        const name = domNameInp.value.trim();
        const pref = domPrefInp.value.trim().toUpperCase();
        if (!name || !/^[A-Z]+$/.test(pref) || pref === 'TL') {
          notify('Provide a domain title and an uppercase letter prefix (e.g. BIO, not TL).');
          return;
        }
        runAction('change', { id: uid(), kind: 'addDomain', entry: '+' + uid(), to: pref, name }, addDomBtn);
      },
    }, '+ Add domain');

    const prevBtn = chs.length ? el('button', {
      type: 'button', class: 'pill-btn', 'aria-pressed': 'true',
      onclick: async () => {
        prevBtn.disabled = true;
        const p = await api.get(`/api/corpus/${SLUG}/preview`);
        prevBtn.disabled = false;
        if (p.error) { notify(p.error); return; }
        if (p.outcome !== 'none') { notify(p.message || p.outcome); return; }
        openDiffModal(p);
      },
    }, 'Preview Diff & Accept…') : null;

    const tray = el('section', { class: 'wb-tray', 'aria-label': 'Changed copy' },
      el('div', { class: 'wb-tray-head' },
        el('strong', { text: chs.length ? `Changed Copy #${cp.cid} · ${chs.length} pending change(s) (original files untouched)` : 'Changed Copy · No pending edits (click any node → Edit in drawer)' }),
        el('div', { class: 'chips' },
          prevBtn,
          chs.length ? el('button', {
            type: 'button', class: 'pill-btn danger',
            onclick: () => { if (confirm('Throw away all staged changes?')) runAction('throw-away', {}); },
          }, 'Throw away') : null,
          WB.undo ? el('button', {
            type: 'button', class: 'chipb',
            onclick: () => { if (confirm(`Undo last accept (copy ${WB.undo.cid}) from backup?`)) runAction('undo-accept', { folder: WB.undo.folder }); },
          }, `Undo last accept (copy ${WB.undo.cid})`) : null)));

    if (chs.length) {
      tray.append(el('ol', { class: 'wb-chlist' }, ...chs.map((c) =>
        el('li', { class: c.bad ? 'is-bad' : '' },
          el('span', { text: c.text + (c.bad ? ' (no longer applies)' : '') }),
          el('button', { type: 'button', class: 'chipb', onclick: () => runAction('take-back', { cid: c.id }) }, 'Take back')))));
    }

    tray.append(el('details', { class: 'wb-inline-add' },
      el('summary', { class: 'cap', style: { fontWeight: '600' }, text: '+ Add new domain to changed copy' }),
      el('div', { class: 'wb-row' }, domNameInp, domPrefInp, addDomBtn)));

    $('#stage').after(tray);
  }
};
})();
