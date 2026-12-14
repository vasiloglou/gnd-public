# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Which AP0 conclusions can the benchmark and its controls actually establish under plan section 11? Try to refute each one on the approved workload. Limit review to the existing AP0 work, with no edit or review of any later optimization.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The direct and session workloads isolate timings from instrumentation and load inputs outside the timer. Count every planned sample and attribute producer, evidence load and fingerprint walks separately.
- C2. Test whether positive evidence, its mutation and recovery, varied populations, broken counters, missing samples and labelled availability are discriminating controls with actual fresh-report parity.
- C3. Check the raw isolated rows against the recorded results, execution consumers and their implications for the AP1 denominator.

## The change under review

The work from `e41250cf52f0c870701a0d94395d89b4100134a0` to the working tree at `56aea0f4e445`. Its diff is `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/diff.patch` | `d3c2b805aa224d48098b356bd3885c00e1bde9d144fac26064570c3764e605e2` |
| `.devtools/ontology-policy.json` | `3a1079abff74559414632ae443afbd6d873b6276612ad7d4d6bc5467537ea4d2` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/.gitignore` | `aa9adb63213f35070d57775f0c8b2f2f1a54ccf2b3677848a269d26923fe0715` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/baseline.jsonl` | `977d0dad4f489602d90cfa4e529475afff56e3fc53d38428eaf13389544d6ac0` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/isolated-baseline.jsonl` | `a3e587d1d5bce6e301b3476c35b08c1abf1a5023d3a3f21c95258e6b71131483` |
| `.gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py` | `9767438b3f9ddfc61ac7dc0d1d2b67deb34ce253f51f29dda57896b91562c067` |
| `.gnd-planning/milestones/assurance-check-performance/notes/AP0-baseline.md` | `73310084bde3326599349b26cc8640d755a12567c251a2a47a13699209e03292` |
| `tests/test_assurance_check_measurement.py` | `616c6d3e3cb785c230a46422947ac0434942ba2bf5d5d40c28172c8a4f64e970` |
| `tools/measure_assurance_check.py` | `6b881c9cda5fcf0309b91af5f71756c8ad4f171c5815faa48a8a430902f8f965` |
| `.gnd-planning/milestones/assurance-check-performance/notes/phase-AP0-spec.md` | `c5b6901d066338a2bee220844b41e1ab7a0a0caaa99665905373502856005051` |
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
