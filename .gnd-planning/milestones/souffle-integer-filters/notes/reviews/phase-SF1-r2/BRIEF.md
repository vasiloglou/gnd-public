# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the SF1 repairs address native equality, expression expansion and joined-column bounds while preserving the issue 417 behavior? Report reproducible remaining defects.

## The change under review

The work from `60981b40` to the working tree at `a42a122701d4`. Its diff is `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/diff.patch` | `cccc386faad2bd64ca9da7ac1f0c223c4fc2c50037a5e1577d84c0553689b983` |
| `dev/components/COMPONENTS.md` | `25743f399dc1b25029c820d57d1465ca583423912edad3beb6fb08426b15c84a` |
| `dev/components/graph.md` | `2e9adca296ee2967d0472440e77373c93cc571ebf7f4709c57a69c14e37678c9` |
| `dev/components/modules/export.md` | `09415a76226aba1a2e19f2fa708350357afd02b4ecc164e26e61b9c59c791795` |
| `src/gnd/export/souffle_integer.py` | `0914a52139162a66146d71ad79e98d80356e165b185590c7752b4bebfee287bc` |
| `src/gnd/export/souffle_runtime.py` | `8de395ceab954255ed915a2bb1361171fd0eb95d50eca1d5d96d6c7ee315a1f0` |
| `src/gnd/skills/gnd-export/references/export-contract.md` | `5ad9d97d0e7ba818ece3b73c96aa32af1371c91e3f776ec20871c6d25480e6a7` |
| `tests/fixtures/souffle_integer/dynamic-query-successor.json` | `2e7c34dfb579a5bdcb1d1657366d342e6d9c617446662d6d34ffa9c79a94b867` |
| `tests/support/pyrel_application_successors.py` | `995b3aeefc18f2928ed8e930db70733a3aebc23e538de7f207c1db229279872c` |
| `tests/test_souffle_integer_filters.py` | `d104913e0d0ca8b729abaa6f9959652bfaddfa93d06d3ee652174d5c358ca93d` |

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
