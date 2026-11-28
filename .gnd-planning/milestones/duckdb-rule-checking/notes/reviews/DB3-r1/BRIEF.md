# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check whether the recorded native comparisons and truncation/coverage controls prove the bounded claims. A complete replay takes about six seconds with .venv/bin/python and /private/tmp/gnd-six-native-duckdb/bin/python; use those local interpreters. Restrict feedback to evidence or data semantics. Use a 45-second ceiling per command.

## The change under review

The work from `f5b4cf8e` to the working tree at `7c21c872e32e`. Its diff is `.gnd-planning/milestones/duckdb-rule-checking/notes/reviews/DB3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-rule-checking/notes/reviews/DB3-r1/diff.patch` | `d5e848e9c70f98dd4de4aad21c7dd16391b394d4db0b7d5c551078856b6808dd` |
| `.gnd-planning/milestones/duckdb-rule-checking/evidence/DB3/replay.py` | `23eb82e7bd7c6e69200c6b3fc6adf0464f8f260cc776f270f713172e91ecdddb` |
| `.gnd-planning/milestones/duckdb-rule-checking/evidence/DB3/results.json` | `761f6459c006e83e6b9c30bdd7a4f120a996af89ceae4b7b224cd8dad2ff01cc` |
| `tests/test_duckdb_backend_parity.py` | `8827661db281b299c85cbe8e734dcdd7daf5d30c140ae956113df62a652e8a4c` |
| `.gnd-planning/milestones/duckdb-rule-checking/notes/phase-DB3-spec.md` | `25bb7db9e5f15b4634fa79b2249dce7b99952f1690ce2c411783e3c93da09c3b` |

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
