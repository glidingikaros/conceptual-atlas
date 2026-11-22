# Chapter 4 · Subtheory C: Defenses & Psychopathology

## Hysterical Conversion Symptoms {#p-hysteria}

```entity
id: p-hysteria
kind: phenomenon
code: C-P1
title: Hysterical Conversion Symptoms
subtitle: Somatic paralyses and anesthesias lacking organic lesion (Breuer & Freud, 1895)
subtheory: sub-defenses
stratum: s3-clinical
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-dynamic]
era: { introduced: 1895 }
citation: "Studies on Hysteria (1895), SE II, pp. 21–47 (Breuer's case of Anna O.)"
relations:
  - { rel: see_also, to: m-catharsis, era: 1895 }
```

Somatic symptoms lacking anatomical lesion — starting from Josef Breuer's patient Anna O. under [[m-catharsis|the cathartic method]] and Freud's own cases in *Studies on Hysteria* — which remit when repressed affective memories are brought into speech.

## Obsessional Rituals & Intrusive Doubts {#p-obsess}

```entity
id: p-obsess
kind: phenomenon
code: C-P2
title: Obsessional Compulsions & Intrusive Thoughts
subtitle: Unwanted hostile impulses neutralized by isolation and magical undoing rituals
subtheory: sub-defenses
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-dynamic]
era: { introduced: 1909 }
citation: "Notes upon a Case of Obsessional Neurosis (1909), SE X, pp. 155–249"
relations:
  - { rel: see_also, to: w-ratman, era: 1909 }
```

Patients remain consciously aware of distressing hostile thoughts while severing them from affective connection and executing compulsive undoing rituals (exemplified by [[w-ratman|the Rat Man]]).

## Pathological Self-Reproach in Melancholia {#p-melancholia}

```entity
id: p-melancholia
kind: phenomenon
code: C-P3
title: Melancholic Self-Vilification
subtitle: Severe self-attack distinguishing melancholia from ordinary mourning
subtheory: sub-defenses
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-topographical, vp-economic]
era: { introduced: 1917 }
citation: "Mourning and Melancholia (1917), SE XIV, pp. 243–248"
```

Unlike ordinary bereavement where the external world feels emptied, the melancholic treats the Ego itself as worthless and morally guilty — exposing an internalized critical agency splitting the Ego.

## Unconscious Guilt & Negative Therapeutic Reaction {#p-guilt}

```entity
id: p-guilt
kind: anomaly
code: C-P4
title: Unconscious Guilt & Ego Resistance
subtitle: Patients unconsciously resist cure and worsen upon therapeutic insight
subtheory: sub-defenses
stratum: s3-clinical
loom_col: c0-phenomena
epistemic_role: anomaly
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1923 }
citation: "The Ego and the Id Ch. I & V (1923), SE XIX, pp. 17–19, 49–50"
relations:
  - { rel: challenges, to: m-top1, era: 1923 }
  - { rel: see_also, to: m-top2, era: 1923 }
```

Clinical observation that patients sabotage improvement out of an unconscious sense of guilt and unconscious ego resistance — breaking the simple alignment of "ego = conscious" in [[m-top1|the First Topography]] and motivating [[m-top2|the Second Topography]].

## Repression & Resistance {#m-repression}

```entity
id: m-repression
kind: mechanism
code: C-M1
title: Repression & Resistance
subtitle: Cornerstone defense withdrawing preconscious cathexis while generating clinical resistance
subtheory: sub-defenses
stratum: s0-core
loom_col: c1-premises
epistemic_role: hard_core
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1895, revised: [1915, 1926] }
citation: "Repression (1915), SE XIV, pp. 146–158; Two Encyclopaedia Articles (1923), SE XVIII, p. 247"
relations:
  - { rel: presupposes, to: hc-conflict, era: 1895 }
  - { rel: presupposes, to: hc-ucs, era: 1895 }
  - { rel: explains, to: p-hysteria, era: 1895 }
```

Explicitly designated by Freud in 1923 as a cornerstone of psychoanalysis (*On the History of the Psycho-Analytic Movement*, SE XIV, p. 16; SE XVIII, p. 247): repression expels incompatible representations from consciousness while leaving their unconscious cathexis active, manifesting clinically as resistance and returning in compromise-formations (symptoms, dreams, slips).

## First Anxiety Theory (Transformed Libido, 1895) {#m-first-anxiety}

```entity
id: m-first-anxiety
kind: model
code: C-M0
title: First Anxiety Theory (Transformed Libido)
subtitle: Early economic model treating anxiety as automatically converted repressed libido (revised 1926)
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: superseded
classifications: [vp-economic]
era: { introduced: 1895, superseded_at: 1926 }
citation: "On the Grounds for Detaching Anxiety Neurosis (1895), SE III, pp. 107–111; Introductory Lectures (1917), SE XVI, pp. 400–404"
relations:
  - { rel: presupposes, to: m-repression, era: 1895 }
  - { rel: presupposes, to: hc-pleasure, era: 1895 }
```

Freud's early economic account of anxiety held that repression blocks libidinal discharge and that dammed-up libido converts mechanically into anxiety — an account reversed in 1926 by [[t-signal-anxiety|Signal Anxiety]].

## Projection {#m-projection}

```entity
id: m-projection
kind: mechanism
code: C-M2
title: Projection
subtitle: Attributing intolerable internal impulses to external agents
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic]
era: { introduced: 1895, revised: [1911] }
citation: "Schreber Case (1911), SE XII, pp. 66–67"
relations:
  - { rel: presupposes, to: hc-conflict, era: 1895 }
  - { rel: see_also, to: w-schreber, era: 1911 }
```

