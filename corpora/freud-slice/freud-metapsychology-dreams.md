---
id: freud-slice
title: Freudian Psychoanalysis — Vertical Slice
subtitle: Metapsychological Hard Core, Dream Theory, and the 1920/1923 Structural Revision
version: "0.1"
updated: "2026-11-22"
kind: theory
editable: true

eras:
  - id: era-1897
    year: 1897
    label: "1897 · Abandonment of Seduction"
    summary: "Freud abandons literal seduction etiology (Fliess Letter 69) and anchors neurosis in infantile phantasy."
  - id: era-1900
    year: 1900
    label: "1900 · Dreams & First Topography"
    summary: "First Topography (Ucs/Pcs/Cs) and Dream-Work lock in under the Pleasure Principle."
  - id: era-1920
    year: 1920
    label: "1920 · Beyond the Pleasure Principle"
    summary: "War neuroses and Fort-Da force Repetition Compulsion and Eros/Thanatos dualism."
  - id: era-1923
    year: 1923
    label: "1923 · Second Topography"
    summary: "Unconscious ego defenses and guilt force the structural model (Id / Ego / Superego)."

strata:
  - id: s0-core
    order: 0
    title: "Stratum 0 · Metapsychological Hard Core"
  - id: s1-apparatus
    order: 1
    title: "Stratum 1 · Apparatus & Drive Models"
  - id: s2-subtheories
    order: 2
    title: "Stratum 2 · Subtheories & Mechanisms"
  - id: s3-clinical
    order: 3
    title: "Stratum 3 · Clinical Phenomena, Warrants & Anomalies"

loom_columns:
  - id: c0-phenomena
    order: 0
    title: "1 · Clinical Phenomena"
  - id: c1-premises
    order: 1
    title: "2 · Premises & Mechanisms"
  - id: c2-theses
    order: 2
    title: "3 · Subtheory Theses"
  - id: c3-warrants
    order: 3
    title: "4 · Warrants & Revisions"

classifications:
  - id: vp-dynamic
    title: "Dynamic Viewpoint"
    question: "Which psychic forces conflict, repress, or form compromises?"
  - id: vp-topographical
    title: "Topographical / Structural Viewpoint"
    question: "Which psychic systems or agencies (Ucs/Pcs/Cs or Id/Ego/Superego) mediate the process?"
  - id: vp-economic
    title: "Economic Viewpoint"
    question: "How is psychic excitation (cathexis) bound, discharged, or conserved?"
  - id: vp-genetic
    title: "Genetic / Developmental Viewpoint"
    question: "What infantile history or developmental trajectory grounds the phenomenon?"
---

# Overview {#overview}

```entity
id: overview
kind: subtheory
code: OV
title: Freudian Metapsychology & Dream Theory Slice
epistemic_role: subtheory
era: { introduced: 1895, revised: [1897, 1900, 1920, 1923] }
citation: "Standard Edition Vols. II, IV–V, XIV, XVIII, XIX"
```

This declarative Theory Pack tests the unified Conceptual Atlas IR against a non-trivial diachronic theory. Every structural node is declared in a fenced `entity` block, and every prose passage below is anchored to its entity with synchronized inline references (`[[id]]`) audited by the zero-silent-drop coverage gate.

---

# Stratum 0 · Metapsychological Hard Core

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

Every mental event — hysterical symptoms, [[p-absurd|manifest dream absurdities]], and everyday parapraxes — obeys an intelligible causal lineage rather than arising from somatic noise alone. Free association relies on [[hc-det|Psychic Determinism]] to reconstruct latent thoughts from surface fragments.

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

Unconscious ideas are not merely dormant memories awaiting recall; they are dynamically excluded from awareness by counter-cathexis while continuing to exert causal pressure through [[sub-rep|Repression & Compromise-Formation]].

## Pleasure / Constancy Principle {#hc-pleasure}

