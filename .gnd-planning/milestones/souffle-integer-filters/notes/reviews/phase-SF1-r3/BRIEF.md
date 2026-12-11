# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Assess the final work-budget delta against the three SF1 round-two findings. Verify by exercising the included regressions and one legal case. Scope the review to changes in the compiler, its contract and tests.

## The change under review

The work from `c07519dd` to the working tree at `82df3ded9042`. Its diff is `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r3/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r3/diff.patch` | `f05d4865180959473a6327984e5898deef8bfb3384808abf362c6fdb21400361` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/BRIEF.md` | `3c6685757dd7d13b100382597f6bb8d11bf49025c132fb1a463d7e1a641fea57` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/FINDINGS.md` | `751d2cd4b2ca8289e542c498749dd9e3257bf746904b184b1a869e390354b277` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/brief.json` | `fcd792b20f13911e2ce3072257d87e5e1988fdfaea03ae1b0899ae4eb25bc021` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/diff.patch` | `cccc386faad2bd64ca9da7ac1f0c223c4fc2c50037a5e1577d84c0553689b983` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/review.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/review.md` | `7a1e63678c2920edf0b8be9cbc944b617985603e17cb2386172753713414e4d1` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r2/run.json` | `1f3d1c0efff7c96c67e5988eff643ec7b60329b1363e41b3e76ca427aa772470` |
| `src/gnd/export/souffle_integer.py` | `5e3017ffc929d5ca9917e284bfa9833a1e0f2060f2630b29212ccad214bf40e6` |
| `src/gnd/skills/gnd-export/references/export-contract.md` | `32c9aa235a76631833816cd1fd2a68b731fa3bb8cf05e4d2c899256503d27a64` |
| `tests/test_souffle_integer_filters.py` | `90ffa0f13c000fe8d36172ff1c25985b0417fc7dff312b28b6cce40550aa49ef` |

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
