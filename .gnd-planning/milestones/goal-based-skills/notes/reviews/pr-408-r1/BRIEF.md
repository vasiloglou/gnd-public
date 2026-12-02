# Review brief: a pull request

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does this change deliver the workflows requested in issue 398, and what breaks for new or existing users?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Adds 11 goal-based skill entries and retains all 22 historical entries.
- C2. Claude and Codex each selected the expected destination on all 46 blind prompts.
- C3. Both historical installations upgraded from 22 to 33 skills in copy and symlink modes on both hosts.
- C4. The upgrade trials checked installation receipts, user edits, idempotence, partial and clean uninstall.
- C5. The final wheel is byte-identical to the tested wheel.
- C6. All 20,595 local links, assets and anchors passed, both historical bookmark sets are preserved, and the isolated wheel passed the migration-table check under optimized Python.
- C7. All 1,191 affected tests passed.
- C8. The remaining 66 also failed independently in a clean Git checkout of the pre-change baseline at 48a67056.

## The change under review

Pull request #408, https://github.com/vasiloglou/gnd-public/pull/408, at head `7086e908de5178fd467b46dcf04844a5c70169a4` (base `d85962d55e39b439960f5a47afda2fa0ff3978a3`). Its diff is `.gnd-planning/milestones/goal-based-skills/notes/reviews/pr-408-r1/diff.patch`.
Your checkout is at that head, so the files in it are the PR's.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/goal-based-skills/notes/reviews/pr-408-r1/diff.patch` | `5e0faacb16e249e30a9283ea0bbd19097c6afc658bbdc3c78f4f080b282041cd` |
| `.gnd-planning/milestones/goal-based-skills/notes/goal-based-skills-plan.md` | `4d4dfa90968cc39a419568e62f432f4360bda4d527ada341e2f965ca37039854` |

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
