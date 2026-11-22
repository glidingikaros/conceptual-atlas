# Complete Theoretical Taxonomy of Intelligence-Gated Task Feasibility, Cognitive Thresholds, and Meta-Criteria

> **Scope:** A formal, domain-general theoretical framework classifying **what cognitive skills are gated by intelligence**, **where and how thresholds emerge across human (and artificial) populations**, **what mathematical shapes task feasibility takes**, **how micro-thresholds aggregate into civilizational dynamics**, and **what meta-criteria govern valid classification and inference** in this domain.

---

## Module I — Formal Ontological Primitives

To avoid conflating raw mental capacity, domain knowledge, task design, and motivation, the domain rests on four distinct primitives:

1. **Latent Cognitive Capacity Vector ($C$):**
   Decomposed via Cattell–Horn–Carroll (CHC) theory and cognitive architecture into:
   - $G_f$ — Fluid reasoning & novel pattern induction
   - $G_{wm}$ — Working-memory parallel relational binding (Halford’s relational arity)
   - $G_c$ — Crystallized chunk library (compressed schemas that reduce online arity)
   - $G_s$ — Processing speed & attentional control
   - $G_v$ — Visuospatial & structural simulation
   - $G_{\text{exec}}$ — Executive inhibition (suppressing intuitive System-1 defaults / cognitive reflection)

2. **Observer-Independent Task Complexity Vector ($K_\tau$):**
   Intrinsic structural properties of task $\tau$, defined *without* circular reference to IQ:
   - **Relational arity ($r$):** Number of variables that must be bound simultaneously in parallel.
   - **Hierarchical nesting order ($h$):** Commons’ MHC order (actions coordinating lower-order actions).
   - **Serial coupling length ($k$):** Number of error-intolerant sequential steps (O-ring depth).
   - **Signal-to-noise ratio ($\text{SNR}$):** Ratio of task-relevant cues to salient distractors / deceptive framing.
   - **Endogeneity & reflexivity ($e$):** Whether the environment reacts strategically or structurally to the agent’s action.
   - **Horizon & feedback delay ($\Delta t$):** Time elapsed between decision and unambiguous empirical correction.

3. **Environmental & Tool Scaffolding ($E$):**
   External memory, formal notation, checklists, software UIs, institutional guardrails, division of cognitive labor, and AI copilots that transform $K_\tau$ (typically converting parallel arity $r$ into serial steps $k$, or replacing generation with verification).

4. **Non-$g$ Execution State ($M$):**
   Agency/initiation, conscientiousness, epistemic disposition (Stanovich’s *mindware* & calibration), emotional regulation, physical/material resources, and coalition incentives.

### Feasibility vs. Population Accessibility

- **Agent-Level Feasibility:**
  $$F(\tau \mid C, E, M) = P(\text{success on } \tau \mid C, E, M)$$
- **Population Accessibility at Reliability Standard $\alpha$** *(e.g., Gottfredson/NALS uses $\alpha = 0.80$)*:
  $$A(\tau, \alpha, E) = \int \mathbb{I}\!\big[F(\tau \mid C, E) \ge \alpha\big]\,\rho(C)\,dC$$

*Key Distinction:* **Feasibility** is a conditional probability curve over intelligence; **accessibility** is the population mass sitting above a chosen reliability cut-point $\alpha$ under a given scaffolding environment $E$.

---

## Module II — Complete 14-Domain Cognitive Skill Taxonomy (60+ Micro-Skills)

Organized into **four MECE macro-clusters**, each skill domain lists its constituent micro-skills, the structural mechanism that gates it, and its characteristic **sub-threshold collapse** when an agent operates one tier below the requirement.

### Cluster A — Representational & Symbolic Mechanics *(The Substrate)*

