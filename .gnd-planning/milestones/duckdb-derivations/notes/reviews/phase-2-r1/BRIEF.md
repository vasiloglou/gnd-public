# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private duckdb-derivations adapter meet all phase 2 spec cases, including resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `9329bbc4f32834c161fe7312e908946926890b1e` to the working tree at `6dfaa0b539cc` with uncommitted changes. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/diff.patch` | `b806de1ece280135cdff37a7039e9d3126f2c041c2e61dc9c7adb7ef5ff396d5` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-2-gate.md` | `cf8b6179b0175ff9ef3ee7406077426c2a203a331010eff033a1ba740e639d1c` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-2-spec.md` | `72327d3fd1dd70273b70265e616eb12d5b51c99042b8d6420378d9d73b2cfd24` |
| `docs/reference/duckdb-derivations.md` | `60f9fb74621b559f3aed922683647fea0f15953adb183c935e3ec89c850847d3` |
| `src/gnd/derivation_backend_duckdb.py` | `17666f46cb41c8e6283993355d4a00bd0a820e7171d9f69e13b1bd4fa1638006` |
| `src/gnd/derivation_backend_duckdb_numeric.py` | `3b46e63fd69d89afee10e5caf5ad1558ffd94535166f69c180c738b2f6739292` |
| `src/gnd/derivation_backend_process.py` | `18a0e94eae3095c701d3fb7e4193efbe3d501e74aa775e2306e666e35ebac6a3` |
| `src/gnd/derivation_backends.py` | `df066edf1355b6a281c30c77052fc126dfa3ceda95f41275047cec28c1509287` |
| `tests/fixtures/derivation_backends/duckdb/phase-2/dynamic-query-successor.json` | `a2dbe2de21ac44951304083c9c7c4825882a0a0052efac602196719ef5675470` |
| `tests/support/pyrel_application_successors.py` | `b708118a107273a4cbcb54ab938fbf7477d4ef0c381122287a5706d30f6de412` |
| `tests/test_duckdb_derivations.py` | `15f638c25194a804bd9dfa4c9fc4ed023532e926d38e0f6b4769378c5b33e4b3` |
| `tools/gnd_layers.json` | `a4413b1edd2bac77508b33e18f32f611cb9ff08102d146dddad54c903c156d07` |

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
