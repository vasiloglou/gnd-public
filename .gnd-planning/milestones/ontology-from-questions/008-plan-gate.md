---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner approved .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md sha256 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc"
    exit: "n/a -- ruling"
---

# Plan gate: draft r4 approved

## Claim

The owner approved plan draft r4 at the digest above. r4 replaces r1 as the
approved plan of this milestone. r4 was not reviewed by the panel; the owner
approved it without a further review, after being told that none had run.

## Gate output (verbatim)

Ruling, from the owner in chat on 2026-12-13, answering "Do you approve r4 as
written, want the panel to review it first, or want changes?": "yes". The
plan's bytes were checked against the digest before this record was written
and had not changed since commit cca1d995. The source of authority is the
owner's own message. It was not delegated.

The reply answers a question with three choices in one word. It is read as
approval, the first choice and the one the question led with. If the owner
meant the review, this record is superseded by the next plan-gate record and
no work depends on it yet.

## What the ruling covers and does not cover

- It approves r4's text, including the three decisions flagged in
  007-plan-gate.md: DateTime values compare by instant and a mixed set is
  refused; the local branch is a private archive; the live run of OQ5
  produces every input.
- Questions 19, 20 and 21 are written in r4 as proposals. The ruling approves
  the plan that carries them; it is not recorded here as a separate ruling on
  each. They are put to the owner again below.
- It approves no phase spec. The OQ0 spec is still draft r1 and must move to
  r2 as r4's OQ0 deliverable lists, then pass its own owner gate. No phase
  code may be written before that gate.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc` (r4, approved)
- Review history of the earlier drafts: 002-plan-gate.md (r1), 004-plan-gate.md (r2), 006-plan-gate.md (r3)

## Boundary

- r4 itself has no review evidence. The three reviews cover r1, r2 and r3;
  the fixes of the third are applied in r4 and unreviewed.
- Local branch only. Nothing has been pushed, and no pull request or post
  has been made.

## Open questions

1. Questions 19, 20 and 21 of r4: accept each proposed answer, or rule
   otherwise.
2. Whether to write the OQ0 spec's r2 now.
