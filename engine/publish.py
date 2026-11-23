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
import html as H
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .adapters.cognitive import compile_cognitive
from .adapters.epistemic_verifier import compile_epistemic_verifier
from .adapters.interests import compile_interests
from .adapters.products import compile_products
from .adapters.thinkers import compile_thinkers
from .ir import ROOT, validate_ir
from .theory_pack import compile_theory_pack

KIT = Path.home() / 'projects/factory/platform/agent-scripts/workflows/plain-web/v1'
WEB = ROOT / 'web'
DIST = ROOT / 'dist'
DIST_PUBLIC = DIST / 'public'
DIST_PRIVATE = DIST / 'private'
BUILD = ROOT / 'build'

# slug -> (compiler_fn, strict_coverage, visibility, brief, opening)
REGISTRY = {
    'freud': (
        lambda: compile_theory_pack(ROOT / 'corpora/freud'),
        True,
        'public',
        'Explore how Freudian psychoanalysis evolved from 1895 to 1930: which postulates anchored each subtheory, which clinical anomalies fractured them, and what revisions absorbed the shock.',
        'How did Freudian psychoanalysis absorb clinical anomalies from 1895 to 1930? Scrub eras, inspect structural dependencies, and trace each claim across strata, looms, and passages.',
    ),
    'cognitive-feasibility': (
        lambda: compile_cognitive(rebuild_extract=True, include_private=False),
        True,
        'public',
        'Explore the Cognitive Task-Feasibility Taxonomy & Manual v2.2: 24 skill domains, 7 tiers, interactive demand calculator, 6 profiles, 2x2 collapse triage, and axioms loom.',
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
        'Private offline atlas of the canonical Intellectual & Scientific Interests Profile (interests.yaml v2.0) with tier filtering, see_also cross-wires, and companion provenance.',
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


def assemble_js(plugins: list[str]) -> str:
    parts = [
        (WEB / 'shell.js').read_text(encoding='utf-8'),
        (WEB / 'views.js').read_text(encoding='utf-8'),
    ]
    for p in plugins:
        pp = WEB / 'plugins' / f'{p}.js'
        if pp.exists():
            parts.append(pp.read_text(encoding='utf-8'))
    parts.append('window.__CA_BOOT__ && window.__CA_BOOT__();')
    code = '\n\n'.join(parts)
    if '</script' in code.lower():
        raise ValueError('JS bundle contains forbidden </script sequence')
    return code


def publish_one(slug: str, out_dir: Path | None = None, build_dir: Path | None = None) -> tuple[Path, Path, dict]:
    if slug not in REGISTRY:
        raise KeyError(f'Unknown corpus: {slug}. Available: {", ".join(REGISTRY)}')
    compiler, strict_cov, visibility, brief, opening = REGISTRY[slug]
    doc = compiler()
    errs = validate_ir(doc, strict_coverage=strict_cov, check_jsonschema=True)
    if errs:
        raise ValueError(f'{slug} failed IR v1 validation:\n  - ' + '\n  - '.join(errs))

    target_dist = Path(out_dir) if out_dir is not None else (DIST_PUBLIC if visibility == 'public' else DIST_PRIVATE)
    target_build = Path(build_dir) if build_dir is not None else BUILD
    target_dist.mkdir(parents=True, exist_ok=True)
    target_build.mkdir(parents=True, exist_ok=True)

    # Save compiled canonical IR JSON alongside the HTML
    ir_path = target_dist / f'{slug}.corpus.json'
    ir_path.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    data_json = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('<!--', '<\\!--')
    js_bundle = assemble_js(doc['corpus'].get('plugins', []))
    body = (WEB / 'body.html').read_text(encoding='utf-8')
    body = (
        body.replace('@@TITLE@@', H.escape(doc['corpus']['title']))
            .replace('@@VERSION@@', H.escape(doc['corpus'].get('version') or doc['corpus']['kind']))
            .replace('@@OPENING@@', H.escape(opening))
            .replace('@@DATA@@', data_json)
            .replace('@@APP@@', js_bundle)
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

    subprocess.run([sys.executable, '-B', str(KIT / 'build.py'), 'freeze', str(bundle), str(bundle / 'input.lock.json')], check=True, timeout=60)
    built_html = slug_build / f'index-{n:03d}.html'
    subprocess.run([sys.executable, '-B', str(KIT / 'build.py'), 'frontend', str(bundle), str(built_html)], check=True, timeout=60)
    out_html = target_dist / f'{slug}.html'
    shutil.copyfile(built_html, out_html)
    return out_html, bundle, doc


def build_hub(built: list[tuple[str, Path, dict]], out_dir: Path, title_suffix: str = 'Public Atlases') -> Path:
    cards = []
    for slug, html_path, doc in built:
        c = doc['corpus']
        views = ', '.join(v.replace('_', ' ') for v in doc['capabilities']['activated_views'])
        plugins = doc['corpus'].get('plugins') or []
        p_note = f' · plugins: {", ".join(plugins)}' if plugins else ''
        cards.append(
            f'<a class="hub-card" href="./{html_path.name}">'
            f'<div class="hub-kicker">{H.escape(c["kind"])} · v{H.escape(c.get("version") or "1.0")}</div>'
            f'<h2>{H.escape(c["title"])}</h2>'
            f'<p>{H.escape(c.get("subtitle") or "")}</p>'
            f'<div class="hub-meta">{len(doc["entities"])} entries · {len(doc["relations"])} relations · views: {H.escape(views)}{H.escape(p_note)}</div>'
            f'</a>'
        )
    hub_html = f"""<!doctype html>
<html lang="en-GB" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Conceptual Atlas — {H.escape(title_suffix)}</title>
<style>
  :root {{ color-scheme: light dark; --bg: light-dark(#faf9f5, #171a20); --ink: light-dark(#1d232d, #f0f1f4); --muted: light-dark(#505967, #b8c1ce); --panel: light-dark(#ffffff, #1e2229); --line: light-dark(#cfd5df, #353d4b); --accent: light-dark(#254d86, #a9cbff); }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.55 system-ui, sans-serif; padding: 2rem 1rem 3rem; }}
  main {{ max-width: 62rem; margin: 0 auto; }}
  h1 {{ margin: 0 0 .4rem; font-size: clamp(1.8rem, 1.4rem + 1.5vw, 2.5rem); letter-spacing: -.02em; }}
  .lead {{ color: var(--muted); max-width: 62ch; margin: 0 0 1.6rem; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr)); gap: 1rem; }}
  .hub-card {{ display: flex; flex-direction: column; gap: .45rem; text-decoration: none; color: inherit; background: var(--panel); border: 1px solid var(--line); border-radius: .6rem; padding: 1.1rem 1.2rem; transition: border-color 140ms; }}
  .hub-card:hover {{ border-color: var(--accent); }}
  .hub-kicker {{ font: 600 .75rem/1.2 ui-monospace, monospace; text-transform: uppercase; letter-spacing: .04em; color: var(--accent); }}
  .hub-card h2 {{ margin: 0; font-size: 1.15rem; line-height: 1.25; }}
  .hub-card p {{ margin: 0; font-size: .92rem; color: var(--muted); }}
  .hub-meta {{ margin-top: auto; padding-top: .6rem; border-top: 1px solid var(--line); font: 500 .78rem/1.35 ui-monospace, monospace; color: var(--muted); }}
</style>
</head>
<body>
<main>
  <h1>Conceptual Atlas — {H.escape(title_suffix)}</h1>
  <p class="lead">Standalone offline interactive atlases compiled from Canonical IR v1 via <code>plain-web/v1</code>.</p>
  <div class="grid">{''.join(cards)}</div>
</main>
</body>
</html>
"""
    hub_path = out_dir / 'index.html'
    hub_path.write_text(hub_html, encoding='utf-8')
    return hub_path


def main():
    ap = argparse.ArgumentParser(description='Build Conceptual Atlas standalone HTML bundles.')
    ap.add_argument('target', nargs='?', default='public', help=f'"public", "private", "all", or corpus id ({", ".join(REGISTRY)})')
    args = ap.parse_args()
    if args.target == 'public':
        targets = [k for k, v in REGISTRY.items() if v[2] == 'public']
    elif args.target == 'private':
        targets = [k for k, v in REGISTRY.items() if v[2] == 'private']
    elif args.target == 'all':
        targets = list(REGISTRY.keys())
    else:
        targets = [args.target]

    by_vis: dict[str, list[tuple[str, Path, dict]]] = {'public': [], 'private': []}
    for slug in targets:
        out_html, bundle, doc = publish_one(slug)
        vis = REGISTRY[slug][2]
        kb = out_html.stat().st_size // 1024
        print(f'{slug:<28} [{vis:<7}] -> {out_html.relative_to(ROOT)} ({kb:>3} KB, {bundle.name}, {len(doc["entities"])} entries, {len(doc["relations"])} rels)')
        by_vis[vis].append((slug, out_html, doc))
    if len(by_vis['public']) > 1:
        hub = build_hub(by_vis['public'], DIST_PUBLIC, 'Public Atlases')
        print(f'hub                          [public ] -> {hub.relative_to(ROOT)}')
    if len(by_vis['private']) > 1:
        hub = build_hub(by_vis['private'], DIST_PRIVATE, 'Private Bench Atlases')
        print(f'hub                          [private] -> {hub.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
