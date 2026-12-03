# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review the GR2 goal router and four knowledge workflows against the approved specification. Check legacy operation scope, checkpoint replay, measurement and receipt-only behavior. Identify reproducible failures. Live discovery evaluations are pending separate transmission approval.

## The change under review

The work from `caefefbf` to the working tree at `caefefbf2cd1` with uncommitted changes. Its diff is `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR2-r1/diff.patch` | `7df5f96c9179d671825266bde3e2369d56d95ec9d6bf5abcc6a09c9dd5604346` |
| `.gnd-planning/milestones/goal-based-skills/notes/phase-GR2-spec.md` | `a672a0384ba2017f8ad699d1e15ee20bc91559816b6f1f6fa9f66e8fc4c12b87` |
| `src/gnd/skills/gnd-authoring/SKILL.md` | `6766570910f0ba147045374662351ea3245b5de9fd2588b5ff9f8f183d4dab36` |
| `src/gnd/skills/gnd-consolidate/SKILL.md` | `71408364554b871a0c9eb9cbdc3e9f2252583153db43f40e7da89ce9b6ed423f` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `9c1860ce89c347c2b564014a12fcda60567dfa311d1dc4cf5accd77cff4563cc` |
| `src/gnd/skills/gnd-formalize/SKILL.md` | `9004d56fe4be2a5e73e4bd6002438597e7d0b595f7b35f448701b7aed6c534f3` |
| `src/gnd/skills/gnd-merge-sanity/SKILL.md` | `587f9f8df1a1e11f85a38d8d5a05ce5733344e2ecce5d4dcede67a8464ffc5f6` |
| `src/gnd/skills/gnd-merge/SKILL.md` | `8dfe00c7b3d2eeb59665109d015debe2cf50a9a0c4dc5a7e8833447662ac4fd7` |
| `src/gnd/skills/gnd-model-from-text/SKILL.md` | `615d4e61773e8a9c87700edae867ce4762f7024cde23c39a5915b353b18444fe` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `0e14e2e3c454051eb8c52c6248313c40049aa86f5e1a0cfc9e9714edacfadda7` |
| `src/gnd/skills/gnd-ontology/SKILL.md` | `81e212619ba5d10cfa74d9d272ae4e568a0b0ff5d09663044c4860f174c505ca` |
| `src/gnd/skills/gnd-ontology/references/host-replay.md` | `fc0d8fa167f6d10630aaadbcb9bfa1b9dba1aced7b759b7ca71e1dfe61125965` |
| `src/gnd/skills/gnd-orm-core/SKILL.md` | `bc389b1860e6e24f3eca9fb984da630645b4d5af51917f49ddd44b24aabe9fde` |
| `src/gnd/skills/gnd-populate/SKILL.md` | `c217e2ab7a711c4341611c12050e8d7e7ad8a132178c9812f47814ad705f415e` |
| `src/gnd/skills/gnd-render-doc/SKILL.md` | `fdd9cb4062adb430ad98555da7dc189360d2be067a70428da88d709ceb78a0b3` |
| `src/gnd/skills/gnd-solve/SKILL.md` | `d3a737ddddc810bff6a9b3e9a51cacfe35de50fa37af09206e4b2e3a9e4ea8c8` |
| `src/gnd/skills/gnd/SKILL.md` | `5fc3298318f77e78c076057f1a8220d9976d89b748d541551c72c55174c2bf0a` |
| `tests/test_goal_knowledge_workflows.py` | `a2e339d0dc4b2adfaa266802866a3061c437bf412ffe6548f91f42100cf6f0ef` |
| `tests/test_install.py` | `e91040ae230686d72e508e0ba2dca00c450c557f94b8b2c6274c93c5fd2ce258` |
| `tests/test_merge_sanity.py` | `0d09d72fbab837756d5dcfe239c7801f05b8939d6bfc9dc3a5bfe0378fb1060f` |
| `tests/test_packaged_skills.py` | `2056fc73a3cd4322fb5a0c6f8bfce9b15d0291e6ba1f7bd321827037b346891e` |
| `tests/test_unattended_growth_guidance.py` | `68f5ec0d3a322e212e2bfe3c897cce04ff2dad1859ef592805ac9110b328bf9e` |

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
