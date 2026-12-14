# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does this phase independently demonstrate the Integer filter behavior required in SF2 T1–T6? Look for false positives and regressions in these tests and docs. Run focused cases including one legal input the tests lack if permitted. Soufflé 2.5 is on PATH. Keep trials bounded. Do not open local settings, transcripts, usage journals or environment files. Report only repository-relative paths.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The public results for both issue examples and composed derivations agree with exact typed extensions on identical inputs.
- C2. The tests discriminate the rejected cases, redaction, tampering, and direct, transitive and unrelated proof targets.
- C3. The documented example is runnable and accurately describes execution limits.

## The change under review

The work from `12309b26` to the working tree at `91cb63c65f8e`. Its diff is `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1/diff.patch` | `82dcfe494cdc79d5d77d9b3eea1ad9aef3b8916e72a471339774f04c07fc4029` |
| `dev/components/COMPONENTS.md` | `ba8d43e9defaa3b86680b48cf98b02b3f48414a54ad469690b80d0f7ed549441` |
| `docs/guides/exports.md` | `0a3a2af9ca3137920f080a524a4ed948250e4b1b1b2239bc359b55c564a97858` |
| `docs/runtimes/souffle.md` | `780b8119c5f7379ce86a5ddafb4389d357a71bff1d7fdafdbe316eafad23ea52` |
| `src/gnd/skills/gnd-export/references/export-contract.md` | `1b335ea9014bf0d7a5d062dcf609e2cab5ae0f7eb270f3d8d0eea106056051c6` |
| `tests/test_souffle_integer_filters.py` | `0750108ad780e00affe92b8bd8c25651396cb2030e121c2f65df4aef47e9866a` |
| `.gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-spec.md` | `b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef` |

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
