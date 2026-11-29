# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check the file-local defaults, unmodified raw identity, whole-field precedence, origin diagnostics and JSON/YAML/include/attachment cases. Use small ordinary modeling inputs, the worktree .venv interpreter, and a 45-second per-command limit. Review for correctness without attack simulation or vulnerability reproduction.

## The change under review

The work from `31ca8845` to the working tree at `2188ed6613e3`. Its diff is `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA1-r1/diff.patch` | `e18037f1bc9ebba64d964e5168782191c09736691f32cbcf56bb441f855fd5bc` |
| `dev/components/COMPONENTS.md` | `40ff39e805b47a9a2023f2dabce8d06d8f9bc6fb29e54d28d5dc4a71469d25c2` |
| `dev/components/graph.md` | `66562bd573bbcbe0f59a007945f1ce28bccd7074786f47454c739d9c930c3941` |
| `dev/components/modules/_root.md` | `f25d29fd49bcf06c4618807322f69f7b44924f7edd5fb35a9420362cb02da2c1` |
| `dev/components/modules/model.md` | `5bd3413d82493d929d6d21adb68de14a1b6c638f3b6783bfc0a1d140643ca6fc` |
| `docs/reference/formats.md` | `1a93713c4e5c190e1cf225a6378a2ec90dd1e19cf491ad3da8133aa6986ca8ce` |
| `src/gnd/documents.py` | `576b0d8d485b6893a2a350c30a78df0c18c49dc1f6a4b542f8f19f70dd88b8d9` |
| `src/gnd/model/__init__.py` | `dbc331a3cc51f2e0fc192fcc70cbb858a2874fb3843cbf5c4c6f44121e67e0bc` |
| `src/gnd/model/_authoring.py` | `b49329b3a0abf67af281657853b421c9897467d83ed3b9169e2972531f6f9ba5` |
| `src/gnd/model/_includes.py` | `b542e76159a4e830dc8e4ab4d300af1cca61ff9b60c5c829780e23c43f6c7ad5` |
| `src/gnd/model/_parsing.py` | `02a1a66c73ae2732fcb3926ec2c3b6c3c97b138929d36d27029445a56c6ca87e` |
| `src/gnd/model/_validation.py` | `e7847e0da14ba429b818b1912874ee3b2fe29fe2879856e3fec9514feb1badaf` |
| `tests/fixtures/model-authoring/explicit.orm.json` | `42d74e03f5665969f6cdeb9bb0f62bc08aa6dfd9609ce848b9414618d36224d7` |
| `tests/test_model_and_population_authoring_phase1.py` | `aab63a48623d0bd5de5500855ee9645b53cc32415ebec7a28e5d10ed8bfe0eb4` |
| `tools/gnd_layers.json` | `04b35424825eb6778e745e8fa991791421d5f786286c8db076093cb0efdf56bb` |
| `.gnd-planning/milestones/model-and-population-authoring/notes/phase-MA1-spec.md` | `5bfad55bc0b5bd84cbc66c95b50569cd5b7c9854aea90f73f6e50168fef9d1a8` |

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
