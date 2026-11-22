# Conceptual Atlas

Unified structural rendering and editing engine for **taxonomies, ontologies, and theories** — consolidating the formally verified changed-copy engine of `taxonomy-visualiser` with the multi-file zero-drop compiler, typed-graph reader, and `plain-web/v1` static publisher of the Cognitive Taxonomy Visualiser.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the 4-layer design and [schema/ir-v1.schema.json](schema/ir-v1.schema.json) for the Canonical IR v1 contract.

## Quick start

### 1. Local Bifocal Workbench (Phase 2 — Live Editing + Static Export)

```bash
python3 -B run.py
```

Opens at `http://127.0.0.1:5730/c/freud` (Ctrl-C to stop; nothing runs in the background afterward):
- **Corpus switcher** across `freud` (Full 5-chapter Theory Pack), `interest-profile` (Sandbox by default; toggle to Live `~/kb/profile/interests.yaml` v2.0 + `interests-taxonomy.md` v2.0), `cognitive-feasibility` v2.2, `thinkers`, `knowledge-products`, and `freud-slice`.
- **Non-destructive Changed Copy** on both Theory Packs (`rename`, `add_entity`, typed `link`/`unlink`, `set_role`) and `interest-profile` (`move`, `rename`, `draw`/`unlink` `see_also`), with `Take back` (cascade dependency check), unified **Preview Diff & Accept**, automatic backups with **Undo**, and one-click **Export Static HTML Atlas**.

### 2. Static Offline Atlases (Phase 1 — `plain-web/v1`)

```bash
python3 -B -m engine.publish all
open dist/index.html
```

Builds zero-server, mobile-verified single-file HTML atlases in `dist/` (`freud.html`, `cognitive-feasibility.html`, `interest-profile.html`, `thinkers.html`, `knowledge-products.html`, plus `index.html`).

## Tests

Unified IR v1, Theory Pack P3 gate, JSON Schema Draft 2020-12, Workbench, and live v2.0 `interests.yaml` sandbox round-trip tests:

```bash
python3 -B -m unittest discover -s tests -p 'test_*.py' -v
```

Preserved rev4 / Mac v1 core, Hypothesis property, and bug-fix tests (127 tests for `vendor/tv/`):

```bash
PYTHONPATH=vendor:tests/tv_legacy ~/projects/taxonomy-visualiser/app/.venv-test/bin/python -m unittest test_fixes test_properties test_rev4_suite
```