```entity
id: hc-pleasure
kind: axiom
code: HC3
title: Pleasure / Constancy Principle
subtitle: Psychic apparatus strives to discharge excitation
stratum: s0-core
loom_col: c1-premises
epistemic_role: hard_core
classifications: [vp-economic]
era: { introduced: 1895, revised: [1920] }
citation: "Project for a Scientific Psychology (1895); Traumdeutung Ch. VII (1900)"
```

Under the economic viewpoint, unpleasure corresponds to an increase in unbound psychic excitation and pleasure to its discharge or stabilization. In 1900, [[hc-pleasure|the Pleasure Principle]] governs [[t-wish|Dream Wish-Fulfillment]] without exception; in 1920, [[p-war|Traumatic War Neuroses]] force Freud to demote it from absolute sovereign law to a bounded tendency subordinated under [[t-repetition|Repetition Compulsion]].

## Internal Psychic Conflict {#hc-conflict}

```entity
id: hc-conflict
kind: axiom
code: HC4
title: Internal Psychic Conflict
subtitle: Incompatible wishes collide with defense
stratum: s0-core
epistemic_role: hard_core
classifications: [vp-dynamic]
era: { introduced: 1894 }
citation: "The Neuro-Psychoses of Defence (1894), SE III"
```

Neurotic formations arise not from weakness of nerves, but from active conflict between incompatible impulses and ego standards, generating [[sub-rep|compromise-formations]] that simultaneously express and disguise the contested wish.

---

# Stratum 1 · Apparatus & Drive Models

## Seduction Etiology (Superseded 1897) {#m-seduction}

```entity
id: m-seduction
kind: model
code: M0
title: Seduction Etiology
subtitle: Literal prepubertal trauma as universal cause of hysteria
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-genetic]
era: { introduced: 1896, superseded_at: 1897 }
citation: "The Aetiology of Hysteria (1896), SE III; Letter 69 to Fliess (21 Sept 1897)"
relations:
  - { rel: presupposes, to: hc-det }
```

Freud's 1896 hypothesis traced every adult hysteria to a repressed literal sexual assault in early childhood. In September 1897 he abandoned [[m-seduction|Seduction Etiology]] because its implied prevalence seemed implausible and because the unconscious contains no reliable index of reality, pivoting instead to [[sub-phantasy|Psychic Reality & Infantile Phantasy]].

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

The 1900 apparatus maps psychic conflict along accessibility to awareness: Unconscious (primary process), Preconscious, and Conscious. It proved unable to cleanly house [[c-guilt|unconscious resistance and guilt]] emanating from the Ego itself, prompting [[m-top2|the Second Topography]] in 1923.

## First Drive Dualism: Libido vs. Ego-Drives {#m-drv1}

```entity
id: m-drv1
kind: model
code: DRV1
title: Libido vs. Self-Preservative Drives
subtitle: First dual-drive opposition
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1905, superseded_at: 1920 }
citation: "Three Essays on the Theory of Sexuality (1905); Instincts and Their Vicissitudes (1915)"
relations:
  - { rel: presupposes, to: hc-conflict }
  - { rel: presupposes, to: hc-pleasure }
```

Initially Freud pitted sexual libido against self-preservative ego-instincts. Narcissism blurred that line by showing libido investing the ego itself, and [[p-war|Traumatic War Neuroses]] triggered replacement by [[r-eros-thanatos|Eros vs. Thanatos]] in 1920.

## Second Topography: Id / Ego / Superego {#m-top2}

```entity
id: m-top2
kind: model
code: TOP2
title: Second Topography (Id / Ego / Superego)
subtitle: Structural agency model absorbing unconscious defenses
stratum: s1-apparatus
epistemic_role: model
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id (1923), SE XIX"
relations:
  - { rel: revises, to: m-top1, era: 1923 }
  - { rel: presupposes, to: hc-ucs }
  - { rel: presupposes, to: hc-conflict }
  - { rel: explains, to: c-guilt, era: 1923 }
```

By reorganizing the psyche into functional agencies — Id, Ego, and Superego — rather than degrees of awareness, [[m-top2|the Second Topography]] explains how an Ego can deploy defenses unconsciously and how an internalized Superego drives [[r-punishment|punishment dreams]] and [[c-guilt|unconscious guilt]].

