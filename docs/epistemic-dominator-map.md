# Epistemic Dominator Map — Architecture & Reference

> **Status:** Shipped as a first-class generic Canonical IR v1 view in [`web/dominator.js`](../web/dominator.js) (`capabilities.activated_views: ["dominator_map"]`).  
> **Activation:** Automatically enabled by [`engine/ir.py`](../engine/ir.py) whenever a corpus contains `>= 4` inferential, evidential, or dialectical relations (currently active on `freud`, `cognitive-feasibility`, `cognitive-feasibility-private`, and `epistemic-verifier`).  
> **Historical exploration:** Originated from the standalone prototype in `prototypes/epistemic-dominator-map.html` (now superseded by `web/dominator.js`).  
> **Inspiration:** Miroslav Lžičař’s [`riemann-proof-map`](https://github.com/mireklzicar/riemann-proof-map) ([`riemannmap.mireklzicar.com`](https://riemannmap.mireklzicar.com/))

## Core Thesis

Formal proof maps make large dependency graphs legible by **collapsing a DAG into a goal-rooted immediate dominator tree**. Claim $A$ *immediately dominates* claim $B$ with respect to an endpoint conclusion $R$ when **every** dependency path from $R$ to $B$ passes through $A$.

Transplanting that geometry from a compiled Lean 4 proof to a **living, defeasible epistemic corpus** (a theory pack, taxonomy of axioms/theorems, or Draftline argument graph) reveals structural properties that flat outlines and force-directed hairballs hide:

1. **Bottlenecks vs. overdetermined bedrock:** A premise that sits deep inside a single branch is a **single point of failure** (its subtree size minus 1 is its epistemic *blast radius*). A foundational claim reached through multiple independent branches automatically lifts to the **inner ring** directly beneath the conclusion root—visually identifying overdetermined bedrock.
2. **Fixed-coordinate endpoint diffing (`Compare Both`):** Comparing two conclusions over a shared union coordinate layout exposes exclusive vs. shared claims and **dominator shifts** (shared claims whose load-bearing immediate dominator changes between Endpoint A and Endpoint B), rendering independent `DOM_A` and `DOM_B` spines simultaneously.
3. **Collision-free landmark labels:** High-leverage bottleneck claims, roots, and active selections receive floating pills placed via greedy 2D bounding-box collision avoidance; micro-claims, excerpts, and citations surface on hover, keyboard focus, or selection.
4. **Guided Audit Walk + `u` (up-to-dominator):** A 4-step walk down the critical dominator spine (docked cleanly above the canvas with zero node overlap) provides an entry ramp, while `u` steps one level up toward the conclusion.

## Where Epistemic Maps Diverge from Formal Proof Maps

| Mechanism | Lean Proof Map (`riemann-proof-map`) | Epistemic Dominator Map (`web/dominator.js`) |
| --- | --- | --- |
| **Validity** | Mechanically checked, binary | Defeasible; **counterfactual ablation** (`Refute / Ablate`) separates *strictly dominated collapse* from *weakened-but-surviving* claims rescued by bypass paths (across both endpoints in Compare mode) |
| **Edge polarity** | Monotone compiled imports | Mixed inferential (`presupposes`, `deduced_from`, `derives`, `derived_from`, `mechanism_for`), evidential (`explains`, `evidenced_by`, `warrants`, `enforces`, `measured_by`), and dialectical (`challenges`, `anomaly_for`, `rebuts`, `revises`, `supersedes`) wires |
| **Cycles** | Acyclic (SCCs form stages) | Iterative fixed-point dominator solver handles cyclic graphs safely; load-bearing cycles are separately surfaced by `lint_theory_pack()` |
| **Cross-zoom integration** | Standalone viewer | Bi-directionally wired into the unified Atlas shell (`CA.focusInDominator`, `Notes & sources` modal drawer, and `Read passage` Bifocal Reader) |

## Algorithm & Canonical IR v1 Graph Contract

Given an endpoint root `R` and directed epistemic edges `u -> v` ("evaluating/sustaining `u` traverses into `v`"):

- **Edge orientation:**
  - Forward dependency / revision / explanatory edges (`presupposes`, `deduced_from`, `derives`, `derived_from`, `revises`, `supersedes`, `explains`, `evidenced_by`, `measured_by`, plus any custom `load_bearing: true` relation): `from -> to`.
  - Inbound evidential / dialectical edges (`warrants`, `enforces`, `challenges`, `anomaly_for`, `rebuts`, `mechanism_for`): oriented `to -> from` so auditing a conclusion traverses into its supporting warrants, enforcing criteria, and dialectical attackers.
- **Endpoint discovery:** Candidates with reachability `>= 3` are ranked by reachable size, epistemic role/kind salience, and year, exposing both quick-switch buttons (`Endpoint A`, `Endpoint B`, `Compare Both`) and a `<select>` picker over the top 14 conclusions.
- **Immediate dominators:** Iterative set-intersection fixed point from `R`, yielding `idom[v]`, `children[u]`, `depth[u]`, `preds[u]`, and `subtree[u]` (blast radius = `subtree[u] - 1`).
- **Counterfactual ablation:** Given a refuted node `X != R`, recomputes reachability from `R` in $G \setminus \{X\}$:
  - **Collapsed:** reachable in $G$, unreachable in $G \setminus \{X\}$.
  - **Weakened (bypass survives):** still reachable in $G \setminus \{X\}$, yet incident to `X` in $G$.
- **Interactions & accessibility:** Pointer-drag pan, cursor-anchored wheel zoom, `+`/`−`/`Fit`, `↑ dom` (`u` shortcut guarded against inputs/dialogs/other views), keyboard-focusable SVG nodes (`tabindex="0"`, `role="button"`, `Enter`/`Space`), and zero `innerHTML` injection.

## Corpus Examples & Draftline Notes

- **Freud (`freud`):** `Civilization (1930)` reaches 39 claims (including `p-guilt` via `m-top2 explains p-guilt`); comparing against `Signal Anxiety (1926)` exposes 27 shared claims and 15 dominator shifts (with `Second Topography` taking over as the dominant bottleneck).
- **Cognitive Feasibility (`cognitive-feasibility`):** Maps derived Theorems (`T1`–`T7`) through Axioms (`A1`–`A10`), Primitives, and enforcing Meta-Criteria (`MC1`–`MC12`).
- **Epistemic Verifier (`epistemic-verifier`):** Maps full **article-wide** Draftline argument trees from each document thesis (`D1`–`D4`) across sections via stamped `draftline.argument.v1` `thesis.aspects[].coverage == 'argued'` (`warrants`) and verified `handoff.taken == true` chains (`presupposes`), down into intra-section `warrants`, `challenges`, and `rebuts` moves (`D1 Common Function of AI Governance`: 35 nodes across all 6 sections; `D4 The Machine Comes Later`: 23 nodes across all 6 sections; `D2 Decisions About AI`: 21 nodes across 5 sections).
