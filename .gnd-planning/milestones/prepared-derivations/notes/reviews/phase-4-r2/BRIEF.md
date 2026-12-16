# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review the frozen phase 4 comparison code and examples for semantic and timing parity, workload correctness, fairness of single and combined models, reporting and oracle coverage. The results table is generated only after review. Prioritize actionable fixes. Concise findings with stable IDs.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `b40431aa` to the working tree at `8f6f7c1ea250` with uncommitted changes. Its diff is `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/diff.patch`.
- new: .gnd-planning/milestones/prepared-derivations/notes/phase-4-progress.md (not tracked yet, so not in the diff: read it whole)
- new: examples/prepared_derivations.py (not tracked yet, so not in the diff: read it whole)
- new: tools/measure_prepared_derivations.py (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/diff.patch` | `7b1bfee8a7e8a75038339a741e8e2a0281d2acb6396d17cf1abbb7b9dd305341` |
| `.gnd-planning/milestones/prepared-derivations/evidence/phase-4/baseline.txt` | `7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-4-gate.md` | `083f07037c7684d5a8fdd52f6f0f05926b41044575b5cd355132918512711d29` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-4-spec.md` | `c3dadaeb607bda0c9fb548d454cb629c9c541fb03ee5ce561c859a29f3789349` |
| `dev/components/modules/tools.md` | `f5001808841d3e0291505a795ab61a56d601d69952fbbb8556a4eb3e1ab18c4e` |
| `docs/reference/python-api.md` | `2006f90692926307ea01af6392c7e0ade7ee82c611f6bfa60ba3468cd116c965` |
| `docs/release-notes.md` | `e4bbabdfb54434390f161f46260ac2c6d82df2e2389c86d75fdd27a104eb98b2` |
| `tests/test_prepared_derivations.py` | `cc7973908f03cab35521732ae40003b0582e2f79ec56f690c39129b619fdf328` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-4-progress.md` | `9995d86c88ecb18a6b65842670625342acb9a6059a37bf43d41c11cf5234af28` |
| `examples/prepared_derivations.py` | `509f2db3fa42787f4b23afa5cbcbd5ca76ae005f7a084cb026d834b7b1f13519` |
| `tools/measure_prepared_derivations.py` | `5be6b2a9d88595fd2be4faac9d169024cb89a20e35fcb681b2e634b932ba439e` |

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
