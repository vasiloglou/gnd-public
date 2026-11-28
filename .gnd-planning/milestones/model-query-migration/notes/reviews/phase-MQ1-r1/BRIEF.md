# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check inventory completeness and the targeted caller-pin observations. Inspect the bound Python code and a small sample of the TSV. Use at most two small ordinary probes; no full suites or agents. Which selected read could lose an input class when routed?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. 287 rows and 351 occurrences reconcile. All 67 migration candidates have an executable per-site observation; strict, optional, order, identity and duplicate controls distinguish several wrong implementations.

## The change under review

The work from `08fa2e80` to the working tree at `08fa2e80b977` with uncommitted changes. Its diff is `.gnd-planning/milestones/model-query-migration/notes/reviews/phase-MQ1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-query-migration/notes/reviews/phase-MQ1-r1/diff.patch` | `f4d9ea013be4429ce1aeee4ef12ebabbfdc3497e5a8a865782f792f3708b27e5` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ1/baseline.json` | `e6b7819b20f3c509e97e1c6c9353d61bc336234f38f256a0cddb52d816f34f2c` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ1/inventory.py` | `a5982aba1978a73e2ace10347a0cb30ff3b61b53e9a8c5759f8fe1d9b45eb55e` |
| `.gnd-planning/milestones/model-query-migration/evidence/MQ1/occurrences.tsv` | `aa9338baf0bd3376cd8d148986aee24829b2bb92274f4732697550cbe8f22219` |
| `.gnd-planning/milestones/model-query-migration/notes/MQ1-inventory.md` | `1c2082880455f7e7ac9c49553c713ccd78d6dc756b2b9a90f51a92fc0884e6fb` |
| `tests/test_model_query_migration.py` | `2c87909fa8a9856de0098488fa5c3401ace1a12ea399e26348ad02f43f293512` |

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
