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

The work from `1160a894766f686e706fe058829bb98aba2cbc94` to the working tree at `bd38793b54e5`. Its diff is `.gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/diff.patch` | `9db5d7e60bac5073f7c6f51045d39ab5a77eb001bc1fdfd2ee1b3f752d225471` |
| `dev/components/COMPONENTS.md` | `78c5febf9515fcd7318c88f94a7a9fb8e031f468ecee5f7d13fdfbc96d237663` |
| `dev/components/modules/skills.md` | `e69630590e2fda042da10c49e993bfa8b006e56adcf76d858379b25355ee6fe9` |
| `src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py` | `069c366cdc8d2d5ef4b5a791391420782333779f237edfdd480105606e9c35ab` |
| `tests/test_update_review_harnesses.py` | `77e0e0f70dd1f16e7da4108d89783ae42984be8bc9b1b68aa5444c99ec2814cf` |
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
