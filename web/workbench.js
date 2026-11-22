/* Conceptual Atlas Phase 2 — Live Bifocal Workbench Layer (loaded only by run.py, never in static exports) */
(() => {
'use strict';
const WB_BOOT = window.__CA_WORKBENCH__;
if (!WB_BOOT) return;
const CA = window.CA;
const { D, E, OUT, $, el, displayTitle } = CA;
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
          const payload = WB.adapter === 'tv_interests' ? { stamp: preview.stamp } : { fingerprint: preview.fingerprint };
          await runAction('accept', payload);
        },
      }, 'Accept & Write Files')));
  document.body.append(dlg);
  dlg.showModal();
}

function openAddEntityModal() {
  let dlg = $('#wb-add-dlg');
  if (dlg) dlg.remove();
  const idInp = el('input', { type: 'text', placeholder: 'e.g. t-sublimation', required: true });
  const titleInp = el('input', { type: 'text', placeholder: 'Title of claim / concept', required: true });
  const subInp = el('input', { type: 'text', placeholder: 'Short one-line subtitle' });
  const citeInp = el('input', { type: 'text', placeholder: 'Primary citation (optional)' });
  const yrInp = el('input', { type: 'number', placeholder: 'Year (e.g. 1915)' });
  const proseInp = el('textarea', { rows: '3', placeholder: 'Prose passage anchored to this entity…' });
  const roleSel = el('select', {}, ...(WB.role_vocab || ['thesis']).map((r) => el('option', { value: r, selected: r === 'thesis' }, r)));
  const subSel = el('select', {}, el('option', { value: '' }, '(no subtheory)'),
    ...D.entities.filter((e) => e.kind === 'subtheory').map((s) => el('option', { value: s.id }, s.title)));
  const colSel = el('select', {}, el('option', { value: '' }, '(not in Loom)'),
    ...(D.loom_columns || []).map((c) => el('option', { value: c.id }, c.title)));
  const chSel = el('select', {}, ...(WB.chapters || []).map((c) => el('option', { value: c }, c)));

  dlg = el('dialog', { id: 'wb-add-dlg', class: 'wb-dlg' },
    el('h3', { style: { margin: '0 0 .65rem' }, text: 'Add entity (staged in changed copy)' }),
    el('div', { class: 'wb-form-grid' },
      el('label', {}, 'ID (slug)', idInp),
      el('label', {}, 'Title', titleInp),
      el('label', {}, 'Subtitle', subInp),
      el('label', {}, 'Role', roleSel),
      el('label', {}, 'Subtheory', subSel),
      el('label', {}, 'Loom column', colSel),
      el('label', {}, 'Year introduced', yrInp),
      el('label', {}, 'Chapter file', chSel),
      el('label', { style: { gridColumn: '1 / -1' } }, 'Citation', citeInp),
      el('label', { style: { gridColumn: '1 / -1' } }, 'Passage', proseInp)),
    el('div', { class: 'chips', style: { marginTop: '1rem', justifyContent: 'flex-end' } },
      el('button', { type: 'button', class: 'chipb', onclick: () => dlg.close() }, 'Cancel'),
      el('button', {
        type: 'button', class: 'pill-btn', 'aria-pressed': 'true',
        onclick: async () => {
          if (!idInp.value.trim() || !titleInp.value.trim()) return;
          dlg.close();
          await runAction('change', {
            id: uid(), kind: 'add_entity', entry: idInp.value.trim(), title: titleInp.value.trim(),
            subtitle: subInp.value.trim(), role: roleSel.value, subtheory: subSel.value || null,
            loom_col: colSel.value || null, introduced: yrInp.value ? parseInt(yrInp.value, 10) : null,
            chapter: chSel.value || null, citation: citeInp.value.trim(), prose: proseInp.value.trim(),
          });
        },
      }, 'Stage Entity')));
  document.body.append(dlg);
  dlg.showModal();
}

