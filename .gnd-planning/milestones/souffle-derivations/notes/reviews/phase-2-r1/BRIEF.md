# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private souffle-derivations adapter meet all phase 2 spec cases, including resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `7ea059b44240dca5058fb4bd860b8c50e9ed6bf9` to the working tree at `9519f9510aac` with uncommitted changes. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/export.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/tools.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/diff.patch` | `32600c8c4dc2ca24026ffe6a37f22267ea1a0feba4aad617998300527433d259` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-2-gate.md` | `fb3011132ff9b127093442e93cbff8bf2fd7f85224a88b95cf9a035e355395a5` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-2-spec.md` | `81e1329abd525038640fd4c99470758de28ac5db9cfb8edcd14546b7880230a5` |
| `docs/reference/souffle-derivations.md` | `f04bb24dd2cc9f7f31a631a612da25d9cbcec51f8f5829523be0e45536caf4d6` |
| `src/gnd/derivation_backend_process.py` | `3985353059ad601e8077478993e7608edb48166d632a4e542f6af21cc842327b` |
| `src/gnd/derivation_backend_souffle.py` | `91fb543cc17b46f588bcdde4ac1ade299f68ec93a27777fd3c127d1a6ff44d9d` |
| `src/gnd/derivation_backend_souffle_projection.py` | `3b7d6af52c4de86ea720563ff349966458639ecb7b0469783b8df1a0edcba1bc` |
| `src/gnd/export/souffle_runtime.py` | `8531f3492f13b4f17d73db737d5a21f95a7b2c4d3518e79b5a70c4a33670166e` |
| `tests/fixtures/derivation_backends/souffle/phase-2/dynamic-query-successor.json` | `4adb80498a5631ed685a42ff780adc85e0d60eb19b23648878b1a2f326c376a9` |
| `tests/fixtures/derivation_backends/souffle/phase-2/query-successor.json` | `d0efd8137cea0aba33c9d6fb9e55c1073806a7bf290fac1fc0c2ec6d4f325b54` |
| `tests/support/pyrel_application_successors.py` | `b504fbce5e94570512e0d66e759be1a9bab5d71ff1795307eaad99b11459c1c8` |
| `tests/test_souffle_derivations.py` | `43db3b86206313ec856f21682ffbe6b624da089ba48bca34320fee2f64da5154` |
| `tools/gnd_layers.json` | `c68db2a69969b41f90d81f5234271defb4fbaeeeecba5f2a8ec8a762ccd62656` |
| `tools/measure_souffle_derivations.py` | `462031cfc90fd1b95fb2c7cfdfdd0c1e395b12064e24e8b9677ca23ddea1ee80` |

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
