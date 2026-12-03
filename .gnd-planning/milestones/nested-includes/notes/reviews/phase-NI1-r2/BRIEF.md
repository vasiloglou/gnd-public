# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Which NI1 acceptance criteria or prior F1–F6 dispositions, if any, remain unsupported by the repaired diff?

## The change under review

The work from `3dc2778e` to the working tree at `86168f453ed4`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r2/diff.patch` | `5f348222504a46cbb39db02d904e3f053472968de49d4f57e2d63e4b4c08c1e8` |
| `.gnd-planning/milestones/nested-includes/evidence/NI1/baseline-ruff.txt` | `82a2e925c25a9f3727dd50d582306cdaa19c9d4e738114ebe56bb7ce3577a78e` |
| `.gnd-planning/milestones/nested-includes/evidence/NI1/static_shapes.py` | `d1085ce533bd8fead8ed85623599a4740d958968636dd217ff2228e381c8b6e3` |
| `.gnd-planning/milestones/nested-includes/notes/NI1-inventory.md` | `a9939e659acd153b0476b3a902cd8fd6fb72e990e99a590bbbdcf576624b8bdb` |
| `.gnd-planning/milestones/nested-includes/notes/review-selection.md` | `03a2da0270d1a416f6fe9a08ae64bcb0cc9af8390f9862c2ce3e034b9364ecfc` |
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r1/BRIEF.md` | `14da8cb702dfdd45e51ddc15470513691dfe935d84f92f4f5cc27716579d00cc` |
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r1/FINDINGS.md` | `b2af461972a2f72fe8194f87ae5a999ac34c6c20bcaa4243c3b9f3405ab431da` |
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r1/brief.json` | `87183942260bde488d927e2ceeebcd43d4fceed2ee1b665d55c97819e842ecf4` |
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r1/diff.patch` | `bbc0b6e9e5d10ff10563daa2f7f9013cb73569dd3d836490589d3117e8825e52` |
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r1/review.md` | `032df324c55c5fd9a0dcb50c57e02387793d08ed642d512502fa9d9c5b886657` |
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI1-r1/run.json` | `e1c7e8afe1be0dfd6e885f42f35c9604ae46d9d015996d72da9d28ac65883b58` |
| `tests/test_mc1_model_includes.py` | `2557213fad7e0fe43fedf1da1dfaaefb796882e197a8cb5725865841d8fd5c75` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI1-spec.md` | `0061bd214d4a9c2403e72bc5d858e280f112fbf68e793889674448cf1c2afe6b` |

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
