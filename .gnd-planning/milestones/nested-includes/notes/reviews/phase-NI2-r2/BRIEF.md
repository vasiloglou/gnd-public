# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Confirm the NI2 root identity, declaring-layer coordinates, rooted buffer resolution, temporal vocabulary and diagnostic documentation repairs. Use read-only defensive source review and existing project tests. Report material regressions.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Version 5 outputs remain stable and nested review repairs satisfy the NI2 contract.

## The change under review

The work from `3863df48` to the working tree at `71e0a906bece`. Its diff is `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI2-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/nested-includes/notes/reviews/phase-NI2-r2/diff.patch` | `67d32fa01a040c727432e1e989dd0cceed7c2d61343b284734859e571802df31` |
| `.gnd-planning/milestones/nested-includes/evidence/NI1/check_ruff.py` | `0f55bc3c7af2bc2b1e5fcd1a462a6412d4bc5d0b40129ad9afa0428c8e4508cf` |
| `dev/components/COMPONENTS.md` | `d180110749c110ecaa214a0da32b7dba52aeef704510353d3ee45ddbcbd43c70` |
| `dev/components/modules/_root.md` | `64a0b62caa3d8f261ba8df3b7c77a8645564d9f147220fad7d9f887245e3636a` |
| `dev/components/modules/model.md` | `551eec8f6dfe7e49908c10edfe422ebd03173c6017ca7f8f42dff1e4d4404832` |
| `src/gnd/model/__init__.py` | `5454eac038bcba4b7a6035deb544d4f780395e7b59b53fa2733f43ef6deca50d` |
| `src/gnd/model/_includes.py` | `d97137aabcd0ab607fed58739a88cf40443941afe62138cc3e628d311e644de2` |
| `src/gnd/model/_validation.py` | `f5d8d161cc4ae2b686415fca4f44803a4a8daf102a2803130e4565af5c6c66f5` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `3128e335c2e511da9435e2dc0faaf083e3386db3dea121a75c32882819a2906d` |
| `tests/test_mc1_model_includes.py` | `4075df4b4ecfa753c5d4b863e7778342b27e96ab938f53c7f93d3a1044d64854` |
| `tests/test_nested_model_includes.py` | `0a604a14001ac61bb107672b0ecd9a3481d7795a191626d0ab1a3d79a2eeb259` |
| `.gnd-planning/milestones/nested-includes/notes/phase-NI2-spec.md` | `580929610cc1ec9153092329909e4a0f6b64b6449e2e42f0c4bc2e6b6277233f` |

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
