---
milestone: ontology-from-questions
station: plan-amendment
scope: plan-amendment
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: owner answered \"yes do both\" in chat to the proposal; delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-3.md sha256 f87dd92c9181175afcf9c114423a31d4fa346c1b75398ec14788ab50ad7322f2"
    exit: "n/a -- ruling"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-3.md
    sha256: f87dd92c9181175afcf9c114423a31d4fa346c1b75398ec14788ab50ad7322f2
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-2.md
    sha256: 69ccc8fd737dd161ad3c20f1e1ee303920153baaaa2a3085a7f81ebe40aa4309
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-1.md
    sha256: 5cb33dbec0b930e7eae689de28e12c6282392cd91ad316cbf6e8d2e8b878d958
---

# Plan amendment 3: general checks, what the size rule counts, the review brief

## Claim

From unit U3: every new check or reader ships with a test on a model
unrelated to the regression case, named in the unit's spec; the size rule
of amendment 1 counts hand-written product code, tests and reference pages,
with generated files, review packets and planning notes listed apart; and
each checkpoint's review brief asks the reviewer to name rules that work
only for the shapes of the regression case, as blocking findings.

## Gate output (verbatim)

The owner's answer, as relayed by the starting session on 2026-12-14: "yes
do both". The proposal it answers is quoted in
[auto-intake.md](notes/auto-intake.md), in the entry of the same date. The
direction is the owner's; the amendment's wording is the agent's, ruled
under the delegation (auto=true) at the digest in the header. This session
did not see the owner's message itself.

## Boundary

- No review ran on this amendment.
- C1 says "nothing to do with the regression case"; which model qualifies is
  the unit's judgement, stated in its spec.
- U1 and U2 were not built under this amendment. What their records say
  about models from other domains is in record 015.
- Local branch only. Nothing has been pushed.

## Open questions

| ID | Question | Owner |
|---|---|---|
| PA3-Q1 | Whether C2's count should be applied to U1 and U2 after the fact; record 015 gives U2's size both ways | the owner, at the checkpoint after U2 |
