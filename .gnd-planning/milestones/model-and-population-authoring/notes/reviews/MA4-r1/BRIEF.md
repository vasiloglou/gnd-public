# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review the new declared types, native component lookup, model and population validation, identity, type generation, unusual valid inputs and scalar compatibility. Use only small ordinary fixtures. No attack simulation or vulnerability reproduction.

## The change under review

The work from `8ca3b23c` to the working tree at `06baed0eb30d`. Its diff is `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA4-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA4-r1/diff.patch` | `c4b8835787477bd84a50b4d81524c5f5c74707d5fbc7a01e1e816eb26364aa86` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA4/dynamic-reader-successor.json` | `3a1b2e9e1e3cd1bbe5ab68d30c5f7eeb1e29949324323f116eeb79e7975ee0b4` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA4/mypy-valid.txt` | `5d4b6d285b77932e3d08212c3b4974d0a803f98ec60408ac6ccf6a063fa6c19e` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA4/valid.py` | `67f8dc8dcdace9dc1fb342e817754209cd894f6931e29772fa6ca82c17caba31` |
| `dev/components/COMPONENTS.md` | `1d49ae3471dc7be6c657c3e89678bf3b8575a27667c2ef6711a3d74ed6d12b46` |
| `dev/components/graph.md` | `617ecb1848a3bb6f50ec38cf9283d745e0170c205b80fe73d4b62ab38b0037ae` |
| `dev/components/modules/_root.md` | `406454d4cec103250214cc5de1b610d1709d138d231e29675ef01044b9c08739` |
| `dev/components/modules/codegen.md` | `481977ae0589160033f6ab9a3ccb7ac017bced7294dffa92e8be8b96786eb3b4` |
| `dev/components/modules/extract.md` | `bc3dff9fe24e750b86a8ed55955d377cb31e04d5163fc713d97e61b3039e9cce` |
| `docs/reference/formats.md` | `190eef6ebb24b30bcdacf91a36d3934b971f48ca7c1297d5bc75444c4fd5624a` |
| `src/gnd/codegen/typed_rows.py` | `8c299c5760e40c56b68b4f375adbb5d89bf59983279351f412d3c448705130ec` |
| `src/gnd/extensions.py` | `0e8deec4468425935b663c0f5c2f0f7b67f2f9bcdda7da5df994f4fbafd2a469` |
| `src/gnd/extract/projection.py` | `82d5e208b9d2681b87bfc5b66caa819e8e5be2f236f1526c2abac9f91747932a` |
| `src/gnd/model_queries.py` | `13f49791c5f164e611c0b5f1b0a6c919cbac1864937b52092c25c372f6f1e6ef` |
| `src/gnd/population.py` | `48e79b924050e85d05de712a20931f61a70131c1dfc147f3b5b9574bec40f7b4` |
| `src/gnd/popvalidate.py` | `2656a80d430dea42dcf0a464627925dd43ce0fc2a84a3a2ac0606020059db538` |
| `src/gnd/schema/orm-meta.schema.json` | `bbac3e5a0844d3dee04506a52f7c2abf775218cb80dfc319121d9945d4c89fff` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `bbac3e5a0844d3dee04506a52f7c2abf775218cb80dfc319121d9945d4c89fff` |
| `src/gnd/skills/gnd-orm-core/references/population-format.md` | `df437c000bf58a73cc1ea097084e54870c4b0006cad637add9ed0450210420cb` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `39d642fe09b277fb8b4f7ea7b326219bb9472b5d6f8c0144279c55b358e6d344` |
| `src/gnd/terms.py` | `34094fc149a7fd4ea030fd22e4ee0c570d0155647b17d5af106800a669540e95` |
| `src/gnd/values.py` | `3b6ffe5dada7ea764add058eb5b98dfeb7042781ef517d83de006379d742adb9` |
| `tests/fixtures/typed-populations/structured.orm.yaml` | `ab688cd6c849504d45ea665ded7115a32451bdc7cba6d09592a7aa7e2d41abf1` |
| `tests/support/pyrel_application_successors.py` | `1dd91aa3e82330b3e41798d2ea4aab5bdec7a998f9a35f6889cb8fc5d4ec1135` |
| `tests/test_composite_populations.py` | `4e45d4628d1f2a4551e417d3ea41b40fac1c49bcb3e87aa0ce357d6ae736a547` |
| `.gnd-planning/milestones/model-and-population-authoring/notes/phase-MA4-spec.md` | `02f8a821b6c7f9240fdc9eee92b315405c25f61b1d0854c49152f753a15cc9fb` |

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