| # | Skill Domain | Granular Micro-Skills | Structural Gate | Characteristic Sub-Threshold Collapse |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Relational Binding & Working-Memory Arity** | Unary categorization $\to$ binary comparison $\to$ ternary transitivity/class inclusion $\to$ quaternary simultaneous constraint satisfaction $\to$ hierarchical chunk compression | Parallel variable slots ($r = 1 \dots 4+$) before chunking | **Variable dropping:** holds 2–3 constraints steady while silently violating the 4th |
| **2** | **Abstraction, Generalization & Structural Transfer** | Concrete exemplars $\to$ prototype categories $\to$ functional schemas $\to$ domain-free formalisms $\to$ cross-domain structural isomorphism | Decoupling invariant deep structure from surface domain skin | **Surface-similarity capture:** fooled by superficial analogy; unable to recognize identical structure in a new domain |
| **3** | **Information De-Noising, Parsing & Synthesis** | Literal single-cue lookup $\to$ multi-cue match under light distractors $\to$ reconciling conflicting multi-document rules $\to$ extracting unstated premises $\to$ de-embedding adversarial framing | Attentional filtering & $\text{SNR}$ extraction | **Salience/keyword capture:** latches onto loudest emotional cue or distractor; fails piecewise exceptions |
| **4** | **Counterfactual, Modal & Scope Scaling** | Actual present $\to$ single-agent hypothetical $\to$ nested conditional (*if $X$, then if $Y$*) $\to$ aggregate/distributional shift $\to$ general-equilibrium endogenous shift $\to$ reflexive regime-change counterfactuals | Decoupling mental simulation from reality & shifting quantifier scope ($\exists \to \forall$) | **Literalism** (*“but my rent isn’t 55%”*) $\to$ **Fallacy of composition** (*“just get a better job”*) $\to$ **Partial-equilibrium blindness** |

### Cluster B — Causal, Quantitative & Systemic Modeling *(The World Model)*

| # | Skill Domain | Granular Micro-Skills | Structural Gate | Characteristic Sub-Threshold Collapse |
| :-: | :--- | :--- | :--- | :--- |
| **5** | **Causal & Mechanistic Reasoning** | Temporal contiguity $\to$ linear chain ($A \to B \to C$) $\to$ conjunctive/disjunctive sufficiency $\to$ confounders, mediators & colliders (DAGs) $\to$ coupled feedback loops, delays, hysteresis & phase transitions | Non-linear graph topology & feedback depth | **Monocausal attribution;** mistaking proximal trigger for root cause; ignoring Cobra / Goodhart feedback |
| **6** | **Probabilistic, Statistical & Distributional Reasoning** | Single anecdote $\to$ binary certainty $\to$ base rates & central tendency $\to$ variance, skew, fat tails & regression to the mean $\to$ Bayesian updating, survivorship/selection/Simpson’s paradox $\to$ non-ergodicity, absorbing barriers & Knightian uncertainty | Distributional representation vs. point estimates | **Anecdote refutation** (*“my uncle smoked to 95”*); confusing $P(A \mid B)$ with $P(B \mid A)$; confusing ensemble EV with time-average survival |
| **7** | **Quantitative, Proportional & Scaling Intuition** | Additive arithmetic $\to$ ratios & percentages $\to$ rates of change & exponential compounding $\to$ elasticities, dimensional analysis & power-law scaling $\to$ constrained multi-objective optimization & asymptotic sensitivity | Multiplicative & non-linear magnitude mental models | **Linear extrapolation of exponentials;** percentage-point vs. relative-% confusion; ignoring orders of magnitude |
| **8** | **Spatiotemporal, Dynamic & Horizon Modeling** | Immediate stimulus (minutes–days) $\to$ concrete routines (weeks–3 mo) $\to$ diagnostic branching (3–12 mo) $\to$ serial projects (1–2 yr) $\to$ parallel interacting workstreams (2–5 yr) $\to$ open-system institutional evolution (5–50+ yr) | Jaques’ Time-Span & parallel path synchronization | **Horizon truncation:** optimizing this quarter’s metric while liquidating compounding long-term capital; big-bang rewrite fantasies |

### Cluster C — Social, Strategic & Normative Intelligence *(The Multi-Agent World)*