---

# Stratum 2 · Subtheories, Mechanisms & Dream Theory Theses

## Psychic Reality & Infantile Phantasy {#sub-phantasy}

```entity
id: sub-phantasy
kind: subtheory
code: SUB1
title: Psychic Reality & Infantile Phantasy
subtitle: Unconscious phantasy replaces literal trauma
stratum: s2-subtheories
epistemic_role: protective_belt
classifications: [vp-genetic, vp-dynamic]
era: { introduced: 1897, revised: [1905] }
citation: "Letter 69 to Fliess (1897); Three Essays (1905), SE VII"
relations:
  - { rel: supersedes, to: m-seduction, era: 1897 }
  - { rel: presupposes, to: hc-ucs }
```

Replacing [[m-seduction|Seduction Etiology]], Freud proposes that unconscious wishful phantasies carry full pathogenic efficacy in psychic life, culminating in the Oedipal constellation.

## Repression & Compromise-Formation {#sub-rep}

```entity
id: sub-rep
kind: mechanism
code: SUB2
title: Repression & Compromise-Formation
subtitle: Return of the repressed in disguised form
stratum: s2-subtheories
epistemic_role: mechanism
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1895, revised: [1915] }
citation: "Repression (1915), SE XIV"
relations:
  - { rel: presupposes, to: hc-conflict }
  - { rel: presupposes, to: hc-ucs }
  - { rel: explains, to: c-hysteria }
```

Repression withdraws preconscious cathexis from an unacceptable idea without destroying its unconscious drive energy; the repressed returns in disguised compromise-formations such as [[c-hysteria|hysterical conversion symptoms]] or dreams.

## Censorship & Dream-Work {#m-dreamwork}

```entity
id: m-dreamwork
kind: mechanism
code: M1
title: Censorship & Dream-Work
subtitle: Condensation, displacement, representability, secondary revision
subtheory: sub-dreams
stratum: s2-subtheories
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic, vp-topographical]
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. VI (1900), SE IV–V"
relations:
  - { rel: presupposes, to: m-top1 }
  - { rel: presupposes, to: sub-rep }
  - { rel: explains, to: p-absurd }
  - { rel: explains, to: p-dayres }
```

To bypass endopsychic censorship during sleep, [[m-dreamwork|Dream-Work]] transforms latent dream-thoughts into the manifest scene via condensation (merging multiple associations into one image), displacement (shifting emotional weight onto trivial [[p-dayres|day residue]]), considerations of representability, and secondary revision.

## Thesis T1: Manifest vs. Latent Content {#t-manifest}

```entity
id: t-manifest
kind: thesis
code: T1
title: Manifest ≠ Latent Content
subtitle: Surface imagery is a compressed cipher of hidden thoughts
subtheory: sub-dreams
loom_col: c2-theses
epistemic_role: thesis
classifications: [vp-topographical]
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. IV & VI (1900), SE IV"
relations:
  - { rel: presupposes, to: hc-det }
  - { rel: presupposes, to: m-dreamwork }
```

The remembered manifest dream is never the direct meaning; [[t-manifest|Manifest vs. Latent distinction]] splits surface narrative from the underlying latent dream-thoughts accessible through free association.

## Thesis T2: Dreams Are Disguised Wish-Fulfillments {#t-wish}

```entity
id: t-wish
kind: thesis
code: T2
title: Dreams Are Disguised Wish-Fulfillments
subtitle: Central 1900 Dream Theory thesis
subtheory: sub-dreams
stratum: s2-subtheories
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1900, revised: [1920, 1923] }
citation: "The Interpretation of Dreams Ch. III (1900), SE IV"
relations:
  - { rel: presupposes, to: hc-pleasure }
  - { rel: presupposes, to: m-dreamwork }
  - { rel: presupposes, to: m-top1 }
```

Freud's flagship 1900 claim holds that every dream — even an apparently distressing one like [[w-irma|Irma's Injection]] — represents the disguised hallucinatory fulfillment of a repressed wish, driven by [[hc-pleasure|the Pleasure Principle]] and shaped by [[m-dreamwork|Dream-Work]].

