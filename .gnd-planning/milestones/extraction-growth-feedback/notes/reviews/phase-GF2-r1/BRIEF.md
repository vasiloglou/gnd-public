# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does GF2 meet the approved D1–D4 and T1–T7 for #403? Inspect the v1/v2 compatibility, authenticated row and span checks, output paths, and the independently source-traced additive proposals. Report reproducible defects, or approve if none. Limit review to the authorized GF2 materials.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The frozen-input replays retain each selected observation independently. In the combined case one additive proposal carries distinct operations whose samples and source traces are individually auditable.

## The change under review

The work from `bc767685` to the working tree at `d8e7f38df539`. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r1/diff.patch` | `d5862d5a3f30fbe85fd92bfd439462792f0fe8bcfa35ea1fde9092809515fb86` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/cli-successors.json` | `4be3564df494703d1d67e0006003ec085c498746257a2ec0bbcd87a10008f86d` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/dynamic-query-successor.json` | `7aaa346cef7fc92194293e278749a0c3cd471b16f1680b231ce648b8b44d85fe` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/proposal.json` | `8b983407922092016a196d64e2a184d9e265233a0e451b975f54e5c5f05f7583` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/trace.json` | `fabf5e7f6a81a0142894b9bb66dd67cd9b8cfa79b33b102b4bad2645c3567a86` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF2-spec.md` | `9e2b95c6d81cd66805b6c6bdb2790caf3840f1c12452d361a94f578f30eae871` |
| `dev/components/COMPONENTS.md` | `5d63f3240b54a06cf5bd3197af2ca81aa925062b9efe58fb3b300296163036f4` |
| `dev/components/graph.md` | `ac8c56b81af43c54c9135ba5b625a5b94b957265aae23b4fb85d9aaf5478f529` |
| `dev/components/modules/extract.md` | `ad518414a5f3448bfe1aa6831b0e4ee42c2f678813232f0013e92a3cbd959547` |
| `src/gnd/export/verification_service.py` | `89f31285fa5463085e6ff3051bc65e9f5c125cc2bca27dca65ddb35b1429ad55` |
| `src/gnd/extract/feedback.py` | `e11180af7415c844b4a57cded2470c8050fa4bdf0fc3f1df2a73601c5a84189b` |
| `src/gnd/extract/manifest.py` | `6702a87c19ab63f0ad284d6698055efe6ae750eac023d2e9e2b9a00d1d3609f9` |
| `src/gnd/output.py` | `c1e2625a09b0f2e1c4dd7266bb556a71da28e34e6c312ddfb302cf40033f18b3` |
| `src/gnd/report.schema.json` | `6b645c2d7a16c4dc04cf13798d10bcb2928e10ce0d16c0f7f58ea2070d5edc77` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `13e879789d0a017ed39ba0b788a224d4bfe4ddacf7cd6ea53075256d77b33e60` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `ebeef463085b6d358c793e83b2f7e16d5534902243d2f786d6ac753eea178957` |
| `tests/fixtures/extraction-feedback/document.txt` | `f4640cf83c9dc4fa6b37c93bdf004ff0520040c86b597a9e4fb814251ece5544` |
| `tests/fixtures/extraction-feedback/expected.json` | `8aa45b1ccb077327ec756041205671515bd99d3bfcb13adb3333c6223c8e2325` |
| `tests/fixtures/extraction-feedback/extracted.population.extraction.json` | `c3c4bef3e5d93a49ba90c1833f2667eded557f0334b313d1199d70c0555ffd8d` |
| `tests/fixtures/extraction-feedback/extracted.population.json` | `b9fde280ea278a7b2f498921d620f65ca384f8fb6a529c00bf0b3d8a88df2afa` |
| `tests/fixtures/extraction-feedback/host-decisions.json` | `19950b51f1e683112132b2b491ad58940004608828be52d6723e7cc7dfa8e0b6` |
| `tests/fixtures/extraction-feedback/model.orm.yaml` | `fbe603624bf50b7c713792da7a5d96066adee1ded1b5f73550844f89c47449e3` |
| `tests/support/pyrel_application_successors.py` | `b094e7a89796d1a94d94d79e5413b015efbb4f88d16522b3878d598231ebe87c` |
| `tests/test_extraction_feedback.py` | `4935c07e1d8fd467c71fe65646aa2460076a2b9c46b7998e3d30290e85973bea` |
| `tests/test_extraction_feedback_growth.py` | `aa674368348cf368fbf3d35453204ce292b1bd7a4457c342b36ea3d666421b2e` |
| `tests/test_rf5_commands.py` | `1123f878e9518f9cec64b53057651b50e98d41d1413416a55329a3db1d4f569b` |
| `tools/gnd_layers.json` | `405db89bd5b6f9435c99fe988871d4df4519681299dd3a66584f8da1c604488d` |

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