| # | Skill Domain | Granular Micro-Skills | Structural Gate | Characteristic Sub-Threshold Collapse |
| :-: | :--- | :--- | :--- | :--- |
| **9** | **Theory of Mind & Recursive Mentalizing** | Egocentric projection $\to$ 1st-order desire/belief $\to$ 2nd-order recursive belief (*what $B$ thinks $A$ thinks*) $\to$ $k$-level strategic depth & common knowledge $\to$ modeling non-human/emergent/institutional optimizers | Recursive embedding depth ($k$-order intentionality) | **Intentionality collapse:** assuming others share your information state; anthropomorphizing emergent systems as a single villain |
| **10** | **Game Theory, Incentives & Mechanism Design** | Direct bilateral reciprocity $\to$ 1-shot direct incentives $\to$ principal-agent & moral hazard $\to$ equilibrium selection, Schelling points & adversarial adaptation $\to$ incentive-compatible mechanism & governance architecture | Endogenous counter-optimization ($e > 0$) | **Naive intent attribution:** attributing equilibrium outcomes to malice/virtue; designing rules that break on first contact with self-interested agents |
| **11** | **Normative, Ethical & Trade-Off Architecture** | Tribal loyalty / punishment avoidance $\to$ concrete bilateral fairness $\to$ universalizable rule consistency $\to$ Pareto trade-offs under physical scarcity $\to$ constitutional meta-rules reconciling irreconcilable value pluralism | Holding scarcity constraints invariant while optimizing values | **Zero-trade-off moralizing:** judging policy by stated benevolence rather than rationing equilibrium; treating resource scarcity as willpower failure |
| **12** | **Communicative & Pedagogical Compression** *(Downward Translation)* | Literal report $\to$ audience vocabulary adjustment $\to$ analogy calibration $\to$ lossless structural simplification $\to$ compiling $T_n$ truths into $T_{n-2}$-executable heuristics/interfaces without fatal edge-case distortion | Simultaneous dual-model tracking (truth model + receiver’s cognitive model) | **Curse of knowledge** (jargon dump incomprehensible below $T_n$) OR **lossy oversimplification** (pop-myth that fails catastrophically in edge cases) |

### Cluster D — Self-Referential, Epistemic & Generative Intelligence *(The Meta-Layer)*

| # | Skill Domain | Granular Micro-Skills | Structural Gate | Characteristic Sub-Threshold Collapse |
| :-: | :--- | :--- | :--- | :--- |
| **13** | **Epistemic Calibration & Meta-Cognition** | Naive realism $\to$ authority/consensus deference $\to$ empirical hypothesis falsification $\to$ map-vs-territory, probabilistic calibration, steelmanning & self-bias auditing $\to$ ontological/index-number critique & model-boundary awareness | Second-order modeling of one’s own cognitive instrument | **Object-level capture:** arguing passionately *inside* an ill-posed metric/frame; constructing unfalsified high-IQ rationalizations (**Midwit Trap**) |
| **14** | **Generative Synthesis & Problem Formulation** | Following given procedure $\to$ selecting known method $\to$ adapting method to edge case $\to$ reframing ill-posed problem $\to$ inventing novel formalisms/abstractions that *lower* downstream $g$-requirements for everyone else | Unbounded hypothesis-space search + compression | **Method fixation:** applying familiar formulas to structurally incompatible problems; mistaking clever variation for paradigm-level compression |

---

## Module III — Complete Threshold Architecture

A complete taxonomy separates **vertical complexity tiers** (how complex the structure is) from **functional depth thresholds** (how deeply an agent can access a *given* task).

### A. Seven-Tier Vertical Stratification (`T0` – `T6`)

*(IQ anchors represent approximate **80% unassisted reliability at Prompted Execution ($\theta_3$)**, synthesized from Gottfredson 1997 / NALS–PIAAC, Commons’ MHC, Halford’s RC, and Jaques’ SST.)*

