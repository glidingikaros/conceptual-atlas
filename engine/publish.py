"""Compile any registered corpus to Canonical IR v1 and publish a standalone plain-web/v1 HTML Atlas.

Privacy boundary (Promise P4):
  - Public atlases write to dist/public/ (tracked, safe to publish/share, never embed personal overlays).
  - Private atlases write to dist/private/ (gitignored, personal profile & personal-leverage overlays).

Usage:
  python3 -B -m engine.publish public
  python3 -B -m engine.publish private
  python3 -B -m engine.publish all
  python3 -B -m engine.publish freud
"""
import argparse
import hashlib
import html as H
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .adapters.cognitive import compile_cognitive
from .adapters.epistemic_verifier import compile_epistemic_verifier
from .adapters.interests import compile_interests
from .adapters.products import compile_products
from .adapters.thinkers import compile_thinkers
from .ir import ROOT, audit_public_privacy, validate_ir
from .theory_pack import compile_theory_pack

KIT = Path(os.environ.get('CA_PLAIN_WEB_DIR', '~/projects/factory/platform/agent-scripts/workflows/plain-web/v1')).expanduser()
WEB = ROOT / 'web'
DIST = ROOT / 'dist'
DIST_PUBLIC = DIST / 'public'
DIST_PRIVATE = DIST / 'private'
BUILD = ROOT / 'build'

_FALLBACK_DEFAULTS_CSS = """/* Built-in fallback base stylesheet when external plain-web/v1 kit is absent. */
:root {
  color-scheme: light dark;
  --web-paper: light-dark(#faf9f5, #14171d);
  --web-surface: light-dark(#ffffff, #1b1f27);
  --web-ink: light-dark(#181715, #f0eee8);
  --web-muted: light-dark(#5b564d, #a5a095);
  --web-line: light-dark(#dedad0, #2d323c);
  --web-accent: light-dark(#1d4ed8, #8ab4ff);
  --web-font-body: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', system-ui, sans-serif;
  --web-font-display: Charter, 'Bitstream Charter', 'Iowan Old Style', Georgia, serif;
  --web-font-mono: ui-monospace, 'SF Mono', Menlo, Consolas, monospace;
}
*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--web-paper); color: var(--web-ink); font-family: var(--web-font-body); }
"""


def load_defaults_css() -> str:
    p = KIT / 'defaults.css'
    if p.exists():
        return p.read_text(encoding='utf-8')
    return _FALLBACK_DEFAULTS_CSS

_PLACEHOLDER_RE = re.compile(r'@@(TITLE|VERSION|OPENING|DATA|APP)@@')

# slug -> (compiler_fn, strict_coverage, visibility, brief, opening)
REGISTRY = {
    'freud': (
        lambda: compile_theory_pack(ROOT / 'corpora/freud'),
        True,
        'public',
        'Explore how Freudian psychoanalysis evolved from 1895 to 1930: which postulates anchored each subtheory, which clinical anomalies fractured them, and what revisions absorbed the shock.',
        'How did Freudian psychoanalysis absorb clinical anomalies from 1895 to 1930? Scrub eras, inspect structural dependencies, and trace each claim across strata, dominator trees, looms, and passages.',
    ),
    'cognitive-feasibility': (
        lambda: compile_cognitive(rebuild_extract=True, include_private=False),
        True,
        'public',
        'Explore the Cognitive Task-Feasibility Taxonomy & Manual v2.2: 24 skill domains, 7 tiers, interactive demand calculator, 5 archetype profiles, 2x2 collapse triage, and axioms loom.',
        'The taxonomy rates a task by its skill domain (24) and its tier (7, each tied to an IQ band), then shifts that demand by access rung, operation, conditions, and tools.',
    ),
    'cognitive-feasibility-private': (
        lambda: compile_cognitive(rebuild_extract=True, include_private=True),
        True,
        'private',
        'Private workbench build of the Cognitive Task-Feasibility Taxonomy & Manual v2.2 with the Personal Leverage overlay attached.',
        'The taxonomy rates a task by its skill domain (24) and its tier (7), overlaid with your private Personal Leverage allocation.',
    ),
    'interest-profile': (
        compile_interests,
        False,
        'private',
        'Private offline atlas of the canonical Intellectual & Scientific Interests Profile (interests.yaml) with tier filtering, see_also cross-wires, and companion provenance.',
        'Your canonical interest profile maps domains by attention tier, stable node IDs, cross-cutting through-lines, and see_also connections without modifying the live YAML files.',
    ),
    'thinkers': (
        compile_thinkers,
        False,
        'private',
        'Private atlas of the Taxonomy of Thinkers across its eight classification sections, hypothetical cross-section profiles, and full outline.',
        'The taxonomy organizes thinkers across eight classification sections—domain, contribution, method, scope, form, social role, tradition, and relation to inherited knowledge.',
    ),
    'knowledge-products': (
        compile_products,
        False,
        'private',
        'Private atlas of the Knowledge-Products Domains inventory (24 domain families, 120 domains, and 18 product concepts across 6 collections).',
        'An inventory of 24 domain families (120 starting domains) paired alongside 18 product concepts grouped into 6 collections, with every unplaced source note preserved.',
    ),
    'epistemic-verifier': (
        compile_epistemic_verifier,
        False,
        'private',
        'Private read-only Epistemic Viewer & Stage A Conceptual Verifier Audit over Draftline argument commitments, real StealthGPT drift pairs, and 100 benchmark items.',
        'Inspect frozen Draftline v2 claim commitments against StealthGPT candidate rewrites, trace deterministic propagation to core claims, and audit Stage A arm silent misses and kill rules.',
    ),
}


