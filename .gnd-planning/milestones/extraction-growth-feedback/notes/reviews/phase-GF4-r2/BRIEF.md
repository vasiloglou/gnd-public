# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Test the five GF4 repairs: missing-index diagnostics, requested refusal outcomes including policy verdicts, loader parity for authored roots, contained links on the named bundle route, and unrelated malformed siblings. Decide whether a remaining defect blocks phase close.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Test the five GF4 repairs: missing-index diagnostics, requested refusal outcomes including policy verdicts, loader parity for authored roots, contained links on the named bundle route, and unrelated malformed siblings. Decide whether a remaining defect blocks phase close.

## The change under review

The work from `6f337f37` to the working tree at `00291b4c1d9c`. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r2/diff.patch` | `4cc41b0abaf484fe0b300d569a2dc6bea20ae566dbdc20ac68d589198e33196a` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF4-review/cli-successors.json` | `ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356` |
| `dev/components/COMPONENTS.md` | `e143683c7b000adf22ada73feb3e5f79f23c8c67873ff13c83dab5fe14690689` |
| `dev/components/modules/evolve.md` | `cf448008b35a737a12c524a5c0043c3c713b0c8d5229c4599b8fa3ba1d9d1c6d` |
| `src/gnd/evolve/models.py` | `d452eee7efc59b400b2dc959f78617734959d2c5cd450308d9abd8d50618799b` |
| `src/gnd/evolve/service.py` | `bbad19dcf42e8765891af28c9e03839f3e543cddfa58e4b6fc2a8b1965e81b20` |
| `src/gnd/extract/service.py` | `61023c0ac9839dc222b814de4bf2a7abefe4dc87e140f7e61ffea5c348cf9b97` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `cf475e71bef9131cbbbf7b9b0542b6e3b34da39a0a4de04448c70467d37387e8` |
| `src/gnd/skills/gnd-model-evolve/references/evolution-contract.md` | `d13efabd83effb5a5fabb69bd6f2b07574907b20238f7fc0d136260439750bb5` |
| `tests/test_growth_feedback_repairs.py` | `92b0ff632d10adc5fda33f9767aba05177cd6e27b84a44ca63cf20105c07ca4b` |
| `tests/test_lx1_flattening.py` | `2a693df52ce68dd881e56061266d39b0a386b86ad0a7c9e15c10288c646ca108` |
| `tests/test_rf5_commands.py` | `506f471f745488b65709deaf0b0d38963cc93a51e5db56f7c5f584f25ae2b01e` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF4-spec.md` | `8a542b5da38a4452489281b1e1eec4354321624cb31a443d3a42aadbbd875c24` |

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
