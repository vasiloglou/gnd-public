# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check C1 independent evidence, typed identities, exposure of private results, refusal reasons, coverage and actual dispatch. For each regex, split, slice or special case construct a fresh legal input and execute when allowed. Identify reproducible failures and unchecked claims with stable IDs.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `f50e2591` to the working tree at `e558c43e5ef5`. Its diff is `.gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/diff.patch`.
- new: tests/support/derivation_backend_cases.py (not tracked yet, so not in the diff: read it whole)
- new: tests/support/derivation_backend_comparison.py (not tracked yet, so not in the diff: read it whole)
- new: tests/support/derivation_backend_models.py (not tracked yet, so not in the diff: read it whole)
- new: tests/test_derivation_backend.py (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/diff.patch` | `bafb7d641588546431e78d698b6c67ffb1a98b15c6df46a828110d03acc8a4bd` |
| `.gnd-planning/milestones/derivation-backends/notes/phase-1-gate.md` | `fb48b083c16fadbfa4f50b9352d7963982f3bcf39bcf09d69f4308dc9f6dd214` |
| `.gnd-planning/milestones/derivation-backends/notes/phase-1-spec.md` | `c5062b99a01271df7730268ca492178abc6863c031d28b7bbd8ec58316b4381d` |
| `tests/fixtures/derivation_backends/README.md` | `15efac5b61978dd11e000ed60954a3789e2301c4abdc04d81ea59453d23b2c4d` |
| `tests/fixtures/derivation_backends/expected.json` | `52980a7e97f9b1960e21a519f0c0ec283af2ef9ead93ba3c86adb84bce48b1f4` |
| `tests/fixtures/derivation_backends/manifest.json` | `a570f9a4bc4ca985c4976554cd5836261953142d9ea6cd69f1f2e966ebde4761` |
| `tests/support/derivation_backend_cases.py` | `c46309427d8bd1125e4146cd645034530def6791245ba1f25fa49ad7c308c540` |
| `tests/support/derivation_backend_comparison.py` | `69e9f47916b8984820b0ad3de1a6a23926b64e4014c0eb6cd87a95b4a9cfa6a5` |
| `tests/support/derivation_backend_models.py` | `675b0542c63dc9a62757602c8026ae802e320aa7045613e1f5d2b33734d6027c` |
| `tests/test_derivation_backend.py` | `e3af4c1ffee14a293502d92e4ed9d66b587985d7ad1737f4745b0eb8ce33cbf9` |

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
