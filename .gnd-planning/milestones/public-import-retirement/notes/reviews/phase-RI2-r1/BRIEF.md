# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does RI2 remove exactly the selected façade names while preserving other bindings, correct patch sites, historical records and accurate public migration guidance? Inspect the code and discriminating negative controls; cite reproducible blocking issues.

## The change under review

The work from `97b4d429` to the working tree at `100c98411bb1`. Its diff is `.gnd-planning/milestones/public-import-retirement/notes/reviews/phase-RI2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/public-import-retirement/notes/reviews/phase-RI2-r1/diff.patch` | `455fcd2e6b29ce6516b68c99c96dc8877b6382db37ac0c856986a0164924f20c` |
| `.gnd-planning/milestones/public-import-retirement/003-RI2-spec-gate.md` | `f4176b681eaddd12abd8c93e63a9d501f9ad16c7d9169d632a4d4a557a127289` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI2/checker-exports.json` | `170b256b0a68c79a963ac530b7f367d2a142f5b4890eef19a723eee9f8e84f52` |
| `.gnd-planning/milestones/public-import-retirement/evidence/RI2/migration.py` | `4e2ad6ced64621e1f04fbcf6a4213cbd180039762510894fccb30888ef7f88d8` |
| `.gnd-planning/milestones/public-import-retirement/notes/phase-RI2-spec.md` | `8c36b8f6e7e4ee23aaf283e67196e2e1fddf15c25bcb6fe0c0536f9e6bccd640` |
| `docs/assets/refactoring-import-migration-0.7.0.tsv` | `486f4e340eff57751679497a9c65cd309a8f705f403a3a220b78e83fdc500928` |
| `docs/refactoring-import-migration.md` | `fc6aa23dbe564bc4324f47b0501405afec34834d08128ef6e26bde1520ad60b9` |
| `docs/reference/evolve-policy.md` | `13a4ea2e645861596621a545481bf421a071a0fef81f6d1254113bb675b9ced8` |
| `docs/release-notes.md` | `abf4e9f810b6d4e5579b37141314beb3b6b4ed271f706a89b8a7823d9d5f920c` |
| `src/gnd/checker/__init__.py` | `2723d0312b96b335905f98b53ae41af5ee750c1b9d4293941f8440024de3084a` |
| `tests/test_rf6_packages.py` | `78d530e146c00deaecb57ff759531c43004328e392c6756866cfdc941cd0ffee` |
| `tests/test_ri2_checker_exports.py` | `92cc9015a582e71673b4f38c6ad151edb7e2c6c803721f33f50aab57d9036116` |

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
