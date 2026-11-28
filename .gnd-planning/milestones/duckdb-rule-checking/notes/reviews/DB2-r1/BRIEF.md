# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review functional data semantics and the read-only API. Check identity, modality, coverage, duplicates, supported shapes and disclosure by inspection and small ordinary-data fixtures. The worktree .venv has DuckDB 1.5.5. Bound individual commands to 45 seconds. Do not conduct attack simulation or vulnerability reproduction.

## The change under review

The work from `5803abd4` to the working tree at `028a9d540c63`. Its diff is `.gnd-planning/milestones/duckdb-rule-checking/notes/reviews/DB2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/duckdb-rule-checking/notes/reviews/DB2-r1/diff.patch` | `696cfb05d8c3ed1908257da5b2eccf0ec0212aeb5324173a8fe365eadad4bfdc` |
| `.gnd-planning/milestones/duckdb-rule-checking/evidence/DB2/query-successor.json` | `6eb8a5e3a59bf50e535a917967e1a8fefccc081a62add03268562bb7eef450e4` |
| `dev/components/COMPONENTS.md` | `55f63ff71b71df2007cac9b8246e83c32ac5a2e76d5eaf5f12010d035cd2720a` |
| `dev/components/graph.md` | `490c2a2459c993ac25d83820b804bd5b874917be0736bf804e33316041d2b04a` |
| `dev/components/modules/_root.md` | `64e5f3757f71669ffa8b5bb9d56e5aec749e17c430f5152497db4bd99036c369` |
| `docs/reference/disclosure.md` | `5b6aa64abedda7af2d95368878c5eeedcbee5b3472564b83f7440824f140cd90` |
| `docs/reference/python-api.md` | `d5417238a09cd27a1c99dc91a6414b84b3a8c4a52180d2f6a6a7f0700f726b53` |
| `src/gnd/api.py` | `8cf79fc6d7529c6dce51607c7dde9138c06122dbb3b2534ba5edbf795f6b7148` |
| `src/gnd/disclosure.py` | `cbc2fc024796edfe3af36a7d415ee94138c085fac45cd857a501bcd68054be92` |
| `src/gnd/duckdb_check.py` | `e04648f138abd1a52663de00de28b11025d3c4b9f00d0e9f7b601a064cb7ae2d` |
| `tests/support/pyrel_application_successors.py` | `520ca8de17795dbcf0c5e5737be413ed52870d5b9cbdd645ec8f6907293bc06c` |
| `tests/test_duckdb_bindings.py` | `690bf6b2d9f9b02eb8aef128e798d58e1b00882d48f9682d727704d2c1b32cc7` |
| `tests/test_public_api.py` | `ad18c8d97d1eeb9c86ddd5a661231e196993f520502c90f59f9bd8656f89e695` |
| `tests/test_v61_phase2_api.py` | `b4eacf6b17098c0c74a3073e55038fea316e3405734f04889ee3c052e5612cda` |
| `tools/gnd_layers.json` | `deaa24642302b640890fc2f80b947acec49ef34921fb46e9c57ec65a38e5475b` |
| `.gnd-planning/milestones/duckdb-rule-checking/notes/phase-DB2-spec.md` | `ac7be8d6454d3fe0878c4edbfdd7d283d84f03875757435db22116c6cac5d9bf` |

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
