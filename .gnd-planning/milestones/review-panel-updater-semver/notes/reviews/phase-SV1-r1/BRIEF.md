# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the shared token preserve pre-release and build parts in each supported reader without changing unrelated behavior?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Snapshot tests distinguish the exact installed build on both supported install sources.

## The change under review

The work from `24bcf34a` to the working tree at `edfc85bedc8c`. Its diff is `.gnd-planning/milestones/review-panel-updater-semver/notes/reviews/phase-SV1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/review-panel-updater-semver/notes/reviews/phase-SV1-r1/diff.patch` | `784d17a8e9d35e8c5117a8919505b64e0fec6a3af5a4574171756c6efb09ecf0` |
| `src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py` | `47b531508f03cb611ce98e0b1b1813f73ef3ac42834bb6bc4e94d8e9f6d75d5d` |
| `tests/test_update_review_harnesses.py` | `b056fa9f8777d10b7f7cd7119273da79d3fefe94bcb724e9ed636510c35832dc` |
| `.gnd-planning/milestones/review-panel-updater-semver/notes/phase-SV1-spec.md` | `2ce36eb3cc222abc54a38fb3c3a46ebb305ced4202076f728107ebc76455e24a` |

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
