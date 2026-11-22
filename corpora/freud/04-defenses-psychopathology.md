# Chapter 4 · Subtheory C: Defenses & Psychopathology

## Hysterical Conversion Symptoms {#p-hysteria}

```entity
id: p-hysteria
kind: phenomenon
code: C-P1
title: Hysterical Conversion Symptoms
subtitle: Somatic paralyses and anesthesias without organic lesion
subtheory: sub-defenses
stratum: s3-clinical
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-dynamic]
era: { introduced: 1895 }
citation: "Studies on Hysteria (1895), SE II"
```

Somatic symptoms lacking anatomical basis (Anna O.) that dissolve when repressed affective ideas are recalled and abreacted.

## Obsessional Rituals & Intrusive Doubts {#p-obsess}

```entity
id: p-obsess
kind: phenomenon
code: C-P2
title: Obsessional Compulsions & Intrusive Thoughts
subtitle: Unwanted cruel impulses neutralized by rigid rituals
subtheory: sub-defenses
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-dynamic]
era: { introduced: 1909 }
citation: "Notes upon a Case of Obsessional Neurosis (1909), SE X"
```

Patients remain conscious of distressing hostile thoughts while stripping them of affective connection and executing magical undoing rituals ([[w-ratman|Rat Man]]).

## Pathological Self-Reproach in Melancholia {#p-melancholia}

```entity
id: p-melancholia
kind: phenomenon
code: C-P3
title: Melancholic Self-Vilification
subtitle: Profound self-attack exceeding ordinary bereavement
subtheory: sub-defenses
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-topographical, vp-economic]
era: { introduced: 1917 }
citation: "Mourning and Melancholia (1917), SE XIV"
```

Unlike ordinary mourning where the world feels poor, the melancholic treats the Ego itself as worthless and morally guilty — revealing an internalized critical agency splitting the Ego.

## Unconscious Guilt & Negative Therapeutic Reaction {#p-guilt}

```entity
id: p-guilt
kind: anomaly
code: C-P4
title: Unconscious Guilt & Clinical Resistance
subtitle: Patients unconsciously resist cure and worsen upon insight
subtheory: sub-defenses
stratum: s3-clinical
loom_col: c0-phenomena
epistemic_role: anomaly
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id Ch. I & V (1923), SE XIX"
relations:
  - { rel: challenges, to: m-top1, era: 1923 }
```

Clinical finding that patients sabotage therapeutic improvement out of an unconscious need for punishment — fracturing [[m-top1|the First Topography]] and forcing [[m-top2|the Second Topography]].

## Repression & Return of the Repressed {#m-repression}

```entity
id: m-repression
kind: mechanism
code: C-M1
title: Repression & Compromise-Formation
subtitle: Cornerstone defense withdrawing preconscious cathexis
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1895, revised: [1915, 1926] }
citation: "Repression (1915), SE XIV; Inhibitions, Symptoms and Anxiety (1926)"
relations:
  - { rel: presupposes, to: hc-conflict }
  - { rel: presupposes, to: hc-ucs }
  - { rel: explains, to: p-hysteria }
```

Expels incompatible representations from consciousness while leaving their unconscious drive energy active; the repressed returns in disguised compromise-formations (symptoms, dreams, slips).

## Projection {#m-projection}

```entity
id: m-projection
kind: mechanism
code: C-M2
title: Projection
subtitle: Attributing unacceptable internal impulses to external agents
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic]
era: { introduced: 1895, revised: [1911] }
citation: "Schreber Case (1911), SE XII"
relations:
  - { rel: presupposes, to: hc-conflict }
```

Externalizes an intolerable internal hostility or desire so it returns as a perceived threat from outside (as analyzed in [[w-schreber|Schreber]]).

## Reaction-Formation, Isolation & Undoing {#m-reaction}

```entity
id: m-reaction
kind: mechanism
code: C-M3
title: Reaction-Formation, Isolation & Undoing
subtitle: Characteristic defenses of obsessional neurosis
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic]
era: { introduced: 1909, revised: [1926] }
citation: "Inhibitions, Symptoms and Anxiety (1926), SE XX"
relations:
  - { rel: presupposes, to: hc-conflict }
  - { rel: explains, to: p-obsess }
```

