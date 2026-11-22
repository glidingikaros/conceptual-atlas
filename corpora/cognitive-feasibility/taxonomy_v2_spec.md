# Formal Specification: Cognitive Task Feasibility & Threshold Taxonomy v2.0

**Architecture:** `24 Cognitive Skill Domains × 10 Elementary Operations × 8 Performance Regimes × 6 Access Rungs (θ₁–θ₆)`  
**Axiomatic Core:** 6 Primitives · 10 Axioms (`A1–A10`) · 7 Derived Theorems (`T1–T7`) · 12 Meta-Criteria (`MC1–MC12`)

---

## 1. Executive Definition & Tensor Formulation

Taxonomy v2.0 models task feasibility not as a single scalar threshold over IQ, but as a **high-dimensional feasibility tensor** over an agent’s capability profile, the task’s intrinsic structure, the active cognitive operation, the performance regime, and environmental scaffolding:

$$F\big(\tau \;\big|\; d, \text{op}, \text{pr}, \theta, E;\; C_i, M_i\big) \in [0, 1]$$

Where:
- **$d \in \{01 \dots 24\}$** — Primary cognitive skill domain across 8 MECE macro-clusters (`A–H`)
- **$\text{op} \in \{\text{OP1} \dots \text{OP10}\}$** — Elementary cognitive operation required on domain $d$
- **$\text{pr} \in \{\text{PR1} \dots \text{PR8}\}$** — Real-world performance regime modifying effective bandwidth
- **$\theta \in \{\theta_1 \dots \theta_6\}$** — Functional access depth (from passive verification to generative invention)
- **$E \in \mathcal{E}$** — Scaffolding/tooling operator shifting effective threshold by $\Delta_E$
- **$C_i \in \mathbb{R}_{\ge 0}^{24}$** — Agent $i$’s domain-resolved capacity vector (accounting for **SLODR ability tilt** in humans and **jagged frontiers** in AI)
- **$M_i$** — Non-$g$ execution state (agency, conscientiousness, mindware $L_i$, calibration $\kappa_i$, coalition incentives)

### Effective Threshold Decomposition (First-Order Additive Approximation)

For a task $\tau$ anchored at a lab baseline requirement $\theta_{\text{base}}(d, T_n)$ (defined at **$\theta_3$ Prompted Execution**, **$\alpha = 0.80$ reliability**, **OP5 Forward**, **Calm/Power/Isolated/Benign** regime), its **effective IQ-equivalent demand** along domain $d$ is:

$$\theta_{\text{eff}}(\tau) \;=\; \theta_{\text{base}}(d, T_n) \;+\; \Delta_\theta \;+\; \Delta_{\text{op}} \;+\; \Delta_{\text{pr}} \;-\; \Delta_E \;-\; \Delta_{L_i}$$

with population accessibility at reliability cut-point $\alpha$ given by integrating over the joint population measure $\rho(C)$:

$$A_\alpha(\tau) \;=\; \int \mathbb{I}\!\big[F(\tau \mid C, M) \ge \alpha\big]\,d\rho(C)$$

and bounded above by non-cognitive execution ceilings $F \le L_{\max}(M_i, \tau)$ (Axiom **A6**).

---

## 2. Axiomatic Core Summary (`A1–A10`)

*(Full mathematical derivations and theorems reside in [`axiomatic_system.md`](./axiomatic_system.md).)*

