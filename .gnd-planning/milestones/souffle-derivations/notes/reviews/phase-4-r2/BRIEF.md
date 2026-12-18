# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Limit your entire reply to 450 words, concise findings only. Always finish with the required VERDICT line. Does the souffle-derivations phase 4 implementation repair the sixth round findings and outstanding prior obligations without regressions? Review phases 3 and 4 together, including early worker exit and group cleanup, runtime admission, aggregate cardinality bounds, scope projection, refusal order, partial response handling, the request deadline and child cleanup. Do not execute commands or tests. Review the actual diff, tests and spec. This is a phase code review. The separate close panel reviews the raw benchmark ledgers.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute each substantive repair. For each added branch, regular expression, split and slice consider a legal input missing from the fixtures. Give distinct numbered findings, severity, path and line, input, expected and observed or predicted result, evidence limits and remaining risks. Distinguish predictions from executed tests.

## The change under review

The work from `bc455b603db27c455375b266fbe89ee2cb15f377` to the working tree at `7c90b67324b6`. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/diff.patch`.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/large.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- .gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/small.json is a generated raw measurement ledger reserved for close. See verification.json for the exact digest and results.md for the measurements.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/export.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/tools.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/diff.patch` | `02b13614fb38d3e7a199ed27e617416ad63c248ecdc7a15d70a8c399f8966225` |
| `.gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/results.md` | `d4dcee0f2337e2fae70138c557856fa384d6ea502a1bc00f4b3e06f5f9f7d3d7` |
| `.gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/verification.json` | `a33b913c7c87d04224f19af9b9c1c1b071d72e726dd621e6d97563fdd905d588` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-4-gate.md` | `ff1523f81ab1af9a0d19fc06faafe5809f79942a6d3c153367e7e8d001d1bbb0` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-4-spec.md` | `7828da6a242d5e0fc996e176f1ba1f2943dab3307b17cc7bb81be8d961e1fe75` |
| `docs/reference/souffle-derivations.md` | `d13e53fb52a1deab2514880247daef9101d9a75d91426f9e845296c1906553a0` |
| `src/gnd/derivation_backend_process.py` | `edff5a38d3dd6f4ec1f5b049a0a2b8c200783318ff1ad4891ef6470d2e8bff26` |
| `src/gnd/derivation_backend_souffle.py` | `1b80f47a45fa9f9b94570341be62dca3dd4a94a3aef34c05259145da685952e2` |
| `src/gnd/derivation_backend_souffle_projection.py` | `d3e14847004b458d94f5e44a89ce71c80a142654ccdd28a92d4968e02468cefc` |
| `src/gnd/export/souffle_runtime.py` | `a78d93e01c111030c5073664079837384a5d5e63565ca83aa15a6cf56364ed8f` |
| `tests/fixtures/derivation_backends/souffle/phase-4/dynamic-query-successor.json` | `f2d51c0260f567c340ffe1b9f7772e30428413faaa74186aa28bb4b9d3c478b7` |
| `tests/support/pyrel_application_successors.py` | `5af1d7827403dd43fd88143b9a4edd8472b6a30f60080801e546872a1edfb7a4` |
| `tests/test_souffle_derivations.py` | `1b142d55bf6a40c2b1d502bad129acf541f4f92c001ce4dc318c2ff731da3632` |
| `tools/measure_souffle_derivations.py` | `295819d9fcd86f2bedeeaaef4cdf662662e60b38bb15d1cac577fb12c3bf7fab` |
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/close-r6/FINDINGS.md` | `43c299e59a397c17772d37a1d262fdfe74620d58d43f8c06b36a46a7bc4a6a56` |
| `.gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md` | `d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33` |
| `src/gnd/derivation_backends.py` | `f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2` |
| `src/gnd/prepared_derivations.py` | `8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de` |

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
