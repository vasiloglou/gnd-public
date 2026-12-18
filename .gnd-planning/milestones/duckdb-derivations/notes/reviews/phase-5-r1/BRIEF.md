# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the duckdb-derivations phase 5 implementation repair the sixth round findings and outstanding prior obligations without regressions? Check Decimal filtering on 100001 inputs with a single survivor, numeric ordering, selective loading, intermediate exact arithmetic, mixed refusals, memory bounds, persistent session reuse and worker cleanup. Do not execute commands or tests. Review the actual diff, tests and spec. This is a phase code review. The separate close panel reviews the raw benchmark ledgers.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute each substantive repair. For each added branch, regular expression, split and slice consider a legal input missing from the fixtures. Give distinct numbered findings, severity, path and line, input, expected and observed or predicted result, evidence limits and remaining risks. Distinguish predictions from executed tests.

## The change under review

The work from `beacd3f191e36d20569a90b36e055a5adddb6ac4` to the working tree at `85b32aa72886`. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/diff.patch`.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/large.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/small.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/diff.patch` | `863af1fdfd3cc1456fa9f4415e8063caa814a08a2f6ef71f253b4650ebd65a91` |
| `.gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/results.md` | `3dbbf196da5c8fdb6ed1f6e738b3320f84ad1a541d1a937fc0f06befd9264c89` |
| `.gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/verification.json` | `3a8d078b82b530324cd9ae1b88ec9f8a76a3b535a731f387c0ae0579a1ff1965` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-5-gate.md` | `a3b63a9a78e806659d39317dd4e92e30f50eb0f707084ddcb149c2d61633a0fb` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-5-spec.md` | `33fec4346b74b86205c8a9ba9b77905ee325bec7752fefbd0c4e16a8405c0fd3` |
| `docs/reference/duckdb-derivations.md` | `cd0383bc7d86cc091d74f03a5e1d31e217c9efeff91a898184f7be2e9bc97086` |
| `src/gnd/derivation_backend_duckdb.py` | `734d7cf96e467983362aae9946b13e20bd2b10c64e233becc8c21ee756c85255` |
| `src/gnd/derivation_backend_duckdb_numeric.py` | `ab3285bf2f976705eebbb2f49a8abee3eea0e738a64081e39342b9f64dcee5e1` |
| `tests/fixtures/derivation_backends/duckdb/phase-5/dynamic-query-successor.json` | `712a2c5b50d2f03f5804672aa1d6a079d5606fcf59f46af9cd8e4ec59914af09` |
| `tests/support/pyrel_application_successors.py` | `bbd73918f9249be3283af5744f242955627d415d3471fc2463be1f1c86cc6e36` |
| `tests/test_duckdb_derivations.py` | `8b7534c614423aa00d3d6a370a78ec4d46eea3137ac7b4dfe3514f432c2705ac` |
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r6/FINDINGS.md` | `d0747ee3786cfefeba85dc31234a20a658aa84a1a684d54534269750770343c8` |
| `.gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md` | `0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2` |
| `src/gnd/derivation_backends.py` | `6548ea35e8c768cf1d808a0de6e53978d84926992cdf1b9ad531fe1905530946` |
| `src/gnd/prepared_derivations.py` | `5eb53f4951f8949146a83d18bfbc9f43aa2ed8de90c1d646e2ca6dccf791d8f6` |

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
