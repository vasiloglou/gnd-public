# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the duckdb-derivations phase 4 implementation repair the fifth close-panel findings without regressions? Investigate selective loading, intermediate exact arithmetic, mixed refusals, memory bounds, persistent session reuse and worker cleanup. Check the actual diff, tests and spec. This is a phase code review. The separate close panel reviews the raw benchmark ledgers.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute each substantive repair. For each added branch, regular expression, split and slice consider a legal input missing from the fixtures. Give distinct numbered findings, severity, path and line, input, expected and observed or predicted result, evidence limits and remaining risks. Distinguish predictions from executed tests.

## The change under review

The work from `a94caee670f46af973353b169dba19a56a0c05da` to the working tree at `48a66a03f190`. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/diff.patch`.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/large.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/small.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/tools.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/diff.patch` | `8379760461242bf60708962b49eeb874711bea08b69c65fc26cf01d997669ba1` |
| `.gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/results.md` | `da79d40fedcf75286af2869344c1f7c71e915189ed03d3f2a07f32714014d562` |
| `.gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/verification.json` | `10a0e1542250e1d90690cf0df0ab882cd897d56637f60597145f27a8477b9ece` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-4-gate.md` | `b29337deaa792bb187a288fc0643ab8b8f0944797587015e4168ef50aaec05e0` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-4-spec.md` | `8660dd9bdc17e7bd8d188e4771e66596939b38fdf326b372645d893f10ca6322` |
| `docs/reference/duckdb-derivations.md` | `f18b9725eb69a3b521cf117beda04d0993adae3f71c6fd2c012a060bdda18233` |
| `src/gnd/derivation_backend_duckdb.py` | `35f4df363bf0beb1d2406cf1a03c49975ec786eac4b0b7280dc84480eddc9240` |
| `src/gnd/derivation_backend_duckdb_numeric.py` | `e23e563aecad2f30fa8b64a23f37b2df73072f048c7f9541408ff4e7905ebadc` |
| `src/gnd/derivation_backend_process.py` | `ba351ac6aab3581e4db65e0122c7899ceeed6ba190affdbc87bfc84dc765152b` |
| `tests/fixtures/derivation_backends/duckdb/phase-4/dynamic-query-successor.json` | `4fb3c7bd9e05c655eacc83f7b6a3f3cad118c3942567ed042d6a8088d3e0115f` |
| `tests/support/pyrel_application_successors.py` | `ea313740686c4c6a9a1ed8ef0f57d8bfe629e6c5464f5a74a4c2ccb51d28a0b0` |
| `tests/test_duckdb_derivations.py` | `c7e686f5e4f07464bf2b539136d83c1b302af416ecac46cd0b1566700da8f450` |
| `tools/measure_duckdb_derivations.py` | `5cebe7e7c29952ed8fbb97326eb33fb9948e18e11c067aecb3ccf849893638be` |
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r5/FINDINGS.md` | `8a6aa98f65e472addbc333815cbc9c3e49d8c59f659c89dc04226618180fd4ed` |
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
