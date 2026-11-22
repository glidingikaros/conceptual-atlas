# Conceptual Atlas

Unified structural rendering and editing engine for **taxonomies, ontologies, and theories** — consolidating the editable changed-copy engine of `taxonomy-visualiser` with the multi-file zero-drop compiler, typed-graph reader, and `plain-web/v1` static publisher of the Cognitive Taxonomy Visualiser.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full 4-layer design and [schema/ir-v1.schema.json](schema/ir-v1.schema.json) for the Canonical IR v1 contract.

## Quick start (Phase 1 — Unified IR & Static Atlases)

Build standalone offline HTML atlases for all four real testbeds (`freud-slice`, `cognitive-feasibility`, `interest-profile`, `thinkers`) plus the local launcher hub:

```bash
python3 -B -m engine.publish all
open dist/index.html
```

Or build one corpus:

```bash
python3 -B -m engine.publish freud-slice
python3 -B -m engine.publish cognitive-feasibility
python3 -B -m engine.publish interest-profile
python3 -B -m engine.publish thinkers
```

Each built file in `dist/<corpus>.html` is a single self-contained, zero-server HTML atlas compiled through `plain-web/v1` (works offline on Mac or phone, shareable as a file, zero external requests).

## Tests

Unified IR v1, Theory Pack P3 coverage gate, JSON Schema Draft 2020-12, and publishing tests:

```bash
python3 -B -m unittest discover -s tests -p 'test_*.py'
```

Preserved rev4 / Mac v1 changed-copy transaction tests (all 143 tests for `vendor/tv/`):

```bash
PYTHONPATH=vendor ~/projects/taxonomy-visualiser/app/.venv-test/bin/python -I -m unittest discover -s tests/tv_legacy -p 'test_*.py'
```

## Layout

| Path | Role |
|---|---|
| `schema/ir-v1.schema.json` | Canonical IR v1 Draft 2020-12 schema |
| `engine/ir.py` | Core relation vocabulary, view capability resolver, strict IR + P3 validator |
| `engine/theory_pack.py` | Declarative Markdown + YAML `entity` block Theory Pack compiler |
| `engine/adapters/` | Read adapters for `interests.yaml`, `thinkers`, `products`, and `cognitive-feasibility` |
| `engine/publish.py` | `plain-web/v1` static HTML publisher & hub generator |
| `vendor/tv/` | Preserved formally verified rev4 / Mac v1 changed-copy backend (ready for Phase 2 Workbench) |
| `web/` | Unified frontend shell (`body.html`, `atlas.css`, `shell.js`), all 7 generic views (`views.js`), and corpus plugins (`plugins/cognitive.js`) |
| `corpora/freud-slice/` | Declarative Theory Pack: Freudian Metapsychology, Dream Theory, and 1920/1923 Revisions |
| `corpora/cognitive-feasibility/` | Promoted 13-file Cognitive Task-Feasibility corpus + extractor + `personal_leverage.json` |
| `dist/` | Built standalone offline HTML atlases and compiled `.corpus.json` IR files |
