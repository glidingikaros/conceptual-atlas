# Chapter 3 · Subtheory B: Drives & Psychosexual Development

## Childhood Phobias & Infantile Curiosity {#p-phobia}

```entity
id: p-phobia
kind: phenomenon
code: B-P1
title: Infantile Phobias & Sexual Curiosity
subtitle: Displaced childhood fears and theories of birth/difference
subtheory: sub-drives
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-genetic]
era: { introduced: 1905 }
citation: "Three Essays (1905); Little Hans (1909), SE X"
```

Early childhood phobias (e.g. fear of horses in [[w-hans|Little Hans]]) and spontaneous infantile sexual curiosity that conflict with pre-Freudian assumptions of asexual childhood.

## Psychotic Withdrawal & Megalomania {#p-psychosis}

```entity
id: p-psychosis
kind: anomaly
code: B-P2
title: Paranoia, Withdrawal & Megalomania
subtitle: Libido withdraws from external objects onto the Ego itself
subtheory: sub-drives
loom_col: c0-phenomena
epistemic_role: anomaly
classifications: [vp-economic]
era: { introduced: 1914 }
citation: "On Narcissism (1914), SE XIV"
relations:
  - { rel: challenges, to: m-drv1, era: 1914 }
```

In dementia praecox and paranoia ([[w-schreber|Schreber]]), patients withdraw libidinal investment from external people and inflate the ego — breaking the clean separation of sexual vs. ego-drives in [[m-drv1|First Drive Dualism]].

## Trieb (Drive) Architecture {#m-trieb}

```entity
id: m-trieb
kind: mechanism
code: B-M1
title: Drive (Trieb) — Source, Pressure, Aim, Object
subtitle: Frontier concept between somatic and psychic with contingent objects
subtheory: sub-drives
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1905, revised: [1915] }
citation: "Three Essays (1905); Instincts and Their Vicissitudes (1915), SE XIV"
relations:
  - { rel: presupposes, to: hc-pleasure }
  - { rel: presupposes, to: m-drv1 }
```

Unlike rigid biological instinct (*Instinkt*), human drive (*Trieb*) has a constant somatic pressure whose object and aim are plastic — allowing sublimation, fixation, and regression across [[t-stages|Psychosexual Stages]].

## Infantile Phantasy & Psychic Reality {#t-phantasy}

```entity
id: t-phantasy
kind: thesis
code: B-T1
title: Psychic Reality & Infantile Phantasy
subtitle: Unconscious wishful phantasy replaces literal seduction as primary organizer
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-genetic, vp-dynamic]
era: { introduced: 1897, revised: [1905] }
citation: "Letter 69 to Fliess (1897); Three Essays (1905)"
relations:
  - { rel: supersedes, to: m-seduction, era: 1897 }
  - { rel: presupposes, to: hc-ucs }
```

After abandoning [[m-seduction|Seduction Etiology]], Freud holds that unconscious wishful phantasies carry full pathogenic force in mental life.

## Psychosexual Stages & Fixation {#t-stages}

```entity
id: t-stages
kind: thesis
code: B-T2
title: Psychosexual Stages (Oral · Anal · Phallic · Genital)
subtitle: Sequential erotogenic zones with fixation and regression points
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-genetic, vp-economic]
era: { introduced: 1905, revised: [1923] }
citation: "Three Essays on the Theory of Sexuality (1905), SE VII"
relations:
  - { rel: presupposes, to: m-trieb }
  - { rel: explains, to: p-phobia }
```

Libidinal organization develops across oral, anal, phallic, latency, and genital phases; frustrations or excesses leave fixation points to which neurosis later regresses (e.g., anal-sadistic regression in [[t-obsessional|Obsessional Neurosis]]).

## Oedipus Complex & Castration Anxiety {#t-oedipus}

```entity
id: t-oedipus
kind: thesis
code: B-T3
title: Oedipus Complex & Castration Threat
subtitle: Nuclear complex of neurosis and origin of the Superego
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-genetic, vp-dynamic]
era: { introduced: 1897, revised: [1909, 1923, 1924] }
citation: "The Dissolution of the Oedipus Complex (1924), SE XIX"
relations:
  - { rel: presupposes, to: t-phantasy }
  - { rel: derives, to: t-stages }
  - { rel: explains, to: p-phobia }
```

Triangular desire and rivalry toward parental figures during the phallic phase; its dissolution under castration anxiety installs internalized moral authority, feeding directly into [[m-top2|the Superego]] and [[t-civ-guilt|civilizational guilt]].

## Primary & Secondary Narcissism (1914) {#t-narcissism}

```entity
id: t-narcissism
kind: thesis
code: B-T4
title: Narcissism & Ego-Libido (1914)
subtitle: Libido invests the Ego itself, introducing the Ego-Ideal
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-economic, vp-topographical]
era: { introduced: 1914 }
citation: "On Narcissism: An Introduction (1914), SE XIV"
relations:
  - { rel: explains, to: p-psychosis, era: 1914 }
  - { rel: revises, to: m-drv1, era: 1914 }
```

Resolves [[p-psychosis|psychotic megalomania]] by distinguishing ego-libido from object-libido and introducing the *Ego-Ideal* — paving the road to [[t-melancholia|Melancholia]], [[t-group-psych|Group Psychology]], and [[m-top2|the Second Topography]].

## Warrant: Case of Little Hans (1909) {#w-hans}

```entity
id: w-hans
kind: case_warrant
code: B-W1
title: Case — Little Hans (1909)
subtitle: Direct childhood observation warranting Oedipal displacement & phobia
subtheory: sub-drives
stratum: s3-clinical
loom_col: c3-warrants
epistemic_role: case_warrant
era: { introduced: 1909 }
citation: "Analysis of a Phobia in a Five-Year-Old Boy (1909), SE X"
relations:
  - { rel: evidenced_by, to: t-oedipus }
  - { rel: evidenced_by, to: t-stages }
```

A five-year-old's horse phobia analyzed via his father's notes as displaced ambivalence and castration fear toward the father, serving as Freud's direct developmental warrant for [[t-oedipus|the Oedipus Complex]].

## Warrant: Schreber Case (1911) {#w-schreber}

```entity
id: w-schreber
kind: case_warrant
code: B-W2
title: Case — Senatspräsident Schreber (1911)
subtitle: Textual analysis of paranoia warranting Projection & Narcissism
subtheory: sub-drives
loom_col: c3-warrants
epistemic_role: case_warrant
era: { introduced: 1911 }
citation: "Psycho-Analytic Notes on an Autobiographical Account of a Case of Paranoia (1911), SE XII"
relations:
  - { rel: evidenced_by, to: t-narcissism }
  - { rel: evidenced_by, to: m-projection }
```

Freud's reading of Schreber's memoirs links persecutory delusions to [[m-projection|Projection]] and libidinal withdrawal onto the ego ([[t-narcissism|Narcissism]]).
