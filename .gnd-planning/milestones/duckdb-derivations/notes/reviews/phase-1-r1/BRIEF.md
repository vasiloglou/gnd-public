# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private duckdb-derivations adapter meet all phase 1 spec cases, including resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `0867e9398c7e61f27ac4b5b7bc283cc48ae799a1` to the working tree at `ed5f9e2945c3` with uncommitted changes. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/diff.patch` | `89c485aa04633df370325d6d711f72d3a2638b85b3b90909c74e35a1e6ff5d00` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-1-gate.md` | `0c14e587e9f81bf23debc98721c9deb32160ff6588b9b6f17821dfa7a0647548` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-1-spec.md` | `47427dfce6bf62faa8ea54a9c1af1af4dfe5dc47447a8521a74f8a32fc6b1836` |
| `docs/reference/duckdb-derivations.md` | `ab1bb034f2fbc431a235e4367f79c31d614adcf3544aaeb1b6c56cc1e4b7717a` |
| `src/gnd/derivation_backend_duckdb.py` | `c8d5d94ec0b941bc6a4bab95a923e8f2da710048adbbcfc755cbb314060f49cd` |
| `src/gnd/derivation_backend_process.py` | `c8e764a2534b117917338f30b97d8f24bca774f9f35dab25e99771d42890ee80` |
| `src/gnd/prepared_derivations.py` | `f0c9e94b16a4cda0e4527987a72c5ff2576ce621558dcac0ffd7a42f89ea27a9` |
| `tests/fixtures/derivation_backends/duckdb/phase-1/dynamic-query-successor.json` | `e9b76a8fa947176c128256a846b2cba96bb0cecd54dae3590deb424bb9df7b3f` |
| `tests/support/pyrel_application_successors.py` | `bd17b2dfd425ccb03f5ab28beb1eb8ee1e9d77e8cdbce68188ca536b7fde5fbd` |
| `tests/test_development_scaffold.py` | `cff15e6cb064d62bcc54ee78f50b9a5c59f21ddbf8fbe54a2d649b8955ff68ae` |
| `tests/test_duckdb_derivations.py` | `fbc059042cecc846005a6e4b1864a9a1c85bee412f25e3c78d3cc18bfde7cba7` |
| `tools/gnd_layers.json` | `860a5358d769db49c863baead58b592f54cc7979cf1c7dd334130c477a9f40ba` |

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
