# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review compact clauses, generated readings, legal atypical inputs and prior contracts. Use bounded read-only commands. No attack simulation or vulnerability reproduction.

## The change under review

The work from `1dea8ecf` to the working tree at `92d527bb109e`. Its diff is `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA2-r1/diff.patch` | `8d0956b7aea08caf966f2d917f21530250d9ce66013ef4cb9666ffb434e8960d` |
| `dev/components/modules/model.md` | `aedf5e9c89102a0fce9527046b169e7a7ce02295b3dad20b391a367617cfba44` |
| `docs/reference/formats.md` | `59821146d8f3356de9ea2115ffe08f7dac364b6c24584d2767635597e0f1b34b` |
| `src/gnd/model/_authoring.py` | `1ca667b21891e068c7859b1ca565425fc6af44c195080e2b06f4ff9e65392361` |
| `tests/test_compact_model_authoring.py` | `6386c79f89fe28b9b157dda2087393f1c2787d5469684d70a78800e994a10422` |
| `.gnd-planning/milestones/model-and-population-authoring/notes/phase-MA2-spec.md` | `e6e909655d7a4cbdde65a49ef4ffd7f64a04bba9bdfdefb4ce929b6d71c295f4` |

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
