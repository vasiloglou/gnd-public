# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the subtype cases and the corrected K3 and H1 observations resolve the three findings from round one? Restrict review to these repairs.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Four distinct subtype-link evidence grades are exercised.

## The change under review

The work from `ed7adf10` to the working tree at `e9d744c012a5` with uncommitted changes. Its diff is `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r2/diff.patch` | `c9cb6ea78ff31adc78c7d475e38e098419f5fe8e6df032072b8b66cfdfe57ba0` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/MGC1-results.md` | `a653f44dd7612eb3155708e4100f0859015b5f441cbe98952815c1be0bf495ea` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/BRIEF.md` | `152c45043877422e14de7f65b999c8cc5ea9b9dc24f665fdc8e44d23aa29ee7c` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/FINDINGS.md` | `1858a2ddfff5bb20f559b8423770fb0398757b6ff835c32f480f7825b7e5f12e` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/brief.json` | `1ce2504664ee13438a99380695a58e430ff2ec293307f69d869058e19203342a` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/diff.patch` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/review.log` | `aa78bc55de72191c0a45955300164f0c1d3c9f4a53ab8999d6e8650e85a8e13b` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/review.md` | `0720e32b0488b01dd488e656add007b79dec19eda631714c71376fc3ddda5fff` |
| `.gnd-planning/milestones/model-growth-and-consolidation/notes/reviews/phase-MGC1-r1/run.json` | `c43e723c680215e0ec7389120b0e1ac81bc166125eaee93a21b0d1c7c564f2f1` |
| `tests/test_evolve_kind_report.py` | `a09b3891c147ed7cbd025614a0e991c9c5021959e8e03037c9252286297462ab` |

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
