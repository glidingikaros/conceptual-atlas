# Chapter 1 · Guiding Postulates, Cornerstones & Apparatus Models

## Overview {#overview}

```entity
id: overview
kind: subtheory
code: FREUD
title: Freudian Psychoanalysis — Architectural Overview
subtitle: "Standard Edition structural-historical reading across four subtheories and eight eras (1895–1930)"
epistemic_role: subtheory
era: { introduced: 1895, revised: [1897, 1900, 1905, 1915, 1920, 1923, 1930] }
citation: "On Narcissism (1914), SE XIV, p. 77; Two Encyclopaedia Articles (1923), SE XVIII, p. 247"
relations:
  - { rel: see_also, to: hc-det }
  - { rel: see_also, to: hc-ucs }
  - { rel: see_also, to: hc-pleasure }
  - { rel: see_also, to: hc-conflict }
  - { rel: see_also, to: sub-dreams }
  - { rel: see_also, to: sub-drives }
  - { rel: see_also, to: sub-defenses }
  - { rel: see_also, to: sub-technique }
```

This atlas presents a **Standard Edition structural-historical reading** of Sigmund Freud's theoretical architecture from 1895 to 1930. Rather than treating metapsychology as an axiomatic foundation from which clinical claims deductively collapse, Freud explicitly warned that theoretical constructs sit at the *top* of an observational edifice and can be revised without destroying clinical inquiry:

> "These ideas are not the foundation of science, upon which everything rests: that foundation is observation alone. They are not the bottom but the top of the whole structure, and they can be replaced and discarded without damaging it."[^narc77]

When Freud named the actual **"corner-stones"** of psychoanalysis in 1923, he singled out four clinical-theoretical commitments: unconscious mental processes, resistance and repression, the recognition of infantile sexuality, and the Oedipus complex.[^enc247] Across this atlas, four guiding postulates ([[hc-det]], [[hc-ucs]], [[hc-pleasure]], [[hc-conflict]]) interact with evolving apparatus models across four regions: [[sub-dreams|Dream Theory]], [[sub-drives|Drives & Psychosexual Development]], [[sub-defenses|Defenses & Psychopathology]], and [[sub-technique|Analytic Technique & Culture]].

[^narc77]: Freud, *On Narcissism: An Introduction* (1914), SE XIV, p. 77.
[^enc247]: Freud, *Two Encyclopaedia Articles* (1923), SE XVIII, p. 247.

## Psychic Determinism {#hc-det}

```entity
id: hc-det
kind: axiom
code: P1
title: Psychic Determinism
subtitle: Symptoms, dreams, and slips follow intelligible causal lineages rather than somatic noise
stratum: s0-core
loom_col: c1-premises
epistemic_role: hard_core
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1895, revised: [1901] }
citation: "The Interpretation of Dreams Ch. VII (1900), SE V, pp. 514–531; Psychopathology of Everyday Life (1901), SE VI, pp. 239–254"
relations:
  - { rel: explains, to: p-absurd, era: 1900 }
```

Freud's methodological commitment that no symptom, slip of the tongue, or apparently nonsensical dream image is arbitrary. Even where waking consciousness sees chaos — as in [[p-absurd|manifest dream absurdity]] — unbroken associative chains can be traced backward once deliberate censorship is suspended through [[t-free-assoc|Free Association]].

This postulate underwrites clinical interpretation across every era, though critics such as Adolf Grünbaum later challenged whether associative convergence proves causal etiology rather than analyst suggestion.[^det-note]

[^det-note]: Freud, *The Interpretation of Dreams* (1900), SE V, pp. 514–531; *The Psychopathology of Everyday Life* (1901), SE VI, pp. 239–254.

## Dynamic Unconscious {#hc-ucs}

```entity
id: hc-ucs
kind: axiom
code: P2
title: Dynamic Unconscious
subtitle: Mentally active processes operating outside consciousness (recast in 1923 beyond the repressed alone)
stratum: s0-core
epistemic_role: hard_core
classifications: [vp-dynamic, vp-topographical]
era: { introduced: 1895, revised: [1915, 1923] }
citation: "The Unconscious (1915), SE XIV, pp. 166–171; The Ego and the Id Ch. I (1923), SE XIX, pp. 13–18"
relations:
  - { rel: see_also, to: m-repression }
```

