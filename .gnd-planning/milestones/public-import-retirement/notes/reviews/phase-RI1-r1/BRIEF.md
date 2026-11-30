# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check release chronology, canonical targets, live patch controls and source vs external use. Read the staged files, at most two short probes, no full suite or delegates.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. RI1 reconciles all historical imports and shows the release trigger is pending.

## The change under review

The work from `ace8b640` to the working tree at `ace8b64053c7` with uncommitted changes. Its diff is `.gnd-planning/milestones/public-import-retirement/notes/reviews/phase-RI1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/public-import-retirement/notes/reviews/phase-RI1-r1/diff.patch` | `705261d6d49cd5d7dd8051eb02255672bc3d1fffd278b798e46fb7b98aef20b6` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI1/historical-suite.json` | `11f0789ffbf8704fc55fd45613fd563100ea7e08933426fd0c93801b2eda8694` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI1/live-imports.tsv` | `b02d106e80575d727024673d4dcea905cd4d3c67ee53790d41e50503e968de93` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI1/observations.json` | `1dcc0a2a30627385f43a2e69936bc83de880c409341fcb89f574e94a0bc1757d` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI1/reconcile.py` | `f43ac035e299fc0bc7c727e0d7a39440f72d7700ea2ed3a22e84cbde9391d72e` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI1/releases.json` | `f07228aab74c3cc041f152fcc1015bc191d11691c20e502fbd347d468c973362` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI1/test_packet.py` | `7b5ab1ee1fcc80258ed79ae897db382d455ce9e192fb2d69c06cdbad779b6f13` |
| `.gnd-planning/milestones/public-import-retirement/notes/RI1-release-packet.md` | `6d3b83593dc56d27c59231c0b7939ac2922603c74e1a6c20cd39788eaf451694` |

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
