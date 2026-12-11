# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do these three changed files resolve the deep arithmetic and equality-cost findings from round three? Run the new boundary tests and one additional legal input. Limit live trials to five seconds per input and flag any unresolved numerical or compiler-work defect.

## The change under review

The work from `8cb0bc3d` to the working tree at `068df4a5d8aa`. Its diff is `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r4/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r4/diff.patch` | `848fe86ddfa384cfc6da8895ccfec15d3121924ed3a20306c9a9d024620ff366` |
| `src/gnd/export/souffle_integer.py` | `550840ea4da972a887442c6b3ce920e6e6256f0aea04da26aeddd63973d3c519` |
| `src/gnd/skills/gnd-export/references/export-contract.md` | `3e54e242824ee77d5cf9683e72a094d5866a732dbd4eac9da2f9c4d5ffaa83a9` |
| `tests/test_souffle_integer_filters.py` | `20df959db7b3b70d01c9903061666283d058142f1ccb38f8571578bcd3d31a3e` |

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