Externalizes an unacceptable internal hostility or desire so it returns as a perceived threat from outside (analyzed textually in [[w-schreber|Schreber]]).

## Reaction-Formation, Isolation & Undoing {#m-reaction}

```entity
id: m-reaction
kind: mechanism
code: C-M3
title: Reaction-Formation, Isolation & Undoing
subtitle: Characteristic ego defenses of obsessional neurosis
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-dynamic]
era: { introduced: 1909, revised: [1926] }
citation: "Inhibitions, Symptoms and Anxiety Ch. VI (1926), SE XX, pp. 119–123"
relations:
  - { rel: presupposes, to: hc-conflict, era: 1909 }
  - { rel: explains, to: p-obsess, era: 1909 }
```

Instead of hysterical amnesia, obsessional defense replaces a hostile impulse with its opposite attitude (reaction-formation), severs thought from affect (isolation), or attempts to erase an event magically (undoing).

## Disavowal & Splitting of the Ego {#m-disavowal}

```entity
id: m-disavowal
kind: mechanism
code: C-M4
title: Disavowal (Verleugnung) & Ego-Splitting
subtitle: Simultaneous acknowledgment and refusal of an intolerable external perception
subtheory: sub-defenses
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-topographical]
era: { introduced: 1927, revised: [1938] }
citation: "Fetishism (1927), SE XXI, pp. 152–157; Splitting of the Ego (1938), SE XXIII, pp. 275–278"
relations:
  - { rel: presupposes, to: m-top2, era: 1927 }
```

Late-Freudian defense distinct from repression: rather than burying an internal wish, the Ego splits so that two mutually incompatible attitudes toward an external perception coexist without cancelling one another.

## Thesis: Obsessional Neurosis as Ambivalence & Anal Regression {#t-obsessional}

```entity
id: t-obsessional
kind: thesis
code: C-T1
title: Obsessional Neurosis
subtitle: Regression to anal-sadistic ambivalence (1913) defended by isolation and undoing
subtheory: sub-defenses
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-dynamic, vp-genetic]
era: { introduced: 1909, revised: [1913, 1926] }
citation: "Rat Man (1909), SE X, pp. 237–249; Disposition to Obsessional Neurosis (1913), SE XII, pp. 317–326"
relations:
  - { rel: presupposes, to: m-reaction, era: 1909 }
  - { rel: presupposes, to: t-stages, era: 1913 }
  - { rel: explains, to: p-obsess, era: 1909 }
  - { rel: see_also, to: w-ratman, era: 1909 }
```

Explains [[p-obsess|compulsive doubt and rituals]] as defensive compromises over love–hate ambivalence ([[w-ratman|Rat Man]], 1909), linked specifically to pregenital anal-sadistic regression in Freud's 1913 paper *The Disposition to Obsessional Neurosis* (SE XII, pp. 317–326).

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
citation: "Mourning and Melancholia (1917), SE XIV, pp. 243–258 (quote p. 249)"
relations:
  - { rel: presupposes, to: t-narcissism, era: 1917 }
  - { rel: explains, to: p-melancholia, era: 1917 }
  - { rel: see_also, to: m-top2, era: 1923 }
```

Shows that [[p-melancholia|melancholic self-reproach]] represents ambivalent rage aimed at a lost object taken inside the Ego via narcissistic identification ("Thus the shadow of the object fell upon the ego", SE XIV, p. 249) — directly feeding the 1923 genealogy of [[m-top2|the Superego]].

## Thesis: Signal Anxiety (1926 Revision) {#t-signal-anxiety}

```entity
id: t-signal-anxiety
kind: thesis
code: C-T3
title: Signal Anxiety Reverses Repression Causality (1926)
subtitle: Ego-generated danger signal triggers repression rather than repression producing anxiety
subtheory: sub-defenses
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-topographical, vp-dynamic]
era: { introduced: 1926 }
citation: "Inhibitions, Symptoms and Anxiety Ch. II & IV (1926), SE XX, pp. 92–106"
relations:
  - { rel: presupposes, to: m-top2, era: 1926 }
  - { rel: supersedes, to: m-first-anxiety, era: 1926 }
  - { rel: revises, to: m-repression, era: 1926 }
```

Explicitly overturns [[m-first-anxiety|the First Anxiety Theory]]: rather than repressed libido automatically turning into anxiety, the Ego generates a small affective **signal of danger**, which then triggers [[m-repression|Repression]] and allied defenses.

## Clinical Case: The Rat Man (1909) {#w-ratman}

```entity
id: w-ratman
kind: case_warrant
code: C-W1
title: Case — The Rat Man (1909)
subtitle: Clinical case grounding obsessional ambivalence, isolation, and magical undoing
subtheory: sub-defenses
stratum: s3-clinical
loom_col: c3-warrants
epistemic_role: case_warrant
classifications: [vp-dynamic]
era: { introduced: 1909 }
citation: "Notes upon a Case of Obsessional Neurosis (1909), SE X, pp. 155–318"
relations:
  - { rel: warrants, to: t-obsessional, era: 1909 }
  - { rel: warrants, to: m-reaction, era: 1909 }
  - { rel: presupposes, to: t-free-assoc, era: 1909 }
```

Demonstrates how Ernst Lanzer's intrusive rat-torture dread and compulsive repayment vows express split love–hate ambivalence toward his father via [[m-reaction|isolation and undoing]].
