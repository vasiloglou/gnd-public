# Review brief: the milestone close

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the integrated checks and measurements establish C1 through C4 on comparable inputs within the approved limits?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. All 200 answers agree at both scales. The median end-to-end time of a prepared batch is lower than repeated loading on the fixed 20 at both scales.

## The change under review

The files below, as they stand at `0c7e9c03b23a`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md` | `1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e` |
| `.gnd-planning/milestones/prepared-derivations/001-plan-gate.md` | `bce5adbd3fab057ee2d10260bb414c30ca6047e9852708ecf0d81155fcf2e02c` |
| `.gnd-planning/milestones/prepared-derivations/002-phase-1.md` | `9db52fa7b146c583db66d65c55ce2ccd23b6f8bb595c1e0b710669c9ace40d7d` |
| `.gnd-planning/milestones/prepared-derivations/003-phase-2.md` | `ef7c5713ea8e9ed61a04a8bed75f683f7248cf552ac50057eadec710d51d8470` |
| `.gnd-planning/milestones/prepared-derivations/004-phase-3.md` | `c4d28a3827a1fbafec65b42ee52d14ff540b1bff231dcac546ee407ae56f0133` |
| `.gnd-planning/milestones/prepared-derivations/005-phase-4.md` | `b2245ceb477cff3610620637c47af281d69ff0a8ac31fd64248894d530c4803c` |
| `.gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md` | `684cccd3ee110ba27f4724c1fc9d3e578ad18b8a1c8c1558c89a5cf81647ad9e` |
| `.gnd-planning/milestones/prepared-derivations/evidence/close/verification.json` | `2ada79de0bb41b4834db34c14f0c145a03edafb68d49d70ff5544a2e932faa93` |
| `.gnd-planning/milestones/prepared-derivations/notes/close-delta.md` | `693dab66383ec3a8b25a04f1552846fc7175a3777962de2ac40943569429de66` |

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
