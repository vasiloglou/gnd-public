# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can legal models refute the new kind report, declared edge scope, budget, replay or compatibility? Exercise a legal input not covered by the fixtures for new token operations and branches.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Partial sample scans cannot establish a singleton and complete scans retain structural reference distinctions. Both selected reports survive CLI replay.

## The change under review

The work from `14ac031c` to the working tree at `9e832d384212`. Its diff is `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG3-r1/diff.patch`.
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG4-spec.md (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG3-r1/diff.patch` | `9fb1701a78d8f6ea5502ab6b9b38a3c7646dce9c2219954f825cdc036c6bbad8` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG3/cli-successors.json` | `97afb7e73b848bf7278634ed84896960f607f4752d5f693c92ec7a28439033a8` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG3/dynamic-query-successor.json` | `65ae71914c5a10a2ebbdb74e40d5f047cbe1f872c4e0300e2d0482b2e89128f4` |
| `dev/components/COMPONENTS.md` | `64d23f0bfa234d726dc606f444241d3e00619e6fadf3608826cfceaf9c4d7623` |
| `dev/components/graph.md` | `9f39000cdace14c63346a4d3e3294c4b42997611d512ef41fb6e1d7d7db758bf` |
| `dev/components/modules/commands.md` | `ea9ad6fc56d55292771baf5b262be304f5561906a527c40622bb66262da7326c` |
| `dev/components/modules/evolve.md` | `b15f289791fae9fa7912d865b0e43feffc169a970c543b6c29dbc5e1152c46c8` |
| `src/gnd/commands/evolve.py` | `18e11b1d26291a3909f79f3a1457b53499346c495626221d44c19e28e764eb66` |
| `src/gnd/evolve/candidates.py` | `1e4dd30cb7576f0640b3c19dd5ec80e039e35eb8104e6cc5944abd032c37f2cd` |
| `src/gnd/evolve/cli_service.py` | `a82301c91fd446015034593d7fd687b8e2713e5523682f90ee863a3b6384588d` |
| `src/gnd/evolve/kinds.py` | `89734427e0d488ab702df44bfad129340bb8c44398d546f79a2a6c31234e84c5` |
| `src/gnd/evolve/models.py` | `3069cb8390d9e1c37b3b2ac46173d217a1455f2cc71a89343d44bcad47fd7496` |
| `src/gnd/evolve/service.py` | `ab57a3f7f27677df8d289a76bd18a984f69877c44fdfe96f1a87e056b739aa6b` |
| `src/gnd/skills/gnd-model-evolve/references/evolution-contract.md` | `00eaa63350d8fdbae1ebdeaab54e03022dd3cb9822aab715b24f73d5ce828cc8` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `62db96d24a5956c35ee6e37144a3210e4ac647da6619a16745c5f2657919d802` |
| `tests/support/pyrel_application_successors.py` | `625dff13979f331490f22e02500930f2074c161779f3c169dbd27cc6cc0cd09f` |
| `tests/test_evolve_kind_report.py` | `32105dce1b333b406e148da6ea8384563cf923c6b8bc04651892838789119e54` |
| `tests/test_rf1_cli_pins.py` | `6fe2403442f972e4afb046eed15466aa4653a1068b7b53c11947caf065a29933` |
| `tests/test_rf5_commands.py` | `0128f2fab7a5d7f66c5107f70c6a14d73b8226666b3fa2ff560ba24e1bfcacf5` |
| `tools/gnd_layers.json` | `0ad1b5c14735d5d27164a7956806c9c37d0723717f78f5b417e69f57fc36a48a` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG4-spec.md` | `8f6f43e4d0aab5dfb8b1fe925dc97a7c13116a23faa275b36df00fc254719756` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG3-spec.md` | `73484de036711593ba60b7a56bdfacdb3d5ad4f936fe51afc4c7a400d4237452` |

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
