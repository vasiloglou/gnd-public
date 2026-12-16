# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does this implementation preserve full evaluation, including exact, opaque, negative, domain and recursive cases, while executing only requested rule bodies? Check visited-body counters and edge-deletion control. One test appears to include visits by its reference run.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `44ff7197` to the working tree at `94c19632aa01` with uncommitted changes. Its diff is `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/diff.patch`.
- new: tests/fixtures/prepared_derivations/phase-3/dynamic-query-successor.json (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/diff.patch` | `db3fdcc16a68f17b9e96bb463632136b6fdc6d5c464228a2868083e91b203bcf` |
| `.gnd-planning/milestones/prepared-derivations/evidence/phase-3/baseline.txt` | `7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-3-gate.md` | `8d910de1dd39dd84584b7760bc7ed22db4dba9a7a9c1db520b887fa5ae627600` |
| `.gnd-planning/milestones/prepared-derivations/notes/phase-3-spec.md` | `e08eba5b028e2cf572aed408761769499b8bbe31205b916c188e611a6f95c32d` |
| `docs/reference/python-api.md` | `35f8d70656f6a70536b011e7d01815c4a6c0e821e0a52c4c61dc06011925b5a5` |
| `src/gnd/extensions.py` | `3f855d3031989797e91484240da0b73d3f6dd9771caaf644f60b051f5a46ada7` |
| `src/gnd/prepared_derivations.py` | `df68662e32006d8931891dff1c010a3bfd81fecee04c8550180bcd9a90ac7b23` |
| `tests/support/pyrel_application_successors.py` | `121f60dc19dc559317711fa23841b3bd5bf894537baf25b053223b4599d69beb` |
| `tests/test_prepared_derivations.py` | `25cd2c2a0c900ed81b59c66c10cc66d1d79af04dba3a092fd046688721860113` |
| `tests/fixtures/prepared_derivations/phase-3/dynamic-query-successor.json` | `66483a3340544c2e88598e3fbef54118ad9246a053e7af591fc6bb90daf8ca37` |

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
