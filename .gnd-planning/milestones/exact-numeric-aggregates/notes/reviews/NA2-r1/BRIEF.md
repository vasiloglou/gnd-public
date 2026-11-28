# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review bounded Decimal and Rational validation, canonicalization and native equality, ordering and round trips. Try ordinary legal values, generated output and model/role variants. Report substantive fixes.

## The change under review

The work from `3ad2f6fe` to the working tree at `d97fa22040bc`. Its diff is `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA2-r1/diff.patch` | `8975d22cf6cfd77bea14b52fd69cabda7710b3a7bc5741c466da4b4f9806edf1` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA2/dynamic-query-successor.json` | `361cdb6c9c5d56f855012a9f5a084c4605fe6c1a5862aa51fca2da0ed68e186c` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA2/focused.log` | `108e93090d6141e40031df5ae139154aec77c7422ccb144872d744ba045b17cc` |
| `dev/components/COMPONENTS.md` | `1cfd69f2929b6e9fa78f43a6ecdcf8d329ae14ffdd749401cda981493613b889` |
| `dev/components/graph.md` | `43696617f97e9d40117d1670b466f2a3594db316b2f14aa82c7a8339fd6d178b` |
| `dev/components/modules/_root.md` | `c884e0200acc640a4db2b924f9529696d951f6bcec0018bb3790e0ed48199de4` |
| `dev/components/modules/codegen.md` | `13ce6ab2722fe753c849f438d52d9c55c81cc56967232cbdf974ddc391403c82` |
| `docs/reference/formats.md` | `d3e3060836b41cf99ac434887264b9ecf37c0ce9b676a2521a8910405b2a26dd` |
| `src/gnd/codegen/typed_rows.py` | `a7f9b1245a6a23a51bf6503f3ae0dc70a2633757b9537b54ab7e59afa54c000e` |
| `src/gnd/exact_numbers.py` | `a1c01ba82d31ef555fb8fb448247c827e250f88102817e146bec148c60c83926` |
| `src/gnd/extensions.py` | `84044821630eca629ecdd04fe763f639a44a8de80a91141a69fbdee2bab7ac54` |
| `src/gnd/graph_snapshot.py` | `2b7d8a9a9cf4d6f8a83437f2081942ef8b09a4557e7020c8df43956fba490fb3` |
| `src/gnd/population.py` | `6b9589d63a4d2718c438e76050ff9cd66012e3aa8085781b3a95beb083867f6a` |
| `src/gnd/popvalidate.py` | `ac883ab8994c38dc2e7db04aeb35201ca65a80b17b1cb8ec7365aaacf4cd316c` |
| `src/gnd/schema/orm-meta.schema.json` | `3d5cf06f8a8c26cd44804e5c3a94b2d108603208bddf51708bf461e770b0ef9e` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `3d5cf06f8a8c26cd44804e5c3a94b2d108603208bddf51708bf461e770b0ef9e` |
| `src/gnd/terms.py` | `03ab0ba9fa83d8a8f74376dfc57cc20387e642214922433057665696dad6df23` |
| `src/gnd/values.py` | `f45242ac8593029f75d5df27b22613ea531b09539d2255f4831b23431afc1190` |
| `tests/support/pyrel_application_successors.py` | `3400146af416a3bf45f8b900b0e66c94142d40d6e16bd56f1930cf45c0e62900` |
| `tests/test_exact_numeric_aggregates_phase2.py` | `c88cc85c206aa6398e1512a6aff891442f544130e0f42ae7bb7043e2b71d4e7d` |
| `tools/gnd_layers.json` | `ced65abb97bf0c392b6bdf12cb423aa7bf71c71a1891d90d55d10b9e3dcf2aea` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/phase-NA2-spec.md` | `a8f9459eadc27926a923b06efb6259884328b88238b73e4ba6792a370ee8345d` |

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
