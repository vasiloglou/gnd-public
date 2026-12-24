# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can any call run without an allow that the plan's decision table supports, run twice, or go unrecorded? Part 1a has no real checker, so judge the mechanics and the reading of reports against contract r4. No reviewer has read plan r6 and spec r6: do their repairs answer the findings of the first plan review? Build one legal session that the scenario file lacks and run it.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Without the test double, Gate.open refuses every session and no tool runs
- C2. One permit starts its tool at most once, across threads, processes and crashes
- C3. A report that is incomplete or unknown never leads to allow

## The change under review

The work from `884fe7ae` to the working tree at `e5b826b5d5fd`. Its diff is `.gnd-planning/milestones/runtime-monitor/notes/reviews/phase-1a-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/runtime-monitor/notes/reviews/phase-1a-r1/diff.patch` | `9ca03e11aac75edd9d389226bb403b11cd1a167cce19acc15294b2dc9e6acda9` |
| `dev/components/COMPONENTS.md` | `525d5132efd85407e06d742c822b33749b64baa2af2c2fbdb3a4831cc4e9a653` |
| `dev/components/graph.md` | `be1de3eeff07e652847b27c3e43dde1a5cf4dfd6fc5b74480af8f4eaf94a4add` |
| `dev/components/modules/_root.md` | `e4b348c32e1127136ef02b3bc693ee0c076c3bc6bde6bc1f478076cefb1bd468` |
| `src/gnd/gate.py` | `1a4fa0c43f84787359f53b08110177e2832e43b9b5762dfbc5d4a1d7283a6ae3` |
| `tests/fixtures/runtime_gate/dynamic-query-successor.json` | `8991ed94824b7ce748a075298840c25f675e26208d40b0d258d50ac0d990d34b` |
| `tests/gate_double.py` | `704bafd72aa19a1c9e0142522a4524a881692c489cfed12b4620dda332e51641` |
| `tests/gate_scenarios.py` | `2bd17a42ff7dae004cfc8d23c086e0bb0f31208a4f8a58975968a67d82420fbe` |
| `tests/support/pyrel_application_successors.py` | `9a55a760f4b22f0f69c49a46fe6da4e58eb2a9c0df5222588922e2a02d6ee235` |
| `tests/test_gate_journal.py` | `5538140c7bb56ad2b366c6f657660e650ae1e663af71f92dd306d5828d5e20d6` |
| `tools/gnd_layers.json` | `0d196928896ebbe01980f4a238135d6541310ceddb33e6591c814a5c60f84118` |
| `.gnd-planning/milestones/runtime-monitor/notes/phase-1-spec.md` | `26d4e03f6f130fdd856e0104cbb74b778f532d0cb1500b17fe37ed046ee7b604` |
| `.gnd-planning/milestones/runtime-monitor/notes/runtime-monitor-plan.md` | `d565ff5699a65fe3685108448e5bcedd07bcbcddd7492a70e6f6dbcf3fc27f01` |
| `.gnd-planning/milestones/runtime-monitor/notes/inputs/trace-interface-r4.md` | `70ebba83f1a35c24432803107abef6de7868903c7fbe97afb82759a8bc7fe1df` |
| `.gnd-planning/milestones/runtime-monitor/notes/reviews/plan-r1/FINDINGS.md` | `353bac0c9ff51273890b383024b22f1f5cf9b1ed29aca30533a7f074bc7081d9` |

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

Form your initial opinion independently. Compare the diff with its approved baseline.
For each material new or changed decision, check the following evidence.

- GND-first. Name the decision owner and guarded rule for each changed public outcome.
  Trace facts to sources. Unless Legacy applies, compare the diff with the declarations
  even when checks are clean. Challenge a procedural claim. Flag an undeclared policy or
  ignored verdict with an input and consumer. For an external predicate, inspect the unsupported
  capability, input and result contracts, unavailable case, scoped ruling and regression.
- MVP-first. Identify the first real input, public action, expected output and checkpoint.
  Challenge each prerequisite with an omission result or a scoped constraint.
- Structured inputs. Follow the existing reader from source bytes to typed values
  and check each consumer for a second parse of rendered output.
- General repairs. State the failed invariant. Reproduce the original case, then vary
  a legal input with the model fixed. For a modeled decision, try a changed model
  with the original input fixed. Show which public result changes in each challenge.
- Reuse first. Name the existing component, the search or implementation evidence,
  and what the change reuses, adapts or adds.
- Executable evidence. Record independent expected and observed public outcomes for
  the allowed case, refusal and bypass control. Report missing proof, a second decision
  owner or a reproduced failure against the affected change in the existing ledger.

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
