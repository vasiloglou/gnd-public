# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does GR1 capture a reproducible, discriminating compatibility baseline for both issue 398 revisions? Check coverage of split routes, helper contracts and documentation targets.

## The change under review

The work from `4689199b` to the working tree at `4689199b6e30` with uncommitted changes. Its diff is `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR1-r1/diff.patch` | `d35aa054c28773ed5d5daa1fc12b718c15eab48c6e297d70fa0f1b28e268c910` |
| `tests/fixtures/skill_migration/48a67056-bookmarks.json` | `0cde5c1477ffcacb6136bec475b6959c6c6535ecd8178975564f893ba0889d03` |
| `tests/fixtures/skill_migration/README.md` | `852bb7a8930b4488e1970de474edfe2295839a87f0e715ea3a20b7d358b4ecc9` |
| `tests/fixtures/skill_migration/answers.json` | `b58407de4fab4afa5bb11865cb6b69d706a9382fda78b7e2516d1a8740220337` |
| `tests/fixtures/skill_migration/package.json` | `5924d3f94d8fafb44564898e1f4879f21be9153323cedd8f03e33947a7fbfa61` |
| `tests/fixtures/skill_migration/prompts.json` | `93123d571c6e6d3dc94494028109a28e6d13909f8dbed0e3f1a944478da46100` |
| `tests/fixtures/skill_migration/v0.6.5-bookmarks.json` | `5c5f9e35b9888cc12721a864740f08e596db8d1a28a93714193887d16d5f2d4c` |
| `tests/test_skill_migration.py` | `f260621f196f4bf107ba9384cb68c801bf35fff51635866746dbbb74d24c88f9` |
| `.gnd-planning/milestones/goal-based-skills/notes/phase-GR1-spec.md` | `b81e2e7bd3846e99a574e7d641b4a45a6b03f3adc8cb11b3f88d650862144d5e` |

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
