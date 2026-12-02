# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review distribution compatibility, historical upgrade coverage, file preservation and maintainer entry redirection. Reproduce any proposed regression.

## The change under review

The work from `61a2138f` to the working tree at `61a2138fa335` with uncommitted changes. Its diff is `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR4-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR4-r1/diff.patch` | `ac074a9cf51617c2a03234f189758e21f62f29faec0f42eedde9aa1d20108c40` |
| `.codex-plugin/plugin.json` | `602cfc71b4437990874611bd310d33d00bacf35dd90bacf4736632c69956225a` |
| `src/gnd/skills/gnd-update-review-panel/SKILL.md` | `13c3533ccb1544aae70f16917621c24d0bb0fa6467ac7fa25f1b390f4642aef4` |
| `tools/check_skill_upgrade.py` | `96d6b56ebdbb4f3007d706d5aeaa7e222755b2599bb86bf0fbb9daf703dd4ee4` |
| `tools/review-panel-maintenance.md` | `418f4791a21c0f46484a8f9233d9d451dc09bed4c9779b47392636b85644072a` |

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
