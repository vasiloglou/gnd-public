# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review model/population validation, coverage and result contracts, role identity, limits and disclosure at design level. Use small ordinary graph fixtures only. No vulnerability reproduction or attack simulation.

## The change under review

The work from `630834d1` to the working tree at `d02d48df9d9b`. Its diff is `.gnd-planning/milestones/bounded-graph-paths/notes/reviews/GP2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/bounded-graph-paths/notes/reviews/GP2-r1/diff.patch` | `98d65c86bd9ea0e43ded5343ec68d8eeb8e02a74b36ff3dd29a5086b4f5946d2` |
| `.gnd-planning/milestones/bounded-graph-paths/evidence/GP2/dynamic-reader-successor.json` | `113399e9dfa098d6baf7b5793818e8b37722145389e478b533f002e0c2141357` |
| `.gnd-planning/milestones/bounded-graph-paths/evidence/GP2/focused.txt` | `a44fbe89d91082ec62d84fd3ed69c663ab6ce427d41f5d9e4545b31aa1ae1c02` |
| `.gnd-planning/milestones/bounded-graph-paths/evidence/GP2/query-successor.json` | `1dc60fed73bfa367283759f980c3efd8bab1ae43dbe750f1243031ca3bdbf54c` |
| `dev/components/COMPONENTS.md` | `9b446284f7f4181b324c8ad2b8229191b954e98ab6b408fe70c90795188cb769` |
| `dev/components/graph.md` | `bf921435e67b0333a0fdb328db1c4a8c8add3a6c00151d47d67639b1288447ce` |
| `dev/components/modules/_root.md` | `3e414b28c7260023aa0db9f32a7741fb0595b6491b7b2c42dc5f454490a0502d` |
| `docs/reference/python-api.md` | `8afbed1b73341eed93b5a719fe1bf0c41fac40d5b7a806e18de5044442036f55` |
| `src/gnd/api.py` | `922977b1df4ea7726da3d9247fe05f24bd9d5062203a6cbee04614dd086c3ca3` |
| `src/gnd/graph_snapshot.py` | `a01a84b35c45c11a01bedb14f221a12dfe28ad73a46e9a63f42b3c0a32d1c544` |
| `tests/fixtures/bounded-graph/diamond.json` | `76bc8ccd084651f35322c592ca602f2f63cce6801c3c988e85a5af6b191ff91c` |
| `tests/fixtures/bounded-graph/model.orm.yaml` | `ff7789844b66f650074f90cfcdf8bea620a5094448df543a4dbfa7eb7f7bde9f` |
| `tests/support/pyrel_application_successors.py` | `234fb4df2470c4ca54341acc63e66d9e0f60ff07ced47d3d328860143dfc6a1e` |
| `tests/test_graph_snapshot.py` | `b014e3c51db519e2a9fc2e5c7f89a326e862324b3305fac57622b7a6fc0ddc01` |
| `tests/test_public_api.py` | `4f2446af15a11da2f47a5a2e811fd16cf9e4bbeedf0711bebd5256a6372ff924` |
| `tests/test_v61_phase2_api.py` | `84879fb665fe87cff169851cd049e72121a765206469c466adc2e4c9495d8509` |
| `tools/gnd_layers.json` | `fd8cfd9ff62cdf777047ad5a40073da0289516f1104221712fa792322034de7b` |
| `.gnd-planning/milestones/bounded-graph-paths/notes/phase-GP2-spec.md` | `1b0821ab4a5fba10ce5b5c19f295cf124023f737c9004a509c49700f4497fb0e` |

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
