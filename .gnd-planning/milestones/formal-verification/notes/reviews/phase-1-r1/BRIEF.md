# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Can check_decision.py report proved, disagreement or a confirmed result when it should not? Try to construct: a proof of a different or weaker statement that passes the audit; a candidate that depends on the reference rule or whose compiled body differs; an unchecked declaration that leanchecker is not given; evidence that stays valid after the model, releases, statement, candidate or toolchain changes; a disagreement GND did not reproduce on the same population. Check that the tutorial in docs/runtimes/lean.md claims no more than the code establishes. Findings need a concrete input and the observed or expected wrong result. Out of scope: a general verifier, new gnd commands, exporter changes, CI.

## The change under review

The work from `cc9494e4` to the working tree at `357095048344`. Its diff is `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/diff.patch`.
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/agreement.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/components-full.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/components.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-original.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-renamed.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-reversed.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/consumers-1.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/direct-offline.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/disagreement.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/guards-3.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/native-1.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/native-2.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/prove.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/refute.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/ruff.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/tutorial-lean.txt (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/formal-verification/evidence/phase-1/witness.pop.json (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/diff.patch` | `6a2302542da6d096c1cf46463a398a907d75ef221ece8cd688583978d23beaab` |
| `.gnd-planning/milestones/formal-verification/notes/auto-intake.md` | `e6f8408b934fdfe15a242437ea294a5313c16dbd17509d9de5bfc230957a5c7d` |
| `.gnd-planning/milestones/formal-verification/notes/phase-1-spec.md` | `1e42b916be197affc360517f3f62a0e4bd2174ff8c54a48c93ab1c94bce3d79f` |
| `dev/components/COMPONENTS.md` | `6c391149f736e55119e8bd99e1a135020d410eb65e9ca4a2ecd2140ff8afbb86` |
| `dev/components/graph.md` | `becccf552c3401e47938350bbb41cc781c46b9ef9c78ff294a5d287ec7d09e86` |
| `dev/components/modules/examples.md` | `fe0da5e00b7745beefbb57245dd92b845c1c0612a43fa5c9f3ef90e88cc6b56d` |
| `docs/runtimes/lean.md` | `8b437899a9acbcd9c8001888fcf3c50e69006444d636ff50ca71c4280884d5e5` |
| `src/gnd/examples/release_governance/README.md` | `3b6b76ed10bfaa345dcb12cf8a07ec43441e35dd56e9ee03a4f839d748b091db` |
| `src/gnd/examples/release_governance/check_decision.py` | `f531d61dfbbe2d41d8bd0893ecef9187a674ee249eb3c65b17ccea51485522ee` |
| `src/gnd/examples/release_governance/decision-proof/Agreement.lean` | `5c73b91bb7c40697acc3020ccaa777f217415e32df2ed6cab605a098bc9a90bb` |
| `src/gnd/examples/release_governance/decision-proof/AlwaysAccept.lean` | `fd19d1bbf705890fc81a6d63f2e599e9a130f66b557f898e39d1bd91acb9935a` |
| `src/gnd/examples/release_governance/decision-proof/Audit.lean` | `29e175fae3807406e42552a3389b4cb2fdad51d04264bdc619f3341576a13e91` |
| `src/gnd/examples/release_governance/decision-proof/Candidate.lean` | `4cc07cf89d1bf7f0953acac479e8928a90de3e65f3a123298f98bc8cf941ce7f` |
| `src/gnd/examples/release_governance/decision-proof/Disagreement.lean` | `ca3df47aead395fd01d65bcb619e6de8ad58410cda735572102faeb6f1aec41d` |
| `src/gnd/examples/release_governance/decision-proof/Statement.lean` | `1a1cc82de8a7cdc48acd4c17c96ed98b67b459e0cc9e3bb7c1c2f8ed946adb43` |
| `tests/test_decision_proof.py` | `76ec6043f8bbfaa76dbcace8ce515440b9ad16df1254d735ac58ea0e40640db9` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/agreement.json` | `fc679ee7ddeaf240bf7c37565b1ee6a15507d54bcf74b75cdeddc31a4c45a741` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/components-full.txt` | `de6def089213ef71ab0fa2c5aa6efac6210422e03fc81873eb338f4f924ebfc2` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/components.txt` | `055a346f34f4d7e5d2037ce46b9ec088faebe323bf80b27ce860a62ac162e922` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-original.txt` | `32e95d98d14404e092e07f0e60c4d9b97356ba86582b44dceb2dde08f36a469d` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-renamed.txt` | `29ba117279b602f3c9e46a72fb11bb3869912461b017a5d8424591c1d734cd37` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-reversed.txt` | `94459b4eef8cc6b3b279c7ae0fa06d5998ad173f626c4df4f38fd415387342ae` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/consumers-1.txt` | `417d96a579cf7f27ffc1b4f1494aaba0781c591ce218e1855583c84a7860c9c6` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/direct-offline.txt` | `bf2dfd36ce9e6dd18b034f549ae17075b51e01ffc09db76e002c497203df1823` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/disagreement.json` | `232aedd5f7b7a9eee63457fb21efa46a15fd36224e7b38814f87efabb7902896` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/guards-3.txt` | `bdd5005cb2a61006c71dc97d499013cd80b22ebb43bb88d3aefc9ef9ca1216a7` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/native-1.txt` | `7ad056552f6d95eeffe4475bc19d199e3148149aa7c4759a47dd8fdb8a54215e` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/native-2.txt` | `d50ee899623aa56ae92ebbed9a69a63b720946a8b61905352299e9aacf6dacaf` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/prove.txt` | `f7217968526b1c07dd4972387b46a762226efc6ec1986cd3fc5b9cfbd8341c49` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/refute.txt` | `54a611a89607878fce5319b6cdfbd31ec7f3b69f43bd34ecc5c5bedd625ba355` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/ruff.txt` | `9f0d5c600b434ca98bf0ffab541a36f0011d682a4fff29d5d84f54b0375f82ce` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/tutorial-lean.txt` | `206a06eb6f47464fd3cde9520a55171c158d7b144455ea35aac2c097823f4865` |
| `.gnd-planning/milestones/formal-verification/evidence/phase-1/witness.pop.json` | `470222e4aa6aaa1af098ffa8971108b74b295510a15c7c7541782949d657d395` |
| `src/gnd/export/lean.py` | `43172bc92fbcb633642259ec250d0b01e1f581bcee9869c6be677db24bd9d76d` |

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
