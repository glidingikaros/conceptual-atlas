/* Conceptual Atlas — Local Workbench Layer (loaded only by run.py, never in static exports)
 * - interest-profile: formalised vendor/tv Sandbox/Live changed-copy editing
 * - theory packs: editor + git authoring workflow with live-reload + structural compiler lints
 */
(() => {
'use strict';
const WB_BOOT = window.__CA_WORKBENCH__;
if (!WB_BOOT) return;
const CA = window.CA;
const { D, $, el, displayTitle } = CA;
const SLUG = WB_BOOT.slug;
const WB = WB_BOOT.workbench;
const CORPORA = WB_BOOT.corpora || [];
const uid = () => 'c' + Math.random().toString(36).slice(2, 9) + Date.now().toString(36).slice(-4);

const api = {
  async get(path) {
    const r = await fetch(path, { cache: 'no-store' });
    return r.json();
  },
  async post(path, body) {
    const r = await fetch(path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CA': '1' },
      body: JSON.stringify(body || {}),
    });
    return r.json();
  },
};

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
  t._tm = setTimeout(() => { t.hidden = true; }, 4800);
}

async function runAction(action, body) {
  const res = await api.post(`/api/corpus/${SLUG}/${action}`, body || {});
  if (res.error) { notify(res.error); return res; }
  if (res.outcome === 'stands-on') {
    const ok = confirm(`Other staged changes depend on this one (${(res.detail || []).length} change(s)). Take them all back?`);
    if (ok) return runAction(action, Object.assign({}, body, { confirm: true }));
    return res;
  }
  if (res.message) notify(res.message);
  if (action !== 'export') location.reload();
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

  dlg = el('dialog', { id: 'wb-diff-dlg', class: 'wb-dlg' },
    el('h3', { style: { margin: '0 0 .5rem' }, text: `Preview & Accept Changed Copy ${preview.cid || ''}` }),
    preview.version ? el('p', { class: 'cap', text: `Version → ${preview.version} (${preview.date || ''})` }) : null,
    el('div', { class: 'wb-diff-list' }, ...(blocks.length ? blocks : [el('p', { text: 'No file changes.' })])),
    el('div', { class: 'chips', style: { marginTop: '1rem', justifyContent: 'flex-end' } },
      el('button', { type: 'button', class: 'chipb', onclick: () => dlg.close() }, 'Cancel'),
      el('button', {
        type: 'button', class: 'pill-btn', 'aria-pressed': 'true',
        onclick: async () => {
          dlg.close();
          await runAction('accept', { stamp: preview.stamp });
        },
      }, 'Accept & Write Files')));
  document.body.append(dlg);
  dlg.showModal();
}

// 1. Inject inline Workbench edit controls into Inspector Drawer (interests.yaml only)
CA.drawerEnhancers.push((e) => {
  if (!WB.editable || WB.adapter !== 'tv_interests') return null;
  const box = el('div', { class: 'd-sec wb-edit-box' }, el('h3', { text: 'Edit (in changed copy)' }));

  const nameInp = el('input', { type: 'text', value: e.title, 'aria-label': 'New title' });
  box.append(el('div', { class: 'wb-row' }, nameInp, el('button', {
    type: 'button', class: 'chipb',
    onclick: () => {
      const v = nameInp.value.trim();
      if (!v || v === e.title) return;
      runAction('change', { id: uid(), kind: 'rename', entry: e.id, name: v });
    },
  }, 'Rename')));

  const domains = D.entities.filter((x) => x.kind === 'domain');
  if (e.kind === 'node') {
    const domSel = el('select', { 'aria-label': 'Move to domain' },
      ...domains.map((dm) => el('option', { value: dm.id, selected: dm.id === e.parent }, `${dm.code}: ${dm.title}`)));
    box.append(el('div', { class: 'wb-row' }, domSel, el('button', {
      type: 'button', class: 'chipb',
      onclick: () => { if (domSel.value !== e.parent) runAction('change', { id: uid(), kind: 'move', entry: e.id, to: domSel.value }); },
    }, 'Move')));
  }
  const tgtSel = el('select', { 'aria-label': 'Draw see_also to' },
    el('option', { value: '' }, 'Draw see_also line to…'),
    ...D.entities.filter((x) => x.id !== e.id).map((x) => el('option', { value: x.id }, displayTitle(x))));
  box.append(el('div', { class: 'wb-row' }, tgtSel, el('button', {
    type: 'button', class: 'chipb',
    onclick: () => { if (tgtSel.value) runAction('change', { id: uid(), kind: 'draw', entry: e.id, to: tgtSel.value }); },
  }, 'Draw line')));
  return box;
});

// 2. Mount Workbench bar + Lint panel (Theory Packs) or Changed-Copy tray (Interests)
const origBoot = window.__CA_BOOT__;
window.__CA_BOOT__ = function wbBoot() {
  origBoot();

  const switcher = el('select', {
    'aria-label': 'Switch corpus', class: 'wb-select',
    onchange: (ev) => { location.href = `/c/${ev.target.value}`; },
  }, ...CORPORA.map((c) => el('option', { value: c.id, selected: c.id === SLUG }, `${c.title} [${c.visibility === 'public' ? 'Public' : 'Private'}]`)));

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
        type: 'button', class: 'chipb', onclick: () => runAction('reset-sandbox', {}),
      }, 'Reset Sandbox') : null,
      WB.adapter === 'theory_editor_git' ? el('span', { class: 'cap', text: 'Author in editor + git' }) : null),
    el('div', { class: 'wb-bar-right' },
      WB.adapter === 'theory_editor_git' ? el('button', { type: 'button', class: 'chipb', onclick: () => location.reload() }, 'Recompile from Disk') : null,
      el('button', { type: 'button', class: 'chipb', onclick: () => runAction('export', {}) }, `Export ${WB.visibility === 'public' ? 'Public' : 'Private'} HTML`)));

  const topbar = $('.topbar');
  topbar.parentElement.insertBefore(bar, topbar);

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
    const det = el('details', { class: 'wb-tray', open: false },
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

  // Changed-copy tray at bottom of stage (interests.yaml)
  if (WB.editable && WB.adapter === 'tv_interests') {
    const cp = WB.copy;
    const chs = (cp && cp.changes) || [];
    const tray = el('section', { class: 'wb-tray', 'aria-label': 'Changed copy' },
      el('div', { class: 'wb-tray-head' },
        el('strong', { text: chs.length ? `Changed Copy #${cp.cid} · ${chs.length} pending change(s) (original files untouched)` : 'Changed Copy · No pending edits (click any node → Edit in drawer)' }),
        el('div', { class: 'chips' },
          chs.length ? el('button', {
            type: 'button', class: 'pill-btn', 'aria-pressed': 'true',
            onclick: async () => {
              const p = await api.get(`/api/corpus/${SLUG}/preview`);
              if (p.outcome !== 'none') { notify(p.message || p.outcome); return; }
              openDiffModal(p);
            },
          }, 'Preview Diff & Accept…') : null,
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
    $('#stage').after(tray);
  }
};
})();
