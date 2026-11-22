# Chapter 3 · Subtheory B: Drives & Psychosexual Development

## Childhood Phobias & Infantile Curiosity {#p-phobia}

```entity
id: p-phobia
kind: phenomenon
code: B-P1
title: Infantile Phobias & Sexual Curiosity
subtitle: Displaced childhood fears and theories of birth and anatomical difference
subtheory: sub-drives
loom_col: c0-phenomena
epistemic_role: phenomenon
classifications: [vp-genetic]
era: { introduced: 1905 }
citation: "Three Essays (1905), SE VII, pp. 194–197; Little Hans (1909), SE X, pp. 5–149"
relations:
  - { rel: see_also, to: w-hans, era: 1909 }
```

Early childhood phobias (such as the horse phobia in [[w-hans|Little Hans]]) and spontaneous infantile curiosity about birth and sexual difference, directly challenging pre-Freudian assumptions of an asexual childhood.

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
citation: "On Narcissism: An Introduction (1914), SE XIV, pp. 74–75"
relations:
  - { rel: challenges, to: m-drv1, era: 1914 }
  - { rel: see_also, to: w-schreber, era: 1914 }
```

In dementia praecox and paranoia (analyzed via [[w-schreber|Schreber's memoirs]]), patients detach libidinal interest from external people and inflate the ego — straining the clean boundary between sexual and self-preservative drives in [[m-drv1|the First Drive Dualism]].

## Trieb (Drive) Architecture {#m-trieb}

```entity
id: m-trieb
kind: mechanism
code: B-M1
title: Drive (Trieb) — Source, Pressure, Aim, Object
subtitle: Frontier concept between somatic and psychic with plastic, contingent objects
subtheory: sub-drives
loom_col: c1-premises
epistemic_role: mechanism
classifications: [vp-economic, vp-dynamic]
era: { introduced: 1905, revised: [1915] }
citation: "Three Essays (1905), SE VII, pp. 168–170; Instincts and Their Vicissitudes (1915), SE XIV, pp. 121–123"
relations:
  - { rel: presupposes, to: hc-pleasure, era: 1905 }
  - { rel: see_also, to: t-stages, era: 1905 }
```

Unlike fixed biological instinct (*Instinkt*), Freud defines human drive (*Trieb*) as a frontier concept between the mental and the somatic characterized by four variables — source, pressure (*Drang*), aim, and contingent object — enabling fixation, sublimation, and regression across [[t-stages|Psychosexual Stages]].

## Infantile Phantasy & Psychic Reality {#t-phantasy}

```entity
id: t-phantasy
kind: thesis
code: B-T1
title: Psychic Reality & Infantile Phantasy
subtitle: Unconscious wishful phantasy replaces universal literal seduction as etiological organizer
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-genetic, vp-dynamic]
era: { introduced: 1897, revised: [1905] }
citation: "Letter 69 to Fliess (1897); Three Essays (1905), SE VII, pp. 190–191; Introductory Lectures (1917), SE XVI, p. 368"
relations:
  - { rel: supersedes, to: m-seduction, era: 1897 }
  - { rel: presupposes, to: hc-ucs, era: 1897 }
```

Following the abandonment of universal [[m-seduction|Seduction Etiology]], Freud holds that unconscious wishful phantasies possess full *psychical reality* and pathogenic force alongside (not instead of) material trauma.

## Psychosexual Stages & Fixation {#t-stages}

```entity
id: t-stages
kind: thesis
code: B-T2
title: Psychosexual Stages (Oral · Anal · Phallic · Genital)
subtitle: Sequential pregenital organizations codified incrementally between 1905 and 1923
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: protective_belt
classifications: [vp-genetic, vp-economic]
era: { introduced: 1905, revised: [1913, 1915, 1923] }
citation: "Three Essays (1905/1915 additions), SE VII, pp. 197–200; The Infantile Genital Organization (1923), SE XIX, pp. 141–145"
relations:
  - { rel: presupposes, to: m-trieb, era: 1905 }
  - { rel: explains, to: p-phobia, era: 1905 }
  - { rel: see_also, to: t-obsessional, era: 1913 }
