# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Which legal inputs refute the String vocabulary selection, blind fidelity or compatibility claims?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Assisted disclosure preserves exact codes and independent checking, with legacy blind outputs unchanged.

## The change under review

The work from `d819a40a` to the working tree at `0ee5fa9cff47`. Its diff is `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/diff.patch` | `80459768a6036a0122608060a014534ec688d59e693678b1df0075aaf76aa494` |
| `dev/components/COMPONENTS.md` | `53e53f3b838653c848c1a4f15f63def7c85227f80af33ba01db313c9d3095b93` |
| `dev/components/modules/commands.md` | `2e293e127bb65f9301b2627fe6120f317f038c92df11e11e5c0ea47fa536ef55` |
| `dev/components/modules/extract.md` | `1020312dd438ede5271defb174e3255f8b823325d626ec94b3a5bd8802105be7` |
| `src/gnd/commands/extract.py` | `6254613577961dcefea8fc890bdd9767e87e6903460f9fbaf40d0ecac24953c1` |
| `src/gnd/extract/guidelines.py` | `b9a5503e9534c4482d49b39aee0b9152e24b3031217cca32a6df5b9e22882bb1` |
| `src/gnd/extract/service.py` | `57c0e56ae885c38570c22703ee68093edf2a186a4fdafb42b561aaff4e0b2996` |
| `src/gnd/fidelity/service.py` | `e98e287c6a854d48b4b2725544776fcfd7a7daac7b4d4a7da91fc9750de9163b` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `6e6e70e3816d17e50e10e12eae32f06d1220ab2fecf68d509812f6eb225389f5` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `97092a9d0419a6f54b97f824c210f80d98a617bb1eea31d9a02e81f5961f51f8` |
| `tests/fixtures/models/polarity_codes.orm.yaml` | `29345cbc0acf2220fff045b28257eed195cdc744092aeda41659c175afde314a` |
| `tests/test_extract_value_lists.py` | `637d57ac0b11920eae0215c14dab0ac520ebc3eec185459ddf351159824d4ebc` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG1-spec.md` | `b419d5a85bf81005603a51da9f8d6e090ff6d4899cb1e905f7fc2d249adb7484` |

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
