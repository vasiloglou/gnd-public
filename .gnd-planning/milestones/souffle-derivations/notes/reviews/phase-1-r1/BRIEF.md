# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the private souffle-derivations adapter meet all phase 1 spec cases, including resource bounds, failure cleanup, typed row identity, disclosure, isolated execution and negative controls? Check for untested cases and regressions. Check each special branch using another legal input.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.

## The change under review

The work from `c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a` to the working tree at `581cde3218d6` with uncommitted changes. Its diff is `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/diff.patch`.
- dev/components/COMPONENTS.md supplied as exact patch only. Generated catalog or index.
- dev/components/graph.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/_root.md supplied as exact patch only. Generated catalog or index.
- dev/components/modules/export.md supplied as exact patch only. Generated catalog or index.
- Current red controls for mandatory repair. The CLI byte comparison in test_first_query fails against a text oracle. Inspect downstream substitution and cleanup checks too.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/diff.patch` | `43d51bfa5347e66f7f935130aceff2d5f3bd86447b632c6b061ede6b5d67d6e1` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-1-gate.md` | `2a44889443d55c593310e0800d0777defd1620a023fa724091ff96c030c21ec6` |
| `.gnd-planning/milestones/souffle-derivations/notes/phase-1-spec.md` | `c83b61aef2dd79b8e318b9dd1c7d403880372c694f4a11ed1dc8e3b582ef8260` |
| `docs/reference/souffle-derivations.md` | `832882934c7fad915b3dbbced354ac0ccff0c6c590c6e04c5278fa356ed1140e` |
| `src/gnd/derivation_backend_souffle.py` | `665cd6af2e23d6d3cb5552bbdc685ad59d150d6401b3622406c6cae3e5e01a62` |
| `src/gnd/export/souffle_runtime.py` | `61069893eaa70f22ec1b4c3c0c57063d9c9aa00446423976c290d2b1818871b4` |
| `tests/fixtures/derivation_backends/souffle/phase-1/dynamic-query-successor.json` | `7048a8d7df396c04e4eff1e31002e99f3df8ed81b0188b2ca104d59fa6f4122d` |
| `tests/fixtures/derivation_backends/souffle/phase-1/query-successor.json` | `ba5ec43e056eb733a40f2c527d58abe15890fccc8d7ad4bf8b2c45ad9bfb7705` |
| `tests/support/pyrel_application_successors.py` | `bf337b530fdc11fac3ea82eb6769559e60354bf47072738091b1d8e827c2a0ff` |
| `tests/test_development_scaffold.py` | `cff15e6cb064d62bcc54ee78f50b9a5c59f21ddbf8fbe54a2d649b8955ff68ae` |
| `tests/test_souffle_derivations.py` | `3c2481fddc570f72cb0c279bb50a545b7039e3389dffeab9dfbb1710a245d16b` |
| `tools/gnd_layers.json` | `8de5c04795c6b323d711ccda74925075bef14be0c37bffbf732b02c5efeed655` |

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
