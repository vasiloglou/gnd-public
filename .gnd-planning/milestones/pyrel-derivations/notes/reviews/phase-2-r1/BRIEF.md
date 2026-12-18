# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private pyrel-derivations adapter meet all phase 2 spec cases, including resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `4298fe42a75c4098d680fccf07dced2671665224` to the working tree at `9b22e91e4d92` with uncommitted changes. Its diff is `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/tools.md supplied as exact patch only. Generated catalog or index.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/diff.patch` | `b9b25e2b812a6567d8f49faa5afb9818fd826929393ed2e1e7e513fc82f46625` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-2-gate.md` | `6135a84300e7979913dd11b8c3eb9645e63be4de3465099f1b9290aedecb6081` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-2-spec.md` | `5cce851d5178cc1a8d12c90857fdd094d23bf4f0c042a83e9b0b3ce2d1167273` |
| `docs/reference/pyrel-derivations.md` | `a23c92c3afb15ef765c24e35c1f9fe0980766f504e8875bfcfadafc614cd2e6d` |
| `src/gnd/derivation_backend_pyrel.py` | `5e5e42c78d3a0b0f3de4c175ae39751443839c1ca3ad1d15532ec5d4e8ba7788` |
| `src/gnd/derivation_backend_pyrel_worker.py` | `6b4b9e2b5b7e12403f3ceb45b4fe4f25e4e0c5728d468f24809fb47f17478548` |
| `tests/fixtures/derivation_backends/pyrel/phase-2/dynamic-query-successor.json` | `f1ae6887e9ff1ec62b35e53917213f6b95d07c7d32ae825bcd0e6b016238799b` |
| `tests/support/pyrel_application_successors.py` | `8701a783df798741af849602a8eeafe2cbf4e149034f33cb77404e172df77781` |
| `tests/test_pyrel_derivations.py` | `15711f815f52b0dc1575d9206a0f5b470dd4f43872fea654cea449f0adf33a25` |
| `tools/measure_pyrel_derivations.py` | `2b06a12daa902e93df9dbf697d2bf12ebe5180ed6fb9447be64a4a86ee4478f8` |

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