| Axiom | Principle | Structural Role in v2.0 |
| :---: | :--- | :--- |
| **A1** | **Objective Structural Complexity** | $K(\tau) = (r, h, k, \nu, e, \Delta t)$ defined independently of IQ scores |
| **A2** | **Finite Parallel Binding & Nesting** | Finite parallel capacity $B_i < \infty$ forces either chunk compression ($L_i$) or serial scaffolding ($E$) |
| **A3** | **Lossy Sub-Threshold Projection** | Capacity deficit triggers projection $\Pi_{h \to h'}$ ($h' \le h_{\text{agent}}$) preserving surface syntax while dropping unbound constraints |
| **A4** | **Monotone Access Ordering** | $C^*(\theta_1) \le C^*(\theta_2) \le C^*(\theta_3) \le C^*(\theta_4) \le C^*(\theta_5) \le C^*(\theta_6)$ spanning ~2.0–2.5$\sigma$ |
| **A5** | **Compositional Reliability Algebra** | Series/O-Ring $F = \prod p_j$ vs. Parallel/Redundant $F = 1 - \prod(1 - p_j)$ |
| **A6** | **Non-$g$ Multiplicative Saturation** | $F \le L_{\max}(M_i, \tau)$ (agency, empirical iteration speed, conscientiousness, physical constraints) |
| **A7** | **Coherence–Correspondence Divergence** | Uncalibrated verbal/formal modeling over long $\Delta t$ creates interior non-monotonic **Midwit dips** ($\partial F/\partial C < 0$) |
| **A8** | **Representational Conservation** | Scaffolds trade complexity coordinates ($r \leftrightarrow k$, or $\theta_6 \to \theta_2$); lossy compression creates boundary failures |
| **A9** | **Manifold Differentiation (SLODR + AI)** | Human positive manifold weakens at high $C$ (ability tilt widens); AI systems lack a positive manifold (jagged frontier) |
| **A10** | **Ecological & Reflexive Coupling** | Strategic systems ($e>0$) exhibit Red-Queen drift ($\dot{\theta} > 0$) and governance-quorum divergence when $A_\alpha(\theta_1) < q$ |

---

## 3. Dimension 1 — Complete 24 Cognitive Skill Domains (8 MECE Clusters)

All 24 domains share the **7-tier vertical scale** (`T0 ≤ 70`, `T1 71–85`, `T2 86–97`, `T3 98–111`, `T4 112–125`, `T5 126–139`, `T6 ≥ 140`, anchored at $\theta_3$, $\alpha = 0.80$).

| ID | Cluster | Skill Domain | Structural Gate | `T1` (71–85) | `T2` (86–97) | `T3` (98–111) | `T4` (112–125) | `T5` (126–139) | `T6` ($\ge 140$) |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **A · Repr.** | **Relational Binding & Arity** | Parallel slots $r$ | Unary | Binary | Ternary | 4-Var Bind | Chunked 4+ | Meta-Symbol |
| **02** | | **Structural Transfer** | Surface-invariant map | Exemplar | Prototype | Schema | Formalism | Isomorph | Cross-Field |
| **03** | | **Info De-Noising & Parsing** | $\text{SNR}$ & exception depth | 1-Cue Look | 2-Cue Match | Multi-Doc | Disembed | Adversarial | Signal Gen |
| **04** | | **Counterfactual Scope** | Decoupling & $\exists \to \forall$ | Literal | 1-Agent If | Nested If | Aggregate | Gen Equilib | Regime Shift |
| **05** | **B · Causal** | **Causal & Feedback Loops** | DAG & cyclicity | Contiguity | 1-Cause | Chain $A\to C$ | Confounder | Feedback | Phase Shift |
| **06** | | **Probability & Fat Tails** | Distributional / ergodic | Anecdote | Binary | Averages | Base Rates | Bayes / Ruin | Knightian |
| **07** | | **Scaling & Ratios** | Non-linear magnitude | Additive | Simple % | Ratios | Compound | Elasticity | Asymptotic |
| **08** | | **Temporal & Stock-Flow** | Time-span & parallel sync | Days–Wks | 1–3 Mo | 1–2 Yr Ser | 2–5 Yr Par | 5–20 Yr Sys | 50 Yr Inst |
| **09** | **C · Social** | **Recursive Theory of Mind** | $k$-order intentionality | Egocentric | 1st-Order | 2nd-Order | $k$-Level | Emergent | Non-Human |
| **10** | | **Incentives & Mechanism** | Endogenous adaptation | Reciprocity | 1-Shot Pay | Prin-Agent | Goodhart | Mechanism | Evol Game |
| **11** | | **Normative Trade-Offs** | Scarcity-invariant values | Tribal | Bilateral | Univ Rules | Scarcity | Meta-Rules | Plural Arch |
| **12** | | **Downward Compression** | Dual-model compilation | Literal Rpt | Vocab Fit | Analogy | Clean Model | $T_5\to T_2$ Tool | Lossless UI |
| **13** | **D · Meta** | **Epistemic Meta-Audit** | Self-instrument audit | Naive Real | Authority | Falsify | Calibrate | Frame Audit | Ontology |
| **14** | | **Generative Synthesis** | Hypothesis compression | Follow Step | Pick Rule | Adapt Edge | Reframe | New Method | New Formal |
| **15** | **E · Percept.** | **Visuospatial Simulation** | 3D/topological frame | 2D Match | 2D Rotate | 3D Rotate | Cross-Sect | Kinematics | $N$-D Topol |
| **16** | | **Perceptual Gestalt (RPD)** | Holistic cue chunking | Single Cue | Feature Scan | Template | Anomaly Gist | Multi-Modal | Expert Sight |
| **17** | | **Sensorimotor Control** | Predictive closed-loop | Ballistic | Slow Track | Bimanual | PID Adapt | Lag-Comp | Polyrhythm |
| **18** | **F · Memory** | **Associative Retrieval** | Cue-sparse indexing | Recognition | Cued Recall | Free Recall | Cross-Link | Far Cue-Free | Lattice Sync |
| **19** | | **Learning & Unlearning** | Sample efficiency / clear | Rote Drill | Guided Rep | Few-Shot | Deliberate | Clear Prior | Meta-Learn |
| **20** | **G · Exec.** | **Attention & Context Stack** | Vigilance & low residue | Single Stim | Short Focus | Dual Track | Deep Stack | Zero-Residue | Multi-Thread |
| **21** | | **Cognitive Reflection** | System-1 lure override | Lure Capture | Post-Catch | Cued Override | Live CRT | Frame Immune | Ambiguity Zen |
| **22** | | **Speed & Latency Triage** | Speed–accuracy Pareto | Slow Serial | Routine Fast | Basic Triage | OODA Loop | Graceful Drop | Real-Time Opt |
| **23** | **H · Hybrid** | **Pragmatic & Craft Taste** | Subtext & quality signal | Literal Tone | Basic Irony | Register Fit | Subtext/Omit | Rhet. Defense | First-Pr. Taste |
| **24** | | **Collective & Human–AI** | Transactive & trust cal. | Solo Follow | Basic Handoff | Interface Cut | Trust Calib. | Multi-Agent | Inst. Mesh |

