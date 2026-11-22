# Unified Conceptual Visualiser — Architecture & IR v1 Blueprint

**Working thesis:** Taxonomies, ontologies, and scientific/philosophical theories are facets of one underlying problem — **Conceptual Cartography**: making the non-linear architecture of complex conceptual systems inspectable, auditable, and editable as spatial objects without losing fidelity to their primary texts.

This blueprint consolidates:
- **General Taxonomy Visualiser** (`~/projects/taxonomy-visualiser`) — formally verified changed-copy transactions, atomic home writeback (`interests.yaml` + `interests-taxonomy.md`), multi-dimension views (`thinkers`), and Promise P3 (no silent drops).
- **Cognitive Taxonomy Visualiser** (`~/.t3/scratch/2026-11-19-https-x-com-devon-eriksen-270a0045/visualiser`) — multi-file zero-drop compilation, typed entity-relation graph (`219` entities, `996` links), Manual + Atlas + Axioms Loom + Archive shell, personal overlays, and zero-server `plain-web/v1` HTML bundling.
- **Theory Visualiser** (new capability, pressure-tested on a real Freudian slice) — nested subtheories, propositional claims, dialectical edge polarity, Lakatosian epistemic roles, diachronic era strata, and load-bearing blast-radius analysis.

---

## 1. Four-Layer Architecture

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ L1 · ADAPTERS (Pluggable Readers + Optional Home Writers)               │
│  • interests.yaml + md (tv/parts.py + tv/core.py home writer)           │
│  • thinkers.md / products.json (fixed read-only readers)                │
│  • cognitive-feasibility/ (multi-file extractor + personal overlay)     │
│  • *.md Theory Packs (declarative Markdown + YAML blocks + P3 gate)     │
│  • Unseen sources (Phase 3: LLM-assisted reading + structural fallback) │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L2 · CANONICAL IR v1 (corpus.json — validated by ir-schema.json)        │
│  entities[] · relations[] · classifications[] · eras[] · overlays[]     │
│  coverage{} (zero silent drops) · capabilities{} · provenance{}         │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L3 · UNIFIED UI SHELL & 3-ZOOM VIEW REGISTRY                            │
│  Macro:  Stratified Era Atlas · Domain Map + Wires · Multi-Dimension    │
│  Meso:   Argumentative / Dependency Loom (swimlane DAG)                 │
│  Micro:  Bifocal Studio (synchronized map + annotated reader + drawer)  │
│  Audit:  Archive + Source Line-Coverage Inspector                       │
│  Plugins: Corpus-specific lenses (e.g., Cognitive Ladder / 2×2 Scatter) │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ L4 · DUAL DELIVERY MODES (Same Frontend Bundle)                         │
│  • build  → Single offline index.html via plain-web/v1 (phone/share)    │
│  • serve  → Local Workbench (changed-copy tray, diff preview, accept)   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Canonical IR v1 (`corpus.json`)

Machine-readable schema: [ir-schema.json](~/.t3/scratch/2026-11-22-take-a-look-at-the-b03f91b5/ir-schema.json).

### Core Invariants (non-negotiable across all corpora)
1. **Stable IDs (P6):** Every entity has a globally unique `id` within its corpus. Renames and moves never mint a new ID.
2. **Zero Silent Drops (P3):** Every source file compiled into `corpus.json` reports `coverage.files[]` (`placed_lines / content_lines`) and `coverage.not_placed[]`. A Theory Pack build **fails** if any non-blank content line is unplaced or if any relation endpoint / inline prose reference `[[id]]` dangles.
3. **Single Graph, Multiple Projections:** Tree hierarchy (`part_of`), untyped cross-cuts (`see_also`), and typed dialectical/deductive edges (`presupposes`, `challenges`, `revises`) all live in `relations[]`. `parent` on an entity is optional sugar only when a corpus has a single primary tree; `classifications[]` defines orthogonal decompositions (e.g., Thinkers' 8 dimensions, Freud's 4 metapsychological viewpoints).
4. **Explicit Epistemic & Revision Metadata:** Every entity and relation may carry `epistemic_role`, `status` (`stated | inferred | drawn`), and `era` (`introduced`, `revised[]`, `superseded_at`) without breaking corpora that don't use them.

