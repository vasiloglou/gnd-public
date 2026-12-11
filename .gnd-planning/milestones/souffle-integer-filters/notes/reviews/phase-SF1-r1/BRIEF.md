# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the Integer filter compiler preserve the declared GND semantics, evidence boundaries and work limits across legal inputs?

## The change under review

The work from `91edba82` to the working tree at `60981b40fca2`. Its diff is `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r1/diff.patch` | `1a0221c81ce42aad20de8188e391bd1eaaedc64d3bc2c0896644a91617411e9a` |
| `dev/components/COMPONENTS.md` | `44a85cb55257e449b372c6386d43505a2df06cf33ef33d4a231f4b8d1e92341d` |
| `dev/components/graph.md` | `dbd2e021a4950c360405c488c6351da3f847cf0f7227db713edf6e3a0772937e` |
| `dev/components/modules/export.md` | `5eb9c4362263bf473a2d6fb3950c1915d241ca53847863374eb4acfb453f148a` |
| `src/gnd/export/souffle.py` | `c4d1726c4426850c77761c8aa1c26ffc4c86a275ee800bae2aa8aa049db3eaa4` |
| `src/gnd/export/souffle_integer.py` | `08a3f61e66a0f883a8d9fe4ff8c5d5e2d3c6a8c643f10c162bc438fbb4689075` |
| `src/gnd/export/souffle_runtime.py` | `73f947592799d3674a01f2a697f1c21fbbb7fdf8473310f87df692466abda44d` |
| `src/gnd/skills/gnd-export/references/export-contract.md` | `f67c32885f3ef888ebc803411d4f9f4b4fef9e06c9284ce3ee70a5953489ef67` |
| `tests/fixtures/souffle_integer/base.pop.json` | `74541fe00c51ba26aa199bcc63f3b2ae12f1c2ecd1f098fa0f9f7a4019e3b969` |
| `tests/fixtures/souffle_integer/model.orm.yaml` | `7cadd984bdaa8cc04023dd3ce3ccdbf99270cc321453fb52e98f6a7c6e7c2c12` |
| `tests/test_souffle_integer_filters.py` | `4fbc8182e093cb2a80a13e4f5e7f058dcf1b951947c97fd8a6475eae8a7bd998` |
| `tools/gnd_layers.json` | `a56b266325554770a3601e811452819fae744cd0a31f69547d6859b20bf78f88` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/phase-SF1-spec.md` | `b41599493b8052ae54c931c4c8b23277948bbd4e25029bed93869a25197ab0bb` |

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
