# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can type identification change a carried fact’s key, scope, identity or later checker verdict, or bypass an existing publication refusal?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Test a legal input absent from the fixtures; distinguish a carried fact from a mapped, pinned, or multiply constrained fact. Check scalar reference compatibility and compound keys.

## The change under review

The work from `efb5e2cd` to the working tree at `efb5e2cd7944` with uncommitted changes. Its diff is `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC2-r1/diff.patch` | `6573b4ca820207300aca2f5d359057fdc7dbef21c8822edbc96c2df63c8c61bb` |
| `dev/components/COMPONENTS.md` | `e28adec6b1c5006400b0d46507aaea2f07579997ca9f9b6ca0c8be0d230ef439` |
| `dev/components/modules/evolve.md` | `47a6519d99a17e6ad2053ab6fbb55eda474fcab2ae4598cc7a32caf73a58949c` |
| `src/gnd/evolve/publication.py` | `aeafcc7753f1cef85313136a1b90f9143d7d7b6e7a9cf8850ad9f8bcea6efde6` |
| `src/gnd/evolve/publication_model.py` | `1b62c0310b843de170e1716f70188733bb55a1362bc98caa50aa83d0b07ad0a7` |
| `src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md` | `56556fdc97709cc0f30d126f90adb37179ce448a6343dbc226555f154542bb38` |
| `tests/test_consolidation_publication.py` | `77bc9f57dfad355968200e772969280bd99c724647365b35080f24854fa77a7f` |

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
