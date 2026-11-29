# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check both head positions, exact spelling, historical -1 and named forms, malformed and body-only inputs, receipt support, and small-population docs. Challenge each new matcher or branch with a legal uncovered term. At most two short probes, no full suite or delegates.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The tagged AMIE head-variable ID class imports atomically and leaves prior figures and typed recount unchanged.

## The change under review

The work from `ebf3562d` to the working tree at `ebf3562d0ead` with uncommitted changes. Its diff is `.gnd-planning/milestones/amie-functional-variables/notes/reviews/phase-AF1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/amie-functional-variables/notes/reviews/phase-AF1-r1/diff.patch` | `f03fbff0482122b8346c62073d7e76f0c5ee02c5d330dd6cac899c949280408a` |
| `.gnd-planning/milestones/amie-functional-variables/evidence/AF1/reported-parsed.json` | `ae0072dcdcf58f8c961c7755db3d3a1562954cabb03de6ed26a779fdfc6205dd` |
| `.gnd-planning/milestones/amie-functional-variables/evidence/AF1/reported-rules.tsv` | `8e48395fe969d6f16f608f605843b5e3d0d71087494eafaa553d9264a56dccaa` |
| `dev/components/modules/export.md` | `fc61fe9cfac4d04453bcfee1c256d318f1245fa73503606d5893ab1bff7fbf53` |
| `docs/how-to/compare-ilp-learners.md` | `cfb3217687f618bb4c6dea6ddc6c6e305e2c92c6e80963454b5b60ebc678ddb3` |
| `docs/reference/ilp-bridge.md` | `b1d3ed78ff410e22f6d8518cf694b2e74ed6620656576c538882e42b4207ebd9` |
| `src/gnd/export/ilp_amie.py` | `2182d5177de5e9416254ff93439949127d78ecc1dc0882e2f2cc5e9451f6c0f6` |
| `tests/test_ilp_amie.py` | `de869197ddbc1a30657a8fae8b250fd403b6f55aa818a99a6c17db0d7e6f20c9` |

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
