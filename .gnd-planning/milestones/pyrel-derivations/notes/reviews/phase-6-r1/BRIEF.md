# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check the phase 6 PyRel private repair against its spec, the amended 2.5.0 target and phase 5 carryovers. Can a derived, semiderived or copied edge bypass the recursive work bound? Does range analysis reject empty Integer intersections before term arithmetic or aggregate evaluation while retaining valid touching endpoints? Assess checks, timing claims, omitted cases, and test/benchmark instrumentation. Review code and tests statically. Do not execute commands. Performance measurements are historical observations. The close panel is separate.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair. For each added branch, regex, split or slice consider a legal missing input. Return concise numbered findings with severity, path and line, input, expected and actual or predicted result. Mark evidence limits. Stay under 550 words and finish with exactly one required VERDICT line.

## The change under review

The work from `01fbebf1ba797419d70ecb37183062af57f7ced2` to the working tree at `02130b1d028f`. Its diff is `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/diff.patch`.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- dev/components/COMPONENTS.md is provided as the generated inventory diff.
- dev/components/modules/_root.md is provided as the generated inventory diff.
- dev/components/modules/tools.md is provided as the generated inventory diff.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/diff.patch` | `043076d19062eb323a41171851ecd3c39a9869e7b829c978aff8b3c779a70d6c` |
| `.gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/results.md` | `b7a97469ae91a6992668b880054f58cbd5c79aab83fd83467aea1a854a4821bd` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-6-gate.md` | `ca7d83f146a5d4f95e7863a9900f303d04b98a7ddf97f62d5a506db5c94d63b5` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-6-spec.md` | `df6e51c8d446a8fcd2e8b54016adb54e93a61697f8aa7686aaee607e4524d3c7` |
| `.gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md` | `760d46e45fc2a1c88530b304c64a62a82d1e2b75ccb1343b9221414fcc87c219` |
| `docs/reference/pyrel-derivations.md` | `aefed2f859d4366b90c62e0dda795bc44bb29ea25b9cf7b0d105bd6407c3563f` |
| `src/gnd/derivation_backend_pyrel.py` | `b1bf56933fb5ffe0db1b5f207a05e8bae4dee955e97563847db4e18104a6c82a` |
| `tests/fixtures/derivation_backends/pyrel/phase-6/dynamic-query-successor.json` | `a8044d0bad516bf22bbc35a663ab41133958989c14c5e327316064c950a209cf` |
| `tests/support/pyrel_application_successors.py` | `743f1eaa69d773a6eba3b8a8e2a91c49f2079c3f8287576773bd6e982be69e55` |
| `tests/test_pyrel_derivations.py` | `6c2595721f2524c31bba39d923ea505dad43aff533ea9d09e65ce618d850de91` |
| `tools/measure_pyrel_derivations.py` | `bb97954aa836f08deb5fe66d0d31d345f27e9006950e2e5f8b1ab6bf1b9c09e0` |
| `src/gnd/derivation_backends.py` | `f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2` |
| `src/gnd/prepared_derivations.py` | `8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de` |
| `src/gnd/derivation_backend_process.py` | `d31e17c5d7e42d20478a4fd3de485184e3592cd26f1d35c723066c6f33f6eec7` |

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
