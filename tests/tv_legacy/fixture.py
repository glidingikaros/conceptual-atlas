"""A synthetic interest profile for the API tests: the real files' shape, invented content.

Nothing here is copied from her profile.  The ids are the ones the requirements' oracles name
(ISP, PL, ST, TL.4, PL.4, ST.1 to ST.7); every name, definition and line of prose is invented.
The shape follows what the fixed reader was written for, read from her files as counts and line
patterns only: a quoted version and `updated`, a newest-first changelog of version/date/change
items, comments and blank lines between nodes, inline see_also lists, through-lines with `name`,
anti-interests with no id, and other top-level blocks; in the companion a `**Version:**` line,
`## N. ID — name (tier)` sections separated by `---` rules, nodes as `###` headings with prose or
as bold list items in both forms (`**ID name**` and `**ID name.**`), a paragraph after a list,
the through-lines as a numbered list in a section of their own, and a newest-first changelog.

Two blocks are made not to hold the record's name in their first line (ST.7 and TL.3), as ten of
the 62 domains and nodes and two of the 13 through-lines in her companion do not.
"""
import os

RECORD = '''# Interest profile (synthetic test fixture; every name and line is invented)
version: "1.2"
updated: "2026-11-01"
status: active
supersedes: nothing
human_companion: interests-taxonomy.md
index: an invented index
maintenance:
  rule: edit in place; bump version + changelog in both files
  node_removal: never delete a node; mute or retire it with a reason
changelog:
  - version: "1.2"
    date: "2026-11-01"
    change: second invented change
  - version: "1.1"
    date: "2026-10-01"
    change: first invented change

interoperates_with:
  digest:
    path: an/invented/path
epistemic_labels:
  - invented label
tiers:
  core: the core domains
  bridge: domains that bridge
  edge: domains at the edge
default_node_state: active
relevance_gates:
  core: an invented gate
identity:
  summary: invented

domains:
  - id: ISP
    label: Invented systems
    tier: core
    definition: an invented definition
    nodes:
      - id: ISP.1
        label: First system
        topics:
          - a topic
      - id: ISP.2
        label: Second system
        topics:
          - a topic

  - id: PL
    label: Practice lines
    tier: core
    nodes:
      - id: PL.1
        label: First practice
        see_also: [ST.1]
      - id: PL.2
        label: Second practice
      - id: PL.3
        label: Third practice
      - id: PL.4
        label: Fourth practice

  - id: ST
    label: Study topics
    tier: bridge
    nodes:

      - id: ST.1
        label: First study
        topics:
          - a topic

      - id: ST.2
        label: Second study
        # an invented comment the accept must leave as it is
        topics:
          - a topic

      - id: ST.3
        label: Third study
        topics:
          - a topic
        see_also: [PL.2]

      - id: ST.4
        label: Fourth study

      - id: ST.5
        label: Fifth study

      - id: ST.6
        label: Sixth study

      - id: ST.7
        label: Seventh study

  - id: BR
    label: Bridges
    tier: bridge
    nodes:
      - id: BR.1
        label: First bridge
      - id: BR.2
        label: Second bridge
      - id: BR.3
        label: Third bridge

  - id: QQ
    label: Quiet edge
    tier: edge
    nodes:
      - id: QQ.1
        label: Only quiet node

through_lines:
  - id: TL.1
    name: First thread
    summary: an invented summary
  - id: TL.2
    name: Second thread
    summary: an invented summary
  - id: TL.3
    name: Third thread
    summary: an invented summary
  - id: TL.4
    name: Fourth thread
    summary: an invented summary

anti_interests:
  - an invented thing she does not follow
  - another invented thing
  - a third invented thing

sources:
  - artifact: an invented source
status_caveat: invented
'''

COMPANION = '''# Invented profile — companion (synthetic test fixture)

- **Version:** 1.2 (2026-11-01)
- **Status:** invented
- **Note:** invented ids `ISP.*` and `ST.*` are stable

---

## 0. How to read this

Invented orientation   with  unusual   spacing.
<!-- an invented comment the accept must leave as it is -->

---

## 1. ISP — Invented systems (core)

An invented sentence about the domain.

### ISP.1 First system

Invented prose about the first system.

### ISP.2 Second system

Invented prose.

---

## 2. PL — Practice lines (core)

### PL.1 First practice

Invented prose.

### PL.2 Second practice

Invented prose.

### PL.3 Third practice

Invented prose.

### PL.4 Fourth practice (stage 2)

Invented prose.

---

## 3. ST — Study topics (bridge)

### ST.1 First study

Invented prose.

### ST.2 Second study

Invented prose.

### ST.3 Third study

Invented prose about the third study,
over two lines.

### ST.4 Fourth study

Invented prose.

### ST.5 Fifth study

### ST.6 Sixth study

### ST.7 Seventh, reworded

Invented prose.

---

## 4. BR — Bridges (bridge)

Invented intro.

- **BR.1 First bridge** — invented prose.
- **BR.2 Second bridge.** Invented prose.
- **BR.3 Third bridge** — invented prose.

A closing paragraph about the bridges.

---

## 5. QQ — Quiet edge (edge)

- **QQ.1 Only quiet node** — invented.

---

## 6. Cross-cutting through-lines

The invented threads:

1. **First thread.** Invented summary.
2. **Second thread.** Invented summary.
3. **Thread three, reworded.** Invented summary.
4. **Fourth thread.** Invented summary.

---

## 7. Anti-interests

- an invented thing she does not follow

---

## 8. Maintenance

**Changelog**
- 1.2 (2026-11-01): second invented change
- 1.1 (2026-10-01): first invented change
'''

README = '''# Invented profile

5 domains, 17 nodes, 4 through-lines (synthetic test fixture).
'''

COUNTS = {'domains': 5, 'nodes': 17, 'through_lines': 4, 'anti_interests': 3, 'lines': 2}
NOT_DRAWN = ['version', 'updated', 'status', 'supersedes', 'human_companion', 'index', 'maintenance',
             'changelog', 'interoperates_with', 'epistemic_labels', 'identity', 'sources', 'status_caveat']


def make(dirpath):
    """Write the fixture into dirpath; return (record, companion, readme, store) paths."""
    prof = os.path.join(dirpath, 'profile')
    os.makedirs(prof, exist_ok=True)
    paths = (os.path.join(prof, 'interests.yaml'), os.path.join(prof, 'interests-taxonomy.md'),
             os.path.join(prof, 'README.md'), os.path.join(dirpath, 'store.json'))
    for p, t in zip(paths[:3], (RECORD, COMPANION, README)):
        with open(p, 'w', encoding='utf-8') as f:
            f.write(t)
    return paths
