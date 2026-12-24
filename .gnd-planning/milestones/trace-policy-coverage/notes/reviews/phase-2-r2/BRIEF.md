# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Second and last round. Check that the eight round 1 findings are really repaired in model.orm.json, cases.json, the two tests, the packaged example and the guide, and that the repairs broke nothing nearby. Try one more legal history against each repaired rule: a10, a11, keyed_unflown, never_seen_flown, seen_unflown_first, flown_then_transfer, and the example's check_unflown_before_cancelling. Report only defects with a concrete input and wrong result, or a false statement in the guide. No findings is a valid answer.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. New expected verdicts were committed in c2ac328a before they ran; old_behaviour.txt shows each old mistake caught.

## The change under review

The work from `e99eb108` to the working tree at `c06f0abdd6ee`. Its diff is `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r2/diff.patch` | `7017b948e3a6938926f40f7673cbbd28976ae2608bb16c7a02920988b576718a` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/build_model.py` | `544d857940b563d268fe8e9cdc085958d4e7a764472714bdb0e6ddbdc75a5f1f` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/first-run.txt` | `43758eed197eede8ae1838526e6ac38a5a2b90171caa3a134067949383507639` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observe.py` | `52dca637c6dd032d67ae5f7aac4e8efe51f2df196d8787d178c7a4f5d846c356` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json` | `63b85a95d3c5a8fbd51754cb0c7c7b9b1395b9f04e07cedb6e1ac514799e0a52` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/old_behaviour.py` | `4568ffb1b71ac2043631e2374975303c286d5117c3ca0a510ea914d4f79a2603` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/old_behaviour.txt` | `1a231b188882aee7447ec4ccfc9d9c9392b57cd76ede80eea157c971efa46ada` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/premises/helper_forms.py` | `0899ed5e6ad53784b25f3d574e0785ee906bab36ce8d0921bdf490386b218fe9` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/premises/helper_forms.txt` | `2ab727acdd63e2183e44547402febba6dc40422a0d0e84bb0543f14bee735984` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/case-ledger.csv` | `ff97dc6d4ce8c9279ed2be94cd1700655ddf9c8619083f19d0dd001833a604d9` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/phase-2-gate.md` | `fb423454384195df0df227d06a0ceb73797c96e8591779dc33461deffecd58b8` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/phase-2-spec.md` | `7ebcc89f754a8d85e19695a4efbb2bb16fd5a6c69f595d5cb2343e029cb401ad` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/policy-map.md` | `5c7450b99ce4f802aad85c8a64ee98234abe84d4e277b3a2775b4f2d5b7eb1e2` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/BRIEF.md` | `b76cbf9ec0a3ed4506731cf7d4fc21b3badfc5fc315f5414e219cbdd7c4ea939` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/FINDINGS.md` | `c0638310c74cc6a267b24113ee230f0edc2b2f7f1b2bb9132f76265cbfeaf9fc` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/brief.json` | `804f5673fe1649bd29e2d201c1801934e09b0e29cd7f9d6dcbbad430be0e2dce` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/diff.patch` | `fbf3688d56441d9b43279a0eb3a43ac0889a43734a663f946c30b7f1ba651444` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/review.md` | `8aa79190555c3f7d9eeddf571b21a70463bba493eabb2671727c7a4eeed50854` |
| `.gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/run.json` | `d19af72effd91de11551393f61ff30829ebc4461ce3dbb768d37ef22afbda84a` |
| `dev/components/modules/tools.md` | `cc6505602b0079da21406cfb877ccd51cd83bc09bb436eec8b22f50b20d2db45` |
| `docs/how-to/check-tool-call-policies.md` | `81d3aafb1544194905de871d386b5a6214697110b5da36f3c0dbd2e4dce18acf` |
| `docs/reference/capabilities.md` | `27baf9f854606678deb1ec7e5e453a56d896891a7bead7b4c17857196906b6d6` |
| `src/gnd/examples/tool_policy/allowed.pop.yaml` | `f9db2d254d1cf09021b857dc4d7e51bd1d272a6cd369883d0cf0c41cc530e337` |
| `src/gnd/examples/tool_policy/answer_unknown.pop.yaml` | `b057c04ad73eba2dd731ffb2b08569f5ae9dcf7574c44b94e1e4967aff29b808` |
| `src/gnd/examples/tool_policy/late_check.pop.yaml` | `f980eb30dec96b8cdd4de0c2cb29832c492bacea6cf42cf701416e01b238bbeb` |
| `src/gnd/examples/tool_policy/model.orm.yaml` | `928a84f36fea75f11757e901fefbcc1056c44a3f386e5aee888e587ee03762b2` |
| `src/gnd/examples/tool_policy/no_answer.pop.yaml` | `d37375c863bcdf8dfb0ad3960f9357dbd6f1487c79bf29d6cb298432c4b8e2eb` |
| `src/gnd/examples/tool_policy/other_reservation.pop.yaml` | `5795f53bd9b9bc5d654d622f599a066c24d684030c325b18b73a26c5455cb925` |
| `src/gnd/examples/tool_policy/replaced_flights.pop.yaml` | `90ea15f5772d1fccef16cd30b3b9423ea379306ce9e58813a87a70d01628b6cf` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `2e51c5f25f8499de7cd21808450bfbcac1bbdc79eea1d5f1c7143cdcf4f2e8b9` |
| `tests/fixtures/trace_policy/cases.json` | `a30a333707272926f4d8306e8f549dcef10af184be665eb9849bec504d090d74` |
| `tests/fixtures/trace_policy/model.orm.json` | `1a02e40f084cd99b9d783907210004ac18571a9b3bcc4696823ca27a9e5bb7b3` |
| `tests/test_trace_policy_baseline.py` | `65a76ec126be36c15117c0ee0049538b80a974e1e79b4f6f9b78d49f11afee6c` |
| `tests/test_trace_policy_inventory.py` | `f4e45c0fc163f54495dfde8b67f3056ce24b58068c6b0cbffa18cb91b14f7ec8` |
| `tools/run_tutorials.py` | `bc06227cb3f0a55d432218e2acd7ed372d0cf5b5fa97d767f151e87e542e53e9` |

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
