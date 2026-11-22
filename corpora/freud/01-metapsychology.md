# Chapter 1 · Metapsychological Hard Core & Structural Models

## Overview {#overview}

```entity
id: overview
kind: subtheory
code: FREUD
title: Freudian Psychoanalysis — Architectural Overview
subtitle: Five interlocking subtheories organized across four Lakatosian strata and seven eras (1895–1930)
epistemic_role: subtheory
era: { introduced: 1895, revised: [1897, 1900, 1905, 1915, 1920, 1923, 1930] }
citation: "Standard Edition of the Complete Psychological Works (SE I–XXIV)"
```

Freudian psychoanalysis is not a flat list of concepts, nor a static doctrine. It is a **layered research programme** resting on four Hard Core postulates ([[hc-det]], [[hc-ucs]], [[hc-pleasure]], [[hc-conflict]]), articulated through macro apparatus models that Freud repeatedly rebuilt under clinical anomalies ([[m-seduction]] → [[m-top1]] → [[m-top2]]; [[m-drv1]] → [[m-drv2]]), and instantiated across four major subtheories: [[sub-dreams|Dream Theory]], [[sub-drives|Drives & Psychosexual Development]], [[sub-defenses|Defenses & Psychopathology]], and [[sub-technique|Analytic Technique & Culture]].

## Psychic Determinism {#hc-det}

```entity
id: hc-det
kind: axiom
code: HC1
title: Psychic Determinism
subtitle: No symptom, dream, or slip is accidental
stratum: s0-core
loom_col: c1-premises
epistemic_role: hard_core
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1895 }
citation: "Studies on Hysteria (1895); Psychopathology of Everyday Life (1901)"
```

Every mental event — hysterical conversion, [[p-absurd|manifest dream absurdity]], parapraxes, and [[t-free-assoc|free-associative chains]] — obeys an intelligible causal lineage rather than arising from random somatic noise.

## Dynamic Unconscious {#hc-ucs}

```entity
id: hc-ucs
kind: axiom
code: HC2
title: Dynamic Unconscious
subtitle: Repressed representations remain causally active
stratum: s0-core
epistemic_role: hard_core
classifications: [vp-dynamic, vp-topographical]
era: { introduced: 1895, revised: [1915, 1923] }
citation: "The Unconscious (1915), SE XIV"
```

Unconscious ideas are not dormant memories waiting passively for recall; they are actively excluded from awareness by counter-cathexis while continuing to exert pressure through [[m-repression|Repression]] and symptom formation.

## Pleasure / Constancy Principle {#hc-pleasure}

```entity
id: hc-pleasure
kind: axiom
code: HC3
title: Pleasure / Constancy Principle
subtitle: Psychic apparatus strives to discharge or stabilize excitation
stratum: s0-core
loom_col: c1-premises
epistemic_role: hard_core
classifications: [vp-economic]
era: { introduced: 1895, revised: [1911, 1920] }
citation: "Project (1895); Two Principles of Mental Functioning (1911); Beyond the Pleasure Principle (1920)"
```

Under the economic viewpoint, unpleasure tracks rising unbound excitation and pleasure tracks its discharge. Modified first by the Reality Principle (1911), [[hc-pleasure|the Pleasure Principle]] is bounded in 1920 when [[p-war|Traumatic War Neuroses]] force [[t-repetition|Repetition Compulsion]] and [[m-drv2|Eros vs. Thanatos]].

## Internal Psychic Conflict {#hc-conflict}

```entity
id: hc-conflict
kind: axiom
code: HC4
title: Internal Psychic Conflict
subtitle: Incompatible wishes collide with defense and reality
stratum: s0-core
epistemic_role: hard_core
classifications: [vp-dynamic]
era: { introduced: 1894 }
citation: "The Neuro-Psychoses of Defence (1894), SE III"
```

Psychopathology and ordinary compromise-formations alike emerge from active antagonism between wishes, defenses, and reality constraints rather than passive neurological degeneration.

## Seduction Etiology (Superseded 1897) {#m-seduction}

```entity
id: m-seduction
kind: model
code: M0
title: Seduction Etiology
subtitle: Literal prepubertal sexual trauma as universal cause of hysteria
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-genetic]
era: { introduced: 1896, superseded_at: 1897 }
citation: "The Aetiology of Hysteria (1896), SE III; Letter 69 to Fliess (21 Sept 1897)"
relations:
  - { rel: presupposes, to: hc-det }
```

Freud's 1896 hypothesis traced every adult hysteria to a repressed literal childhood sexual assault. Abandoned in September 1897 when prevalence implausibility and the absence of a reality-marker in the unconscious forced the pivot to [[t-phantasy|Infantile Phantasy & Psychic Reality]].

## First Topography: Ucs / Pcs / Cs {#m-top1}

```entity
id: m-top1
kind: model
code: TOP1
title: First Topography (Ucs / Pcs / Cs)
subtitle: Spatial-functional split by access to consciousness
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-topographical]
era: { introduced: 1900, superseded_at: 1923 }
citation: "The Interpretation of Dreams Ch. VII (1900), SE V"
relations:
  - { rel: presupposes, to: hc-ucs }
  - { rel: presupposes, to: hc-pleasure }
```

Maps psychic conflict along accessibility to awareness (Unconscious primary process, Preconscious, Conscious). Fractured once Freud recognized that [[p-guilt|ego defenses, clinical resistance, and moral guilt]] operate unconsciously, forcing [[m-top2|the Second Topography]].

## First Drive Dualism: Libido vs. Ego-Drives {#m-drv1}

```entity
id: m-drv1
kind: model
code: DRV1
title: Libido vs. Self-Preservative Drives
subtitle: First dual-drive opposition (1905–1920)
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1905, superseded_at: 1920 }
citation: "Three Essays (1905); Instincts and Their Vicissitudes (1915)"
relations:
  - { rel: presupposes, to: hc-conflict }
  - { rel: presupposes, to: hc-pleasure }
```