---

## 4. Dimension 2 — The 10 Elementary Cognitive Operations (`OP1–OP10`)

Each operation transforms the required threshold inside any given domain $d$ by an operational shift $\Delta_{\text{op}}$ (relative to `OP5 Forward Simulation = 0`):

| Code | Operation | Formal Role | Typical $\Delta_{\text{op}}$ (IQ pts) | Human Bottleneck | Current Frontier LLM Profile |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **OP1** | **Encode / Perceive** | Map raw sensory/symbolic input to features | $-12$ | Sensory fidelity / $G_v, G_a$ | High text/code; uneven spatial/embodied |
| **OP2** | **Discriminate** | Separate subtle signal/anomalies from distractors | $-4$ | $d'$ perceptual/semantic sharpness | Strong text; brittle on subtle visual/logical lures |
| **OP3** | **Retrieve / Index** | Recall relevant schema without surface-word cues | $+3$ | Cue-sparse $G_{lr}$ (inert knowledge) | Extreme breadth (`T5–T6`), occasionally confabulatory |
| **OP4** | **Bind / Compose** | Hold $r$ interacting constraints simultaneously | $+5$ | Finite $G_{wm}$ parallel slots ($r \le 4$) | Strong in-context; degrades on long hidden-state chains |
| **OP5** | **Forward Simulate** | Propagate cause/state forward under rules | $0$ *(ref)* | Dynamic updating & step accuracy | Very strong symbolic/code; weaker physical kinematics |
| **OP6** | **Inverse Diagnose** | Infer latent cause from noisy, many-to-one symptoms | $+9$ | Hypothesis pruning & Bayes inversion | Strong textbook differentials; weaker noisy wild debugging |
| **OP7** | **Factor / Decompose** | Cut a tightly coupled system at natural seams | $+11$ | Identifying low-coupling boundaries | Moderate–high with scaffolding; struggles on messy org seams |
| **OP8** | **Verify / Falsify** | Audit candidate outputs against edge cases & invariants | $-6$ to $+6$* | Calibration $\kappa_i$ & adversarial suspicion | Strong formal checks (tests); vulnerable to sycophancy |
| **OP9** | **Compress / Compile** | Convert $T_n$ structure into $T_{n-2}$ tool/heuristic | $+15$ | Dual-modeling truth + receiver mind | Strong summarization; weaker lossless UI/affordance design |
| **OP10** | **Generate / Reframe** | Search unbounded space; invent new formal primitives | $+22$ | Unbounded abduction + taste/rigor | High combinatorial fluency; scarce true paradigm invention |

