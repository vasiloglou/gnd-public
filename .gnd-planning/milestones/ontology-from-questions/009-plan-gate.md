---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner accepted the proposed answers to questions 19, 20 and 21 of .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md sha256 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc"
    exit: "n/a -- ruling"
  - command: "uv run pytest -q tests/test_development_scaffold.py --tb=short"
    exit: 0
---

# Questions 19 to 21 ruled; OQ0 spec r2 drafted

## Claim

The owner accepted the proposed answers to the three questions plan r4 left
open, and asked for the OQ0 spec's r2. The spec's r2 is written against plan
r4. **The spec is not approved**: it awaits the owner's spec gate, and no
phase code may be written before that gate.

## Gate output (verbatim)

Ruling, from the owner in chat on 2026-12-13, answering "1. Do you accept the
proposed answers to questions 19, 20 and 21 ... 2. Should I write the OQ0
spec's r2 now": "1 yes I accept 2 yes write it". The source of authority is
the owner's own message. It was not delegated.

What is now ruled:

- **19.** One live run produces all of OQ5's inputs (specification, needs
  file, catalogue, growth replies, rules), and the owner's checkpoint
  decisions in that run are kept; all are fixtures.
- **20.** The published group records are named `NNN-phase-P1.md` to
  `NNN-phase-P4.md`.
- **21.** Published records sit at the milestone folder's top level on
  `main`; the local branch is a private archive that never meets `main`.

The plan's bytes are unchanged: the rulings are recorded here, and the plan
keeps its approved digest.

The link check over the tree, run after the spec was rewritten:

```
153 passed, 1 deselected in 29.20s
```

## The spec's r2

r2 makes every change plan r4's OQ0 deliverable lists; the spec's section 12
maps each to its place. Beyond that list, r2:

- names the six test-support modules that read the planning folder today,
  which the static guard refuses to import (found by scanning
  `tests/support/`);
- locates finding 8's reading-pattern noise in the code: two readings that
  differ only in one entity slot make the finder pair the two entity types,
  so `region` becomes an entity beside `division`;
- gives the DateTime instance values whose string order and instant order
  differ, in literal forms today's population validator accepts (read from
  the code);
- proposes four new decisions, D7 to D10, for the owner's spec gate: how a
  proper name is detected in free text; which four rules the grown model
  proposes; how a "kept with a reason" fact type is carried; and where the
  DateTime instance lives.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md`, sha256 `decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8` (draft r2, awaiting the owner's spec gate)
- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc` (r4, approved, unchanged)

## Boundary

- The spec's r2 has not been reviewed.
- Nothing in the spec was run. Its statements about today's behaviour come
  from intake observations on scratch models and from reading the code, and
  are marked as such; the phase's reproductions measure them. Two are open
  measurements: what `gnd evolve preview` does with the widening (R13), and
  whether the authored fixture produces each noise kind (R8).
- Local branch only. Nothing has been pushed.

## Open questions

1. The spec gate: approve the spec's r2 at the digest above, with D7 to D10
   as proposed or otherwise, ask for changes, or review it first. Owner's
   call.
