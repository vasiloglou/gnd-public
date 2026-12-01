# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can exact equality, preview membership deltas, bounded ranking or replay be refuted using legal models?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Identical forward readings and ordered roles group deterministically and preserve admission outcomes and legacy previews.

## The change under review

The work from `d862427e` to the working tree at `32e2e564ad5d`. Its diff is `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG2-r1/diff.patch`.
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG3-spec.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG4-spec.md (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG2-r1/diff.patch` | `9b06d78b15975b16d50f64a9075465a36f1d6d20fd4343ce7752ab3bd2af9faa` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG2/cli-successors.json` | `7c801a3a5040e54ff15585286505ce9c9032af25b8ddb79aa09bd4715ebc199d` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG2/dynamic-query-successor.json` | `6755ed15896ed5bcab34f0c402faaf22d64a5b34b76e16494a3a9b21536e4864` |
| `dev/components/COMPONENTS.md` | `13e124d18d422313a04541b95b1c74d7bcbb9d7c0b4a71e316fb5407068ca99d` |
| `dev/components/graph.md` | `1bfd90c931859b501798115683b0739192f53cea72b445674ed8ca4c6e7ab832` |
| `dev/components/modules/_root.md` | `18fd202ffd09c3a83c3a6e6af554c09f42a3dff3ff114a9c89da693bb58bf6af` |
| `dev/components/modules/evolve.md` | `84263a208aee780d3781a6a20019e128b71ed4d9010e670963cbe773d89b53b3` |
| `src/gnd/api.py` | `42b51f744e87cee5c2372116b1d1c2f7f7d812f3a8b8b4a89329fa85e6768714` |
| `src/gnd/evolve/candidates.py` | `c7fd2080870b6bb8d1be5d876b0b12df38184c647f232d242a821425fb52556c` |
| `src/gnd/evolve/cli_service.py` | `9a25f06d42da6b1f0299a4936ad61c1f89c65a8db9a589a530b95710dae35db9` |
| `src/gnd/evolve/models.py` | `a953bbc48ed6c9c14d46e3146a7e769f120365390d03b8d122cd5ff6ec4d83df` |
| `src/gnd/evolve/service.py` | `044059e735073967bd38e2aee3a13926fd1008585a0fa0f72cd9b3877e01a787` |
| `src/gnd/skills/gnd-consolidate/SKILL.md` | `0438e4685c279ad3d2198dd028260839d5e897afbe558b60d7dca794952374fc` |
| `src/gnd/skills/gnd-model-evolve/references/evolution-contract.md` | `490966258dd5b1b0132a95f1981aca937b17e29c6b9e1e65d644a9d2b3054c58` |
| `src/gnd/vocabulary.py` | `539372d1c9d551ee46edcca47249e7e5a86db47c73ccd15965310d39a73a97b2` |
| `tests/fixtures/models/identical_readings.orm.yaml` | `59ba1ce46461a88536478020085b42d08a5b046cb5e64a47ca99c392ded7bf94` |
| `tests/support/pyrel_application_successors.py` | `33d81cc5e30280fec2203ddf843a5ee494a3c75ab9a62f8547b0dd7a39f76dd1` |
| `tests/test_identical_readings.py` | `6731ce35022aa7187954c1987c579aa8062537f35b44852ec44c7b81cba8edf7` |
| `tests/test_rf5_commands.py` | `df9b88dcbdf8e6add613229fad7baec2355626e2f3144d16e5cdb730d3b6a000` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG3-spec.md` | `344af13488ec0c758edbf1b97cddedfa39a25af32c8e3b935eff8771c76cbbb3` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG4-spec.md` | `cfc6eb1ab894b6b5d3da984624c013e8137fdbc83a6db673a43a69e2166452e6` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG2-spec.md` | `4772df0c1fa4d5be264c396cee3c733bc5c2f127ad0863b592e1439af0e42b4e` |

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