// 1. Inject inline Workbench edit controls into Inspector Drawer
CA.drawerEnhancers.push((e) => {
  if (!WB.editable) return null;
  const box = el('div', { class: 'd-sec wb-edit-box' }, el('h3', { text: 'Edit (in changed copy)' }));

  // Rename (works for both interests and theory packs)
  const nameInp = el('input', { type: 'text', value: e.title, 'aria-label': 'New title' });
  box.append(el('div', { class: 'wb-row' }, nameInp, el('button', {
    type: 'button', class: 'chipb',
    onclick: () => {
      const v = nameInp.value.trim();
      if (!v || v === e.title) return;
      if (WB.adapter === 'tv_interests') runAction('change', { id: uid(), kind: 'rename', entry: e.id, name: v });
      else runAction('change', { id: uid(), kind: 'rename', entry: e.id, title: v });
    },
  }, 'Rename')));

  if (WB.adapter === 'tv_interests') {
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
  } else if (WB.adapter === 'theory_pack') {
    const roleSel = el('select', { 'aria-label': 'Epistemic role' },
      ...(WB.role_vocab || []).map((r) => el('option', { value: r, selected: r === e.epistemic_role }, r)));
    box.append(el('div', { class: 'wb-row' }, roleSel, el('button', {
      type: 'button', class: 'chipb',
      onclick: () => runAction('change', { id: uid(), kind: 'set_role', entry: e.id, role: roleSel.value }),
    }, 'Set role')));

    const relSel = el('select', { 'aria-label': 'Relation type' },
      ...['presupposes', 'derives', 'explains', 'evidenced_by', 'challenges', 'rebuts', 'revises', 'supersedes', 'see_also']
        .map((r) => el('option', { value: r }, r)));
    const tgtSel = el('select', { 'aria-label': 'Target entity' },
      el('option', { value: '' }, 'Target entity…'),
      ...D.entities.filter((x) => x.id !== e.id).map((x) => el('option', { value: x.id }, displayTitle(x))));
    box.append(el('div', { class: 'wb-row' }, relSel, tgtSel, el('button', {
      type: 'button', class: 'chipb',
      onclick: () => { if (tgtSel.value) runAction('change', { id: uid(), kind: 'link', entry: e.id, rel: relSel.value, to: tgtSel.value }); },
    }, 'Link')));

    const outEdges = OUT.get(e.id) || [];
    if (outEdges.length) {
      box.append(el('div', { class: 'chips', style: { marginTop: '.45rem' } }, ...outEdges.map((r) =>
        el('button', {
          type: 'button', class: 'chipb', title: 'Remove this relation in changed copy',
          onclick: () => runAction('change', { id: uid(), kind: 'unlink', entry: r.from, rel: r.rel, to: r.to }),
        }, `× ${r.rel} → ${r.to}`))));
    }
  }
  return box;
});

// 2. Mount Workbench bar + Changed-Copy Tray after shell boots
const origBoot = window.__CA_BOOT__;
window.__CA_BOOT__ = function wbBoot() {
  origBoot();

  // Workbench bar above topbar
  const switcher = el('select', {
    'aria-label': 'Switch corpus', class: 'wb-select',
    onchange: (ev) => { location.href = `/c/${ev.target.value}`; },
  }, ...CORPORA.map((c) => el('option', { value: c.id, selected: c.id === SLUG }, `${c.title}${c.editable ? ' [Edit]' : ' [RO]'}`)));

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
      }, 'Reset Sandbox') : null),
    el('div', { class: 'wb-bar-right' },
      WB.adapter === 'theory_pack' ? el('button', { type: 'button', class: 'chipb', onclick: openAddEntityModal }, '+ Add Entity') : null,
      el('button', { type: 'button', class: 'chipb', onclick: () => runAction('export', {}) }, 'Export Static HTML Atlas')));

  const topbar = $('.topbar');
  topbar.parentElement.insertBefore(bar, topbar);

  // Changed-copy tray at bottom of stage (when editable)
  if (WB.editable) {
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
