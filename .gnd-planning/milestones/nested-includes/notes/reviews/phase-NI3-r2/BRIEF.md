# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Confirm the deterministic v6 re-pin refusal and deep path publication repairs, including the existing tests for a colliding filename. Check remaining material regressions in the NI3 diff, the versioned wire and v5 controls using defensive source review and existing tests.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Both material findings from NI3 r1 have focused controls.

## The change under review

The work from `0c2212b2` to the working tree at `87da3a427764`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI3-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI3-r2/diff.patch` | `1c908a5a1e67884389412761f82e74bdc2fee71807213713dffc6b7fab991211` |
| `.gnd-planning/milestones/nested-includes/evidence/NI3/dynamic-query-successor.json` | `13a9818e3a113716fdf526d8b0a11c097fdcd2b0420ff7fdab196212dc335bae` |
| `.gnd-planning/milestones/nested-includes/evidence/NI4/expected.json` | `077c6fb80b084585f80a41e734c953d437135f34568ebb174be07f6826b247bd` |
| `.gnd-planning/milestones/nested-includes/notes/NI3-consumers.md` | `634f6dd515fe8c37daafe2d3f0f6cb9a7065c18ff50663f24fbd8db4fc471d6c` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI4-spec.md` | `1563bfd0c50fbe8edc9481376af84e231d66f6cebe93ea1105b59ca4b6a5077d` |
| `dev/components/COMPONENTS.md` | `df662ff2b721f2228fcb664b22678567aed2e3ae83dda461d506fe438da8b6f8` |
| `dev/components/graph.md` | `4cb27a19b5247e5f371b24e94a0d2d05d54d4bdb2f228d44276c6e897bbf6d5f` |
| `dev/components/modules/_root.md` | `41e9f31305155a9adc2af88a84d954274aadb29b3d1b0fcad94b0656d62ced62` |
| `dev/components/modules/evolve.md` | `ce1599e69de4163e2e721867e34f0b7eaa30966b6ce8d670061c132f46257067` |
| `src/gnd/api.py` | `6d499827fdaa181e4f2155798e84de00e57a24bdedbdeb55eef194b8ae4c7272` |
| `src/gnd/evolve/_includes.py` | `76b590b71abe1f458c6014d6d36ac83a2aebe2e6132aca1b0d2c336604c689c4` |
| `src/gnd/evolve/cli_service.py` | `74a37c3a75cff380e07494d41a640e3e1c8684885b8aadc96c079464c3c5a548` |
| `src/gnd/evolve/consolidation_inputs.py` | `bc3d015e821e86879873e6417cc22d1754d068a283b91aa003fb3719c2cc2c0a` |
| `src/gnd/evolve/models.py` | `4660cd0c3b66460377f8b74bdaee023d6237c0a42e041b8178879e4986db9a12` |
| `src/gnd/evolve/publication_model.py` | `86301125b1628ad7aadc0233151b003dc4673965d3f05386097217f0d9da3847` |
| `src/gnd/evolve/service.py` | `012702715dd31ef8dca5276d582b2055875edca9271b6173dc0c469dbe80c3be` |
| `src/gnd/model/_documents.py` | `ecc4dd40e434baea4ef5f4d9e38ca84d1f9834ffd06b3c25e4df59a6cb6a86c4` |
| `tests/support/pyrel_application_successors.py` | `c84022fde6fd9ccf86e22c3ff879ba0135cf577087a98358f3a9f2db24e048f1` |
| `tests/test_consolidation_publication.py` | `8488089009f8ba655c8967e6108f2e7725c9b66b52224fa2f1773b6472b2fe39` |
| `tests/test_mc3_evolution.py` | `8d676ae5d6e0a925b711f9820312f7be72e1f02f49eb82ea04c0ff91dd64e10e` |
| `tests/test_nested_include_consumers.py` | `a3efdf1e468c570816a77c5c2bc5265654b837ad021d93861b2574ab77684fd9` |
| `tests/test_rf1_cli_pins.py` | `04eb4d3277497a542d10a54a57055747877a5d905cb94d7b92cabed9ad10d9d5` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI3-spec.md` | `d318b7caae0d616b5fe945e74f53ea7e05c2f02f1ffe9af7be5d7c5467ccb367` |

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
