# Review brief: the milestone close

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the integrated results support C1 and C2 for the stated Python version and explicit refusal scope?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The two routes matched 12 positive and six negative controls each. Only Python is admitted.

## The change under review

The files below, as they stand at `b1e177fd79a6` with uncommitted changes.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md` | `5bde412938a1ea07d19abbc6ab457585dfbe49315983cf551982e50a15354d98` |
| `.gnd-planning/milestones/derivation-backends/001-plan-gate.md` | `2838a12c85c50e35554f89f9b129ea9f4e610b41767559fa833a5d6d25716ae8` |
| `.gnd-planning/milestones/derivation-backends/002-phase-1.md` | `befb8d46af90b8ef8659f9d32b7977e56682c7512d014c69cdeba64e7ed36468` |
| `.gnd-planning/milestones/derivation-backends/003-phase-2.md` | `57f3e72dda48f844f26a55111cc7eebaa3ae80d81b0a4b5630ce120e1ed9512c` |
| `.gnd-planning/milestones/derivation-backends/evidence/close/results.md` | `c802d72e6f74b7ff8aa264295384b1b8b9c2d1d7d0ef4b0258a5a496dbf96a3c` |
| `.gnd-planning/milestones/derivation-backends/evidence/close/verification.json` | `5f4215e717333103eca94564e272235ebf5cb15e4c7740966d69fb33db02f3a5` |
| `.gnd-planning/milestones/derivation-backends/notes/close-delta.md` | `3cda952a1885e5d10bee68bc5d02a6d16f3dc16a261fc151f7e4a7847502e2ef` |

You may read anything else in the repository that helps you answer.

## Rules

- Read only. Do not edit, create, stage, commit, push or post anything.
- Do not open `.env` files, keys, tokens, `auth.json` or any other credential file, and do
  not print environment variables. If you need one, name it and go on without it.
- A finding names its file and line and the consequence someone would observe. Run what
  you can to show it; where you only read, say so.

## What to return

1. Findings, each with an id (F1, F2, ...), file and line, what is wrong, the observable
   consequence, and how to reproduce it. A finding with no observable consequence is
   style: label it so.
2. What you checked and found true.
3. What you could not check, and why.
4. A last line: `VERDICT: APPROVE` or `VERDICT: CHANGES_REQUESTED`.