One of Freud's explicit 1923 cornerstones: unconscious ideas are not dormant memories waiting passively for recall, but dynamically active mental processes excluded from awareness by counter-cathexis ([[m-repression|Repression]]).

Crucially, the meaning of "unconscious" shifts across eras. In 1900–1915 it largely tracks the *repressed* system *Ucs.* inside [[m-top1|the First Topography]]; by 1923 Freud recognizes that the ego's own defensive resistances are also dynamically unconscious, forcing [[m-top2|the Second Topography]] so that "unconscious" becomes a descriptive/dynamic quality shared across Id, Ego, and Superego.[^ucs-note]

[^ucs-note]: Freud, *The Unconscious* (1915), SE XIV, pp. 166–171; *The Ego and the Id* (1923), SE XIX, pp. 13–18.

## Pleasure & Constancy Principles {#hc-pleasure}

```entity
id: hc-pleasure
kind: axiom
code: P3
title: Pleasure Principle (Bounded 1920)
subtitle: Mental events tend toward avoiding unpleasurable tension; separated from constancy/Nirvana in 1920–24
stratum: s0-core
loom_col: c1-premises
epistemic_role: hard_core
classifications: [vp-economic]
era: { introduced: 1895, revised: [1911, 1920, 1924] }
citation: "Beyond the Pleasure Principle Ch. I (1920), SE XVIII, pp. 7–11; Economic Problem of Masochism (1924), SE XIX, pp. 159–161"
relations:
  - { rel: see_also, to: t-repetition, era: 1920 }
```

Under Freud's economic viewpoint, mental functioning is regulated by an effort to avoid mounting unpleasurable excitation and obtain discharge:

> "In the psycho-analytical theory of the mind we take it for granted that the course taken by mental events is automatically regulated by the pleasure principle."[^pp7]

In 1900 Freud treats this regulation as nearly sovereign in sleep, grounding [[t-wish|Dreams as Wish-Fulfillments]]. He first qualifies it with the Reality Principle (1911), then downgrades it in 1920 from an exceptionless law to a *tendency* once [[p-war|Traumatic War Dreams]] compel [[t-repetition|Repetition Compulsion]] and [[m-drv2|Eros vs. the Death Drive]]. In 1924 (*The Economic Problem of Masochism*, SE XIX, pp. 159–161), Freud further separates the qualitative Pleasure Principle from the quantitative Constancy and Nirvana principles rather than fusing all three.[^pp-note]

[^pp7]: Freud, *Beyond the Pleasure Principle* (1920), SE XVIII, p. 7.
[^pp-note]: Freud, *Formulations on the Two Principles of Mental Functioning* (1911), SE XII, pp. 218–226; *The Economic Problem of Masochism* (1924), SE XIX, pp. 159–161.

## Internal Psychic Conflict {#hc-conflict}

```entity
id: hc-conflict
kind: axiom
code: P4
title: Internal Psychic Conflict
subtitle: Symptoms and dreams arise as compromise-formations between antagonistic agencies
stratum: s0-core
epistemic_role: hard_core
classifications: [vp-dynamic]
era: { introduced: 1894, revised: [1923] }
citation: "The Neuro-Psychoses of Defence (1894), SE III, pp. 45–61"
```

Psychopathology and ordinary dream compromises alike emerge from active antagonism between incompatible wishes, defensive agencies, and external reality rather than passive neurological weakness. This dynamic commitment survives every model change from 1894 through 1930.[^conf-note]

[^conf-note]: Freud, *The Neuro-Psychoses of Defence* (1894), SE III, pp. 45–61.

## Seduction Etiology (Abandoned 1897, Retracted 1905–06) {#m-seduction}

