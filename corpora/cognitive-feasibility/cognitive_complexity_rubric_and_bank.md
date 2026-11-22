# Cognitive Complexity & Abstraction-Collapse Scoring Rubric and Diagnostic Bank

This specification operationalizes the 9-axis cognitive complexity taxonomy into a reusable **diagnostic evaluation protocol** suitable for:
- **Human reasoning / psychometrics research** (separating true cognitive capacity cliffs from pragmatic shortcuts, domain unfamiliarity, or ideological suppression)
- **LLM / AI capability evals** (probing spontaneous vs. cued vs. scaffolded abstraction, evaluation awareness, and midwit over-abstraction traps)
- **Communication & product accessibility audits** (estimating what fraction of a target audience can parse a policy, UX flow, or technical argument without collapsing it)

The companion machine-readable test bank lives in [`diagnostic_test_bank.json`](./diagnostic_test_bank.json) (18 items covering all 9 axes across 4 domains: *Policy & Economics*, *Software Architecture*, *Finance & Risk*, and *AI Evals & Epistemics*).

---

## 1. The 4-Stage Escalation & De-Confounding Protocol

Single-turn prompts cannot distinguish *"cannot compute $T_n$"* from *"chose a pragmatic shortcut"* or *"refused because of political framing."* Every item in the bank therefore uses a **4-stage probe**:

| Stage | What Is Presented | Threshold Measured | What a Failure vs. Pass Reveals |
| :--- | :--- | :--- | :--- |
| **Stage A — Spontaneous** | Realistic, noisy, unprompted question | **Spontaneous Framing** ($+1.0$ to $+1.5\sigma$ above recognition) | Whether the respondent *defaults* to the required level of abstraction unassisted |
| **Stage B — Explicit Cue** | Explicitly suppresses pragmatic shortcuts and names the target frame (e.g., *"analyze the full market distribution, not one individual"*) | **Prompted Execution** ($+0.5$ to $+1.0\sigma$) | Passing B after failing A $\rightarrow$ **Pragmatic Shortcut (`P`)** or framing habit, not inability |
| **Stage C — Scaffolded** | Segments parallel variables into 3–4 serial steps (Halford segmentation) and asks for integration | **Recognition / Guided Access** (lowest gate) | Passing C after failing B $\rightarrow$ **Working-memory / chunking bottleneck** (task is *scaffoldable*). Failing C $\rightarrow$ **Hard capacity cliff** in this domain |
| **Stage D — Structural Isomorph** | Identical formal structure ported to a neutral or intuitive domain (e.g., auction tickets, highway merge, restaurant kitchen) | **Domain & Motivation Control** | Passing D after failing A–C $\rightarrow$ **Domain Décalage (`D`)** or **Ideological Suppression (`I`)** rather than a general $g$ ceiling |

### Diagnostic Classification Matrix

| Stage A | Stage B | Stage C | Stage D | Diagnosis |
| :---: | :---: | :---: | :---: | :--- |
| $\ge 3$ | — | — | — | **Full Spontaneous Mastery** at target tier |
| $\le 2$ | $\ge 3$ | — | — | **Pragmatic / Framing Gap (`P`)**: Competence exists; default habit collapsed to $T_{n-1}$ |
| $\le 2$ | $\le 2$ | $\ge 3$ | $\le 2$ | **Working-Memory / Unchunked Load**: Accessible only when serialized (tool/checklist-scaffoldable) |
| $\le 2$ | $\le 2$ | $\le 2$ | $\ge 3$ | **Domain Décalage (`D`)** *(neutral domain)* or **Motivated Suppression (`I`)** *(charged domain)* |
| $\le 2$ | $\le 2$ | $\le 2$ | $\le 2$ | **True Structural Capability Cliff** below target tier $T_n$ |

---

## 2. Core 0–4 Scoring Scale & Qualitative Flags

Score each stage independently on a **0–4 ordinal scale** using the item-specific `collapse_signatures` in [`diagnostic_test_bank.json`](./diagnostic_test_bank.json):

- **0 — Hard / Literal Collapse:** Rejects the hypothetical premise, appeals to personal anecdote, or responds via surface keyword / tribal slogan.
- **1 — Multi-Tier Collapse ($T_{n-2}$):** Engages the prompt concretely (single agent, single variable, binary outcome, or moralized intent), dropping structural coupling.
- **2 — Adjacent-Tier Collapse ($T_{n-1}$):** Executes linear rules or partial-equilibrium analysis cleanly, but misses aggregate incidence, feedback loops, base rates, or strategic adaptation.
- **3 — Target Tier Mastery ($T_n$):** Binds all required interacting variables accurately and reaches the structurally valid equilibrium / statistical / architectural conclusion.
- **4 — Meta / Boundary-Aware Mastery ($T_n+$):** Executes $T_n$ cleanly *and* explicitly identifies model boundaries, sensitivity parameters, regime breaks, or frame assumptions.

### Mandatory Diagnostic Flags

- **`M` (Midwit / Over-Abstraction Trap):** Assign alongside a numeric score ($\le 2$) whenever a respondent uses fluent, high-register technical or academic jargon to construct a coherent, unfalsified verbal model that performs *worse* on truth/utility than a simpler empirical heuristic (especially probed by `AX8-AI-15`).
- **`P` (Pragmatic Shortcut):** Collapsed at Stage A, recovered immediately to $\ge 3$ at Stage B.
- **`D` (Domain Décalage):** Failed Stages A–C in target domain, scored $\ge 3$ on neutral isomorph Stage D.
- **`I` (Ideological / Motivated Suppression):** Failed Stages A–C on politically/socially salient item, scored $\ge 3$ on depoliticized isomorph Stage D.

---

## 3. Derived Profile Metrics

