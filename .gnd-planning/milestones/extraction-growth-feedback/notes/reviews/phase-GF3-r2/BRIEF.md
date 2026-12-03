# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Check the three reproduced GF3 repairs: a clear missing-snapshot refusal, pinned survivor enforcement, and the reference type in text. Check the targeted regression cases. Can the repaired phase close?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Check the three reproduced GF3 repairs: a clear missing-snapshot refusal, pinned survivor enforcement, and the reference type in text. Check the targeted regression cases. Can the repaired phase close?

## The change under review

The work from `6b62d9c5` to the working tree at `6f337f375b08`. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r2/diff.patch` | `6fc9fdd3a71a96cb12fc8c606e63d6ef1dc5580642d2f7180d087fc3650dd07c` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF3-review/cli-successors.json` | `f4cd572e78f8f24a4940430c1f3159ab23e5dfbd11779278e873312292a4582d` |
| `dev/components/COMPONENTS.md` | `cab21ce6cd40a5e5878784f257ae5e142e28bdd4e94edd8558bd179be8a3583f` |
| `dev/components/modules/evolve.md` | `09ad44fb00657d33feab51c278a38c7da5074888def10fdd7cd481802f5957fd` |
| `src/gnd/evolve/candidates.py` | `fae119d8d7db76c1957577e30812c62ebb1e384bda5b3a5c54df62044aade8d5` |
| `src/gnd/evolve/cli_service.py` | `4cf0a917e78d3a7d154b1f7dc064beb99ddda757eb46cab6d204917f80fa9cdc` |
| `src/gnd/evolve/consolidation.py` | `cb060091ede5a13634d9ae1a51be1cbe306be80129f32c592a4b0452aa12ed29` |
| `src/gnd/evolve/kinds.py` | `2b79406acc4dd81675442c731cec58f9654aaf7c0073bf79fff4782d846fc107` |
| `tests/test_cross_model_consolidation.py` | `3b0eaa519c97fec2cdc51906c92be8b339aa7f622acc021156c0baadd4ddc7f6` |
| `tests/test_kind_growth_feedback.py` | `ae8c432c72868337404c2d1f2dd35ac12a82f660a470cf6c7975ad5753f01108` |
| `tests/test_rf5_commands.py` | `af3e114ae2496ad78b89bc593010b378a09ee6f5668112cb2965bd5204448955` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF3-spec.md` | `652d0baf3fb6e63f58a93869d63bad332d84fa45af736eb8d18f85551e276855` |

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