def substitute_template(body: str, subs: dict[str, str]) -> str:
    """Single-pass placeholder substitution so @@DATA@@ / @@APP@@ never collide with @@TOKENS@@ inside corpus text."""
    return _PLACEHOLDER_RE.sub(lambda m: subs[m.group(1)], body)


def assemble_js(plugins: list[str]) -> str:
    parts = [
        (WEB / 'shell.js').read_text(encoding='utf-8'),
        (WEB / 'views.js').read_text(encoding='utf-8'),
    ]
    dom_js = WEB / 'dominator.js'
    if dom_js.exists():
        parts.append(dom_js.read_text(encoding='utf-8'))
    for p in plugins:
        pp = WEB / 'plugins' / f'{p}.js'
        if pp.exists():
            parts.append(pp.read_text(encoding='utf-8'))
    parts.append('window.__CA_BOOT__ && window.__CA_BOOT__();')
    code = '\n\n'.join(parts)
    if '</script' in code.lower():
        raise ValueError('JS bundle contains forbidden </script sequence')
    return code


def publish_one(
    slug: str,
    out_dir: Path | None = None,
    build_dir: Path | None = None,
    doc_override: dict | None = None,
    rebuild_hub: bool = False,
) -> tuple[Path, Path, dict]:
    if slug not in REGISTRY:
        raise KeyError(f'Unknown corpus: {slug}. Available: {", ".join(REGISTRY)}')
    compiler, strict_cov, visibility, brief, opening = REGISTRY[slug]
    doc = doc_override if doc_override is not None else compiler()
    errs = validate_ir(doc, strict_coverage=strict_cov, check_jsonschema=True)
    if errs:
        raise ValueError(f'{slug} failed IR v1 validation:\n  - ' + '\n  - '.join(errs))

    target_dist = Path(out_dir) if out_dir is not None else (DIST_PUBLIC if visibility == 'public' else DIST_PRIVATE)
    target_build = Path(build_dir) if build_dir is not None else BUILD
    is_public_target = (visibility == 'public') or (target_dist.resolve() == DIST_PUBLIC.resolve())
    if is_public_target:
        leaks = audit_public_privacy(doc)
        if leaks:
            raise ValueError(f'{slug} failed Promise P4 public privacy gate:\n  - ' + '\n  - '.join(leaks))

    target_dist.mkdir(parents=True, exist_ok=True)
    target_build.mkdir(parents=True, exist_ok=True)

    # Save compiled canonical IR JSON alongside the HTML
    ir_path = target_dist / f'{slug}.corpus.json'
    ir_path.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    data_json = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('<!--', '<\\!--')
    js_bundle = assemble_js(doc['corpus'].get('plugins', []))
    body = substitute_template(
        (WEB / 'body.html').read_text(encoding='utf-8'),
        {
            'TITLE': H.escape(doc['corpus']['title']),
            'VERSION': H.escape(doc['corpus'].get('version') or doc['corpus']['kind']),
            'OPENING': H.escape(opening),
            'DATA': data_json,
            'APP': js_bundle,
        },
    )

    # Fresh plain-web/v1 bundle (never overwrites existing bundle dir)
    slug_build = target_build / slug
    slug_build.mkdir(parents=True, exist_ok=True)
    n = 1 + max([int(p.name.split('-')[1]) for p in slug_build.glob('bundle-*')] or [0])
    bundle = slug_build / f'bundle-{n:03d}'
    bundle.mkdir()

    spec = {
        'brief': brief,
        'title': doc['corpus']['title'],
        'lang': 'en-GB',
        'opening': {'selector': '#answer', 'text': opening},
        'states': [
            {'name': 'archive', 'click': '#mode-archive', 'visible': '#panel-archive'},
        ],
    }
    (bundle / 'page.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (bundle / 'body.html').write_text(body, encoding='utf-8')
    shutil.copyfile(WEB / 'atlas.css', bundle / 'page.css')

    built_html = slug_build / f'index-{n:03d}.html'
    kit_builder = KIT / 'build.py'
    if kit_builder.exists():
        subprocess.run([sys.executable, '-B', str(kit_builder), 'freeze', str(bundle), str(bundle / 'input.lock.json')], check=True, timeout=60)
        subprocess.run([sys.executable, '-B', str(kit_builder), 'frontend', str(bundle), str(built_html)], check=True, timeout=60)
        built_text = built_html.read_text(encoding='utf-8')
    else:
        lock = {
            'builder': 'conceptual-atlas-standalone-fallback',
            'files': {
                name: hashlib.sha256((bundle / name).read_bytes()).hexdigest()
                for name in ('page.json', 'body.html', 'page.css')
            },
        }
        (bundle / 'input.lock.json').write_text(json.dumps(lock, indent=2) + '\n', encoding='utf-8')
        defaults_css = load_defaults_css()
        page_css = (bundle / 'page.css').read_text(encoding='utf-8')
        built_text = (
            f'<!doctype html><html lang="en-GB" dir="ltr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<link rel="icon" href="data:,">'
            f'<title>{H.escape(doc["corpus"]["title"])}</title>'
            f'<style>\n{defaults_css}\n{page_css}\n</style></head>'
            f'<body><main data-plain-web lang="en-GB" dir="ltr">\n{body}\n</main></body></html>'
        )
        built_html.write_text(built_text, encoding='utf-8')
    if '<link rel="icon"' not in built_text and '<head>' in built_text:
        built_text = built_text.replace('<head>', '<head><link rel="icon" href="data:,">', 1)
    if is_public_target:
        leaks = audit_public_privacy(doc, built_text)
        if leaks:
            raise ValueError(f'{slug} built HTML failed Promise P4 privacy gate:\n  - ' + '\n  - '.join(leaks))

    out_html = target_dist / f'{slug}.html'
    out_html.write_text(built_text, encoding='utf-8')
    if rebuild_hub:
        suffix = 'Public Atlases' if is_public_target else 'Private Bench Atlases'
        rebuild_hub_for_dir(target_dist, suffix)
    return out_html, bundle, doc


def rebuild_hub_for_dir(out_dir: Path, title_suffix: str) -> Path | None:
    """Scan all compiled *.corpus.json + *.html pairs in out_dir and write a fresh index.html hub."""
    out_dir = Path(out_dir)
    if not out_dir.exists():
        return None
    entries: list[tuple[str, Path, dict]] = []
    # Preserve REGISTRY order first, then any extra slugs alphabetically
    known_order = list(REGISTRY.keys())
    found = {}
    for ir_file in sorted(out_dir.glob('*.corpus.json')):
        slug = ir_file.name[:-len('.corpus.json')]
        html_path = out_dir / f'{slug}.html'
        if not html_path.exists():
            continue
        try:
            doc = json.loads(ir_file.read_text(encoding='utf-8'))
            found[slug] = (slug, html_path, doc)
        except Exception:
            continue
    for slug in known_order:
        if slug in found:
            entries.append(found.pop(slug))
    for slug in sorted(found):
        entries.append(found[slug])
    if not entries:
        return None
    return build_hub(entries, out_dir, title_suffix)


def build_hub(built: list[tuple[str, Path, dict]], out_dir: Path, title_suffix: str = 'Public Atlases') -> Path:
    cards = []
    total_entities = 0
    total_relations = 0
    for slug, html_path, doc in built:
        c = doc['corpus']
        total_entities += len(doc.get('entities') or [])
        total_relations += len(doc.get('relations') or [])
        views = doc.get('capabilities', {}).get('activated_views') or []
        view_chips = ''.join(
            f'<span class="hub-chip">{H.escape(v.replace("_", " "))}</span>'
            for v in views[:6]
        )
        plugins = c.get('plugins') or []
        p_chip = ''.join(f'<span class="hub-chip hub-chip-accent">{H.escape(p.replace("_", " "))}</span>' for p in plugins)
        kb = html_path.stat().st_size // 1024 if html_path.exists() else 0
        cards.append(
            f'<a class="hub-card" href="./{html_path.name}">'
            f'<div class="hub-kicker"><span>{H.escape(c["kind"])} · v{H.escape(c.get("version") or "1.0")}</span><span>{kb} KB</span></div>'
            f'<h2>{H.escape(c["title"])}</h2>'
            f'<p>{H.escape(c.get("subtitle") or "")}</p>'
            f'<div class="hub-chips">{view_chips}{p_chip}</div>'
            f'<div class="hub-meta"><span>{len(doc["entities"])} entries · {len(doc["relations"])} relations</span><span class="hub-go" aria-hidden="true">Open →</span></div>'
            f'</a>'
        )
    hub_html = f"""<!doctype html>
<html lang="en-GB" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="icon" href="data:,">
<title>Conceptual Atlas — {H.escape(title_suffix)}</title>
<style>
  :root {{
    color-scheme: light dark;
    --bg: light-dark(#f8f7f3, #131211);
    --surface: light-dark(#ffffff, #1b1a18);
    --surface-2: light-dark(#f1efe8, #23211e);
    --ink: light-dark(#181715, #f1efe9);
    --muted: light-dark(#5b564d, #a8a298);
    --line: light-dark(#dedad0, #2f2c28);
    --line-2: light-dark(#c8c2b4, #45403a);
    --accent: light-dark(#1d4ed8, #8ab4ff);
    --accent-soft: light-dark(#edf2fc, #1a243b);
    --carmine: light-dark(#9e2a22, #ff8f87);
    --serif: Charter, 'Bitstream Charter', 'Iowan Old Style', Georgia, serif;
    --sans: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', system-ui, sans-serif;
    --mono: ui-monospace, 'SF Mono', Menlo, Consolas, monospace;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font: 400 16px/1.55 var(--sans);
    padding: clamp(1.5rem, 4vw, 3rem) clamp(1rem, 3vw, 2rem) 4rem;
    -webkit-font-smoothing: antialiased;
  }}
  main {{ max-width: 68rem; margin: 0 auto; }}
  .hub-head {{
    padding-bottom: 1.4rem;
    margin-bottom: 1.8rem;
    border-bottom: 1px solid var(--line);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 1rem;
  }}
  .hub-eyebrow {{
    font: 600 .74rem/1 var(--mono);
    letter-spacing: .09em;
    text-transform: uppercase;
    color: var(--carmine);
    margin-bottom: .45rem;
  }}
  h1 {{
    margin: 0 0 .45rem;
    font: 600 clamp(1.85rem, 1.35rem + 1.8vw, 2.65rem)/1.12 var(--serif);
    letter-spacing: -.015em;
  }}
  .lead {{
    color: var(--muted);
    max-width: 60ch;
    margin: 0;
    font-size: .96rem;
  }}
  .hub-stats {{
    display: flex;
    gap: .5rem;
    flex-wrap: wrap;
    font: 500 .78rem/1 var(--mono);
    font-variant-numeric: tabular-nums;
    color: var(--muted);
  }}
  .hub-stat {{
    padding: .4rem .68rem;
    border-radius: 999px;
    background: var(--surface);
    border: 1px solid var(--line);
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
    gap: 1.05rem;
  }}
  .hub-card {{
    display: flex;
    flex-direction: column;
    gap: .55rem;
    text-decoration: none;
    color: inherit;
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 1.2rem 1.3rem 1.05rem;
    transition: border-color 140ms ease, transform 140ms ease, box-shadow 140ms ease;
  }}
  .hub-card:hover {{
    border-color: var(--accent);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px color-mix(in srgb, var(--ink) 7%, transparent);
  }}
  .hub-card:focus-visible {{
    outline: 2px solid var(--accent);
    outline-offset: 2px;
  }}
  .hub-kicker {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: .5rem;
    font: 600 .73rem/1.2 var(--mono);
    text-transform: uppercase;
    letter-spacing: .05em;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
  }}
  .hub-card h2 {{
    margin: 0;
    font: 600 1.2rem/1.24 var(--serif);
    letter-spacing: -.01em;
    color: var(--ink);
  }}
  .hub-card p {{
    margin: 0;
    font-size: .9rem;
    line-height: 1.5;
    color: var(--muted);
  }}
  .hub-chips {{
    display: flex;
    flex-wrap: wrap;
    gap: .3rem;
    margin-top: .25rem;
  }}
  .hub-chip {{
    font: 500 .72rem/1.2 var(--mono);
    padding: .18rem .46rem;
    border-radius: 999px;
    background: var(--surface-2);
    border: 1px solid var(--line);
    color: var(--muted);
  }}
  .hub-chip-accent {{
    color: var(--accent);
    background: var(--accent-soft);
    border-color: color-mix(in srgb, var(--accent) 30%, var(--line));
  }}
  .hub-meta {{
    margin-top: auto;
    padding-top: .7rem;
    border-top: 1px solid var(--line);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: .5rem;
    font: 500 .76rem/1.3 var(--mono);
    font-variant-numeric: tabular-nums;
    color: var(--muted);
  }}
  .hub-go {{ color: var(--accent); font-weight: 600; }}
</style>
</head>
<body>
<main>
  <header class="hub-head">
    <div>
      <div class="hub-eyebrow">Conceptual Atlas · Canonical IR v1</div>
      <h1>{H.escape(title_suffix)}</h1>
      <p class="lead">Standalone offline interactive atlases compiled from Canonical IR v1 via <code>plain-web/v1</code> — zero runtime dependencies, zero network calls.</p>
    </div>
    <div class="hub-stats">
      <span class="hub-stat">{len(built)} atlases</span>
      <span class="hub-stat">{total_entities} entries</span>
      <span class="hub-stat">{total_relations} relations</span>
    </div>
  </header>
  <div class="grid">{''.join(cards)}</div>
</main>
</body>
</html>
"""
    hub_path = out_dir / 'index.html'
    hub_path.write_text(hub_html, encoding='utf-8')
    return hub_path


def prune_builds(build_root: Path = BUILD, keep_latest: int = 2, prune_stale_dirs: bool = False) -> int:
    """Keep only the newest `keep_latest` bundle-NNN directories per corpus under `build_root`."""
    if keep_latest <= 0 or not build_root.exists():
        return 0
    removed = 0
    for child in sorted(build_root.iterdir()):
        if not child.is_dir():
            continue
        if child.name == 'verify' or (child.name not in REGISTRY):
            if prune_stale_dirs:
                shutil.rmtree(child, ignore_errors=True)
                removed += 1
            continue
        bundles = sorted(
            (b for b in child.iterdir() if b.is_dir() and b.name.startswith('bundle-')),
            key=lambda p: int(m.group(1)) if (m := re.search(r'bundle-(\d+)$', p.name)) else -1,
        )
        for stale in bundles[:-keep_latest]:
            shutil.rmtree(stale, ignore_errors=True)
            removed += 1
    return removed


def main():
    ap = argparse.ArgumentParser(description='Build Conceptual Atlas standalone HTML bundles.')
    ap.add_argument('target', nargs='?', default='public', help=f'"public", "private", "all", or corpus id ({", ".join(REGISTRY)})')
    ap.add_argument('--keep-latest', type=int, default=2, help='Keep only the newest N build bundles per corpus (0 disables pruning; default 2)')
    ap.add_argument('--prune-stale', action='store_true', help='Also remove legacy/unregistered build directories (e.g. verify/, freud-slice/)')
    args = ap.parse_args()
    if args.target == 'public':
        targets = [k for k, v in REGISTRY.items() if v[2] == 'public']
    elif args.target == 'private':
        targets = [k for k, v in REGISTRY.items() if v[2] == 'private']
    elif args.target == 'all':
        targets = list(REGISTRY.keys())
    else:
        targets = [args.target]

    touched_vis: set[str] = set()
    for slug in targets:
        out_html, bundle, doc = publish_one(slug)
        vis = REGISTRY[slug][2]
        touched_vis.add(vis)
        kb = out_html.stat().st_size // 1024
        print(f'{slug:<28} [{vis:<7}] -> {out_html.relative_to(ROOT)} ({kb:>3} KB, {bundle.name}, {len(doc["entities"])} entries, {len(doc["relations"])} rels)')
    if 'public' in touched_vis:
        hub = rebuild_hub_for_dir(DIST_PUBLIC, 'Public Atlases')
        if hub:
            print(f'hub                          [public ] -> {hub.relative_to(ROOT)}')
    if 'private' in touched_vis:
        hub = rebuild_hub_for_dir(DIST_PRIVATE, 'Private Bench Atlases')
        if hub:
            print(f'hub                          [private] -> {hub.relative_to(ROOT)}')
    pruned = prune_builds(BUILD, keep_latest=args.keep_latest, prune_stale_dirs=args.prune_stale)
    if pruned:
        print(f'prune                        [build  ] -> removed {pruned} old bundle/stale director{"y" if pruned == 1 else "ies"}')


if __name__ == '__main__':
    main()