| Tier | Approx. IQ Band | Band Share | Accessible Pool ($\ge$ floor) | Parallel Arity / MHC / SST | Core Unlocked Operators | Signature Failure on $(T+1)$ Tasks |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| **T0** | $\le 70$ | ~2.3% | 100% | Unary–Binary / Pre-Primary (7–8) / Pre-Stratum I | Direct sensory-motor routines, single-step concrete execution under supervision | Cannot generalize rules across minor context changes |
| **T1** | 71–85 | ~13.6% | ~97.7% | Binary–Low Ternary / Primary–Concrete (8–9) / Low Stratum I | Literal single-cue lookup, concrete bilateral rules, rote mastery learning | **Premise refusal / Literalism** (*Luria’s 1931 syllogism / single hypothetical rejection*) |
| **T2** | 86–97 | ~28% | ~84% | Ternary / Abstract (10) / Stratum I–II (Declarative–Cumulative) | Single-agent counterfactuals, 2-cue matching with light distractors, hands-on procedure chains | Drops conditional exceptions; overwhelmed by conflicting multi-source rules |
| **T3** | 98–111 | ~35% | ~55% | High Ternary–Low Quaternary / Formal (11) / Stratum II–III (Serial $A \to B \to C$) | Multi-document rule integration, linear causal logic, single-variable algebra & schedules | **Fallacy of composition** (collapses aggregate shifts to individual advice); base-rate neglect |
| **T4** | 112–125 | ~17% | ~21% | Quaternary / Systematic (12) / Stratum III–IV (Parallel streams) | Distributional hypotheticals, base rates, selection bias, feedback loops, 4-variable parallel binding | **Partial-equilibrium / single-system capture:** models one system cleanly but misses cross-institutional coupling or strategic meta-adaptation |
| **T5** | 126–139 | ~3.8% | ~4.2% | Chunked Meta-Quaternary / Metasystematic (13) / Stratum V–VI | Coupled general equilibria, mechanism design, adversarial eval awareness, ontological frame audits | **Paradigm conservatism:** optimizes brilliantly *within* existing formalisms but struggles to invent new representational primitives |
| **T6** | $\ge 140$ | ~0.4% | ~0.4% | Recursive Meta-Compression / Paradigmatic–Cross-Paradigmatic (14–16) / Stratum VII+ | Novel formalisms, reconciling incompatible paradigms, deep cross-domain isomorphism, generative compression | Vulnerable to **isolation/communication failure** (downward translation breakdown) or untethered abstraction when divorced from empirical feedback |

### B. Six Functional Access Thresholds for the *Same* Task ($\theta_1 \dots \theta_6$)

Any single task $\tau$ does not have *one* intelligence threshold—it has a **six-rung access staircase** spanning roughly **2.0 to 2.5 standard deviations** from bottom to top:

| Threshold | Mode of Access | Typical Shift vs. $\theta_3$ | Operational Definition |
| :---: | :--- | :---: | :--- |
| **$\theta_1$** | **Passive Recognition / Verification** | $-0.8\sigma$ to $-1.2\sigma$ | Can follow and assent to a worked step-by-step explanation *(NP-verification analogue)* |
| **$\theta_2$** | **Scaffolded Execution** | $-0.4\sigma$ to $-0.8\sigma$ | Executes accurately when parallel arity is externalized via checklists, UI constraints, or spreadsheets |
| **$\theta_3$** | **Prompted / Cued Execution** | $0.0\sigma$ *(Lab baseline)* | Executes unassisted when the problem is cleanly bounded and the relevant abstraction is named |
| **$\theta_4$** | **Spontaneous Framing (In-the-Wild)** | $+0.6\sigma$ to $+1.0\sigma$ | Unprompted, selects the right abstraction amid real-world noise, ambiguity, and competing frames |
| **$\theta_5$** | **Adversarial / High-Stress Robustness** | $+1.0\sigma$ to $+1.5\sigma$ | Maintains execution under time pressure, emotional arousal, deceptive framing, or social coalition pressure |
| **$\theta_6$** | **Generative Invention / Compression** | $+1.5\sigma$ to $+2.5\sigma$ | Invents the abstraction from scratch *or* compiles it into a $\theta_2$-accessible tool/heuristic for others |

