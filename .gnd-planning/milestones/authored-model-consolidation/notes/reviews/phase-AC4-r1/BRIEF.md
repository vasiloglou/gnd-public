# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the AC4 implementation establish all seven isolated publications and both combined orders, including source-specific answers, ordered rules, verdicts, citations, refusal boundaries and recovery? Check new splits, slices, regular expressions and special cases against legal untested inputs per project rules. Report actionable findings and verdict.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The fixture is a public analogue. The private corpus is unavailable.

## The change under review

The work from `e4fdd810` to the working tree at `e4fdd81016b9` with uncommitted changes. Its diff is `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC4-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/authored-model-consolidation/notes/reviews/phase-AC4-r1/diff.patch` | `558e4c8605dd9ade0ad130cd1e5a0de855d5f6b6261082dbd5e092036287452d` |
| `.gnd-planning/milestones/authored-model-consolidation/notes/phase-AC4-spec.md` | `c1367ac06095f1d8cf91121fd1eb05a4dc0406708b748934bec1527c2c629109` |
| `tests/fixtures/consolidation/authored-roots/A.txt` | `96740a0cbb68b30122059c59c918e3ea99e517fa45ad0c01db54c539206113f4` |
| `tests/fixtures/consolidation/authored-roots/A.yaml` | `917e5d52c2f6b27a2141c767b2d5a3d905b667281e3ef77e2c96f47dc8077154` |
| `tests/fixtures/consolidation/authored-roots/B.txt` | `b64783aeb2effe3be597d3df53eb80c9112633bd8c677af3924e5d3968e4da1d` |
| `tests/fixtures/consolidation/authored-roots/B.yaml` | `282d8fe3e2381ae2e099fccb0a51a7ef220b62deb1710b5a3aa72076c85292bc` |
| `tests/fixtures/consolidation/authored-roots/C.txt` | `338bde4637becac6bd5b9612d914a68d0a5a893ff78af3cb1a434986b16be254` |
| `tests/fixtures/consolidation/authored-roots/C.yaml` | `af383b479bf70486ddc0d24fb3a4eec2fcd2b208f1483db37a3e6b8291668c70` |
| `tests/fixtures/consolidation/authored-roots/expected.json` | `b2678ce3fb84bcb3a65ef9620f5a34b9134e8a8b1244636d242fded3b7f369c4` |
| `tests/fixtures/consolidation/authored-roots/seed.yaml` | `dbf26bf4dc4586256bd0c7a9715343625a7ab313f92616b91ffb69239a3d73e0` |
| `tests/test_authored_model_acceptance.py` | `df5c20f546740ee35d9af6e3ac1d283be3411e275add8aec29cc2b306079a5cb` |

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
