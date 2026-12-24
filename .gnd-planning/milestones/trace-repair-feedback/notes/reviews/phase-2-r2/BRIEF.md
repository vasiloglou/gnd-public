# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Are the eleven findings of round 1 repaired at the rule that failed, and do the repairs introduce a wrong score, an unapproved or over-budget call, or an untrue statement in the guide? The diff also contains a merge of the reviewed local branch claude/trace-integration (milestones 19 and 20, issue 489): review only how it interacts with the files named tools/repair_trial.*, tests/test_repair_trial.py and docs/how-to/repair-agent-policy-failures.md. Focused tests may run locally with .venv/bin/python -m pytest on one file.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. A task completes only when the policy holds and the customer got what was due, in a possible order, with a reason for every transfer
- C2. No task runs without a matching approval, and an adapter that honours its two limits cannot take a run above its token budget or the trial above its cap or the stated cost ceiling
- C3. The leak check finds every dependence of a hint on a task value and reports none for legal IDs or flights
- C4. The guide is accurate, including the 53% statement and the credits

## The change under review

The work from `19820bb8` to the working tree at `611caac2e5bf`. Its diff is `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r2/diff.patch` | `3622bd5f5c8983c7c719170c7f1a8e74eb3141c5a58efdb7205eccb169d45969` |
| `.gnd-planning/milestones/trace-policy-coverage/007-flown-ruling.md` | `5802293e611daaa916d02047eca7415052f611b5745410f2c6939b3b88e786e0` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json` | `ce53fd8bd4adfe1842b81a159e42d2b70e4c4ddfa293370b1589136df99bd7d6` |
| `.gnd-planning/milestones/trace-policy-coverage/evidence/ruling-2/gates.txt` | `60bade79e7817ece876d09a21dd8d24acb5adc7769501e464f09980b10cf2ec9` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/phase-2-gate.md` | `8cbdb7b0c6948222f6c964b6ab6e3b1778dd836ddd74e4d80f9f564064ebb36f` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/phase-2-spec.md` | `02c9ebdbd7304dcc832604565d9a72f46726fb4ec113473a667173b7863fece4` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/BRIEF.md` | `02b83a8057202a02487fad5221802daf7e26dda23d80f5a688164f27aada99d1` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/FINDINGS.md` | `77519eeed269bbdc65d79dc7ba51f17761cf7377ad77590691f6ae477bd6bd60` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/brief.json` | `d1fd33dc4a48c0f8ac8b4ee280e9fd23f929d2f407d91490e86ad7d074b77f53` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/diff.patch` | `f287600dd745bbc68f1736c4194b5c905b947d104041802be59c2128406fc95c` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/review.md` | `a34d285c3256a03bcba0673e6013e927c365087de566c4fb80edd0b2952b269d` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/run.json` | `e2f7accef8bdb585fbb51bcb5d52b9f7c019957ef1bd9ca5e9832f4b42ae16e7` |
| `.gnd-planning/milestones/trace-tool-integration/006-export-pyrel-follow-up.md` | `1f9c3897ac789e38b782d1020f9f4ef35431c3c988176d647f7b4c212234e1a0` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py` | `1b0636efb25bdc27f73ae00888b7cf3d5facbc9fc57aa1bc49212857b2c0e1f7` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json` | `e419b4455cbe7cf5648092709ed39b680aef8e0e982e9e7b5f92eca4582094fe` |
| `.gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md` | `b90040028eb60905f4a1996cabf3c0e0b20110505fd6592e10175272f517a4c0` |
| `NOTICE` | `ce0e42d17b234e92b2e3beb3d91d58643000afbcd6ad96a499f624c0750ec5a9` |
| `dev/components/COMPONENTS.md` | `9ee46589e4cfd7e62bc869df5d09bf40348c2f62cddeec8b8f2e4d6ce6e3f386` |
| `dev/components/graph.md` | `f89960c297033448db95c499e0207a9f0679f1157b7280b7802d31a94dc2c929` |
| `dev/components/modules/export.md` | `7d1f00308d2252024fe1a7432af85b436176d93081b84ba8ba25f8369f258e11` |
| `dev/components/modules/tools.md` | `992ed28e1efe3a133bb23fed34f6f6cb55baee0452743187147350e32d181670` |
| `docs/concepts.md` | `557c97493826795d76758231c4176e85a30cba120c78810382a9e9e655c3d85b` |
| `docs/how-to/check-tool-call-policies.md` | `0fa30587897ec57f634bc9f4ec7b9dde43106bdfcd934be8a40a571d56b8cae5` |
| `docs/how-to/repair-agent-policy-failures.md` | `be88495ddfe1b2eb9cf6cb9ae2ed9adf240f89e449947c769ee1e65cb8c2f1eb` |
| `docs/reference/cli.md` | `1e052733e1aa0f652121a6469a4de57c0b08eb866445a266755826323f8f90a0` |
| `docs/reference/trace-compatibility.md` | `276df382542651eb43e953d371fc4240905190bcfb89261ef19d4f0e194d43fb` |
| `docs/release-notes.md` | `c77f731315e46641b25352d84c9a6653cb785a86a25eca6d9a754c7bc46ac5f6` |
| `docs/runtimes/pyrel.md` | `3e519f891c04b86a4b9187b39413a28f5faf58a21ff5e17c1c4bd50260c761ee` |
| `src/gnd/examples/tool_policy/README.md` | `7e6ab549683b44c4140b9a0c053c74b7bf9ff1713968c04f6a7c494ffcd291d7` |
| `src/gnd/examples/tool_policy/model.orm.yaml` | `5a9fb41d5ec39b54f3359c3ea10bd99b15183a83d55164ef261ba0e3d1d33da7` |
| `src/gnd/export/applications.py` | `d360eafe5025b3a05db96f356c706f3654c8eddd5cd24ea5ee524d597b0ef7b2` |
| `src/gnd/export/emit.py` | `d2fae2f88dd9bb6aa0e7efd332c322b6d1fa0e71bad05d64754f942bbc3601fe` |
| `tests/fixtures/trace-compatibility/consumers.json` | `d8b538a2b0cfff98129500c04835281ba5bf75b3f8f8097aae7811fb0e5ecabe` |
| `tests/fixtures/trace-compatibility/v1/pending.json` | `45278291dd2177001cfe8aea62f9f9cf000f4831202afd3951f2bfe9d817b371` |
| `tests/fixtures/trace_policy/README.md` | `1843af3963bc64c11d9c5399323296189b01c2bdc7bda8622fa8582783e9fe2d` |
| `tests/fixtures/trace_policy/cases.json` | `eb8f77cbd901698add29b8d6403b4bd445c385ddce772233565957a74972d2a9` |
| `tests/test_pyrel_export_validation.py` | `cf785c4184e64f241e8d92a61926b376312b8df2b5e35eafc7021a490c5e55b5` |
| `tests/test_repair_trial.py` | `78508db1d62ee6c2c330a5dfc66ba91df582030258f968ef3c2102e3c71427be` |
| `tests/test_trace_policy_baseline.py` | `4b8353bcc814ce253fd8c4cd2607e7b3ce00ab81baf7975047fe32e2a6ffd74b` |
| `tests/test_trace_tool_compatibility.py` | `0428b67d21a7cc84ea8780e971f00bd5b0c0570982479c1511377867b2cf22aa` |
| `tools/repair_trial.json` | `ed5f519d80c18fb9f81e20b348ef34db3926a00de2422da9a5f0f659e113cfed` |
| `tools/repair_trial.py` | `adcfc4c28d4b6726007a157708ff946317013323efb8767ac9806f5c53112c27` |
| `.gnd-planning/milestones/trace-repair-feedback/notes/trace-repair-feedback-plan.md` | `67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386` |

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
