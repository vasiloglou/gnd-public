# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Is every decision in notes/tool-compatibility.md supported by the run or the code it cites, and can each test fail if the behaviour it describes changes?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Every consumer row has an owner, version, negative case and two decisions, and no row rests on a shared parser alone
- C2. Rows marked silent really say nothing about operations, and gnd export pyrel really accepts both unknown-rule models
- C3. The loader census is complete and its exclusions are stated honestly
- C4. The step finding, receipt, session replay and coverage claims match the source

## The change under review

The work from `76333aca1668fd0866dfd89ab4e122a1d8dfc4b4` to the working tree at `0255a2c0e478`. Its diff is `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/diff.patch` | `84cee14fcbe08c1eeb9335a8a2d8fa0009d1dabca36f6797a2332640fe41222e` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json` | `59bc57c659a74a8b01822da2c4cf9323eb8c3e032e10b0a1ec0b14a0b8a7fc08` |
| `.gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md` | `706a50adfa50b89ee7f64b9b374dc88fd2721a40dab32d01df48873cf3f5210e` |
| `tests/fixtures/trace-compatibility/consumers.json` | `72439915aa337bc22cafee46563bdaf9985ea21553a5e52bbc5f8c1d70aef5d3` |
| `tests/test_trace_tool_compatibility.py` | `05c261806de5780b5d8f0899453e7a8dbe5cca6a75890cd60e6a82face03fba8` |
| `.gnd-planning/milestones/trace-tool-integration/notes/phase-1-spec.md` | `17b218ede2ac2c14e98fcf3bdc109556745d8a6884a60849701d5f833ca3f45c` |
| `.gnd-planning/milestones/trace-tool-integration/notes/trace-tool-integration-plan.md` | `cf598444909ec491f94ff4748024e4cd072e78965bbe925849c7e8b3d3c37a50` |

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
