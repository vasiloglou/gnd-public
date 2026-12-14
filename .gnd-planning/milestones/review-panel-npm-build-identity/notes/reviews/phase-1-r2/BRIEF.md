# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

How does this diff behave with mixed npm and native sources, changing registry and route observations, and interrupted updates? Exercise a legal input outside the corpus using offline stubs only. Do not contact a registry, execute installers or touch real reviewer settings. Report the exact input, observed outcome, and limitations.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Only complete case-sensitive agreement confirms version identity. Omitting an agreed local npm build skips that package alone. Missing local confirmation is diagnosed and eligible for repair.
- C2. After successful action the fresh state controls the exit. Native identity, preflight and Qwen routing stay independent. Partial failures stop work and give actionable diagnostics.
- C3. The tests, operator guide and updater cover the approved behaviors in the phase spec without relying on planning fixtures at runtime.

## The change under review

The work from `1160a894766f686e706fe058829bb98aba2cbc94` to the working tree at `8084ced60475`. Its diff is `.gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/diff.patch` | `de6a40d9266e33fab367d015534ffa015d485688b228ad2d9702606776153c7f` |
| `dev/components/COMPONENTS.md` | `475c841ace6af364dfcb60963aceeabb6e9dccc43b8a6d0eb328a5439e5e5564` |
| `dev/components/modules/skills.md` | `5e29c097f8dc3a55c17551309d44f71b8a9d073a002586a10839a2a4ee036773` |
| `src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py` | `771f884271cd13b981104ae64b128edbcc5f82089de799728411487126f251d7` |
| `tests/test_update_review_harnesses.py` | `08c87ea5ed8f743096fac5ceb5ba413e5f64b37824281be2459f1c89e0a59f08` |
| `tools/review-panel-maintenance.md` | `0e4bf53e54bc3adcd938c5441c0140ca2fccbf8bc97dad13ca0967e85c1f885d` |
| `.gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-spec.md` | `9eb049ceac5e821bb134f6aec7b6a68a1779764691b5fa0b0c836aab1357af76` |
| `.gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-cases/inputs.json` | `d80097410337a050abb81592d185a961bcc1711059755ddeddc5b4c2e633529e` |
| `.gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-cases/expected.json` | `8d701cf3eab1351e441d66371f9ac6988a512bafa8515259a1ec2d482c359d41` |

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
