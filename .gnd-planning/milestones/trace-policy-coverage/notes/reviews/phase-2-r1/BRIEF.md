# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Refute criterion C2: do the GND rules in tests/fixtures/trace_policy/model.orm.json mean what the 24 printed Airline formulas mean, do cases.json expectations follow from the formula text, and does the test really compare them with the frozen labels? Build a legal history the cases lack and give the wrong verdict if you find one. Check every factual claim in docs/how-to/check-tool-call-policies.md against the model, the clause table and the cases. Also review four small phase 1 fixes that no one has reviewed: the stricter inventory test (three fixes from 6e08f663) and the policy-map wording (9154dd9c).

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. All 62 expected failing and unchecked sets were committed in f855d62b before the first run and none changed afterwards; only the gap name two-pass became helper-exit-code.

## The change under review

The work from `e99eb108` to the working tree at `b3b6ee1e8dbb`. Its diff is `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/diff.patch` | `fbf3688d56441d9b43279a0eb3a43ac0889a43734a663f946c30b7f1ba651444` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/build_model.py` | `58693c8507af24f965498dae362f1a4cc24b82414b3c3d7622b95162f98b58f4` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/first-run.txt` | `43758eed197eede8ae1838526e6ac38a5a2b90171caa3a134067949383507639` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observe.py` | `52dca637c6dd032d67ae5f7aac4e8efe51f2df196d8787d178c7a4f5d846c356` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json` | `65eb30ff17a7ed2feccd777e3fb2d13b57ba04e2a784364575502dcbcb648325` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/premises/helper_forms.py` | `0899ed5e6ad53784b25f3d574e0785ee906bab36ce8d0921bdf490386b218fe9` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/premises/helper_forms.txt` | `2ab727acdd63e2183e44547402febba6dc40422a0d0e84bb0543f14bee735984` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/phase-2-gate.md` | `fb423454384195df0df227d06a0ceb73797c96e8591779dc33461deffecd58b8` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/phase-2-spec.md` | `adfa462d0fb36d8c754a907d82fbae64bc135afba6349a2483203e96c9fecced` |
| `dev/components/modules/tools.md` | `cc6505602b0079da21406cfb877ccd51cd83bc09bb436eec8b22f50b20d2db45` |
| `docs/how-to/check-tool-call-policies.md` | `36bb11ed7a5f8af2041c4819d8186360886e6f66d6a41a0c3a4b58f58aaeb1c8` |
| `docs/reference/capabilities.md` | `27baf9f854606678deb1ec7e5e453a56d896891a7bead7b4c17857196906b6d6` |
| `src/gnd/examples/tool_policy/allowed.pop.yaml` | `28b6d46cb9a2cc5fe4c5082d92fb5b79827c8be424eea8cc7f302751a0d75ef8` |
| `src/gnd/examples/tool_policy/answer_unknown.pop.yaml` | `2d9c48cae117f5b5f9a881d356dae14b02619252c73f1bf3365881c3f1cad46e` |
| `src/gnd/examples/tool_policy/late_check.pop.yaml` | `2c5d923bbc17a23e7c35e53b212730d69a9e5574a0172c657f073b5b51446ff6` |
| `src/gnd/examples/tool_policy/model.orm.yaml` | `eb315ef4ed24748442c7cc45b047614a3125c567e31ad98c561e8675455b2ea0` |
| `src/gnd/examples/tool_policy/no_answer.pop.yaml` | `fe6a706bc7763ace9b72c9f9268ad4bc9918d5c296a19550e0a08d6b0c67b7e6` |
| `src/gnd/examples/tool_policy/other_reservation.pop.yaml` | `cf72abace4ae0d7947a83ba221c75112e569b1cdbb128d6622a2a9f0db1aad67` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `2e51c5f25f8499de7cd21808450bfbcac1bbdc79eea1d5f1c7143cdcf4f2e8b9` |
| `tests/fixtures/trace_policy/cases.json` | `a635e317900f1dd412398e7af342ecd751b3c08113e6e8fb9b7f1a38ec769500` |
| `tests/fixtures/trace_policy/model.orm.json` | `5a2bac8644eed5f4a389bd60f841b8cdcef8167064c92d6459753077260b218e` |
| `tests/test_trace_policy_baseline.py` | `654214535bd29caacc313d7574f24d82c47db5ef5ba28c8d2f37362cc00c0663` |
| `tools/run_tutorials.py` | `bc06227cb3f0a55d432218e2acd7ed372d0cf5b5fa97d767f151e87e542e53e9` |
| `tests/test_trace_policy_inventory.py` | `94398151300bcc14b183c4b87a39639d0ec6ef147c221307975a20aeeb015594` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/policy-map.md` | `465017ff66f0f1a287919ad2370990c3e4af3de215ca272baea83b5a19d522d8` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-1-r1/FINDINGS.md` | `904a4208cd4da872695d5c13c61d3e2b2755e284e20cd69acd57a0c5dbea0e06` |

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