Instead of total amnesia (hysteria), obsessional defense replaces a hostile impulse with its opposite attitude (reaction-formation), severs idea from affect (isolation), or magically cancels it (undoing).

## Disavowal & Splitting of the Ego {#m-disavowal}

```entity
id: m-disavowal
kind: mechanism
code: C-M4
title: Disavowal (Verleugnung) & Ego-Splitting
subtitle: Simultaneous acknowledgment and refusal of an intolerable reality
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-topographical]
era: { introduced: 1927, revised: [1938] }
citation: "Fetishism (1927), SE XXI; Splitting of the Ego (1938)"
relations:
  - { rel: presupposes, to: m-top2, era: 1927 }
```

Late-Freudian defense distinct from repression: rather than burying an internal wish, the Ego splits to both register and deny a painful external perception.

## Thesis: Obsessional Neurosis as Ambivalence & Anal Regression {#t-obsessional}

```entity
id: t-obsessional
kind: thesis
code: C-T1
title: Obsessional Neurosis
subtitle: Regression to anal-sadistic ambivalence defended by isolation and undoing
subtheory: sub-defenses
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1909, revised: [1926] }
citation: "Rat Man (1909); Inhibitions, Symptoms and Anxiety (1926)"
relations:
  - { rel: presupposes, to: m-reaction }
  - { rel: presupposes, to: t-stages }
  - { rel: explains, to: p-obsess }
```

Explains [[p-obsess|compulsive doubt and rituals]] as defensive compromises over intense love–hate ambivalence reinforced by regression to anal-sadistic control, backed by [[w-ratman|Rat Man]].

## Thesis: Mourning vs. Melancholia (1917) {#t-melancholia}

```entity
id: t-melancholia
kind: thesis
code: C-T2
title: Mourning vs. Melancholia
subtitle: "‘The shadow of the object fell upon the ego’ — narcissistic identification"
subtheory: sub-defenses
loom_col: c2-theses
epistemic_role: thesis
classifications: [vp-topographical, vp-economic]
era: { introduced: 1917 }
citation: "Mourning and Melancholia (1917), SE XIV"
relations:
  - { rel: presupposes, to: t-narcissism, era: 1917 }
  - { rel: explains, to: p-melancholia, era: 1917 }
```

Shows that [[p-melancholia|melancholic self-reproach]] is actually ambivalent rage aimed at a lost object that has been taken into the Ego by narcissistic identification — directly anticipating [[m-top2|the Superego]].

## Thesis: Signal Anxiety (1926 Revision) {#t-signal-anxiety}

```entity
id: t-signal-anxiety
kind: thesis
code: C-T3
title: Signal Anxiety Reverses Repression Causality (1926)
subtitle: Anxiety causes repression rather than repressed libido turning into anxiety
subtheory: sub-defenses
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1926 }
citation: "Inhibitions, Symptoms and Anxiety (1926), SE XX"
relations:
  - { rel: presupposes, to: m-top2, era: 1926 }
  - { rel: revises, to: m-repression, era: 1926 }
```

Reverses Freud's early toxic-libido theory: the Ego actively generates small doses of *signal anxiety* upon sensing danger, which then triggers [[m-repression|Repression]] and other defenses.

## Warrant: Rat Man Case (1909) {#w-ratman}

```entity
id: w-ratman
kind: case_warrant
code: C-W1
title: Case — The Rat Man (1909)
subtitle: Canonical warrant for obsessional ambivalence, isolation & undoing
subtheory: sub-defenses
stratum: s3-clinical
loom_col: c3-warrants
epistemic_role: case_warrant
era: { introduced: 1909 }
citation: "Notes upon a Case of Obsessional Neurosis (1909), SE X"
relations:
  - { rel: evidenced_by, to: t-obsessional }
  - { rel: evidenced_by, to: m-reaction }
```

Demonstrates how terrifying obsessional fantasies (the rat torture) and bizarre repayment rituals express split love–hate ambivalence toward the father via [[m-reaction|isolation and undoing]].
