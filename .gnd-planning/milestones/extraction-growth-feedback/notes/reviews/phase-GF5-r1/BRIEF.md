# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check the one-paragraph edit, both preview reports and the host/extractor handoff against the package and fixture walkthrough. Can GF5 close on its three acceptance tests?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the one-paragraph edit, both preview reports and the host/extractor handoff against the package and fixture walkthrough. Can GF5 close on its three acceptance tests?

## The change under review

The work from `36d8a5f8` to the working tree at `06d047ef5d4b`. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF5-r1/diff.patch` | `64c45da8bd46c447913ad61f5f300c974fac659ab39baa1f5cbb26f513a8d7fc` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF5/walkthrough.json` | `f698b9cc882fda4270184167177c032d61f6e1678842ac21648f4eabcf2f5cdf` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `db70fe47ce2aab896310b9b15c236a8c9905237c5f10599773f9c882061fcc31` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF5-spec.md` | `0ab90a6f8a046f937fe2c555abfc5b98d94bc267ea37457feab08470dd50b170` |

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