> **Critical Corollary:** In public discourse, a claim that *"only 5% of people can engage with this argument"* ($\theta_4/\theta_5$) and a psychometric finding that *"25% can solve it on a test"* ($\theta_3$) or *"55% nod along to a clear video explaining it"* ($\theta_1$) can all be **simultaneously true** for the exact same task.

---

## Module IV — Ten Mathematical Archetypes of Task Feasibility $F(\tau \mid g)$

| # | Archetype | Parametric Structure | Mechanism | Real-World Examples |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Hard Step / Relational Cliff** | $\sigma\!\big(a(g - \theta)\big),\; a \gg 1$ | Discrete arity or recursive embedding gate | Counterfactual syllogisms, fallacy of composition, formal proof comprehension |
| **2** | **Graded Reliability Logistic** | $\sigma\!\big(a(g - \theta)\big),\; a \sim 1$ | Continuous error-rate decay under moderate noise | NALS/PIAAC everyday tasks: dosing regimens, comparing contracts, avoiding errors |
| **3** | **O-Ring Multiplicative Cascade** | $\prod_{i=1}^k p_i(g) \approx p(g)^k$ | Unforgiving serial coupling turns gentle curves into cliffs | Tax/regulatory compliance, small-business ops, multi-module software launches |
| **4** | **Redundant / Error-Tolerant Parallel** | $1 - \prod_{i=1}^k \big(1 - p_i(g)\big)$ | Institutional backups, guardrails, and review layers shift effective $\theta$ *leftward* | Commercial aviation checklists, automated bank overdraft guards, double-entry accounting |
| **5** | **Threshold + Non-$g$ Saturation Ceiling** | $L_{\max}\cdot \sigma\!\big(a(g - \theta)\big),\; L_{\max} < 1$ | Intelligence unlocks entry; physical iteration, agency, or luck caps asymptotic performance | Hardware engineering iteration *(Eriksen’s Substack thesis)*, sales, skilled trades |
| **6** | **Convex Uncapped Right-Tail Frontier** | Super-linear value $V(g)$ for $g > +2\sigma$ | Winner-take-most leverage in open-ended search spaces | Pure mathematics, novel algorithms, frontier theory, asymmetric macro strategy |
| **7** | **Tool-Shifted / Scaffoldable Left-Shift** | $F(\tau \mid g, E') \approx F(\tau \mid g + \Delta_E, E_0)$ | Externalizing working memory shifts threshold left by 1–2$\sigma$ | GPS navigation, calculators, type checkers, tax software, structured AI workflows |
| **8** | **Inverted-U / Midwit Over-Abstraction Dip** | Local minimum around $+1\sigma$–$+2\sigma$ | Verbal/formal model-building outruns empirical falsification & feeds motivated reasoning | Over-parameterized ML pipelines, fad management theories, ideological rationalization |
| **9** | **Bimodal / Two-Strategy Equifinality** | High $F$ via cultural heuristic (low $g$) OR first principles (high $g$), trough between | Evolutionary/traditional heuristics encode compressed equilibrium wisdom that mid-tier reasoners prematurely discard | Traditional savings/diet/social norms vs. naive mid-tier optimization vs. deep first-principles rediscovery |
| **10** | **Adversarial / Red-Queen Drift** | $\theta(t) = \theta_0 + \gamma(t)$ rising endogenously | Competitors, scammers, markets, and AI raise environmental complexity dynamically | Financial alpha generation, cybersecurity/phishing defense, frontier AI safety evals |

---

## Module V — Systemic & Civilizational Aggregation Laws

Individual feasibility curves generate emergent macro-phenomena when aggregated across institutions:

1. **The Complexity–Democracy Divergence Law:**
   As institutional, financial, and technological complexity $K_{\text{civ}}(t)$ grows while population $\rho(C)$ remains approximately stationary, the accessible voter fraction $A(K_{\text{civ}}, \alpha)$ shrinks monotonically. Once $A < 50\%$ for core governance questions (monetary policy, pension math, land-use incidence), majoritarian feedback loops systematically reward **T2/T3 narrative collapses** over T4/T5 equilibrium solutions.

2. **The Verification–Generation Asymmetry in Governance:**
   Institutions remain democratically self-correcting whenever **verification is cheap** ($\theta_1 \ll \theta_6$: voters don’t need to build bridges to see whether a bridge collapsed). They enter structural failure whenever **even outcome attribution requires T4+ causal inference** ($\theta_1 \approx \theta_4$: delayed multi-decade fiscal, demographic, or monetary feedback loops where causal blame is easily misattributed).

3. **The Historical Compression Ratchet (Equalizers vs. Amplifiers):**
   - **T6 $\to$ T2 Compression (Equalizers):** Paradigm breakthroughs (Arabic numerals, double-entry accounting, sanitation rules, GPS, modern compilers) compress once-elite tasks into T2/T3 routines, expanding civilization’s productive base.
   - **Execution-Offloading Tools (Amplifiers):** Tools that automate *execution* while leaving *framing, verification, and problem formulation* ($\theta_4/\theta_5$) to the user (spreadsheets, software, LLMs) simultaneously raise the floor on routine tasks *and* steepen convex returns at the right tail.

4. **The Civilizational Reproduction Floor Law:**
   A stable society must engineer its **baseline life-reproduction bundle** (earning a household-supporting wage, securing housing, maintaining health, navigating legal compliance) to exhibit **Redundant / Error-Tolerant** curves with accessibility $A \ge 85\%$ (T1–T2). When bureaucracy, housing scarcity, or financialization converts baseline life into an **O-Ring T4+ cascade**, social cohesion and fertility erode even if aggregate GDP rises.

---

## Module VI — Twelve Formal Meta-Criteria (Governing Any Taxonomy or Threshold Claim)

Without strict meta-criteria, intelligence-threshold frameworks degenerate into unfalsifiable folklore, elitist circularity, or category errors. Every threshold claim, diagnostic item, or taxonomy in this domain must be audited against **12 Meta-Criteria** across 4 families:

### Family 1 — Construct & Psychometric Validity

1. **Non-Circular Complexity Grounding:**
   Task complexity $K_\tau$ *must* be specified via independent structural invariants (relational arity $r$, MHC nesting order $h$, causal loop count, coupling length $k$, $\text{SNR}$)—never circularly defined as *"tasks correlated with high IQ."*
2. **Construct Purity ($g$-Isolation):**
   Claims of an intelligence ceiling must separate general processing limits ($G_f, G_{wm}$) from four primary confounders:
   - Crystallized vocabulary / jargon familiarity ($G_c$)
   - Formal schooling norms (*Luria / Flynn abstraction habit*)
   - Conversational pragmatics (*Gricean implicature*)
   - Emotional or coalition-status motivation (*Stanovich’s myside bias*)
3. **Cross-Domain Isomorphism Invariance:**
   A genuine $g$-gated threshold must replicate on a **structurally isomorphic** task stripped of specialized vocabulary and political salience. Failure in domain $X$ paired with success on its neutral isomorph $X'$ diagnoses **Domain Décalage (`D`)** or **Motivated Suppression (`I`)**, *not* a hard capacity cliff.
4. **Parametric Curve Fidelity (Anti-Binaries):**
   Every claim must state (a) whether the feasibility function is a steep cliff ($a \gg 1$) or a smooth graded slope ($a \sim 1$), and (b) the **explicit reliability cut-point $\alpha$** (e.g., 50% vs. 80% vs. 95% success) attached to any quoted IQ band.

### Family 2 — Epistemic & Empirical Falsifiability

5. **Collapse-Signature Specificity:**
   A valid threshold hypothesis must predict the **specific structural projection** ($T_n \to T_{n-1}$) exhibited by sub-threshold agents (e.g., composition fallacy, literal refusal, base-rate inversion)—not merely lower accuracy.
6. **Access-Depth Disambiguation ($\theta_1 \dots \theta_6$):**
   Every accessibility figure must declare *which* of the six functional access thresholds is measured. Treating a failure of **spontaneous framing ($\theta_4$)** as proof of inability to **verify when explained ($\theta_1$)** is a fatal meta-error.
7. **Reference-Class & Tail-Extrapolation Honesty:**
   Population accessibility estimates $A(\tau)$ must specify the reference population (general public vs. graduates vs. specialists), propagate psychometric measurement error ($\text{SEM} \approx 3\text{–}5$ IQ points), and flag extreme-tail uncertainty beyond $\pm 2.5\sigma$ where normality and test ceilings degrade.
8. **Midwit / Non-Monotonicity Symmetry Audit:**
   The taxonomy must actively test for **non-monotonic feasibility** (Archetypes 8 & 9: where higher abstraction degrades real-world accuracy via overfitting or ideological rationalization), blocking the *"intelligence chauvinism"* fallacy that $\partial F / \partial g \ge 0$ everywhere.

### Family 3 — Dynamic & Ecological Completeness

9. **Scaffold Elasticity / Compressibility Score ($\Sigma_\tau$):**
   Every task classification must report how far its threshold can be shifted leftward ($\Delta_E$ in $\sigma$ units) via notation, checklists, UI redesign, or AI copilots—separating **irreducible cognitive cliffs** from **hostile interface design**.
10. **Non-$g$ Bottleneck Accounting:**
    Every applied task must declare its asymptotic saturation ceiling $L_{\max}$ and binding non-$g$ co-factors (agency, conscientiousness, empirical iteration speed, capital, physical latency) so intelligence is never modeled as sufficient where it is only an entry gate.
11. **Temporal / Red-Queen Stationarity Audit:**
    Distinguish **stationary physical/mathematical thresholds** (constant over decades) from **endogenous adversarial thresholds** ($\theta(t)$ drifting upward under strategic competition, e.g., markets, security, AI benchmarks).

### Family 4 — Inference & Ethical Guardrails

12. **Distributional-to-Individual Non-Determinism (Ecological Guardrail):**
    Population accessibility distributions govern **macro institutional design, communication strategy, and statistical priors**—they never warrant asserting a hard personal ceiling on a specific individual without direct, multi-stage, de-confounded evidence (avoiding the exact mirror-image fallacy of confusing a population distribution with an individual point case).

---

## Module VII — Meta-Audit Checklist for Classifying Any New Task $\tau$

When adding a new task or real-world cognitive bottleneck to this taxonomy, complete this 8-field specification card:

1. **Primary & Secondary Skill Domains:** Map to Module II (Domains 1–14).
2. **Independent Complexity Profile ($K_\tau$):** Specify arity $r$, MHC order $h$, O-ring chain length $k$, $\text{SNR}$, endogeneity $e$, and feedback lag $\Delta t$.
3. **Target Tier & Access Rung:** Assign vertical tier (`T0`–`T6`) + explicit access rung ($\theta_1 \dots \theta_6$) + reliability cut-point $\alpha$.
4. **Feasibility Curve Archetype:** Assign from Module IV (1–10) and note any non-$g$ saturation ceiling $L_{\max}$.
5. **Predicted Collapse Ladder:** Write exact $T_{n-1}$ and $T_{n-2}$ failure signatures.
6. **De-Confounding Isomorph:** Provide a neutral-domain structural twin to separate $g$ from `P`, `D`, and `I`.
7. **Scaffold Elasticity ($\Sigma_\tau$):** Estimate $\Delta_E$ achievable via checklists, UI, institutional guardrails, or AI assistance.
8. **Systemic / Governance Impact:** Note whether $\theta_1 \ll \theta_6$ (democratically verifiable) or $\theta_1 \approx \theta_4$ (prone to institutional feedback collapse).