Contrasts sexual libido against self-preservative ego-instincts. Eroded first by [[t-narcissism|Narcissism]] (1914) showing libido investing the ego itself, then superseded in 1920 by [[m-drv2|Eros vs. Thanatos]].

## Second Drive Dualism: Eros vs. Thanatos {#m-drv2}

```entity
id: m-drv2
kind: model
code: DRV2
title: Eros vs. Thanatos (Life & Death Drives)
subtitle: Binding life forces vs. conservative drive toward quiescence (1920)
stratum: s1-apparatus
epistemic_role: model
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1920, revised: [1930] }
citation: "Beyond the Pleasure Principle Ch. V–VI (1920), SE XVIII"
relations:
  - { rel: supersedes, to: m-drv1, era: 1920 }
  - { rel: revises, to: hc-pleasure, era: 1920 }
  - { rel: derives, to: t-repetition, era: 1920 }
```

Reorganizes drive theory around Eros (binding sexual and self-preservative life drives) opposed to Thanatos (the conservative drive toward inorganic quiescence and outward/inward aggression), later powering [[t-civ-guilt|Civilization & Its Discontents]].

## Second Topography: Id / Ego / Superego {#m-top2}

```entity
id: m-top2
kind: model
code: TOP2
title: Second Topography (Id / Ego / Superego)
subtitle: Functional structural agencies absorbing unconscious defense and guilt (1923)
stratum: s1-apparatus
epistemic_role: model
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id (1923), SE XIX"
relations:
  - { rel: revises, to: m-top1, era: 1923 }
  - { rel: presupposes, to: hc-ucs }
  - { rel: presupposes, to: hc-conflict }
  - { rel: explains, to: p-guilt, era: 1923 }
```

Splits the mind into functional agencies — Id (drive reservoir), Ego (reality mediator deploying unconscious defenses), and Superego (internalized Oedipal/parental authority inherited from [[t-melancholia|Melancholia]] and [[t-oedipus|the Oedipus Complex]]).

## Subtheory Hub: Dream Theory {#sub-dreams}

```entity
id: sub-dreams
kind: subtheory
code: SUB-A
title: Dream Theory & Dream-Work
subtitle: Via regia to the unconscious — wish-fulfillment and its 1920 fracture
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1900, revised: [1920, 1923] }
citation: "The Interpretation of Dreams (1900), SE IV–V"
relations:
  - { rel: presupposes, to: m-top1 }
  - { rel: presupposes, to: hc-pleasure }
  - { rel: presupposes, to: hc-det }
```

Analyzes dreams as compromise-formations linking [[m-dreamwork|Dream-Work]] to [[t-wish|Disguised Wish-Fulfillment]], anchored by [[w-irma|Irma's Injection]] and revised after [[p-war|Traumatic War Neuroses]].

## Subtheory Hub: Drives & Psychosexual Development {#sub-drives}

```entity
id: sub-drives
kind: subtheory
code: SUB-B
title: Drives & Psychosexual Development
subtitle: Infantile sexuality, Oedipal structuring, Narcissism, and Death Drive
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-genetic, vp-economic]
era: { introduced: 1897, revised: [1905, 1914, 1920] }
citation: "Three Essays (1905); On Narcissism (1914)"
relations:
  - { rel: supersedes, to: m-seduction, era: 1897 }
  - { rel: presupposes, to: m-drv1 }
  - { rel: presupposes, to: m-drv2, era: 1920 }
```

Replaces literal seduction with [[t-phantasy|Infantile Phantasy]], [[t-stages|Psychosexual Stages]], [[t-oedipus|the Oedipus Complex]], and [[t-narcissism|Narcissism]].

## Subtheory Hub: Defenses & Psychopathology {#sub-defenses}

```entity
id: sub-defenses
kind: subtheory
code: SUB-C
title: Defenses & Psychopathology
subtitle: Repression, symptom choice across hysteria, obsessional neurosis, and melancholia
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-dynamic, vp-topographical]
era: { introduced: 1895, revised: [1915, 1917, 1926] }
citation: "Repression (1915); Mourning and Melancholia (1917); Inhibitions, Symptoms and Anxiety (1926)"
relations:
  - { rel: presupposes, to: hc-conflict }
  - { rel: presupposes, to: hc-ucs }
  - { rel: presupposes, to: m-top2, era: 1923 }
```

Traces how distinct ego defenses — [[m-repression|Repression]], [[m-projection|Projection]], [[m-reaction|Reaction-Formation & Isolation]], and [[m-disavowal|Disavowal]] — generate specific clinical syndromes ([[p-hysteria|Hysteria]], [[t-obsessional|Obsessional Neurosis]], [[t-melancholia|Melancholia]]).

## Subtheory Hub: Analytic Technique & Culture {#sub-technique}

```entity
id: sub-technique
kind: subtheory
code: SUB-D
title: Analytic Technique & Cultural Theory
subtitle: Free association, transference, working-through, and civilizational guilt
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1905, revised: [1914, 1921, 1930] }
citation: "Papers on Technique (1911–1915); Group Psychology (1921); Civilization and Its Discontents (1930)"
relations:
  - { rel: presupposes, to: hc-det }
  - { rel: presupposes, to: m-top2, era: 1923 }
  - { rel: presupposes, to: m-drv2, era: 1920 }
```

Connects the clinical laboratory ([[t-free-assoc|Free Association]], [[t-transference|Transference]], [[t-working-through|Working-Through]]) to Freud's cultural diagnostics ([[t-group-psych|Group Psychology]] and [[t-civ-guilt|Civilization & Its Discontents]]).