```

Libidinal development passes through sequential erotogenic organizations — articulated incrementally rather than all at once in 1905 (anal-sadistic organization in 1913, oral and anal pregenital sections added to *Three Essays* in 1915, and the phallic phase in 1923). Fixations create vulnerability points for later neurotic regression, such as anal-sadistic regression in [[t-obsessional|Obsessional Neurosis]].

## Oedipus Complex & Castration Threat {#t-oedipus}

```entity
id: t-oedipus
kind: thesis
code: B-T3
title: Oedipus Complex & Castration Threat
subtitle: Freud's 1923 cornerstone of neurosis and genealogical precursor of the Superego
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: hard_core
classifications: [vp-genetic, vp-dynamic]
era: { introduced: 1900, revised: [1909, 1923, 1924] }
citation: "The Interpretation of Dreams (1900), SE IV, pp. 261–264; The Dissolution of the Oedipus Complex (1924), SE XIX, pp. 173–179"
relations:
  - { rel: presupposes, to: t-phantasy, era: 1900 }
  - { rel: derives, to: t-stages, era: 1905 }
  - { rel: explains, to: p-phobia, era: 1909 }
  - { rel: see_also, to: m-top2, era: 1923 }
  - { rel: see_also, to: t-civ-guilt, era: 1930 }
```

Named by Freud in 1923 (*Two Encyclopaedia Articles*, SE XVIII, p. 247) as one of psychoanalysis's non-negotiable cornerstones: triangular desire and rivalry toward parental figures during the phallic phase, whose dissolution under castration anxiety installs internalized parental authority — feeding directly into [[m-top2|the Superego]] and [[t-civ-guilt|civilizational guilt]].

## Primary & Secondary Narcissism (1914) {#t-narcissism}

```entity
id: t-narcissism
kind: thesis
code: B-T4
title: Narcissism & Ego-Ideal (1914)
subtitle: Libido invests the Ego itself, introducing the Ego-Ideal as Superego precursor
subtheory: sub-drives
loom_col: c2-theses
epistemic_role: revision
classifications: [vp-economic, vp-topographical]
era: { introduced: 1914 }
citation: "On Narcissism: An Introduction (1914), SE XIV, pp. 73–102"
relations:
  - { rel: explains, to: p-psychosis, era: 1914 }
  - { rel: revises, to: m-drv1, era: 1914 }
  - { rel: see_also, to: t-melancholia, era: 1917 }
  - { rel: see_also, to: t-group-psych, era: 1921 }
  - { rel: see_also, to: m-top2, era: 1923 }
```

Addresses [[p-psychosis|psychotic megalomania]] by distinguishing ego-libido from object-libido and introducing the *Ego-Ideal* — initiating the conceptual lineage leading through [[t-melancholia|Melancholia]] and [[t-group-psych|Group Psychology]] into [[m-top2|the Second Topography]].

## Clinical Case: Little Hans (1909) {#w-hans}

```entity
id: w-hans
kind: case_warrant
code: B-W1
title: Case — Little Hans (1909)
subtitle: Father-mediated childhood phobia analysis grounding Oedipal displacement
subtheory: sub-drives
stratum: s3-clinical
loom_col: c3-warrants
epistemic_role: case_warrant
classifications: [vp-genetic, vp-dynamic]
era: { introduced: 1909 }
citation: "Analysis of a Phobia in a Five-Year-Old Boy (1909), SE X, pp. 5–149"
relations:
  - { rel: warrants, to: t-oedipus, era: 1909 }
  - { rel: warrants, to: t-stages, era: 1909 }
  - { rel: presupposes, to: t-free-assoc, era: 1909 }
```

A five-year-old boy's horse phobia analyzed indirectly through his father's written reports (with only one brief direct meeting with Freud) as displaced ambivalence and castration fear, serving as Freud's primary developmental case for [[t-oedipus|the Oedipus Complex]].

## Clinical Case: Schreber Memoirs (1911) {#w-schreber}

```entity
id: w-schreber
kind: case_warrant
code: B-W2
title: Case — Senatspräsident Schreber (1911)
subtitle: Textual reading of paranoid memoirs linking Projection and libidinal withdrawal
subtheory: sub-drives
loom_col: c3-warrants
epistemic_role: case_warrant
classifications: [vp-dynamic, vp-economic]
era: { introduced: 1911 }
citation: "Psycho-Analytic Notes on an Autobiographical Account of a Case of Paranoia (1911), SE XII, pp. 9–82"
relations:
  - { rel: warrants, to: t-narcissism, era: 1914 }
  - { rel: warrants, to: m-projection, era: 1911 }
```

Freud's textual analysis of Daniel Paul Schreber's published memoirs links persecutory delusions to [[m-projection|Projection]] and anticipates the withdrawal of object-libido onto the ego formalized three years later in [[t-narcissism|Narcissism]].
