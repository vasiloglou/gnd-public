# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can legal models refute the reported fact witnesses, budget accounting, completeness or historical replay? Exercise an untested mapping and counterexample for new branches and iteration.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. All compatible player-multiset substitutions are returned on completion, earlier witnesses are preserved on exhaustion, and earlier kind-report previews still apply.

## The change under review

The work from `e9a8488d` to the working tree at `25bb39e1c6fc`. Its diff is `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG4-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG4-r1/diff.patch` | `41613b66d55a69384b8732ae06b930ae4eb0ae8e12029d9c0dff6fb28befb302` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG4/cli-successors.json` | `9b7a090201e01dc3fe5f94d8034795f3e37a3212b132a8e782faa99d7413ea39` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG4/dynamic-query-successor.json` | `547b1fb1d2393744a19662dcebc5c91cc6a47636d97c735229ac7c3568d194eb` |
| `dev/components/COMPONENTS.md` | `6e9ff67eed97d65d310f88e18657522c1d30111913c612cc60f1f1a8d6f36ec4` |
| `dev/components/graph.md` | `a499d5d7483d76dfa8aa1a66f435feedf3375d8371a6e3b11052af65083f43e6` |
| `dev/components/modules/evolve.md` | `8b8854ddf3199f9e98ecb2a09c01f70ef9e4bb86f6b4fc886c1cc3f387e23e6c` |
| `src/gnd/evolve/cli_service.py` | `4af6d32d19baff4e1d5c5ff3072313d698fdbd35891aa0b490d3c6bd0f2ad8f8` |
| `src/gnd/evolve/kinds.py` | `7dbf2084e99161e03e2ecb35c671d0671b063d048d466ffc54b0ea6cf656b613` |
| `src/gnd/evolve/models.py` | `8410e2865cb08f696188f0b54b4a46f958209bf59d0462803a316c48cdc220e5` |
| `src/gnd/evolve/service.py` | `f5d8d64936246dda4df5370b1d10b8a3dec36122485bb47219f637e62eded591` |
| `src/gnd/evolve/substitutions.py` | `9abbae7323c4ed9a7ce4cdbe84792b4417393fa05dc302752b10d0576fcc0297` |
| `src/gnd/skills/gnd-model-evolve/references/evolution-contract.md` | `4c06ef056f4401e25996abc3c1d274e90b6a910b00d0f9496b846837f969c24c` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `03aedee9a05d70a50864df2a98dc745f812be07bbc16ad3904f85276c587a0f9` |
| `tests/support/pyrel_application_successors.py` | `a4632ffed92862e71420e0a975d64d720b82ada86ebd6d01eb4f9abc035a3d77` |
| `tests/test_evolve_substitutions.py` | `9d7968f596369e94b00aeac25e07b101d51ac9f08524c9826954670b3f16584b` |
| `tests/test_rf5_commands.py` | `4d32f777a57f23e7a87b4cde1a873db438728112eff3854ae73d4842045164e9` |
| `tools/gnd_layers.json` | `cc130c691874772f5ae416f560dccc613594ca180e88e14188d595401a7a6f01` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG4-spec.md` | `001895d9676c95d7c1d0b916ef74d60d9c3b8a259e06ff4014fe7b2c2294633b` |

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
