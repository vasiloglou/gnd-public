# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Confirm the four NI4 repairs covering checkout version guidance, exact structured failure locations, declared and root paths and owner digests, and the explanation of importing a stripped projection. Report material remaining problems.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The worked example now checks the precise expected refusal and authored ownership.

## The change under review

The work from `fff345fa` to the working tree at `e86a61cc84c9`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI4-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI4-r2/diff.patch` | `6d26de7e73c1fa7299d2fe669b8e68c2c2f5373d21411ce4f69327d3f99d998d` |
| `.gnd-planning/milestones/nested-includes/evidence/NI4/expected.json` | `b129cae9bb1e3689629c3aad9196bf09e0df8750e326e96c2465daea4f6dc824` |
| `examples/layered-vocabularies/README.md` | `231d99cf4f942e45b16ef9d275f521f6275a0bf5bbcc4514a8e8abf0bb73f50a` |
| `examples/layered-vocabularies/walkthrough.py` | `b41d188530d41593ee9f2853ec7f00e19f286e5ff013136e639e53435e7d97bb` |
| `tests/test_layered_vocabulary_example.py` | `2a58343a2c2de044b2f8d4c31e577f2bbb732556f9c05017e6f5d22f80bb55ab` |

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
