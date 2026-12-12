# Conceptual Atlas — Architecture & Canonical IR v1 Blueprint

**Working thesis:** Taxonomies, ontologies, and scientific/philosophical theories are facets of one underlying problem — **Conceptual Cartography**: making the non-linear architecture of complex conceptual systems inspectable, auditable, and editable as spatial objects without losing fidelity to their primary texts.

This architecture consolidates:
- **Living Taxonomy Engine (`vendor/tv/`)** — formally verified changed-copy transactions, atomic home writeback (`interests.yaml` + `interests-taxonomy.md` v2.0 & v3.1), multi-dimension views (`thinkers`, `knowledge-products`), and Promise P3 (no silent drops).
- **Cognitive Task-Feasibility Corpus (`corpora/cognitive-feasibility/`)** — multi-file zero-drop compilation, typed entity-relation graph (`218` public / `219` private entities), Manual + Ladder/Demand Calculator + Axioms Loom + Dominator Map + Archive shell, personal overlays isolated under Promise P4, and zero-server `plain-web/v1` HTML bundling.
- **Declarative Theory Packs (`corpora/freud/`)** — nested subtheories, propositional claims, dialectical edge polarity, Lakatosian epistemic roles, diachronic era strata, Cooper–Harvey–Kennedy Epistemic Dominator Maps, and load-bearing blast-radius analysis.
- **Epistemic Verifier Adapter (`engine/adapters/epistemic_verifier.py`)** — read-only inspection of Draftline argument commitments, real StealthGPT drift pairs, deterministic support propagation, and Stage A benchmark kill rules.

---

