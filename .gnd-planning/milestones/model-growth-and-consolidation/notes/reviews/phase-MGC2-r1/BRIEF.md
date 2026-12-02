# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can a legal publication choice produce misleading readings, misbind a group, break compatibility or recover a different destination under these changes?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. N1–N4 preserve role binding, source views, exact approval and installed recovery.

## The change under review

The work from `c22b795c` to the working tree at `367c0e4c11a0`. Its diff is `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC2-r1/diff.patch` | `055964702375d9828d11d6e659c754cc53dd4f919b4cddcaa496a4b2390adeb1` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/MGC2-upgrade-results.md` | `bd305089a426f865b9bb48292888bd8b014c5296f7514c36b33737301049118b` |
| `dev/components/COMPONENTS.md` | `9dd5682479a5492a38f1720c9bf13855119c551cbcaf732d66cf96bf68ea353c` |
| `dev/components/modules/evolve.md` | `999840e40d9e73b3cd07e86dacfd2f57798243f64b457a90a8eb8fe0b01d9a3e` |
| `src/gnd/evolve/publication.py` | `a674aa5a03a183887c42a31fec40f0b92187592d18e6c407e8d310e865d80083` |
| `src/gnd/evolve/publication_model.py` | `252c94c8e1f08cf4a431799f965498dc567369ee67c05cb57aed79fc1ff73a30` |
| `src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md` | `f4a5e4b01a9973d278d38e7a3d2c1d8f4df16b904dfe66165974ccd125f3b6c1` |
| `tests/test_authored_model_acceptance.py` | `d0b186efdd6d59abc38fab3c3795d3968be30cab20fd6b9386ef7fed68ee7342` |
| `tests/test_consolidation_measurement_review.py` | `42e4f9fe62da7ecfa9a873ab70d648ffee13de37ac6c68586b22593ad5d0737f` |
| `tests/test_consolidation_publication.py` | `7a148f04441da0c15bd1dbacd957c7ffcb6adc5ab2e13ff62b22c462645f06c8` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/phase-MGC2-spec.md` | `75eb82c2f5eba648c656870f7cee4298056d1824949aab4d945d59d92c44e27f` |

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
