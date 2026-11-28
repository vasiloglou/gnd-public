# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Refute count, scalar identity, deterministic witness and work budget on small legal directed graphs and normal API boundaries; do not run attack simulations or vulnerability reproductions. Limit each check to 45 seconds.

## The change under review

The work from `76917293` to the working tree at `82ff9e4b5fea`. Its diff is `.gnd-planning/milestones/bounded-graph-paths/notes/reviews/GP1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/bounded-graph-paths/notes/reviews/GP1-r1/diff.patch` | `2999844cec4fb1a39991a8944e3133e0b2bed07f0baea2dc88cc7b1f2d30327f` |
| `.gnd-planning/milestones/bounded-graph-paths/evidence/GP1/dynamic-reader-successor.json` | `e8e027ad9568807e55122a3c1621ae5ff170fbb3f1316084b0866fd5b751440f` |
| `.gnd-planning/milestones/bounded-graph-paths/evidence/GP1/focused.txt` | `a54b3f6829581347b13e9a8f3e1609fbb3df867ab4ef8ca52cf78cd7a65381f2` |
| `dev/components/modules/_root.md` | `16eb4c0f208f809ac4309de1956e4b8c266f6ade2da000d7670f19589d8328b3` |
| `docs/reference/python-api.md` | `41c851342c68d7c7fc63bd823b1e99ab3e6b68fcad86104c0d6f2a032e8e8d46` |
| `src/gnd/graphs.py` | `453ff97065377761492be897827a268754582d413fba6bd42457ca8c76a3d573` |
| `tests/support/pyrel_application_successors.py` | `55723a6c966230d33a9e86af1bc56a863365313bf46660c0add0de56bbbddef9` |
| `tests/test_bounded_graph_paths_phase1.py` | `46db39517a2f8274cde7c8683c3b4dded2696b975d77ce9d71978e66fc1c5613` |
| `.gnd-planning/milestones/bounded-graph-paths/notes/phase-GP1-spec.md` | `cecf6f476188fb345dc7f26ec862684614d479e37146e837f747ebe187ea69c2` |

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
