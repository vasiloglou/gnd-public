# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the cumulative PyRel diff from the phase 3 base through the final phase 5 candidate meet the phase 3 obligations? Distinguish earlier failed attempts from unresolved defects on the final revision. Focus on phase 3 recursion, normalization, typed count and disambiguation, coverage and deadline reporting through later repairs. Review code and tests statically. Do not execute commands. Performance measurements are historical observations. The close panel is separate.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Try to refute the repair. For each added branch, regex, split or slice consider a legal missing input. Return concise numbered findings with severity, path and line, input, expected and actual or predicted result. Mark evidence limits. Stay under 550 words and finish with exactly one required VERDICT line.

## The change under review

The work from `abff120d50c24674b75c4f5d5eff228cfd5fcc1a` to the working tree at `99cc06a52b03`. Its diff is `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/diff.patch`.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/large.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/small.json is a measurement or verification ledger. See the committed results summary.
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/verification.json is a measurement or verification ledger. See the committed results summary.
- dev/components/COMPONENTS.md is provided as the generated inventory diff.
- dev/components/graph.md is provided as the generated inventory diff.
- dev/components/modules/_root.md is provided as the generated inventory diff.
- dev/components/modules/tools.md is provided as the generated inventory diff.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/diff.patch` | `5e8cb72d0496e18e4d8d9b8d6d839a307556d3876c555e73cf362077d9eaf2cc` |
| `.gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/results.md` | `ca77768beba247f42fa032484dbd6e0795b5eec2bb88611bf7a74c17f8d8385d` |
| `.gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/results.md` | `f7680990494e2775c8129cea5c1d76ffdfb16d50be740032913ace53d89efe46` |
| `.gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/results.md` | `4826d75ca9f8aca9a116de8c8b78d41229fe5d8fa1887483f358cd32be098c7d` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-3-gate.md` | `24c9b1825ec7e873219da1314d745d0028c67805ba267e7115c315323630a1e3` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-3-spec.md` | `a23dd3a1b2b48dc635c45774e11c678b3eb756c0f78da73918849cbe43d17aae` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-4-gate.md` | `d93ff759470fac0ceaa1adb504a354d5482f432cfeb5dcc269cdf58e3e206fbc` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-4-spec.md` | `82db046546f3513c25fa5f5977f8837b788e21e432334b95a0110df8d4b38007` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-5-gate.md` | `99e686ce66ac72005ec1741c9e4d942521f4a32b7e4ed7c46f79a2b7abcd73fa` |
| `.gnd-planning/milestones/pyrel-derivations/notes/phase-5-spec.md` | `44f7ae423a6fee099368a2adb5fece259560c0ae665f86e2c2adf6a15be30bca` |
| `docs/reference/pyrel-derivations.md` | `0c60b45cdb647610945cbeebd397af7f0a00736c0d39e63a4e54b84b317f02a7` |
| `src/gnd/derivation_backend_process.py` | `d31e17c5d7e42d20478a4fd3de485184e3592cd26f1d35c723066c6f33f6eec7` |
| `src/gnd/derivation_backend_pyrel.py` | `8c2314539ff0c9aaaac57bfb99f525f6c88c94dd1170590923e8ef65a6c70a95` |
| `src/gnd/derivation_backend_pyrel_worker.py` | `0f53736ada28674ada57351350e4a696569e24f1addf96acf9fd211f26043df1` |
| `tests/fixtures/derivation_backends/pyrel/phase-3/dynamic-query-successor.json` | `935e0766762488d6c4aa587282dd405af851b989169f3b04adaf234294d03020` |
| `tests/fixtures/derivation_backends/pyrel/phase-4/dynamic-query-successor.json` | `a86c3adce2a5fabb2c1292c5bd9b41ea12b342da0275fd90b104f99c73718085` |
| `tests/fixtures/derivation_backends/pyrel/phase-5/dynamic-query-successor.json` | `49bdf86ec7fe6f50464bd0b55cbf689a2a94f2a6518ac4c4d5e98e9c0c08b2f4` |
| `tests/support/pyrel_application_successors.py` | `07c3d961e013f45c4a473857ee6857145b634973ef051d67bae707947bf79c7c` |
| `tests/test_pyrel_derivations.py` | `8add58b8a20db0a7f4174864583a1d30d226faebe8891f7d0c2fb7c8893ba325` |
| `tools/measure_pyrel_derivations.py` | `27991141254e0fa67800a7e7752a72ad3d9418f6d812d755b49a13341813b347` |
| `.gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md` | `7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91` |
| `src/gnd/derivation_backends.py` | `f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2` |
| `src/gnd/prepared_derivations.py` | `8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de` |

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
