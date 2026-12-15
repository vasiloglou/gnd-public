# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

This diff repairs the findings of the first review round (review.md of phase-OQ0-r1, listed as a file). For each of its findings F1 to F6 and F8 to F14, does the repaired code now fail on the counterexample that finding gave, and did the repair introduce a new defect?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. No test of this module can open or list a path under the planning folder without failing, however the path is spelled.
- C2. The name check fails on a capitalized run that is not made of whole roster names and ordinary words, in every container the fixture readers produce.
- C3. The repaired bindings of the Q07 needs can be joined on the acquisition, and a swap of two announcement dates is detected.
- C4. Each strict xfail target fails on a finder or an extraction that lacks the behaviour its name states, and would pass on one that has it.

## The change under review

The work from `812591c8` to the working tree at `62f10140ca94`. Its diff is `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r2/diff.patch`.
- new: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/BRIEF.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/FINDINGS.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/brief.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/diff.patch (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/review.md (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r2/diff.patch` | `0312059c8d55689f5932aa83cd45c05e9be769d8c03fb381fb37e76c5e9cebaf` |
| `tests/fixtures/ontology-from-questions/regression/expected/finder-baseline.json` | `0d1d8d3288523dcfb56a80a730968a43e4a4085b99f217fd2dcefa2643e5b019` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `67e9c31e0bfb18bc5b8a86a9f9aa1aba96052b8d2b99573c951e5266ccca24be` |
| `tests/fixtures/ontology-from-questions/regression/grown/model.orm.yaml` | `a46dbbacb26f8dc744d52ce66cd53d1cd193e805e76835bc2c4dafb72bfdee72` |
| `tests/fixtures/ontology-from-questions/regression/growth/repaired/round-03.reply.json` | `da7ee45637308787e028022b3bb6d3cc79e5471ac04fcf46093d35f512704bf9` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-03.proposal.json` | `3cb9efbaf394c1257b89eed05074ae6606ad71236b662cadcdd33d28a86f6ed4` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04-rerun.proposal.json` | `e8923c245daa503283bca2215576378293a909ca925bd4c987c1e9c117488062` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04-rerun.reply.json` | `4da62e4eb240b484d3fb24a317d247b87cd685d0e43bd5f9c9b3f87ecc26a8a6` |
| `tests/fixtures/ontology-from-questions/regression/growth/round-04.proposal.json` | `02765be1b5b0bd961589bf9b03596d9cb1e04d3006eeb2994d3acd3eab02e418` |
| `tests/fixtures/ontology-from-questions/regression/names.yaml` | `5201befc5e1d493fd2d56264caaac833457cb8b4fc499f59579e5f8e21b83876` |
| `tests/fixtures/ontology-from-questions/regression/needs.v0.yaml` | `183fca40c7fa72992545121e9be43a4583c8429298077370299a08d1a34a4818` |
| `tests/fixtures/ontology-from-questions/regression/nominations/transaction-family.json` | `5e0f954b0e8d5a691dcaecffcb725d6943d388c145f1ee9121498a1271266426` |
| `tests/fixtures/ontology-from-questions/regression/spec/03-transactions.md` | `bdcab02be5ecf7a5d2020dfcb71a39f1c81d9b5da792ab1f77d3842930e604c2` |
| `tests/support/oq_regression.py` | `3cf0805b2f797b8f1b30cefc702aac67b5ef5118cac185723a22733e6f486043` |
| `tests/test_oq0_regression_case.py` | `7e883983a31bdf84c1a4f68eb5ab8693362726b2e3cd62b20619ea09cf09e7cd` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/BRIEF.md` | `7c8508d2394c58666a6ea2a0f7b7c07afed236765f074f175de1067d00cb1e33` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/FINDINGS.md` | `c0daa9f789998a23290310e8d7f4f6fa289f13881a259e9817d32601d05c7804` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/brief.json` | `c8d8b8b45cfebfb3c52c3036a60d60090d0124bcda65dc61acecb23cfe6c7e62` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/diff.patch` | `85323839945d83cdbe2acf67e6945424a109ab0cb3bb41eca16eb8e3ebb12590` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-OQ0-r1/review.md` | `4a6b9ff19f9dae9b688aa52ee7c2a289a73e115aa072a648c6be3b1097adba8d` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md` | `decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8` |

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
