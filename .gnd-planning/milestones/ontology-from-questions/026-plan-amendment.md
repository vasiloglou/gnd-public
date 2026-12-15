---
milestone: ontology-from-questions
station: plan-amendment
scope: plan-amendment
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: owner said \"pause and cut it to the minimum. Then merge it to gnd-public and create a new milestone\" (relayed); delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-6.md sha256 dc427b020ca361d555567237c4d189105d1252c819ab41c2f3bc284191048d1b"
    exit: "n/a -- ruling"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-6.md
    sha256: dc427b020ca361d555567237c4d189105d1252c819ab41c2f3bc284191048d1b
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-5.md
    sha256: 9e86495d595b7ef251ce0643bf58fb00845c7ab5179cdf1eb74934426e2ecd20
  - path: .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md
    sha256: 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc
---

# Plan amendment 6: the milestone is cut to the minimum

## Claim

The milestone ends with what units U3 to U5 landed, one U7 run on made-up
material and a short close. Unit U6 is dropped and parked, unreviewed, on
the local branch `ontology-from-questions-u6-parked` (commit `9d71afeb`).

## Gate output (verbatim)

The owner's words, as relayed by the starting session on 2026-12-14: "pause
and cut it to the minimum. Then merge it to gnd-public and create a new
milestone". The starting session then ruled, on this session's question,
that U5 stays as committed and that the U6 working tree is parked as one
commit on a local side branch, not pushed.

The direction is the owner's. The amendment's wording is the agent's, ruled
under the delegation (auto=true) at the digest in the header. It is not the
owner's own reading of the amendment. This session did not see the owner's
message itself.

## Decisions in the amendment that are the agent's

| # | Decision | Why |
|---|---|---|
| 1 | The U6 spec stays in the folder, marked not in force | Removing a committed file would hide what was planned |
| 2 | The U6 measurement (no new rule form needed) is carried as an unreviewed note | It answers a question the plan asked, and the next milestone will want it |

## Boundary

- No review ran on this amendment.
- The cut as relayed asked for U5 as skill text only. U5 had landed in
  full, with product code, before the ruling. It was not reduced.
- The parked commit had no Codex round and no affected-tests run. Its unit
  tests passed; its guard list was not run again after its last changes.
- Local branch only. Nothing is pushed.

## Open questions

| ID | Question | Owner |
|---|---|---|
| PA6-Q1 | Whether U5, which landed in full before the ruling, is merged as it is or reduced to the skill text first | the owner, before the merge |
| PA6-Q2 | What happens to the parked U6 commit: the next milestone takes it up, with its review, or it is discarded | the owner |
| PA6-Q3 | The two error-message hints of F4 as the first issue of the next milestone | the owner |