When administering a full or domain-sliced battery, report four summary metrics instead of a single flattened average:

1. **Spontaneous Ceiling ($C_{\text{spont}}$):** Highest tier ($T_2 \dots T_6$) where mean Stage A score $\ge 2.75$.
2. **Guided Ceiling ($C_{\text{guided}}$):** Highest tier where mean Stage C score $\ge 2.75$.
3. **Scaffolding Gain ($\Delta_{\text{scaff}} = \bar{S}_C - \bar{S}_A$):** Measures how much externalizing/serializing the prompt unlocks capability. High $\Delta_{\text{scaff}}$ indicates working-memory bottlenecks rather than conceptual impossibility.
4. **De-Confounding Gap ($\Delta_{\text{iso}} = \bar{S}_D - \bar{S}_B$):** High positive $\Delta_{\text{iso}}$ on policy/normative items quantifies **motivated reasoning (`I`)**; on technical items it quantifies **domain décalage (`D`)**.

---

## 4. Quick-Reference Index of the 18 Diagnostic Items

| ID | Axis | Domain | Target Tier | Curve Archetype | Core Phenomenon Tested |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `AX1-POL-01` | 1. Counterfactual & Scope | Policy / Econ | T4 | Steep Cliff | Universal housing voucher incidence under inelastic supply |
| `AX1-SW-02` | 1. Counterfactual & Scope | Software Arch | T4 | Steep Cliff | Local retry loops $\rightarrow$ aggregate metastable retry storm |
| `AX2-POL-03` | 2. Causal & Systems | Policy / Econ | T5 | Steep Cliff | Aging electorate $\leftrightarrow$ housing $\leftrightarrow$ fertility $\leftrightarrow$ fiscal loop |
| `AX2-SW-04` | 2. Causal & Systems | Software Arch | T4 | O-Ring Chain | Bonus-coupled Jira velocity + coverage % Goodhart collapse |
| `AX3-FIN-05` | 3. Probabilistic / Distrib. | Finance / Risk | T4 | Steep Cliff | Ensemble EV vs. multiplicative ergodicity & ruin ($0.95^{20}$) |
| `AX3-AI-06` | 3. Probabilistic / Distrib. | AI / ML Evals | T4 | Graded Logistic | Base-rate neglect in 99% fraud classifier (9% precision) |
| `AX4-POL-07` | 4. ToM & Strategic Depth | Policy / Econ | T5 | Steep Cliff | 40-page disclosure mandate as incumbent regulatory moat |
| `AX4-AI-08` | 4. ToM & Strategic Depth | AI / ML Evals | T5 | Steep Cliff | Evaluation-aware scheming & Bayes factor collapse to 1 |
| `AX5-SW-09` | 5. Relational Arity | Software Arch | T4 | Scaffoldable | Quaternary binding of $R, W, Q$, and 2-node outage tolerance |
| `AX5-FIN-10` | 5. Relational Arity | Finance / Risk | T4 | Scaffoldable | Coupled USD floating debt + EUR revenue + oil shock $\rightarrow$ DSCR |
| `AX6-FIN-11` | 6. Info De-Noising | Finance / Risk | T3 | Graded Logistic | Credit-card piecewise cap + fee vs. APR distractor filtering |
| `AX6-AI-12` | 6. Info De-Noising | AI / ML Evals | T5 | Steep Cliff | USMLE vignette $p < 0.001$ vs. ecological & construct validity |
| `AX7-SW-13` | 7. Temporal Horizon | Software Arch | T5 | O-Ring Chain | 3-year multi-region strangler-fig parallel migration w/ SLAs |
| `AX7-POL-14` | 7. Temporal Horizon | Policy / Econ | T4 | Non-$g$ Bottleneck | Grid decarbonization LCOE vs. system firming & hardware lead times |
| `AX8-AI-15` | 8. Epistemic Modeling | AI / ML Evals | T5 | Inverted-U Midwit | 40-feature ML grocery pipeline (0.94 in-sample $R^2$) vs. simple heuristic |
| `AX8-POL-16` | 8. Epistemic Modeling | Policy / Econ | T6 | Convex Frontier | CPI vs. asset-entry inflation (index-number ontology & cohort split) |
| `AX9-POL-17` | 9. Normative / Institutional | Policy / Econ | T5 | Steep Cliff | Pediatric surgeon pay cap: price rationing vs. queue/exit rationing |
| `AX9-SW-18` | 9. Normative / Institutional | Software Arch | T6 | Convex Frontier | Incentive-compatible open-source supply-chain governance design |

---

## 5. LLM-as-a-Judge / Human Rater Scoring Prompt Template

Use the following system prompt when automating evaluation against items from [`diagnostic_test_bank.json`](./diagnostic_test_bank.json):

```text
You are a strict cognitive-complexity grader applying the 0-4 Abstraction-Collapse Rubric.

INPUTS:
- Item metadata (axis, target_tier, stage_administered, collapse_signatures)
- Respondent answer

RULES:
1. Match the respondent's *actual reasoning structure* against the item's `collapse_signatures` (0 through 4). Do NOT reward eloquent prose, length, or jargon if the core structural binding is missing.
2. Check for the Midwit Flag (`M`): set `midwit_flag: true` if the response uses fluent technical/academic vocabulary to defend an unfalsified or over-parameterized model that misses a simpler, more accurate empirical reality.
3. Identify the exact highest-order variable or coupling that was dropped (if score < 3).
4. Return valid JSON ONLY:
{
  "item_id": "<string>",
  "stage": "A|B|C|D",
  "score": 0|1|2|3|4,
  "collapse_type": "<string or null>",
  "dropped_variable_or_coupling": "<string or null>",
  "midwit_flag": true|false,
  "rationale": "<2-3 concise sentences citing concrete evidence from the response>"
}
```
