# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does publication preserve each source rule, its answer and its source domain, including future populations and unsupported cases?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Challenge every admitted derivation reference position, including domain, negate and clauses, and the checker behavior for cited results, unknown inputs, recovery and shared sources.

## The change under review

The work from `08701c68` to the working tree at `08701c68307e` with uncommitted changes. Its diff is `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC3-r1/diff.patch`.
- new: .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/dynamic-query-successor.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/rate.orm.yaml (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/replay.py (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/authored-model-consolidation/evidence/AC3/results.jsonl (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/authored-model-consolidation/notes/phase-AC3-spec.md (not tracked yet, so not in the diff: read it whole)
- new: tests/test_carried_derivations.py (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC3-r1/diff.patch` | `fbddf6ac64d72179af35f6c0835b90838a50535f0edb68a824fc7a94f11e139d` |
| `dev/components/COMPONENTS.md` | `8a408820e71a8f9de5967f230becd422bf1c584d9fa1a793532c0e024c2e43c1` |
| `dev/components/graph.md` | `06683ed5cf9707a22421932bc6ce6c8755085f5ecb9765d26d1b8c598b662195` |
| `dev/components/modules/evolve.md` | `6378dceaeac577c8df8fe1c2614adab4ae34bd1abdcbe879d7502e995c84852d` |
| `src/gnd/evolve/publication_checks.py` | `eb8a6fcbaf96132c2c08f0ad666eaeef57f2eed7bebfc84eeec83c7664bc7898` |
| `src/gnd/evolve/publication_model.py` | `73c0115eb8293b4366b4c80334f81571ce564d1cec4739f6c889981fef9f6fcf` |
| `src/gnd/evolve/publication_rules.py` | `4c12d632b935b0194ec5373414670e92b2fdbc2c5c870cee0b7f1b95005b5919` |
| `src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md` | `2d7ad00583184beb015485eb3b87c229591ba6f952b5797edfb8006350fe3d4c` |
| `tests/support/pyrel_application_successors.py` | `47cbe307d68c22219c412140d8981a2d928ff967d7f9ab92ad57d5926ef179f7` |
| `.gnd-planning/milestones/authored-model-consolidation/evidence/AC3/dynamic-query-successor.json` | `e5defe4e961c4b798f56288d0f8092ddc9032d585ec4a877f7f0bf2cd109b6e6` |
| `.gnd-planning/milestones/authored-model-consolidation/evidence/AC3/rate.orm.yaml` | `fbfdc74bf83736780412d1487e7ee508f0b1f3ace5873fc3938f4d5bd75fcdf7` |
| `.gnd-planning/milestones/authored-model-consolidation/evidence/AC3/replay.py` | `242eeed54c7020ff411f4ea6a845c0bc20ef5645fe08b1e5ddf9886f44de728d` |
| `.gnd-planning/milestones/authored-model-consolidation/evidence/AC3/results.jsonl` | `a1b852de3ea2392ef0664c4fa0cdbdc52fdfbb15bab65e81d786ab706abebd0f` |
| `.gnd-planning/milestones/authored-model-consolidation/notes/phase-AC3-spec.md` | `e645a17475b2401966cb6a0bb751c597be8c3ebb011308e33da4672e49abdf3d` |
| `tests/test_carried_derivations.py` | `3db34c071f7b3dbe2e0480456c5497913f7747567ec495123105a44dbb8bdfea` |

You may read anything else in the repository that helps you answer.

## A standing check: code fitted to its examples

Whatever the question above, also look in the code this change adds or changes for a
solution that handles the examples in its tests and fixtures, and not the whole class of
input it is given:

- a regular expression, string split, slice or index over structured text (JSON, YAML,
  TOML, source code, paths, command lines) that a parser or an existing reader in this
  repository already reads;
- a pattern over output this project renders itself (a report, a table, a log line), where
  the code could have been handed the data instead;
- a pattern fitted to the fixtures: it matches every committed example and fails on a
  legal input with other whitespace, quoting, casing, nesting, Unicode or a line break;
- a branch on one literal name, file or message, added to make one case pass;
- a second matcher for something an existing helper already does.

A regular expression is not a finding in itself: one that states the whole grammar of a
flat token (an identifier, a version number, a hex digest) is the right tool. For each
suspect, build a legal input that the tests and fixtures lack and run the code on it.
Report a finding only with that input: what the code returned and what it should have
returned. A suspicion with no breaking input is style: label it so. In your list of what
you checked, name each matcher you tried and the input you tried it with.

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
