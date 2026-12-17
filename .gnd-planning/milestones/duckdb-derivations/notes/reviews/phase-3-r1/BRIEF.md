# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private duckdb-derivations adapter meet all phase 3 spec cases, including recursive SQL, workload and performance evidence, resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `6685c5571cc2f04de8e43490de42bd381802124a` to the working tree at `b8e18715fc4b` with uncommitted changes. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/tools.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/diff.patch` | `a8b726b52e01657ec946941a95150952faff34f98ed016dfb3f63b53a7647fae` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-3-gate.md` | `e1a6ac91452d3bad0230c3760fd70d8d3362e3be99ab15d4227dc3d821321edc` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-3-spec.md` | `cae50c906e3b0d281ddb3e2d5b0cbc213ab78385f25edad34bc2533b1c2a798f` |
| `docs/reference/duckdb-derivations.md` | `091f94a7be5059bdbb639e5524d42f241ff3d3bcc936138aeccef5fe8b16992b` |
| `src/gnd/derivation_backend_duckdb.py` | `03e02ccd7034987383b3f2dd889059677ce374c910c60ec7f9104d91d8c80a52` |
| `src/gnd/derivation_backend_duckdb_recursive.py` | `3e7974a97fc83210fb02fe037621c4eac0346f92cd4161d6b8bb4a28c270a770` |
| `src/gnd/derivation_backends.py` | `6548ea35e8c768cf1d808a0de6e53978d84926992cdf1b9ad531fe1905530946` |
| `src/gnd/prepared_derivations.py` | `5eb53f4951f8949146a83d18bfbc9f43aa2ed8de90c1d646e2ca6dccf791d8f6` |
| `tests/fixtures/derivation_backends/duckdb/phase-3/dynamic-query-successor.json` | `9768640b6c8978729d7c1e3d820a6b9bc6eb41b63930e87dee4aed14f81e6282` |
| `tests/support/pyrel_application_successors.py` | `65078464550541393b45429de57affb5c4a63edf7ba5fc139b876c2745cc1a71` |
| `tests/test_duckdb_derivations.py` | `28dacdd2e6ff9fc3dc3fc4ad9ee545c56dec942f98bae7a1bc092646918f3689` |
| `tools/gnd_layers.json` | `0d7f28cb7e2315528b691e6be22399b940411e1dc13946ae1e4ae08afd4dae1b` |
| `tools/measure_duckdb_derivations.py` | `ab14489f029ab0b1c857d189dc7a1c3d9245fdd5a7cf8b56c31569d57eb0381e` |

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
