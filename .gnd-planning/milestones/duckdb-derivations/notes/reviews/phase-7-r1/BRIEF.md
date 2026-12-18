# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Assess requested rows, overflow, compatibility, unsupported operand admission and component proof against criteria. Review statically, no commands. Performance measurements historical.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair. For each added branch, regex, split or slice consider a legal missing input. Return concise numbered findings with severity, path and line, input, expected and actual or predicted result. Mark evidence limits. Stay under 450 words and finish with exactly one required VERDICT line.

## The change under review

The work from `b42fb5cc917f1205854240b3d856713e67b839ec` to the working tree at `ffb2f29b286f`. Its diff is `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/diff.patch`.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-large.csv.gz is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-small.csv.gz is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/stats-large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/stats-small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/probes.txt is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- dev/components/COMPONENTS.md is provided as the generated inventory diff.
- dev/components/modules/_root.md is provided as the generated inventory diff.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/diff.patch` | `dabc74cee3189f6d0b2a490cb18011940544f793fe19b3e512cd677b4211db9e` |
| `.gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/results.md` | `9e7319cc1068c85aaa705b0898e563070b844d7441c47a165b3e30185b759b50` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-7-gate.md` | `ba87f9c45f21513072b8e0838bfc4e9bc46c83cdd0c0b6ee5083956afffc1c55` |
| `.gnd-planning/milestones/duckdb-derivations/notes/phase-7-spec.md` | `2bc69cb49e7c43ff1343fe6bc37e65749d381628060f6d3de87ee989246ed70e` |
| `docs/reference/duckdb-derivations.md` | `0d1fe240ef97f947b29a6d24a298955a97b0c5aeff259ff9ea08b8f7513d7dca` |
| `src/gnd/derivation_backend_duckdb.py` | `503983fccd1b65b30b4f7915825b96c6e8a3d85149b49422c523560537e3c61b` |
| `src/gnd/derivation_backends.py` | `c2e5721d910b02d30c4d5199c404b0ee0815c53f9e3552cb42b059d017867398` |
| `src/gnd/prepared_derivations.py` | `bed516fbdabfa1316b77c1e3b927930a84eb284c494dcb6a4f76154feacd8db9` |
| `tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json` | `15546832c95d255efb1f09eff6c4f2db4833224d18e5b3327b630e9e96b5711f` |
| `tests/support/pyrel_application_successors.py` | `9a7a3cf7b6cd75c217216032922dfaebebb22a7cb899e1c83b7c53165daf30a6` |
| `tests/test_duckdb_derivations.py` | `fa6ef4ad353cb0b7599f5fe9803e01379b18541cef16fe7901283f975eefb1f4` |
| `.gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md` | `0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2` |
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