### Closed Core Relation Vocabulary (maps directly to visual edge grammar)

| Group | Core `rel` values | Visual channel | Primary use |
|---|---|---|---|
| **Taxonomic / Structural** | `part_of`, `in_cluster`, `belongs_to`, `uses_concept`, `combines_in`, `has_layer` | Containment / neutral line | All 4 testbeds |
| **Associative** | `see_also`, `mentions`, `pairs_with`, `applies` | Thin muted curve | `interests.yaml`, `cognitive` |
| **Inferential / Generative** | `presupposes`, `deduced_from`, `derives`, `mechanism_for` | Solid `--chart-1` (load-bearing; powers Blast Radius) | `cognitive` Axioms, `freud` |
| **Evidential / Explanatory** | `explains`, `evidenced_by`, `measured_by`, `enforces` | Solid `--success` / `--chart-4` | `cognitive`, `freud` |
| **Dialectical / Diachronic** | `challenges`, `anomaly_for`, `rebuts`, `revises`, `supersedes` | Dashed `--destructive` / dotted `--warning` | `freud` (and theory revisions) |

*Domain-specific relation verbs (e.g. Cognitive's `taxes`, `peaks_in`, `troughs_in`, `routes_to`) remain valid via `relation_types[]` metadata mapping any custom `rel` onto one of the 5 visual groups above.*

### Core Epistemic / Lakatosian Roles (`epistemic_role`)
- **Theory roles:** `hard_core`, `protective_belt`, `model`, `subtheory`, `mechanism`, `thesis`, `phenomenon`, `case_warrant`, `anomaly`, `rebuttal`, `revision`, `superseded`, `axiom`, `theorem`, `criterion`, `primitive`
- **Living-profile states:** `approved`, `unratified`, `hypothesis`, `promoted`, `retired`, `muted`

---

## 3. Declarative Theory Pack Format (`.md` + YAML blocks)

To prevent an authoring bottleneck (opaque JSON) while preserving primary-text fidelity and P3 coverage, theories are authored as **plain Markdown documents** containing:
1. **YAML frontmatter** defining corpus metadata, `eras[]`, `strata[]` (for Macro Stratified Atlas), `loom_columns[]` (for Meso Argumentative Loom), and `classifications[]` (e.g., Freud's Dynamic / Topographical / Economic / Genetic viewpoints).
2. **Fenced ` ```entity ` blocks** declaring structured nodes (ID, kind, code, title, stratum, loom column, subtheory, era lifecycle, Lakatosian `epistemic_role`, primary citation, and typed `relations[]`).
3. **Markdown prose sections** anchored to an entity via heading attribute `{#entity-id}` (or `<!-- @for: entity-id -->`), using inline **`[[entity-id]]`** or **`[[entity-id|Display Label]]`** chips that compile into synchronized bidirectional map ↔ reader links!
4. **Strict P3 coverage compiler:** Every non-blank line outside frontmatter/fences must belong to a declared entity or overview section; every `relations[].to` and every `[[id]]` reference must resolve to an existing entity ID.

Worked real example: [freud-metapsychology-dreams.md](~/.t3/scratch/2026-11-22-take-a-look-at-the-b03f91b5/corpora/freud-slice/freud-metapsychology-dreams.md).

---

## 4. How the Three Zoom Levels & Views Auto-Activate

The unified shell inspects `corpus.json` and lights up views declaratively — zero forked codebases:

| View | Activation condition in `corpus.json` | Role in Zoom Stack |
|---|---|---|
| **Stratified Era Atlas** | `strata.length > 0` (era scrubber enabled if `eras.length > 1`) | **Macro:** Whole theory architecture + historical reorganization + Drop-Premise Blast Radius |
| **Domain Map + Wires** | Hierarchical `part_of` entities (2-level or card groups) | **Macro:** Living taxonomies (`interests.yaml`, `products`) |
| **Multi-Dimension Switcher** | `classifications.length > 1` | **Macro:** Orthogonal slices (`thinkers` 8 dimensions; Freud's 4 metapsychological viewpoints) |
| **Argumentative Loom** | `loom_columns.length >= 2` or inferential/dialectical edges present | **Meso:** Single subtheory's inferential DAG (`Freud Dream Theory`, `Cognitive Axioms Core`) with edge-type filters |
| **Bifocal Studio (Map + Reader)** | Entities with prose `facets[]` (and inline `[[ref]]` links) | **Micro:** Synchronized spatial outline/map on left + annotated handbook on right + slide-over Provenance Drawer |
| **Outline** | Any `part_of` hierarchy | Fast structural scan |
| **Archive + Coverage** | Always active | Full entity index by kind + P3 source line-coverage audit (`placed/total`) + `not_placed` list |
| **Corpus Plugins** | `plugins[]` declared in manifest | Domain-specific analytical lenses (`cognitive-feasibility`: Ladder & Demand Calc, 6-Profile Chart, 2×2 Scatter, Human–AI Seam Map) |

---

## 5. Consolidation & Persistence Plan

### Where the unified repo should live
Keep the existing projects intact while migrating into one clean repository (either evolving `~/projects/taxonomy-visualiser` on a new `v2-unified` branch or creating a sibling `~/projects/conceptual-atlas` that imports `tv/core.py` and `plain-web/v1`):

```text
conceptual-atlas/
├── schema/
│   └── ir-schema.json              # Canonical IR v1 contract
├── engine/
│   ├── ir.py                       # Schema validator + P3 coverage gate + view resolver
│   ├── theory_pack.py              # Declarative .md + YAML Theory Pack compiler
│   ├── adapters/
│   │   ├── interests.py            # Wraps tv/parts.py (read) + tv/core.py (atomic home write)
│   │   ├── thinkers.py             # Wraps tv/thinkers.py
│   │   ├── products.py             # Wraps tv/products.py
│   │   └── cognitive.py            # Adapts cognitive-feasibility/visualiser/taxonomy.json
│   ├── workbench/
│   │   ├── core.py                 # Generalized changed-copy engine (move, rename, add, link, unlink, tag)
│   │   ├── home_interests.py       # Preserves all 143 tests & rev4 TLA+ guarantees on interests.yaml
│   │   └── server.py               # Local loopback Workbench server + Export Static HTML button
│   └── publish.py                  # plain-web/v1 compiler → single offline mobile-verified index.html
├── web/
│   ├── shell/                      # Unified topbar, / combobox, GPU slide-over drawer, hash routing
│   ├── views/                      # stratified-atlas.js, loom.js, bifocal.js, map.js, dimensions.js, archive.js
│   ├── workbench/                  # changed-copy tray, inline relation drawer, diff preview modal
│   └── plugins/
│       └── cognitive-atlas.js      # Ladder, Profiles, 2×2 Scatter, Human–AI Seam Map
└── corpora/
    ├── cognitive-feasibility/      # Promoted out of ~/.t3/scratch!
    └── freud/                      # Modular Theory Pack (metapsychology, dreams, drives, defenses, clinic...)
```

### Phased Build Sequence
- **Phase 1 — Unified IR + Compiler + All 4 Testbeds (Static Atlas first):**
  Wire `engine/ir.py`, `theory_pack.py`, all 4 adapters, and the unified `web/shell` + `Stratified Atlas` + `Argumentative Loom` + `Bifocal Reader` + `Map` + `Multi-Dimension` + `Archive` + `cognitive-atlas.js` plugin, compiling any corpus into a verified single-file `plain-web/v1` HTML atlas. Result: `cognit-taxo` promoted out of scratch, `interests.yaml` gets F13/F14 phone snapshots, `thinkers` runs in the new shell, and the **Freud vertical slice** is live and explorable.
- **Phase 2 — Live Bifocal Workbench (Generalized Changed-Copy):**
  Mount `engine/workbench/` onto the exact same frontend (`editable: true`): keep `tv/core.py` + all 143 tests intact for `interests.yaml`, and add **typed-edge & claim changed-copy transactions** (`add_entity`, `link`, `unlink`, `retag_era`, `move`, `rename`) for Theory Packs and held taxonomies, with diff preview, undo backup, and one-click `Export Static HTML Atlas`.
- **Phase 3 — Unseen Sources & Commercial Packaging:**
  Add F11 (paste/drop any unseen Markdown/chat/paper → LLM-assisted extraction into Theory Pack / IR with 30s structural fallback and P3 coverage report) + multi-corpus launcher + shareable/publishable atlas bundles.
