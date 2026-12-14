# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can the AP1 diff alter report semantics, leak producerless executions or leave a stale claim? Check actual dispatch, patch sites, ordering, counter liveness and different populations. Reproduce concrete legal counterexamples using focused offline checks if possible. Limit review to AP1, no network, broad tests, delegation, writes, new certification or timing replay.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Both ordinary Python report routes retain scope and fresh evidence while eliminating producer walks when unavailable. Execution consumers and authenticated evidence retain independent producer binding. The six profiles and tests distinguish these cases. AP2 owns paired timings and docs.

## The change under review

The work from `a820acbd47c7a17369042074fa877572130971cc` to the working tree at `47c9911ee99f`. Its diff is `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/diff.patch` | `9e387bcb6e88ec3ffc6f21f747e091682edd8cce19951bc21f5bce57cc5a8bbc` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP1/profiles.jsonl` | `a61ba34f5cede90ba02deec3bbd3b9907159d032bc5b7d774ab67215a577dc82` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP1/readiness.json` | `73fcd566c2e18292949cf5f43b136b87375bb9489d3be4928e0189777de72c4a` |
| `.gnd-planning/milestones/assurance-check-performance/notes/phase-AP1-ruling.md` | `136793765202f898bd6fdfaa35bddd1f01db244b4b6ea9e728a5512dae968723` |
| `.gnd-planning/milestones/assurance-check-performance/notes/phase-AP1-spec.md` | `915c992a27d8e500be102e52f3324083610d499371be946223c533e144f1828c` |
| `dev/components/COMPONENTS.md` | `100440c0bbfc1bd1174192e246490242bea05fecf6f8c420c3b32df9bc5672a8` |
| `dev/components/modules/_root.md` | `5425af272b6da66e516472b7d51873f1cd4fd31c297e55da3dd87eae68b9fdb1` |
| `dev/components/modules/assurance.md` | `802117dfd1e4fea9b1f1405d9ffefb31c6bf370a4cf1bd3f0d65d1a64a59e395` |
| `src/gnd/api.py` | `154b5c66ba7ea0f1259f3db54a5cb1ea6bfea1bb6f8d639d0b4240ce1fc1fc61` |
| `src/gnd/assurance/core.py` | `bfca209003ea6dd1438e1815714aac93dc40e9377aa47596bf1c6e226f866a54` |
| `src/gnd/checking_service.py` | `42e698ed0e7c91973f5e780ff5ab61041afca9bc5a107fa6a80a98d9ab153568` |
| `tests/test_assurance_check_measurement.py` | `071b76dd8804b6f3de106f7c23c3835280b0088f0f09444d85cc53c1a6011667` |
| `.gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md` | `65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e` |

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
