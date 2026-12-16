# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the population byte limit preserve default behavior, guards and failure ordering across all routes? The decoder-default regression currently sets the internal cap below schema size and requires correction. Check all other behavior independently.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `0aa86b90` to the working tree at `de6b63b68854` with uncommitted changes. Its diff is `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/diff.patch` | `dfca10a0e5c8e8d1da3568e2d906041aa171deb607a083401614b92d9c342f04` |
| `.gnd-planning/milestones/prepared-derivations/evidence/phase-1/baseline.txt` | `391b4968c644cb65e38478574b756f62fd26db405a000399105cce72841e2ba8` |
| `.gnd-planning/milestones/prepared-derivations/evidence/phase-1/range.txt` | `bca3e1a919a43cea11937e16b6d0e47b3097548fd2ff08e8e0d1b3540292c859` |
| `.gnd-planning/milestones/prepared-derivations/notes/auto-intake.md` | `a4ae956faf6c6db67ac254c398984f8d1ae9a8a2b9e8f8ef41da56cfcd26b180` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-1-gate.md` | `17796b7dd2e32d27d553c552cd15cf48944f2725261a3a7778fd8d2b7e417b48` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-1-spec.md` | `c74b42d6d9626eb519e182fb2ca08d832145ba61512d84ff0245006e98101e8f` |
| `docs/reference/python-api.md` | `e11b053faec610eba39e9ae2a81ee1c0db2f549f31f71979294f700e99846e30` |
| `src/gnd/population.py` | `d38f16fc7299985a7d56a1a2de2adedcbfdd50f2df84957be01539d1dbd154d8` |
| `tests/fixtures/population_bounds/README.md` | `002233fc1289b5d629a257226b23998324e7524264c224d6dca5a8fc9316493c` |
| `tests/fixtures/population_bounds/expected.json` | `230111c130628d1408f4bd3fcc8d4d1e5a84e95e85774c3d4003d5ec1ed5a3ce` |
| `tests/test_prepared_derivations.py` | `101b568dd52ef061fd332d5cdf2dd8c016789b6cd606579b004ac2f160e67e9d` |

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
