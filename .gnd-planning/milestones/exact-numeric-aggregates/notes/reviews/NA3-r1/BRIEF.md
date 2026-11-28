# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review public exact/binary arithmetic, validation, bounds, output and legacy behavior. Use ordinary legal numerical examples and compare with Fraction. Identify substantive corrections.

## The change under review

The work from `cde24b4a` to the working tree at `01a447b96e2e`. Its diff is `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/reviews/NA3-r1/diff.patch` | `4bcac6c4a6d6473c294410afb5198307d51226a1f8d291c313520b1eeb7ef7f2` |
| `.gnd-planning/milestones/exact-numeric-aggregates/evidence/NA3/focused.log` | `e7350ac223c194c9ec02021be1a8acb3e3348d5ebe4768700030a9c66df21d21` |
| `dev/components/modules/_root.md` | `9c89261d6c14bad9f0810cc29ba486a75938aba348ad4403aaec5b98c624588e` |
| `dev/components/modules/model.md` | `ee343791bafb55de3e9f6725525663d038330aadd20b81dd22379d678d9f3466` |
| `docs/reference/formats.md` | `aa85584787dd8e543ce1c6638300418949387972e7b38e7fe680be9be7c22b8a` |
| `src/gnd/extensions.py` | `1110ec4139de50b0fdf63cf600dc2071c3f3b096b78e17a3855256fa8e380aa6` |
| `src/gnd/model/_validation.py` | `e7f0b60bebb22d3013e4a8f5ba3d1abe6daf9bb6fa5251e50354013e13d2d082` |
| `src/gnd/schema/orm-meta.schema.json` | `01368ad66cf879402c51d1fc85d41ac37cea03ca3e04aa479c81a9ee7fa7d95a` |
| `src/gnd/semantic_adapter.py` | `171e03293a73bc8382265c3d2476cc095c7cd23ae5bf00d868a756163e06cde9` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `01368ad66cf879402c51d1fc85d41ac37cea03ca3e04aa479c81a9ee7fa7d95a` |
| `src/gnd/terms.py` | `df6a33a2a747600d4061381527a31411f291c998b00573d9098b05b34e43f095` |
| `tests/test_exact_numeric_aggregates_phase3.py` | `1607a1b8d3b2c5db59a88c83eb59460e95940dffa5a14e1bced80fd08625338f` |
| `.gnd-planning/milestones/exact-numeric-aggregates/notes/phase-NA3-spec.md` | `c893abd9b098e5ba53de6570d7e2dc3086f70329d8d865e231774517479be5db` |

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