*\*Note on OP8: Verification of crisp formal proofs sits at $-6$ to $-12$ pts ($\theta_1 \ll \theta_6$); adversarial auditing of deceptive/wicked systems sits at $+6$ to $+12$ pts ($\theta_5$).*

---

## 5. Dimension 3 — The 8 Performance Regimes (`PR1–PR8`)

Psychometrics samples the **zero-load reference corner** (*Peak, Power, Practiced, Single-Shot, Isolated, Benign, Calm, Naked*). Real-world operational regimes shift effective demand by $\Delta_{\text{pr}}$:

| Code | Regime Shift (Reference $\to$ Operational) | Effective Shift $\Delta_{\text{pr}}$ (IQ pts) | Primary Cognitive Channel Taxed |
| :---: | :--- | :---: | :--- |
| **PR1** | **Peak (Maximal) $\to$ Typical (Habitual)** | $+10$ | Epistemic disposition / cognitive reflection (`21`) |
| **PR2** | **Power (Untimed) $\to$ Speeded (Hard Deadline)** | $+8$ | Processing speed & graceful constraint shedding (`22`) |
| **PR3** | **Asymptotic (Practiced) $\to$ Cold-Start (Novel)** | $+11$ | Fluid induction ($G_f$) without compiled chunks (`19`) |
| **PR4** | **Single-Shot $\to$ Sustained 99.9% Vigilance** | $+9$ | Tonic attention, conscientiousness & O-ring error floor (`20`) |
| **PR5** | **Isolated $\to$ Multi-Threaded / Interrupted** | $+8$ | Context-stack integrity & switching-residue resistance (`20`) |
| **PR6** | **Benign (Nature) $\to$ Adversarial (Active Deceiver)** | $+14$ | Recursive ToM, adversarial de-noising & skeptical calibration (`03, 09, 13`) |
| **PR7** | **Calm $\to$ High-Arousal / Cortisol / Status-Threat** | $+12$ | Executive inhibition, working-memory bandwidth & ego detachment (`13, 21`) |
| **PR8** | **Naked Brain $\to$ Tool-Extended / Hybrid Scaffold** | $-10$ to $-22$ | Scaffolding elasticity ($\Delta_E$) & automation trust calibration (`24`) |

---

## 6. Manifold Geometry: SLODR Ability Tilt vs. Human–AI Jagged Frontier

### A. Quantifying Profile Shape (Beyond a Scalar IQ)

For any agent $i$ with domain-level scores $\{c_{i,1}, \dots, c_{i,24}\}$ expressed on the standardized IQ-equivalent scale ($\mu=100, \sigma=15$), v2.0 replaces scalar IQ with a **3-tuple profile signature**:

1. **Mean Elevation ($\bar{c}_i$):** Average capability across the 24 domains.
2. **Profile Dispersion / Jaggedness ($\sigma_i = \text{SD}_d(c_{i,d})$):** Standard deviation across domains.
3. **Manifold Coherence Index ($\text{MCI}_i \in [0, 1]$):**
   $$\text{MCI}_i \;=\; \frac{1}{1 + \sigma_i / 15}$$
   - **Flat Biological Manifold ($\sigma_i \approx 3\text{–}6$, $\text{MCI} \approx 0.71\text{–}0.83$):** Typical human profile near IQ 75–110.
   - **SLODR Right-Tail Tilted Human ($\sigma_i \approx 10\text{–}16$, $\text{MCI} \approx 0.48\text{–}0.60$):** High-$g$ human specialist (e.g., $+3\sigma$ quantitative/spatial tilt paired with $+0.5\sigma$ pragmatic/social or executive score).
   - **Jagged Artificial Frontier ($\sigma_i \approx 22\text{–}35$, $\text{MCI} \approx 0.30\text{–}0.41$):** Frontier LLM exhibiting `T5–T6` symbolic breadth, retrieval, and syntax (`02, 03, 18, OP5`) alongside `T1–T2` physical/sensorimotor embodiment (`15, 17`) and brittle `T3` adversarial/long-horizon self-verification (`08, 13, 21`).

### B. Canonical Reference Profiles (Plotted in `bell_curve_v2_jagged_map.html`)

