# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the v6 resolver implement authenticated bounded composition while preserving the v5 contract and refusing unadapted consumers?

## The change under review

The work from `599f4098` to the working tree at `3863df48e8e6`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI2-r1/diff.patch` | `6102735f6b4638c19e5d6de7510c4715c5f85918a8fddea92d428436d18a2042` |
| `dev/components/COMPONENTS.md` | `66cd71752a02fe99b23b8fb2e1ec9c56a59dd9e870c27202a17db06ff6c6bfa2` |
| `src/gnd/api.py` | `0ab8e661ce3d8ba553f48a1e593580ea065401940db8551d1701498c93867854` |
| `src/gnd/model/_includes.py` | `1ebe1dbf6b5768445eb8c91cf035ae1814eb5a98546cc4e84bfa4e7356e626e0` |
| `src/gnd/schema/orm-meta.schema.json` | `da0d9f7a7b22c3a89b6037b4f64a881a19ac22dd0e41eb40f912302268509c5b` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `da0d9f7a7b22c3a89b6037b4f64a881a19ac22dd0e41eb40f912302268509c5b` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `d29aacaf0a5f8c199b3ee152113082b0f891914e5dfa8e9d80abb1ff9daeb4d6` |
| `tests/test_nested_model_includes.py` | `c7d7315972540dc23ec2b636adb2a05699c41805e762126dbaf6e08b8cec13be` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI2-spec.md` | `580929610cc1ec9153092329909e4a0f6b64b6449e2e42f0c4bc2e6b6277233f` |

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
