# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

This is an ordinary correctness review of a data validation library: it checks JSON logs of business operations against business rules. Phase 2 adds the evaluator for rules over several calls (src/gnd/trace_rules.py). Its meaning is defined in sections 3 to 5 of notes/trace-interface.md (contract r7); notes/phase-2-spec.md has the rulings D1 to D6. Read the contract first and form your own view of what each rule should answer. Then write new logs and rules that the tests lack, run them, and compare. Look hardest at: (1) a pass or fail that some history allowed by the log contradicts; (2) which reason, cause, evidence and missing entries are named; (3) facts matched by some of their roles, several atoms, several calls that end the evidence, and one call that plays two parts of a rule; (4) equality of values: numbers written as 1 and 1.0, Boolean and number, dates, decimals, text; (5) preview, record, check_trace, api.transition and the command giving the same answer; (6) long logs and a small max_work; (7) whether tests/support/trace_worlds.py, the second evaluator of the tests, reads the contract correctly and does not share a mistake with the first; (8) whether the sentences of gnd validate --trace say exactly what the rule means. The reference documentation for users is phase 3 and not part of this review.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. A pass holds in every history that the log allows and a fail in none
- C2. unchecked is exact when calls come one after another; otherwise it can be cautious only under ruling D6
- C3. preview of a call gives the requires-earlier findings that this call gets in every longer log
- C4. Every trace rule appears exactly once for every call, in findings, pending or not_applicable
- C5. A small max_work gives unchecked with trace:work-limit and never a different verdict
- C6. No trace message, finding or text line repeats an argument or a result value
- C7. A refused event leaves a TraceSession unchanged, and check_trace changes no input
- C8. Schema 1 walks and call logs without trace rules give the same bytes as at commit 97c543ac

## The change under review

The work from `97c543ac` to the working tree at `3511a99431fb`. Its diff is `.gnd-planning/milestones/trace-audit/notes/reviews/phase-2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-2-r1/diff.patch` | `83fce91ecc7a904062898145ed3f2e923cdd626a09f580d9e7c31ff6c39ca789` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-2/dynamic-query-successor.json` | `4e8e4a67c61ae26076463f4d80e1e8ffd18daff15d7706938f6a404523a05d6c` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-2/source-successors.json` | `76126efbe76f98649524958210b06a724950efe2cd9c91fb2c55ef76bf697ad3` |
| `dev/components/COMPONENTS.md` | `081e7a646be1c632527f4cac44a815dad13c01a7a55cb3d352c036b262daa203` |
| `dev/components/graph.md` | `f52c111bcd4ec9abb17df4d017a55ec197eccf014772c376e81ca00c3c864965` |
| `dev/components/modules/_root.md` | `f9daa354fc1c6ba452bf8f756af7a418204efd51c657220934a7cc0912cea712` |
| `dev/components/modules/model.md` | `3526f6af1eb31bcf9cae96225493e051b7de6309ad64bccc806492e575eb46b6` |
| `src/gnd/model/_trace.py` | `7ed84d911bd36c757fa5076415fa2740a778e03e5e7952d42b5ea73ae8b5882b` |
| `src/gnd/output.py` | `9b4e5e999025c588f0efb7509b2cd87f96b423be530a5f0d42ea00a24df52acb` |
| `src/gnd/trace.py` | `94e5068c782f6350b782f99a3e5701cb3b08a0458d5e089e48976fbff4183f4f` |
| `src/gnd/trace_log.py` | `828106973925c2e30580521defd64ddd1cc15391301cfd1d92224ff8296cbe54` |
| `src/gnd/trace_rules.py` | `d07cd32343b5d2e4c24fe64d4f5be0927755d58b726c89141ccb6ca9e68a5c79` |
| `src/gnd/trace_service.py` | `0d560c89d31bb9f44c699c3cec6c76b4992b58bd866d05d7ea93d11b2118d8f0` |
| `tests/fixtures/trace-compatibility/v1/vectors.json` | `58e173a108fb7b14fca61c80ff5a39dd5c2db825448a50ee881a0c28b0d62d17` |
| `tests/support/pyrel_application_successors.py` | `f5e8ff0dc8264f7ffe601f42dd6b3b4ccd68ff154b37be7446ed692dc4dea5b6` |
| `tests/support/rf9_ci_sources.py` | `e340c31a10dbf4d025ef46c8609eda7b16ac63727ef20e0ddd590172828eec02` |
| `tests/support/trace_worlds.py` | `5582ba3af96b9dedcb2199ac634d99f47444c21b3a9f19898e850242889f6e81` |
| `tests/test_rf1_semantic_pins.py` | `53850cc5ae4f2728727910fd58d1b1939e1250d39c61f460361b808edb984930` |
| `tests/test_trace_audit.py` | `324193f287d2397718c0022af8baf217ca21d26905e870994cb20033cf07f6d8` |
| `tests/test_trace_rules.py` | `d0b798d0bff78df1083bcdbfaa33b9d33097688969a4fa102b46ddaacf59eb4a` |
| `tests/test_trace_vectors.py` | `4497c35d88674501d4097dde53186bcd6203194658685ea56a18b970c81dcfbb` |
| `tools/gnd_layers.json` | `c0217540d3a455e1eb952930e3d019a630d908e1e8e62869b085e1b96c646337` |
| `.gnd-planning/milestones/trace-audit/notes/trace-interface.md` | `6c69d7e168f4fdbb621bbb75e97447a7410fbe0549fc97ea4b43a7ec3770680e` |
| `.gnd-planning/milestones/trace-audit/notes/phase-2-spec.md` | `0f48dfc1f853a466d99d0470cf1027e3bf881a4af0d87a43b33dc176a154a0f7` |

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