## 1. Four-Layer Architecture

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ L1 · ADAPTERS (Pluggable Readers + Optional Atomic Home Writers)        │
│  • interests.yaml + md (vendor/tv/parts.py + core.py home writer)       │
│  • thinkers.md / products.json (fixed read-only readers)                │
│  • corpora/cognitive-feasibility/ (multi-file extractor + P4 split)     │
│  • corpora/*.md Theory Packs (declarative Markdown + YAML + P3 gate)    │
│  • epistemic_verifier.py (read-only Draftline + Stage A audit)          │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L2 · CANONICAL IR v1 (corpus.json — validated by ir-v1.schema.json)     │
│  entities[] · relations[] · classifications[] · eras[] · overlays[]     │
│  coverage{} (zero silent drops) · capabilities{} · privacy audit (P4)   │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L3 · UNIFIED UI SHELL & MULTI-ZOOM VIEW REGISTRY                        │
│  Macro:  Stratified Era Atlas · Epistemic Dominator Map · Domain Map    │
│          Multi-Dimension Switcher                                       │
│  Meso:   Argumentative / Dependency Loom (typed swimlane DAG)           │
│  Micro:  Bifocal Studio (synced TOC + annotated reader + modal drawer)  │
│  Audit:  Outline + Archive + Source Line-Coverage Inspector             │
│  Plugins: Cognitive Feasibility (Atlas + My leverage), Epistemic Audit  │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L4 · DUAL DELIVERY MODES (Same Frontend Bundle)                         │
│  • publish → Single offline HTML via plain-web/v1 + dist hubs           │
│  • run.py  → Local Loopback Workbench (changed-copy, lints, export)     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Canonical IR v1 (`corpus.json`)

Machine-readable schema: [schema/ir-v1.schema.json](schema/ir-v1.schema.json).

### Core Invariants (non-negotiable across all corpora)
1. **Stable IDs (P6):** Every entity has a globally unique `id` within its corpus. Renames and moves never mint a new ID.
2. **Zero Silent Drops (P3):** Every source file compiled into `corpus.json` reports `coverage.files[]` (`placed_lines / content_lines`) and `coverage.not_placed[]`. A Theory Pack build **fails** if any non-blank content line is unplaced or if any relation endpoint / inline prose reference `[[id]]` dangles.
3. **Single Graph, Multiple Projections:** Tree hierarchy (`part_of`), untyped cross-cuts (`see_also`), and typed dialectical/deductive edges (`presupposes`, `challenges`, `revises`, `explains`, `warrants`, `enforces`) all live in `relations[]`. `parent` on an entity is optional sugar; `classifications[]` defines orthogonal decompositions (e.g., Thinkers' 8 dimensions, Freud's 4 metapsychological viewpoints, Epistemic Verifier's weight/force/speaker/manuscript slices).
4. **Public/Private Boundary (P4):** Public builds in `dist/public/` pass `audit_public_privacy()` on both IR JSON and compiled HTML, rejecting any `is_personal` entity (`prof-6`), `personal-leverage-v2` overlay, or local path (`/Users/`, `.t3/scratch/`).
5. **Explicit Epistemic & Revision Metadata:** Every entity and relation may carry `epistemic_role`, `status` (`stated | inferred | drawn`), and `era` (`introduced`, `revised[]`, `superseded_at`) without breaking corpora that don't use them.

### Closed Core Relation Vocabulary (maps directly to visual edge grammar)

| Group | Core `rel` values | Visual channel | Primary use |
|---|---|---|---|
| **Taxonomic / Structural** | `part_of`, `in_cluster`, `belongs_to`, `has_layer` | Containment / neutral line | Taxonomies & hierarchies |
| **Associative** | `see_also`, `mentions`, `pairs_with`, `applies` | Thin muted curve | `interests.yaml`, `cognitive` |
| **Inferential / Generative** | `presupposes`, `deduced_from`, `derives`, `derived_from`, `mechanism_for` | Solid cobalt `--c-inf` (load-bearing; powers Blast Radius & Dominator Map) | `cognitive` Axioms, `freud` |
| **Evidential / Explanatory** | `explains`, `evidenced_by`, `warrants`, `measured_by`, `enforces` | Solid botanical `--c-ev` / plum `--c-enf` | `cognitive`, `freud`, `epistemic-verifier` |
| **Dialectical / Diachronic** | `challenges`, `anomaly_for`, `rebuts`, `revises`, `supersedes` | Dashed carmine `--c-anom` / dotted ochre `--c-rev` | `freud`, `epistemic-verifier` |

---

## 3. Declarative Theory Pack Format (`.md` + YAML blocks)

Theories are authored as modular Markdown documents under `corpora/<slug>/` (see [corpora/freud/index.md](corpora/freud/index.md)):
1. **YAML frontmatter** defining corpus metadata, `chapters[]`, `eras[]`, `strata[]`, `loom_columns[]`, and `classifications[]`.
2. **Fenced ` ```entity ` blocks** declaring structured nodes (ID, kind, code, title, stratum, loom column, subtheory, era lifecycle, Lakatosian `epistemic_role`, primary citation, and typed `relations[]`).
3. **Markdown prose sections** anchored via `{#entity-id}`, using inline `[[entity-id]]` or `[[entity-id|Display Label]]` chips, blockquotes, pipe tables, lists, fenced code, and `[^fn]` footnotes compiled via `engine/mdlite.py`.
4. **Strict P3 coverage & structural linter:** `validate_ir()` enforces zero silent drops and referential integrity; `lint_theory_pack()` surfaces anachronistic edges, superseded load-bearing dependencies, unbacked prose refs, role/edge mismatches, missing page locators, and load-bearing cycles.

---

## 4. Declarative View Activation

The unified shell (`web/shell.js`, `web/views.js`, `web/dominator.js`) inspects `corpus.json` and activates views automatically:

| View | Activation condition in `corpus.json` | Role |
|---|---|---|
| **Stratified Era Atlas** | `strata.length > 0` | **Macro:** Whole theory architecture + historical era scrubber + Dependency Check |
| **Epistemic Dominator Map** | `>= 4` inferential, evidential, or dialectical edges | **Macro/Meso:** Radial Cooper–Harvey–Kennedy dominator tree, dual-endpoint diff, counterfactual ablation & Audit Walk |
| **Domain Map + Cross-Wires** | Hierarchical `parent` / `part_of` entities without `strata` | **Macro:** Living taxonomies & document inventories (`interests.yaml`, `thinkers`, `knowledge-products`, `epistemic-verifier`) |
| **Multi-Dimension Switcher** | `classifications.length > 1` | **Macro:** Orthogonal slices & profile comparisons |
| **Argumentative Loom** | `loom_columns.length >= 2` | **Meso:** Multi-column typed dependency DAG with polarity filters |
| **Bifocal Studio / Manual** | Entities with prose `facets[]` (`> 40` chars) | **Micro:** Synchronized TOC + annotated reader + modal Provenance Drawer |
| **Outline** | Any `parent` or `part_of` hierarchy | Fast structural scan with Expand/Collapse all |
| **Archive + Coverage** | Always active | Full searchable index by kind + P3 source line-coverage audit |
| **Corpus Plugins** | `corpus.plugins[]` | Specialized lenses (`web/plugins/cognitive.js`, `web/plugins/epistemic_verifier.js`) |

---

## 5. Repository Layout

```text
conceptual-atlas/
├── schema/ir-v1.schema.json        # Canonical IR v1 JSON Schema
├── engine/
│   ├── ir.py                       # Vocabulary, capability derivation, P3/P4 audits, linter
│   ├── mdlite.py                   # Safe Markdown + [[ref]] + footnotes + tables renderer
│   ├── theory_pack.py              # Modular .md + YAML Theory Pack compiler
│   ├── publish.py                  # plain-web/v1 bundler, P4 privacy gate & hub builder
│   ├── adapters/                   # cognitive.py, interests.py, thinkers.py, products.py, epistemic_verifier.py
│   └── workbench/server.py         # Loopback-guarded Workbench server (6-op Interests + Theory lints + Export)
├── vendor/tv/                      # Formally verified changed-copy core & v2/v3.1 Interests writeback
├── web/
│   ├── body.html                   # 2-tier editorial masthead & modal inspector drawer
│   ├── atlas.css                   # Cartographic Editorial Studio theme (light/dark/print, mobile-clean)
│   ├── shell.js                    # IR index, routing, / combobox, accessible drawer, 3-state theme
│   ├── views.js                    # Stratified Atlas, Loom, Bifocal Reader, Domain Map, Multi-Dim, Outline, Archive
│   ├── dominator.js                # Generic first-class Epistemic Dominator Map
│   ├── workbench.js                # Local Workbench bar, 6-op drawer/tray, diff modal, toasts, lints
│   └── plugins/                    # cognitive.js, epistemic_verifier.js
├── corpora/
│   ├── freud/                      # 5-chapter Theory Pack (1895–1930)
│   └── cognitive-feasibility/      # Cognitive Task-Feasibility Taxonomy & Manual v2.2
├── dist/
│   ├── public/                     # Tracked public HTML atlases + hub (P4 audited)
│   └── private/                    # Gitignored private bench atlases + hub
├── tests/                          # Unit, privacy, Workbench security, and 139 legacy tv/ tests
└── run.py                          # Local Workbench CLI launcher
```
