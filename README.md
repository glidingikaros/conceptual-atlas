# Conceptual Atlas

Unified structural rendering and publishing engine for **published Conceptual Atlases** (Mode B) backed by a **local authoring bench** (Mode A) for living taxonomies, multi-chapter theory packs, and epistemic audit corpora.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the architecture and [schema/ir-v1.schema.json](schema/ir-v1.schema.json) for the Canonical IR v1 contract.

## Privacy & Delivery Boundary (Promise P4)

- **Public atlases (`dist/public/`, tracked):** zero-dependency single-file `plain-web/v1` HTML (`freud.html`, `cognitive-feasibility.html`, and hub `index.html`), audited automatically by `audit_public_privacy()` to ensure zero personal entities (`prof-6`), personal overlays, or local machine paths (`/Users/...`) ever ship.
- **Private bench atlases (`dist/private/`, gitignored):** `interest-profile.html`, `cognitive-feasibility-private.html` (with personal leverage overlay), `thinkers.html`, `knowledge-products.html`, `epistemic-verifier.html`, and hub `index.html`.

## Views & Interactive Capabilities

Views auto-activate declaratively from Canonical IR v1:
- **Stratified Era Atlas** — diachronic era scrubbing + load-bearing Dependency Check (`freud`)
- **Epistemic Dominator Map** — Cooper–Harvey–Kennedy dominator tree, dual-endpoint comparison, counterfactual claim ablation, collision-free landmarks, and guided Audit Walk (`freud`, `cognitive-feasibility`, `epistemic-verifier`)
- **Argumentative / Axioms Loom** — typed multi-column dependency DAG with relation-polarity filters
- **Domain Map + Cross-Wires** — attention-tier filtering, nested counts, and `see_also` overlays (`interest-profile`, `thinkers`, `knowledge-products`, `epistemic-verifier`)
- **Multi-Dimension Switcher** — orthogonal slices & profile cross-cuts (`freud`, `thinkers`, `epistemic-verifier`)
- **Bifocal Studio / Manual** — synchronized TOC + prose reader with bidirectional `[[ref]]` chips and in-pane footnotes
- **Outline & Archive** — full structural tree and P3 line-coverage audit
- **Corpus Plugins** — Cognitive Feasibility (`Atlas` Ladder/Demand Calculator, Profiles, Collapses 2×2, Shifts, private `My leverage`) and Epistemic Verifier (`Epistemic Audit` + `Stage A Benchmark`)

## Quick start

### 1. Local Authoring Workbench (Mode A)

```bash
python3 -B run.py
```

Opens at `http://127.0.0.1:5730/c/freud` (loopback-only with `Host`/`Origin`/`X-CA` guards; Ctrl-C to stop):
- **Theory Packs (`freud`):** authored in your text editor + `git`; the Workbench recompiles live from disk, surfaces IR validation errors & structural compiler lints, and exports clean public static HTML.
- **Living Interest Profile (`interest-profile`):** Sandbox by default, backed by `vendor/tv/` atomic changed-copy editing (`rename`, `move`, `addNode`, `addDomain`, `draw`, `unlink`, Preview Diff & Accept, backups & Undo, v2.0 + v3.1 companion writeback).
- **Reference & Audit Corpora:** `cognitive-feasibility` (public & private-leverage builds), `thinkers`, `knowledge-products`, and `epistemic-verifier` (read-only Stage A audit).

### 2. Static Offline Atlases (Mode B — `plain-web/v1`)

```bash
python3 -B -m engine.publish public   # -> dist/public/ (safe to share)
python3 -B -m engine.publish private  # -> dist/private/ (gitignored)
python3 -B -m engine.publish all      # -> both + hubs (auto-prunes old build/ bundles, keeping latest 2)
```

Optional environment overrides: `CA_KB_DIR` (default `~/kb`), `CA_PRODUCTS_DIR` (default `~/projects/product-hub`), and `CA_PLAIN_WEB_DIR`. Pass `--keep-latest N` or `--prune-stale` to control `build/` retention. `.github/workflows/pages.yml` deploys `dist/public/` directly to GitHub Pages on pushes to `main`.

## Tests

Unified IR v1, `mdlite`, Theory Pack linter, Promise P4 privacy gate, products/verifier adapters, and Workbench security & 6-op roundtrip tests:

```bash
python3 -B -m unittest discover -s tests -p 'test_*.py' -v
```

Playwright Chrome E2E verification (hubs, Dominator Map, modal drawer, theme persistence, 390 px zero-overflow, isolated Sandbox Workbench 6-op UI; skips cleanly when Playwright is absent):

```bash
/opt/homebrew/bin/python3.11 -B -m unittest discover -s tests -p test_frontend_e2e.py -v
```

Legacy `vendor/tv/` core (`core.py` formally verified), Hypothesis property, bug-fix, and live real-copy tests (139 tests; verifies SHA-256 of live `~/kb/` files is unchanged):

```bash
PYTHONPATH=vendor:tests/tv_legacy ~/projects/taxonomy-visualiser/app/.venv-test/bin/python -m unittest test_fixes test_properties test_rev4_suite test_real_copies
```
