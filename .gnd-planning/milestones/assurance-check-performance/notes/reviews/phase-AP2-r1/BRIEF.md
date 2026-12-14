# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the AP2 example work and do the observations and complete report comparisons support the plan section 11 default-mode gate? Look for mistakes in input binding, denominators, changes in scope and interpretation of slower authenticated results. Check the raw AP0 reverified and AP2 candidate data. No network, broad tests, new timing replay, writes, delegation or certification.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Both report-only routes meet the default threshold. Synthetic evidence still costs both walks and was slower on this shared host. The example uses both routes with independent candidates and disposes of its session. No fixed performance promise or release claim.

## The change under review

The work from `efbc50276802d0727a99b3f775422fc84f9ab7dc` to the working tree at `9be470e1024c`. Its diff is `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/diff.patch` | `e6d4eb9f03d5d4f2ac6cc3847bb3fceb21d965ede5b598eefaed47ed27e48d81` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl` | `0aac87b776819458d4d25887b4e53de074659d4cbfc19e79fa997e9209404e54` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP2/order.jsonl` | `437754812d8d48f26fb24671b89e5757324abacb39c6dcecf14efbdfe1b45b0b` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP2/readiness.json` | `73fcd566c2e18292949cf5f43b136b87375bb9489d3be4928e0189777de72c4a` |
| `.gnd-planning/milestones/assurance-check-performance/notes/AP2-results.md` | `ebc34da641d9b77cd0eea1988f78d70055fcfa7fbd68e8063f7a70ec83d0cb95` |
| `.gnd-planning/milestones/assurance-check-performance/notes/phase-AP2-ruling.md` | `7cafe38aad4080eac96700f59081329feaafccfb7bc4559f05a948f01f04d981` |
| `.gnd-planning/milestones/assurance-check-performance/notes/phase-AP2-spec.md` | `f5f71cb635c27156e322d8dc625c958d7e6401d4954c93e9e2a96699e30c58b8` |
| `docs/reference/python-api.md` | `707ef493e8b21b5b6e73bcde7e7da1632bd64adf08446d266c4dc666ccfc0dca` |
| `docs/release-notes.md` | `2d1892d5ec2926c8aa4a6147d53224c2cdb2144bd053f98b3bebd661e8e367f5` |
| `tests/test_assurance_check_measurement.py` | `dd5486a2e66e50643c00644384f52e9074b497470450f31dc5325bd637224225` |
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
