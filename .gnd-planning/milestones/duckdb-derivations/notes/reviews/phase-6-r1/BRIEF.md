# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does DuckDB phase 6 repair duplicate projection across strata, work accounting, the public deadline, Float isolation and bounded predicate pruning? Check precision and failure ordering, parameters, typed identity and snapshot reuse. Review code and tests statically. Do not execute commands. Performance measurements are historical observations. The close panel is separate.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair. For each added branch, regex, split or slice consider a legal missing input. Return concise numbered findings with severity, path and line, input, expected and actual or predicted result. Mark evidence limits. Stay under 550 words and finish with exactly one required VERDICT line.

## The change under review

The work from `8bce65d623e4c7f61afb55c9bb438b89e943e0b9` to the working tree at `70212aa4b4c3`. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/diff.patch`.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- dev/components/COMPONENTS.md is provided as the generated inventory diff.
- dev/components/modules/_root.md is provided as the generated inventory diff.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/diff.patch` | `6877cfe3ac82f7d978c361ed83e6129e822eee26d53a6e7debedeb462a61ef37` |
| `.gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/results.md` | `881a9e9ebadf704039f80c48321a0a676055a5d3fac72022d9a8cd8803a10f9a` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-6-gate.md` | `6f9392cf61f66ea1476c501657d800909f67a0fc835c8d341679b93d579c62ff` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-6-spec.md` | `bd4750a8b33582ed61fd9d941f3fede8785fe1ffa41c8cea606ba7a6cde24336` |
| `docs/reference/duckdb-derivations.md` | `8f21bd19a826d155da12bc57be20ea9b465964218c0c80c5dbd4e6c6e1c969ab` |
| `src/gnd/derivation_backend_duckdb.py` | `2e1d2ae3746986b67a239748f6a0f4e7eda26cc4efcd760ca847b7f1d2353c9a` |
| `tests/fixtures/derivation_backends/duckdb/phase-6/dynamic-query-successor.json` | `527a8fd574269a9225fddb859b4247dc31fae884615b8ff99e48e0b549318ebd` |
| `tests/support/pyrel_application_successors.py` | `ca07666e9ee914332328b2cc6d2dc3128ca93c3bac2823967d64ce2caaefbf0d` |
| `tests/test_duckdb_derivations.py` | `fb393f0aeec3c8026a8242ae1d6876ffe22cbf12b02441e7a870e6997a1e56e8` |
| `.gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md` | `0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2` |
| `src/gnd/derivation_backends.py` | `6548ea35e8c768cf1d808a0de6e53978d84926992cdf1b9ad531fe1905530946` |
| `src/gnd/prepared_derivations.py` | `5eb53f4951f8949146a83d18bfbc9f43aa2ed8de90c1d646e2ca6dccf791d8f6` |
| `src/gnd/derivation_backend_process.py` | `ba351ac6aab3581e4db65e0122c7899ceeed6ba190affdbc87bfc84dc765152b` |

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