| Profile Archetype | Mean $\bar{c}$ | Dispersion $\sigma_i$ | $\text{MCI}$ | Peak Domains | Trough Domains |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **1. Median Human (Flat)** | ~100 | ~4 | ~0.79 | Tightly clustered across T2–T3 | Uniform ceiling near T4 |
| **2. SLODR Quant–Spatial Specialist** | ~127 | ~13 | ~0.54 | `01, 04, 05, 06, 07, 15` (T5–T6) | `12, 20, 23` (T3–low T4) |
| **3. SLODR Verbal–Strategic Specialist** | ~127 | ~13 | ~0.54 | `02, 03, 09, 10, 11, 12, 23` (T5–T6) | `07, 15, 17` (T3) |
| **4. Frontier LLM (Jagged)** | ~118 | ~26 | ~0.37 | `02, 03, 07, 18, 22` (T5–T6) | `15, 17, 19, 20, 21` (T1–T3) |
| **5. Synergistic Human + AI Hybrid** | ~136 | ~9 | ~0.63 | `max(H, AI) + Δ_E` where $H \ge \theta_1$ | Collapses to **Midwit-at-Scale** wherever $H < \theta_1$ |

### C. Hybrid Complementarity Law
Let $H_d$ and $A_d$ be the human and AI scores on domain $d$, and let $\theta_1(d)$ be the human’s verification floor on that task:

$$C^{\text{hybrid}}_d \;=\; \begin{cases} \max(H_d, A_d) + \Delta_{\text{syn}}(H_{24}) & \text{if } H_d \ge \theta_1(d) \text{ (calibrated verification)} \\ \min(H_d, A_d) - \delta_{\text{confab}} & \text{if } H_d < \theta_1(d) \text{ (blind automation bias / Midwit-at-Scale)} \end{cases}$$

---

## 7. Collective Aggregation & Institutional Governance Layer

Using Steiner’s 5 aggregation laws over population measure $\rho(C)$:

1. **Additive Tasks:** Output scales with $\mathbb{E}_\rho[C]$.
2. **Disjunctive / Eureka Tasks:** Feasibility scales with $\max_{i \in G} C_i \;\times\; P(\text{group verifies } \theta_1)$.
3. **Conjunctive / O-Ring Tasks:** Feasibility scales with $\min_{i \in G} C_i$ (governed by left tail).
4. **Compensatory / Crowd Tasks:** Noise drops as $1/\sqrt{N}$ *iff* errors are uncorrelated; collapses under tribal cascades.
5. **Discretionary / Institutional Tasks:** Viable iff **Reproduction Floor** tasks stay Redundant at $A \ge 85\%$ (`T1–T2`) while **Governance Verification** satisfies $A(\theta_1) > q$.

---

## 8. Taxonomy v2.0 Formal Task Specification Card (10-Field Audit Schema)

Every task classified under Taxonomy v2.0 must emit a complete 10-field record passing all **12 Meta-Criteria (`MC1–MC12`)**:

```yaml
task_id: "<DOMAIN>-<OP>-<NUM>"
primary_domain: "01..24"
secondary_domains: ["..."]
intrinsic_complexity_K:
  arity_r: 1..6
  mhc_order_h: 7..16
  o_ring_length_k: 1..N
  noise_load_nu: "low | med | high | adversarial"
  endogeneity_e: 0..3
  feedback_lag_dt: "instant | days | months | years | decades"
operation_op: "OP1..OP10"
performance_regime_pr: ["PR1..PR8"]
threshold_coordinates:
  vertical_tier: "T0..T6"
  access_rung: "theta_1..theta_6"
  reliability_alpha: 0.80
  effective_iq_theta: 112
curve_topology:
  archetype: "1..10"
  slope_a: "steep | moderate | flat"
  heuristic_floor_c: 0.0..0.7
  non_g_ceiling_Lmax: 0.0..1.0
  midwit_dip_risk: true | false
  temporal_drift: "stationary | compressing | red_queen"
collapse_signatures:
  T_minus_1: "..."
  T_minus_2: "..."
  midwit_trap_M: "..."
deconfounding_isomorph: "Neutral-domain structural twin prompt"
scaffold_elasticity_delta_E: "-0.5 to -2.0 SD (specify tool class)"
manifold_sensitivity:
  slodr_tilt_dependence: "high | med | low"
  ai_hybrid_mode: "synergistic | verification_bottlenecked | human_dominant"
```
