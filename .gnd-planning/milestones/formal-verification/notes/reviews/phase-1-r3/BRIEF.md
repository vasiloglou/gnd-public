# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the repairs in this diff close round 1's F1 to F8, and did any repair introduce a new way for check_decision.py to report proved, disagreement or a confirmed result wrongly? Report only findings with a concrete input and a wrong result, blocking ones first. Known and accepted limits: attribute [local csimp] leaves no entry; the build folder check is not a sandbox against hostile code. Do not use SSH or run test suites; gates run separately. Out of scope: a general verifier, exporter changes, CI.

## The change under review

The work from `58e694e1` to the working tree at `10cdc468c28f`. Its diff is `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r3/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r3/diff.patch` | `88e884776b87805d7e41987a048428c7b2620f97fd92cadcd0ece31d7af128fb` |
| `.gnd-planning/milestones/formal-verification/notes/auto-intake.md` | `e6f8408b934fdfe15a242437ea294a5313c16dbd17509d9de5bfc230957a5c7d` |
| `.gnd-planning/milestones/formal-verification/notes/phase-1-spec.md` | `534fb268323063b9866c6d99c2c61bfadadd547e5803469223ee2bf37273822b` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/BRIEF.md` | `f7fef76c8bf8a804829dfc9ecff701c11e6f674a0611a80999fb5872cf43616a` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/FINDINGS.md` | `6122b1091f0f8fc0f7c9ddc7931ad5013a220afb47f9da3b25e14c15d7f1b3e2` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/brief.json` | `60136bea5cecd30ba3924b5c98179e2585d365ef92ffc5a620cadc152d08d057` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/diff.patch` | `6a2302542da6d096c1cf46463a398a907d75ef221ece8cd688583978d23beaab` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/review.md` | `18b0cf1d607d4aa6f602d4ab757c6a1f7bd61e09409f278eec65888844393c08` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/run.json` | `483a16fdf4b4c07db21da52e995aa735f5525bfce0bc115b7e28f61d33f7d552` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/BRIEF.md` | `6a40076b176cfb5efe1cecbb5e8484d4517aa39f6cf0f361638aada36e2feba2` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/FINDINGS.md` | `01567f398f9239b3dfdb5f27f1e085ede85d02741e28244e64534d52348e636a` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/brief.json` | `263d3c37cefa64eb284585e5ac2b3df016501d3013a90c0e7486b4269de1dab9` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/diff.patch` | `e9208c3553fb17cdd38f5ac8712fe1588722119d04d32626c67264a50736fd42` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/review.md` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/run.json` | `006bcad7972292c0cc80c33fdec12f29802ce0763e5938ca3c858b2f40914226` |
| `dev/components/COMPONENTS.md` | `d8efa818ed956e5acf2c23e1e72b8f595c473c09f3a389aa60aa42d9245434ac` |
| `dev/components/modules/examples.md` | `ce6715dc55c7e16feaebec808d6a0eac64ad6497bc44890be4e83d55fdb1ac46` |
| `docs/runtimes/lean.md` | `5667eeac2abf1bb8275180fd28cd555954d4a0f4dad15b41b9afd00da1dde214` |
| `src/gnd/examples/release_governance/README.md` | `41e45468009a0e2661ae410f44de3574c30edb9ad9a4ab0a3c58e19159db8163` |
| `src/gnd/examples/release_governance/check_decision.py` | `b02da4d09acedafc2b87938bec052f787bee3e68107fddceaa82c3a2d04bc73c` |
| `src/gnd/examples/release_governance/decision-proof/Audit.lean` | `87bf5c6dca87268a2f64461934d7f7efb13e7a4dd62a2015676bb10566be1ee4` |
| `src/gnd/examples/release_governance/decision-proof/README.md` | `a0b0d9f4ad933f47b1baea514c9837af4988dac9faa15d5d5258a5a9f8b8f1a0` |
| `tests/test_decision_proof.py` | `60006c81b2bd8759b922cb67bd83d8ffa880e2eb87706c6c172d08e9f1d00bd0` |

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
