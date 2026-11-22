# Chapter 5 · Subtheory D: Analytic Technique & Cultural Theory

## Clinical Blocking & Repeating Instead of Remembering {#p-repeat-clinic}

```entity
id: p-repeat-clinic
kind: phenomenon
code: T-P1
title: Acting Out & Resistance in Analysis
subtitle: Patients enact repressed relationships onto the analyst instead of recalling them
subtheory: sub-technique
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-dynamic]
era: { introduced: 1905, revised: [1914] }
citation: "Remembering, Repeating and Working-Through (1914), SE XII"
```

Rather than calmly remembering forgotten conflicts, patients stall free association and re-enact intense love, hostility, or dependency directly toward the analyst.

## Mass Conformity & Civilizational Discontent {#p-civilization}

```entity
id: p-civilization
kind: phenomenon
code: T-P2
title: Crowd Regression & Chronic Social Guilt
subtitle: Irrational mass obedience and rising unhappiness despite material progress
subtheory: sub-technique
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1921, revised: [1930] }
citation: "Group Psychology (1921); Civilization and Its Discontents (1930)"
```

Explains why intelligent individuals regress emotionally in organized crowds and why modern civilization generates pervasive guilt and malaise even as external dangers recede.

## Fundamental Rule: Free Association {#t-free-assoc}

```entity
id: t-free-assoc
kind: mechanism
code: T-M1
title: Free Association & Evenly-Suspended Attention
subtitle: Replacing hypnosis with uncensored verbal drift
subtheory: sub-technique
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic]
era: { introduced: 1895, revised: [1912] }
citation: "Recommendations to Physicians Practising Psycho-Analysis (1912), SE XII"
relations:
  - { rel: presupposes, to: hc-det }
  - { rel: presupposes, to: hc-ucs }
```

Operationalizes [[hc-det|Psychic Determinism]]: by suspending conscious selection, the patient's associative detours and sudden silences reveal where [[m-repression|resistance]] guards repressed material.

## Transference & Transference Neurosis {#t-transference}

```entity
id: t-transference
kind: thesis
code: T-T1
title: Transference — From Obstacle to Therapeutic Engine
subtitle: Displaced infantile prototypes re-enacted live inside the analytic frame
subtheory: sub-technique
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1905, revised: [1912, 1914] }
citation: "The Dynamics of Transference (1912), SE XII"
relations:
  - { rel: presupposes, to: t-free-assoc }
  - { rel: explains, to: p-repeat-clinic }
  - { rel: derives, to: t-oedipus }
```

Initially treated as an unwelcome interference (missed in [[w-dora|Dora]]), [[t-transference|Transference]] becomes the central therapeutic arena where infantile conflicts become directly observable and revisable.

## Remembering, Repeating & Working-Through (1914) {#t-working-through}

```entity
id: t-working-through
kind: thesis
code: T-T2
title: Working-Through (Durcharbeiten)
subtitle: Intellectual interpretation alone never dissolves resistance
subtheory: sub-technique
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1914 }
citation: "Remembering, Repeating and Working-Through (1914), SE XII"
relations:
  - { rel: presupposes, to: t-transference, era: 1914 }
  - { rel: explains, to: p-repeat-clinic, era: 1914 }
```

Revises early cathartic optimism: simply telling a patient the repressed meaning fails; change requires patiently working through lived resistances repeatedly inside [[t-transference|the Transference]].

## Group Psychology & Shared Ego-Ideal (1921) {#t-group-psych}

```entity
id: t-group-psych
kind: thesis
code: T-T3
title: Group Psychology — Leader as Shared Ego-Ideal
subtitle: Collective bonds form via libidinal identification around a common external ideal
subtheory: sub-technique
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-topographical, vp-economic]
era: { introduced: 1921 }
citation: "Group Psychology and the Analysis of the Ego (1921), SE XVIII"
relations:
  - { rel: presupposes, to: t-narcissism, era: 1921 }
  - { rel: explains, to: p-civilization, era: 1921 }
```

Explains mass cohesion (army, church, crowds) as individuals placing the same leader in the slot of their Ego-Ideal (later [[m-top2|Superego]]) and consequently identifying with one another.

## Civilization & Structural Guilt (1930) {#t-civ-guilt}

```entity
id: t-civ-guilt
kind: thesis
code: T-T4
title: Civilization & Its Discontents (1930)
subtitle: Society contains Thanatos by redirecting aggression inward through the Superego
subtheory: sub-technique
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-economic, vp-topographical]
era: { introduced: 1930 }
citation: "Civilization and Its Discontents Ch. VII–VIII (1930), SE XXI"
relations:
  - { rel: presupposes, to: m-drv2, era: 1930 }
  - { rel: presupposes, to: m-top2, era: 1930 }
  - { rel: explains, to: p-civilization, era: 1930 }
```

Synthesizes [[m-drv2|Eros vs. Thanatos]] with [[m-top2|the Second Topography]]: civilization suppresses outward human aggression by installing it inside the individual as a harsh Superego, trading security for structural guilt.

## Clinical Counter-Warrant: Dora Case (1905) {#w-dora}

```entity
id: w-dora
kind: case_warrant
code: T-W1
title: Case — Dora (1905)
subtitle: Abrupt termination exposing missed transference as decisive technical lesson
subtheory: sub-technique
loom_col: c3-warrants
epistemic_role: case_warrant
era: { introduced: 1905 }
citation: "Fragment of an Analysis of a Case of Hysteria (1905), SE VII"
relations:
  - { rel: evidenced_by, to: t-transference }
  - { rel: evidenced_by, to: t-working-through }
```

Dora's abrupt 11-week walkout forced Freud to recognize that intellectual decoding of symptoms fails unless [[t-transference|transference]] onto the analyst is interpreted in time.
