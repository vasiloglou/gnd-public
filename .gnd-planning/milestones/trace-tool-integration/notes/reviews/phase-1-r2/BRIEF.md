# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Are the ten findings of round 1 repaired, and did a repair introduce a false statement or a check that cannot fail? Report only defects that make a row of notes/tool-compatibility.md wrong or untested.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Every sample in evidence/phase-1/samples.json agrees with consumers.json
- C2. The extract and codegen rows describe what those commands write
- C3. Rows that were not run say so

## The change under review

The work from `76333aca1668fd0866dfd89ab4e122a1d8dfc4b4` to the working tree at `02fce5f7dcb5`. Its diff is `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r2/diff.patch` | `70d49f14b243388e4331c00f54329d57964d087b8c7fb5d2f691af4f3bdce5b4` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py` | `fe10e82ab0ff32c110e80a1e602dc0f64079008f206a1cc84663b602f27ac2f3` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json` | `11bfda96cf71bae1009779fc90e224d9e2a5c79723dd0f7f19c882b941a6fcb6` |
| `.gnd-planning/milestones/trace-tool-integration/notes/auto-intake.md` | `2f53dd44e0b74a41f773026341f54e7cee2c28aa886d5a5d729f7e67c78979fa` |
| `.gnd-planning/milestones/trace-tool-integration/notes/phase-2-spec.md` | `da606d92d73ace255cdbdd018693c7cf241e13c4db5896e3e3d8e2fd5eaf211d` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/BRIEF.md` | `b5c2c8c065e7c5f2af113dcef51672822f46fefb64e03bf8e22965b526697763` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/FINDINGS.md` | `a906d227fc05234521f0deea309fa2ca56da4b03985e7e015825bb35a30e9744` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/brief.json` | `63e79ef0eabea47933d518582408b38f772cfa028c2d7a3cfc113bc58725cb71` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/diff.patch` | `84cee14fcbe08c1eeb9335a8a2d8fa0009d1dabca36f6797a2332640fe41222e` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/review.md` | `3427c05fd6154b2b5e15617d8d7015885e478b790630976acb561ab9155d4c30` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/run.json` | `e11da7b4463dfbee5add78a19951650ccc90a2954a90ea731450adce2f13ac99` |
| `.gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md` | `74ac619aa8c9f961bf120454319d51eaa94df5670ef6d1af207deb16f4b008ce` |
| `tests/fixtures/trace-compatibility/consumers.json` | `cedf6ae5db07c29219ee142c975b434231a23d485a3e5d9db0c8bcb90df12d20` |
| `tests/test_trace_tool_compatibility.py` | `5b5b8c684225dc1b63e98e36f97e55c6006a7266b3729eff738f5c729eab5ff4` |
| `.gnd-planning/milestones/trace-tool-integration/notes/phase-1-spec.md` | `17b218ede2ac2c14e98fcf3bdc109556745d8a6884a60849701d5f833ca3f45c` |

Earlier patches are listed by hash only. Read the current diff and prior findings.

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
