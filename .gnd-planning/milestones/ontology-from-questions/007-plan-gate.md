---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner chose to amend .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md sha256 b91244aab277598999a6b36524fb725cb22084bf9663b464d9126b025490d657 to r4 with fixes F01 to F14 of 006-plan-gate.md"
    exit: "n/a -- ruling"
---

# Plan amended to r4, awaiting the owner's gate

## Claim

The owner chose to amend plan draft r3 with the fourteen fixes of the r5
review (006-plan-gate.md) and to have r4 brought back for approval. Draft r4
is written. **r4 is not approved.** The owner's approval of r1 in
001-plan-gate.md still stands for r1's bytes only.

## Gate output (verbatim)

Ruling, from the owner in chat on 2026-12-13, answering "amend to r4 and
bring it back for your approval, or approve r3 and carry the fixes into each
phase's spec": "ammend r4 bring it back for my approval". The source of
authority is the owner's own message. It was not delegated. It authorizes
writing r4; it does not approve r4.

## What r4 changes

r4's section 10 ends with a table mapping each fix to the sections it
changes. In short:

- OQ0 fixes the content and the expected outcome of every gate input. Where
  a later phase designs the input's format, that phase only transcribes the
  ledger's content; changing an expected value needs the owner's ruling.
- The list of changes the OQ0 spec's r2 must make is complete.
- N08's amount clause applies only where no share is given; the gate counts
  3 rows for 3 acquisitions.
- Published records hold no relative link, are staged under `published/`,
  and the local branch is a private archive that never meets `main`.
- OQ5 replays every stage from the seed, and one live run produces every
  input, including the rules and the owner's decisions.
- Every target is classified under B5: four findings have strict `xfail`
  targets in six tests, eleven have ledger data, and what OQ2b changes for
  the widening is decided by OQ0's reproduction.
- OQ2c gates its packet extension, a second checkpoint and the deontic breach
  on its own population.
- OQ3b owns the family outcomes and now runs after OQ3c; P3's order is OQ3a,
  OQ3c, OQ3b.
- OQ2d gates its direct forms; OQ1c gates Date `min` and DateTime `min` and
  `max`; a fact type kept unconstrained with a reason is cleared.

The graph stays acyclic and each group stays closed: the one new edge, OQ3b
on OQ3c, is within P3, and section 4 now runs OQ3c first.

Decisions taken in writing r4 that the owner may want to look at: DateTime
values compare by instant and a mixed set is refused (OQ1c); the archive rule
for the local branch (section 8, question 21); and question 19 now covers the
rules and decisions of the live run as well as the replies.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc` (draft r4, awaiting the owner's gate)
- r3, sha256 `b91244aab277598999a6b36524fb725cb22084bf9663b464d9126b025490d657`, remains in history at commit 92b12763

## Boundary

- r4 has not been reviewed.
- Three reviews have each found new problems in the text the previous
  amendment added. Another review of r4 is likely to do the same; whether
  that is worth another round is the owner's call.
- The OQ0 spec is still r1 and ungated. No phase code may be written before
  its spec gate.
- A scan of r4's added text found no proper name outside the fixture roster
  and no private term. The owner's private-name scan is still the authority.
- Local branch only. Nothing has been pushed.

## Open questions

1. Approve r4 at the digest above, ask for changes, or review it first.
   Owner's call.
2. Questions 19, 20 and 21 of r4.
