# Chapter 2 · Subtheory A: Dream Theory (1900 → 1920)

## Manifest Dream Absurdity {#p-absurd}

```entity
id: p-absurd
kind: phenomenon
code: D-P1
title: Manifest Dream Absurdity
subtitle: Bizarre, condensed, non-linear dream imagery
subtheory: sub-dreams
loom_col: c0-phenomena
epistemic_role: phenomenon
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. I (1900), SE IV"
```

Surface incoherence that somatic theories dismissed as random nocturnal firing and Freud recasts as the distortion signature of [[m-dreamwork|Dream-Work]].

## Day Residue {#p-dayres}

```entity
id: p-dayres
kind: phenomenon
code: D-P2
title: Day Residue
subtitle: Indifferent recent impressions acting as disguise hooks
subtheory: sub-dreams
loom_col: c0-phenomena
epistemic_role: phenomenon
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. V (1900), SE IV"
```

Trivial events from the preceding 24 hours recur in dreams because their neutrality allows them to slip past censorship as carriers for older repressed wishes.

## Anxiety Dreams {#p-anxiety}

```entity
id: p-anxiety
kind: anomaly
code: D-P3
title: Anxiety Dreams
subtitle: Unpleasurable affect challenging simple wish-fulfillment
subtheory: sub-dreams
loom_col: c0-phenomena
epistemic_role: anomaly
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. IV (1900), SE IV"
relations:
  - { rel: challenges, to: t-wish }
```

Dreams saturated with dread pose an immediate objection to [[t-wish|Dreams as Wish-Fulfillments]], later answered via failed censorship and [[r-punishment|Superego punishment dreams]].

## Traumatic War Neuroses & Fort-Da {#p-war}

```entity
id: p-war
kind: anomaly
code: D-P4
title: Traumatic War Neuroses & Fort-Da
subtitle: Verbatim replay of battlefield trauma without wishful disguise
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

WWI shell-shock veterans relive battlefield horror verbatim in sleep, and a child compulsively stages his mother's departure (*Fort-Da*). Unable to absorb this anomaly into [[t-wish|T2]], Freud introduces [[t-repetition|Repetition Compulsion]] and [[m-drv2|Eros vs. Thanatos]].

## Censorship & Dream-Work {#m-dreamwork}

```entity
id: m-dreamwork
kind: mechanism
code: D-M1
title: Censorship & Dream-Work
subtitle: Condensation, displacement, representability, secondary revision
subtheory: sub-dreams
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic, vp-topographical]
era: { introduced: 1900 }
citation: "The Interpretation of Dreams Ch. VI (1900), SE IV–V"
relations:
  - { rel: presupposes, to: m-top1 }
  - { rel: presupposes, to: m-repression }
  - { rel: explains, to: p-absurd }
  - { rel: explains, to: p-dayres }
```

Transforms forbidden latent thoughts into the disguised manifest dream by merging associations (condensation), shifting affect onto [[p-dayres|trivial day residue]] (displacement), translating abstractions into visual images, and smoothing the narrative upon waking.

## Thesis T1: Manifest vs. Latent Content {#t-manifest}

```entity
id: t-manifest
kind: thesis
code: D-T1
title: Manifest ≠ Latent Content
subtitle: Remembered imagery is a cipher for hidden dream-thoughts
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

Separates the remembered manifest surface from the latent dream-thoughts accessible through [[t-free-assoc|Free Association]].

## Thesis T2: Dreams Are Disguised Wish-Fulfillments {#t-wish}

```entity
id: t-wish
kind: thesis
code: D-T2
title: Dreams Are Disguised Wish-Fulfillments
subtitle: Flagship 1900 thesis revised in 1920
subtheory: sub-dreams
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

Claims every dream enacts the disguised hallucinatory fulfillment of a repressed wish — warranted by [[w-irma|Irma's Injection]] and bounded in 1920 by [[t-repetition|Repetition Compulsion]].

## Thesis T3: Dream as Guardian of Sleep {#t-sleep}

```entity
id: t-sleep
kind: thesis
code: D-T3
title: Dream as Guardian of Sleep
subtitle: Hallucinatory compromise protects nocturnal rest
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

By draining nocturnal excitation into a disguised hallucination rather than waking motor discharge, the dream protects sleep until [[p-anxiety|censorship failure]] breaks the compromise.

## Thesis T4: Repetition Compulsion (1920 Revision) {#t-repetition}

```entity
id: t-repetition
kind: thesis
code: D-T4
title: Repetition Compulsion
subtitle: Retroactive mastery of trauma prior to the Pleasure Principle
subtheory: sub-dreams
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1920 }
citation: "Beyond the Pleasure Principle Ch. II–III (1920), SE XVIII"
relations:
  - { rel: revises, to: t-wish, era: 1920 }
  - { rel: explains, to: p-war, era: 1920 }
```

Explains [[p-war|Traumatic War Neuroses]] and clinical compulsion to repeat unpleasurable patterns as an elementary effort to retroactively bind overwhelming stimulus, directly motivating [[m-drv2|Eros vs. Thanatos]].

## Warrant: Dream of Irma's Injection {#w-irma}

```entity
id: w-irma
kind: case_warrant
code: D-W1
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

Freud's specimen dream analysis unpacking an anxious medical dream into a wish to absolve himself of therapeutic failure, anchoring [[t-manifest|D-T1]] and [[t-wish|D-T2]].

## Rebuttal: Superego Punishment Dreams {#r-punishment}

```entity
id: r-punishment
kind: rebuttal
code: D-R1
title: Rebuttal — Punishment Dreams
subtitle: Anxiety dreams fulfill a Superego wish for punishment (1923)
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

Absorbs [[p-anxiety|Anxiety Dreams]] into [[t-wish|D-T2]] once [[m-top2|the Second Topography]] allows a wish to originate in the punitive Superego rather than the Id.
