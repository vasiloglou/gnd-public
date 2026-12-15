---
milestone: ontology-from-questions
station: plan-amendment
scope: plan-amendment
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner directed the trimming in chat; delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-1.md sha256 5cb33dbec0b930e7eae689de28e12c6282392cd91ad316cbf6e8d2e8b878d958"
    exit: "n/a -- ruling"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-1.md
    sha256: 5cb33dbec0b930e7eae689de28e12c6282392cd91ad316cbf6e8d2e8b878d958
  - path: .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md
    sha256: 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc
---

# Plan amendment 1: fewer units, lighter gates

## Claim

The fifteen remaining phases run as seven units with one short spec, one
diff-review round and one record each, and the run stops for the owner after
the core (U2). Token capture is off and the run uses the repository's pinned
protocol. The plan's bytes are unchanged.

## Gate output (verbatim)

The owner, in chat on 2026-12-13, after reading OQ0's result and the account
of how the plan grew: "yes submit an issue and then do the five things you
suggested to trim it down". The five things are listed in
[auto-intake.md](notes/auto-intake.md), in the entry of the same date.

The direction is the owner's. The amendment's wording is the agent's, ruled
under the delegation (auto=true) at the digest in the header. It is not the
owner's own reading of the amendment.

## How the plan grew (measured from the branch's history)

| Version | Fixes applied | Plan words | OQ0 section, words |
|---|---|---|---|
| r1 | n/a | 6,600 | 330 |
| r2 | 15 | 9,200 | 531 |
| r3 | 13 | 10,400 | 814 |
| r4 | 14 | 12,000 | 1,186 |

Each of the 42 fixes added text and none removed any. The source plan
already had 16 stages and named the needs check as the one to protect; the
plan mapped all 16 as equally required.

## Boundary

- **No review ran on this amendment.** The repository's plan-review bar is
  the four-reviewer panel. It was not run here: the owner's direction was to
  trim, and three panels had already run on the plan. The close review
  remains.
- The grouping follows the source plan's dependency table. It was not
  re-derived from each phase's gates; A1 says what a unit does when a gate
  needs a later unit.
- Local branch only. Nothing has been pushed. The owner's request to push
  the branch is on hold at the owner's word.

## Open questions

| ID | Question | Owner |
|---|---|---|
| PA1-Q1 | After U2: continue with U3 to U7 here, or close at the core and plan a successor | the owner, at the checkpoint |
| PA1-Q2 | The publication groups, now that the phase groups changed | the owner, at the checkpoint |