## Thesis T3: Guardian of Sleep {#t-sleep}

```entity
id: t-sleep
kind: thesis
code: T3
title: Dream as Guardian of Sleep
subtitle: Hallucinatory compromise prevents waking
subtheory: sub-dreams
loom_col: c2-theses
epistemic_role: thesis
classifications: [vp-economic]
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. V & VII (1900), SE V"
relations:
  - { rel: derives, to: t-wish }
  - { rel: presupposes, to: hc-pleasure }
```

By draining nocturnal excitation into a hallucinatory compromise rather than motor arousal, the dream protects sleep itself — failing only when censorship breaks down into [[p-anxiety|anxiety dreams]].

## Thesis T4: Repetition Compulsion (1920 Revision) {#t-repetition}

```entity
id: t-repetition
kind: thesis
code: T4
title: Repetition Compulsion
subtitle: Retroactive binding of trauma prior to pleasure
subtheory: sub-dreams
stratum: s2-subtheories
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1920 }
citation: "Beyond the Pleasure Principle Ch. II–III (1920), SE XVIII"
relations:
  - { rel: revises, to: t-wish, era: 1920 }
  - { rel: explains, to: p-war, era: 1920 }
```

Confronted with [[p-war|Traumatic War Neuroses]] and the child's Fort-Da game, Freud posits an older, more elementary compulsion to repeat unpleasurable experience in order to retroactively master excess stimulus — carving an explicit 1920 exception out of [[t-wish|Wish-Fulfillment]].

---

# Stratum 3 · Clinical Phenomena, Warrants, Anomalies & Revisions

## Hysterical Conversion Symptoms {#c-hysteria}

```entity
id: c-hysteria
kind: phenomenon
code: C1
title: Hysterical Conversion Symptoms
subtitle: Somatic symptoms without organic lesion (Anna O.)
stratum: s3-clinical
epistemic_role: phenomenon
classifications: [vp-dynamic]
era: { introduced: 1895 }
citation: "Studies on Hysteria (1895), SE II"
```

Motor paralyses, anesthesias, and speech disturbances lacking anatomical correlates that remit when the repressed affective memory is voiced and worked through.

## Manifest Dream Absurdity {#p-absurd}

```entity
id: p-absurd
kind: phenomenon
code: P1
title: Manifest Dream Absurdity
subtitle: Bizarre, non-linear dream imagery
subtheory: sub-dreams
loom_col: c0-phenomena
epistemic_role: phenomenon
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. I (1900), SE IV"
```

The surface incoherence of remembered dreams, which somatic theories dismissed as random cortical firing and Freud recasts as the distortion signature of [[m-dreamwork|Dream-Work]].

## Day Residue {#p-dayres}

```entity
id: p-dayres
kind: phenomenon
code: P2
title: Day Residue
subtitle: Indifferent recent events serving as disguise hooks
subtheory: sub-dreams
loom_col: c0-phenomena
epistemic_role: phenomenon
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. V (1900), SE IV"
```

Trivial impressions from the preceding 24 hours recur disproportionately in dreams because their neutrality allows them to pass censorship as carriers for deeper repressed wishes.

## Anxiety Dreams {#p-anxiety}

```entity
id: p-anxiety
kind: phenomenon
code: P3
title: Anxiety Dreams
subtitle: Unpleasurable dream affect challenging simple wish-fulfillment
subtheory: sub-dreams
loom_col: c0-phenomena
epistemic_role: anomaly
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. IV (1900), SE IV"
relations:
  - { rel: challenges, to: t-wish }
```

Dreams saturated with dread pose an immediate surface objection to [[t-wish|Dreams as Wish-Fulfillments]], later neutralized inside the framework via [[r-punishment|Superego punishment wishes]] and failed censorship.

## Traumatic War Neuroses & Fort-Da {#p-war}