```entity
id: m-seduction
kind: model
code: M0
title: Seduction Etiology
subtitle: Universal literal prepubertal sexual trauma as cause of hysteria (1896)
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-genetic]
era: { introduced: 1895, superseded_at: 1897 }
citation: "The Aetiology of Hysteria (1896), SE III, pp. 191–221; Letter 69 to Fliess (21 Sept 1897); My Views on Sexuality (1906), SE VII, p. 274"
relations:
  - { rel: presupposes, to: hc-det, era: 1895 }
```

Freud's 1896 etiological hypothesis traced every case of adult hysteria to a repressed literal childhood sexual assault. He privately abandoned its universality in Letter 69 to Wilhelm Fliess (21 September 1897), citing prevalence implausibility and the absence of a reliable reality-marker in the unconscious, and publicly retracted it in 1905–1906 in favour of [[t-phantasy|Infantile Phantasy & Psychic Reality]].[^sed-note]

[^sed-note]: Freud, *The Aetiology of Hysteria* (1896), SE III, pp. 191–221; *My Views on the Part Played by Sexuality in the Aetiology of the Neuroses* (1906), SE VII, p. 274.

## First Topography: Ucs / Pcs / Cs {#m-top1}

```entity
id: m-top1
kind: model
code: TOP1
title: First Topography (Ucs / Pcs / Cs)
subtitle: Functional systems ordered by access to consciousness (retained alongside TOP2 after 1923)
stratum: s1-apparatus
epistemic_role: model
classifications: [vp-topographical]
era: { introduced: 1900, revised: [1915, 1923] }
citation: "The Interpretation of Dreams Ch. VII (1900), SE V, pp. 536–549; The Unconscious (1915), SE XIV, pp. 172–176"
relations:
  - { rel: presupposes, to: hc-ucs, era: 1900 }
  - { rel: presupposes, to: hc-pleasure, era: 1900 }
```

Maps the mental apparatus into three functional systems — Unconscious (*Ucs.*), Preconscious (*Pcs.*), and Conscious (*Cs.*) — separated by censorship barriers and governed by primary versus secondary process.

When [[p-guilt|unconscious ego resistance and guilt]] showed that "ego" and "conscious" do not coincide, Freud introduced [[m-top2|the Second Topography]] in 1923 as a structural overlay rather than a total erasure, continuing to use both models together through *An Outline of Psycho-Analysis* (1938, SE XXIII).[^top1-note]

[^top1-note]: Freud, *The Interpretation of Dreams* (1900), SE V, pp. 536–549; *The Unconscious* (1915), SE XIV, pp. 172–176.

## First Drive Dualism: Sexual vs. Self-Preservative Drives {#m-drv1}

```entity
id: m-drv1
kind: model
code: DRV1
title: Sexual vs. Self-Preservative Drives
subtitle: First dual-drive opposition (1905–1920), superseded by Eros vs. Death Drive
stratum: s1-apparatus
epistemic_role: superseded
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1905, superseded_at: 1920 }
citation: "Three Essays (1905), SE VII, pp. 135–243; Psycho-Analytic View of Psychogenic Disturbance of Vision (1910), SE XI, pp. 214–215"
relations:
  - { rel: presupposes, to: hc-conflict, era: 1905 }
  - { rel: presupposes, to: hc-pleasure, era: 1905 }
  - { rel: presupposes, to: m-trieb, era: 1905 }
```

Opposes sexual drives (libido) against self-preservative ego-drives. Strained in 1914 when [[t-narcissism|Narcissism]] showed libido investing the ego itself (collapsing the clean dualism toward Jungian monism), and replaced in 1920 by [[m-drv2|Eros vs. the Death Drive]].[^drv1-note]

[^drv1-note]: Freud, *The Psycho-Analytic View of Psychogenic Disturbance of Vision* (1910), SE XI, pp. 214–215.

## Second Drive Dualism: Eros vs. Death Drive (Todestrieb) {#m-drv2}

```entity
id: m-drv2
kind: model
code: DRV2
title: Eros vs. Death Drive (Todestrieb)
subtitle: Binding life drives opposed to a conservative drive toward inorganic quiescence (1920)
stratum: s1-apparatus
epistemic_role: model
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1920, revised: [1930] }
citation: "Beyond the Pleasure Principle Ch. V–VI (1920), SE XVIII, pp. 34–61"
relations:
  - { rel: supersedes, to: m-drv1, era: 1920 }
  - { rel: revises, to: hc-pleasure, era: 1920 }
  - { rel: derives, to: t-repetition, era: 1920 }
```

