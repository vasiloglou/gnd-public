# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review C2 selection, reference compatibility, optional lifecycle and bounds, typed plan fidelity, coverage, disclosure and absence of fallback. For every new regex, split, slice or special case construct a fresh legal input and run it if possible. Return reproducible findings with stable F numbers. Check the patch including the new modules.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the diff for regressions, correctness and example-fitted code. Describe legal discriminating inputs and their predicted outcomes where execution is unavailable. Report distinct findings with stable IDs, severity and supporting code. Include any limits on your checks.
- C2. The full patch includes all three catalog changes. The unchanged portions of the large catalog files are omitted. The driver identified pending catalog rereads and the generated disclosure table mismatch.

## The change under review

The work from `725519cf` to the working tree at `16091d76edb9` with uncommitted changes. Its diff is `.gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/diff.patch` | `91ad9308e1886354c01051f983a78f2d82299aee7b7688215e9b2c2cfac3f09f` |
| `.gnd-planning/milestones/derivation-backends/notes/phase-2-gate.md` | `49c8661baf401b563e74c83d8dc794a6ee602270fc8e687a25d4d7cd06a248ba` |
| `.gnd-planning/milestones/derivation-backends/notes/phase-2-spec.md` | `c82d8c2045861c353d5b7aea38c0aed64f060c4e4079cb95bee42655a195993f` |
| `docs/reference/disclosure.md` | `7c962ec721cb38f229f3a730adbb453359feb6b78111cfa89c71a4d7d3c061c7` |
| `docs/reference/python-api.md` | `47a50a6adf947bf8731734db2c020e4a8862c9016c585f1cb95e57f949ebde86` |
| `src/gnd/api.py` | `ce54365b5895a78e39fc5dc833aee2d86e215e0bfce19c36ed33629a0f5c7c5b` |
| `src/gnd/derivation_backend_process.py` | `78959c53b1b705c516a145c183f489fc414cc85c5c98e07aea5cfc8b3c131b16` |
| `src/gnd/derivation_backends.py` | `1fc8b4d00446bdcd282a69a7c2357fed3fc2e7732eae46a9c5d9a5b936b446b1` |
| `src/gnd/prepared_derivations.py` | `773664fd18ea5c0ef03969187ba9f1bb5d37a8793df33cad50cbe0a2a2626cc6` |
| `tests/support/derivation_backend_spy.py` | `659313523881d078a0a988bd87ebc1c9870fd22f5b8489bded18a6b3862183de` |
| `tests/test_derivation_backend_api.py` | `9fb6e22c511ae6118b323deca19b49a69c1a27578451ac68a665a68b8e57fd09` |
| `tests/test_public_api.py` | `a44977a2faca41512dc7199acb86a2f56515504d3b585c9efb5686e201ab4d3c` |
| `tools/gnd_layers.json` | `34c25be8d5fa31024f2e46576b204a58e62f2f770f1623c81c12aa9a6a0dedea` |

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
