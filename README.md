# Conceptual Atlas

Unified structural rendering and publishing engine for **published Conceptual Atlases** (Mode B) backed by a **private authoring bench** (Mode A) for living taxonomies and multi-chapter theories.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the architecture and [schema/ir-v1.schema.json](schema/ir-v1.schema.json) for the Canonical IR v1 contract.

## Privacy & Delivery Boundary (Promise P4)

- **Public atlases (`dist/public/`, tracked):** zero-dependency single-file `plain-web/v1` HTML (`freud.html`, `cognitive-feasibility.html`), stripped of all personal overlays and private data.
- **Private bench atlases (`dist/private/`, gitignored):** `interest-profile.html`, `cognitive-feasibility-private.html` (with personal leverage overlay), `thinkers.html`, and `knowledge-products.html`.

## Quick start

### 1. Local Authoring Workbench (Mode A)

```bash
python3 -B run.py
```

Opens at `http://127.0.0.1:5730/c/freud` (Ctrl-C to stop; nothing runs in the background afterward):
- **Theory Packs (`freud`):** authored in your text editor + `git`; the Workbench recompiles live from disk, surfaces structural & epistemic compiler lints (anachronistic edges, unbacked prose `[[refs]]`, superseded dependencies, role/edge mismatches, missing page locators, cycles), and exports public static HTML.
- **Living Interest Profile (`interest-profile`):** Sandbox by default, backed by `vendor/tv/` atomic changed-copy editing (`move`, `rename`, `draw`/`unlink` `see_also`, Preview Diff & Accept, backups & Undo).
- **Reference Corpora:** `cognitive-feasibility` (public & private-leverage builds), `thinkers`, and `knowledge-products`.

### 2. Static Offline Atlases (Mode B — `plain-web/v1`)

```bash
python3 -B -m engine.publish public   # -> dist/public/ (safe to share)
python3 -B -m engine.publish private  # -> dist/private/ (gitignored)
python3 -B -m engine.publish all      # -> both
```

## Tests

Unified IR v1, `mdlite`, Theory Pack linter, privacy boundary, and Workbench tests (9 tests):

```bash
python3 -B -m unittest discover -s tests -p 'test_*.py' -v
```

Legacy `vendor/tv/` core (`core.py` formally verified), Hypothesis property, bug-fix, and live v2.0 real-copy tests (139 tests):

```bash
PYTHONPATH=vendor:tests/tv_legacy ~/projects/taxonomy-visualiser/app/.venv-test/bin/python -m unittest test_fixes test_properties test_rev4_suite test_real_copies
```