```entity
id: p-war
kind: anomaly
code: P4
title: Traumatic War Neuroses & Fort-Da
subtitle: Verbatim replay of battlefield trauma without disguise
subtheory: sub-dreams
stratum: s3-clinical
loom_col: c0-phenomena
epistemic_role: anomaly
classifications: [vp-economic]
era: { introduced: 1920 }
citation: "Beyond the Pleasure Principle Ch. II (1920), SE XVIII"
relations:
  - { rel: challenges, to: t-wish, era: 1920 }
  - { rel: challenges, to: hc-pleasure, era: 1920 }
```

WWI shell-shock veterans repeatedly relive battlefield horror verbatim in sleep, waking in terror with zero wishful disguise. Unlike [[p-anxiety|ordinary anxiety dreams]], [[p-war|War Neuroses]] resist absorption into [[t-wish|T2]] and force both [[t-repetition|Repetition Compulsion]] and [[r-eros-thanatos|Eros vs. Thanatos]].

## Unconscious Guilt & Clinical Resistance {#c-guilt}

```entity
id: c-guilt
kind: anomaly
code: C2
title: Unconscious Guilt & Resistance
subtitle: Patients unconsciously resist cure (negative therapeutic reaction)
stratum: s3-clinical
epistemic_role: anomaly
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id Ch. I & V (1923), SE XIX"
relations:
  - { rel: challenges, to: m-top1, era: 1923 }
```

Patients systematically resist interpretation without knowing they do so, and worsen upon clinical progress out of unconscious need for punishment — fracturing [[m-top1|the First Topography]]'s alignment of Ego with Consciousness.

## Warrant: Dream of Irma's Injection {#w-irma}

```entity
id: w-irma
kind: case_warrant
code: W1
title: Case — Irma's Injection (1895)
subtitle: Canonical self-analysis warranting wish-fulfillment
subtheory: sub-dreams
stratum: s3-clinical
loom_col: c3-warrants
epistemic_role: case_warrant
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. II (1900), SE IV"
relations:
  - { rel: evidenced_by, to: t-manifest }
  - { rel: evidenced_by, to: t-wish }
```

Freud's specimen dream analysis dissects an anxious medical dream of July 1895 into a hidden wish to exculpate himself for a patient's lingering symptoms by shifting fault onto a colleague, serving as the anchor clinical warrant for [[t-manifest|T1]] and [[t-wish|T2]].

## Rebuttal: Superego Punishment Dreams {#r-punishment}

```entity
id: r-punishment
kind: rebuttal
code: R1
title: Rebuttal — Punishment Dreams
subtitle: Anxiety dreams fulfill a Superego wish for self-punishment
subtheory: sub-dreams
loom_col: c3-warrants
epistemic_role: rebuttal
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id (1923); Remarks on Dream Interpretation (1923)"
relations:
  - { rel: rebuts, to: p-anxiety, era: 1923 }
  - { rel: presupposes, to: m-top2, era: 1923 }
  - { rel: explains, to: t-wish, era: 1923 }
```

Using [[m-top2|the Second Topography]], Freud rescues [[t-wish|T2]] from [[p-anxiety|anxiety dreams]] by arguing that the wish fulfilled belongs to the punitive Superego rather than the Id.

## Revision: Eros vs. Thanatos Dualism {#r-eros-thanatos}

```entity
id: r-eros-thanatos
kind: revision
code: R2
title: Revision — Eros vs. Thanatos (1920)
subtitle: Second drive dualism bounding the Pleasure Principle
subtheory: sub-dreams
loom_col: c3-warrants
epistemic_role: revision
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1920 }
citation: "Beyond the Pleasure Principle Ch. V–VI (1920), SE XVIII"
relations:
  - { rel: derives, to: t-repetition, era: 1920 }
  - { rel: revises, to: hc-pleasure, era: 1920 }
  - { rel: supersedes, to: m-drv1, era: 1920 }
```

Generalizing [[t-repetition|Repetition Compulsion]] into a biological drive to return to inanimate quiescence (Thanatos) opposed by life-binding Eros, Freud replaces [[m-drv1|the 1905 drive dualism]] and bounds [[hc-pleasure|the Pleasure Principle]].