Reorganizes drive theory around **Eros** (combining sexual and self-preservative drives as binding forces) opposed to the **Death Drive** (*Todestrieb* — Freud never used the term "Thanatos" in his published works), a speculative biological tendency to restore an earlier inorganic state. Redirected outward as aggression and inward via the Superego, this dualism underpins [[t-civ-guilt|Civilization & Its Discontents]].[^drv2-note]

[^drv2-note]: Freud, *Beyond the Pleasure Principle* (1920), SE XVIII, pp. 34–61. (The Greek name "Thanatos" was popularized orally/by later commentators such as Paul Federn, not in Freud's published writings.)

## Second Topography: Id / Ego / Superego {#m-top2}

```entity
id: m-top2
kind: model
code: TOP2
title: Second Topography (Id / Ego / Superego)
subtitle: Structural agencies absorbing unconscious ego resistance and moral guilt (1923)
stratum: s1-apparatus
epistemic_role: model
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id (1923), SE XIX, pp. 13–59"
relations:
  - { rel: revises, to: m-top1, era: 1923 }
  - { rel: presupposes, to: hc-ucs, era: 1923 }
  - { rel: presupposes, to: hc-conflict, era: 1923 }
  - { rel: derives, to: t-melancholia, era: 1923 }
  - { rel: derives, to: t-oedipus, era: 1923 }
  - { rel: derives, to: t-narcissism, era: 1923 }
  - { rel: explains, to: p-guilt, era: 1923 }
```

Freud's 1923 structural synthesis splits the mind into three functional agencies: the **Id** (unorganized drive reservoir), the **Ego** (reality mediator deploying unconscious defenses), and the **Superego** (internalized critical authority genealogically derived from [[t-narcissism|the Ego-Ideal]], [[t-melancholia|melancholic object-identification]], and the dissolution of [[t-oedipus|the Oedipus Complex]]).

> "We have come upon something in the ego itself which is also unconscious, which behaves exactly like the repressed—that is, which produces powerful effects without itself being conscious and which requires special work before it can be made conscious."[^ego19]

[^ego19]: Freud, *The Ego and the Id* (1923), SE XIX, p. 19.

## Subtheory Hub: Dream Theory {#sub-dreams}

```entity
id: sub-dreams
kind: subtheory
code: SUB-A
title: Dream Theory & Dream-Work
subtitle: "Royal road to the unconscious: wish-fulfillment, censorship, and the 1920 traumatic fracture"
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1900, revised: [1920, 1923] }
citation: "The Interpretation of Dreams (1900), SE IV–V, p. 608"
relations:
  - { rel: presupposes, to: m-top1, era: 1900 }
  - { rel: presupposes, to: hc-pleasure, era: 1900 }
  - { rel: presupposes, to: hc-det, era: 1900 }
  - { rel: see_also, to: m-dreamwork, era: 1900 }
  - { rel: see_also, to: t-wish, era: 1900 }
  - { rel: see_also, to: w-irma, era: 1900 }
  - { rel: see_also, to: p-war, era: 1920 }
```

> "The interpretation of dreams is the royal road to a knowledge of the unconscious activities of the mind."[^via608]

Analyzes dreams as disguised compromise-formations generated by [[m-dreamwork|Dream-Work]] to support [[t-wish|Wish-Fulfillment]], anchored clinically by [[w-irma|Irma's Injection]] and structurally tested in 1920 by [[p-war|Traumatic War Dreams]].

[^via608]: Freud, *The Interpretation of Dreams* (1900), SE V, p. 608.

## Subtheory Hub: Drives & Psychosexual Development {#sub-drives}

```entity
id: sub-drives
kind: subtheory
code: SUB-B
title: Drives & Psychosexual Development
subtitle: Infantile phantasy, developmental stages, Oedipal structuring, and narcissism
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-genetic, vp-economic]
era: { introduced: 1897, revised: [1905, 1914, 1920] }
citation: "Three Essays on the Theory of Sexuality (1905), SE VII, pp. 125–243; On Narcissism (1914), SE XIV, pp. 73–102"
relations:
  - { rel: supersedes, to: m-seduction, era: 1897 }
  - { rel: presupposes, to: m-drv1, era: 1905 }
  - { rel: presupposes, to: m-drv2, era: 1920 }
  - { rel: see_also, to: t-phantasy, era: 1897 }
  - { rel: see_also, to: t-stages, era: 1905 }
  - { rel: see_also, to: t-oedipus, era: 1905 }
  - { rel: see_also, to: t-narcissism, era: 1914 }
```

Replaces universal literal seduction with [[t-phantasy|Infantile Phantasy]], [[t-stages|Psychosexual Stages]], [[t-oedipus|the Oedipus Complex]], and [[t-narcissism|Narcissism]].

## Subtheory Hub: Defenses & Psychopathology {#sub-defenses}

```entity
id: sub-defenses
kind: subtheory
code: SUB-C
title: Defenses & Psychopathology
subtitle: Repression, anxiety reversal, and symptom specificity across neuroses and melancholia
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-dynamic, vp-topographical]
era: { introduced: 1895, revised: [1915, 1917, 1926] }
citation: "Repression (1915), SE XIV, pp. 146–158; Mourning and Melancholia (1917), SE XIV, pp. 243–258; Inhibitions, Symptoms and Anxiety (1926), SE XX, pp. 87–172"
relations:
  - { rel: presupposes, to: hc-conflict, era: 1895 }
  - { rel: presupposes, to: hc-ucs, era: 1895 }
  - { rel: presupposes, to: m-top2, era: 1923 }
  - { rel: see_also, to: m-repression, era: 1895 }
  - { rel: see_also, to: m-projection, era: 1911 }
  - { rel: see_also, to: m-reaction, era: 1909 }
  - { rel: see_also, to: m-disavowal, era: 1927 }
  - { rel: see_also, to: p-hysteria, era: 1895 }
  - { rel: see_also, to: t-obsessional, era: 1909 }
  - { rel: see_also, to: t-melancholia, era: 1917 }
```

Traces how distinct defenses — [[m-repression|Repression]], [[m-projection|Projection]], [[m-reaction|Reaction-Formation & Isolation]], and [[m-disavowal|Disavowal]] — generate specific clinical syndromes ([[p-hysteria|Hysteria]], [[t-obsessional|Obsessional Neurosis]], [[t-melancholia|Melancholia]]).

## Subtheory Hub: Analytic Technique & Cultural Theory {#sub-technique}

```entity
id: sub-technique
kind: subtheory
code: SUB-D
title: Analytic Technique & Cultural Theory
subtitle: Clinical method (free association, transference, working-through) and later social diagnostics
stratum: s2-subtheories
epistemic_role: subtheory
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1905, revised: [1914, 1921, 1930] }
citation: "Papers on Technique (1911–1915), SE XII, pp. 89–171; Group Psychology (1921), SE XVIII, pp. 69–143; Civilization and Its Discontents (1930), SE XXI, pp. 64–145"
relations:
  - { rel: presupposes, to: hc-det, era: 1905 }
  - { rel: presupposes, to: m-top2, era: 1923 }
  - { rel: presupposes, to: m-drv2, era: 1920 }
  - { rel: see_also, to: t-free-assoc, era: 1905 }
  - { rel: see_also, to: t-transference, era: 1905 }
  - { rel: see_also, to: t-working-through, era: 1914 }
  - { rel: see_also, to: t-group-psych, era: 1921 }
  - { rel: see_also, to: t-civ-guilt, era: 1930 }
```

Pairs Freud's clinical technique ([[t-free-assoc|Free Association]], [[t-transference|Transference]], [[t-working-through|Working-Through]]) with his later speculative cultural applications ([[t-group-psych|Group Psychology]] and [[t-civ-guilt|Civilization & Its Discontents]]) — noting that the cultural essays carry far thinner clinical warrant than the technical papers.
