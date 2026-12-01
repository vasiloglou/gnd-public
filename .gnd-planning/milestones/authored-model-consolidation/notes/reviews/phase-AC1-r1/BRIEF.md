# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the public workflow preserve valid source locator coordinates, citations and evidence across model encodings and reject invalid inputs?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Exercise a legal locator input absent from the fixtures and check retained citation evidence and public refusal behavior.

## The change under review

The work from `ec8bf7bc` to the working tree at `ec8bf7bce5be` with uncommitted changes. Its diff is `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC1-r1/diff.patch` | `28d8e0cb4a02a89dd12dc5efe771f0b984f9ec28cafe06c081a7c355e70fba98` |
| `dev/components/COMPONENTS.md` | `a0c596c4eefe89cd54d28a96230eb10886f2a61de1e815d0f1027c6b862d9ef4` |
| `dev/components/graph.md` | `70e8620c649cb0831eeaa6961d89e835cc7f2f9f27bba7cf7254f4f21ba0b9d9` |
| `dev/components/modules/evolve.md` | `e790a1390c24466906d0fabc6d026e2e90323326a5698f288daae379a6694e59` |
| `src/gnd/evolve/consolidation.py` | `9ccac119e7f5553bd25ead9c3377a1c84e5a1b44f978a2d0d1ee0be7fd29e922` |
| `src/gnd/evolve/consolidation_inputs.py` | `6e41fcff4dd52498ed238ac0e724d3bd51273ad63922e6b9d68fba191429c24b` |
| `src/gnd/evolve/nominations.py` | `da05b02dc12299b5acddc757f298bf9e5e0b7dc7af6dedff61800ed403baa10a` |
| `src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md` | `22e711b552283ed82f7317818f9acd5530b045d1588ab995c357443dbf1fb956` |
| `tests/test_consolidation_candidates.py` | `e8369920fd98c2ee342e8f590560cfede6fe54adb00b7ea821d314823943597d` |
| `tests/test_consolidation_loop.py` | `739f72ea4f10d42b2ad2f2fc7be4a13daffad952418a764279a5b033236875bf` |
| `tests/test_development_scaffold.py` | `f32554e79adad3d3efba0e384cee3ab1aeaa3b76ca4fb32536ebe0b3de51241c` |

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
