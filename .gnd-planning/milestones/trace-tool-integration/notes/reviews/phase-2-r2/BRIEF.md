# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Are the twelve findings of phase-2-r1 repaired, and did a repair make a statement in docs/reference/trace-compatibility.md or notes/tool-compatibility.md false? Report a test weakness only if a realistic regression in GND would pass it.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Each excluded consumer and each gap has a pending expectation with an owner and a target test
- C2. The upgrade and rollback steps can be followed and stop a user before an unsupported tool ignores a rule

## The change under review

The work from `eddd5fc7ac0e25bfbf525d7da4132783aacbdc1f` to the working tree at `3ca56358d1fd`. Its diff is `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r2/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r2/diff.patch` | `c708eaccf6d381d378626dad300d7b0960d03c12ea97cfdba745c6cc502f8138` |
| `.gnd-planning/milestones/trace-tool-integration/002-phase-1.md` | `f4d43270cfc4afd35b81ceb8ad36de79766f7628fbed77bdbeee07d357905fcd` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py` | `1253ebb24810084606cdbc4139dfd9e67bce6c21a10d995a1c11739c0c489678` |
| `.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json` | `6964ba92602cddded64e20f1d1ef0a74779bbd98864e838068dd7cbaa9d5054e` |
| `.gnd-planning/milestones/trace-tool-integration/notes/auto-intake.md` | `fb0b45546d185201e3ab9bae131bb6a45ca08155d53f7267a9240a49881e0856` |
| `.gnd-planning/milestones/trace-tool-integration/notes/issue-drafts/diff-ignores-operations.md` | `f802bb9ca5bac3c4746f1a7d7b66a464eee7850c2e2950f2aa3b886ca5c5bba7` |
| `.gnd-planning/milestones/trace-tool-integration/notes/issue-drafts/export-pyrel-unknown-keys.md` | `5b8b8076b01d19dd969fc4fe26ce62c08e0b9921aadd9b814bec2d7aa130809a` |
| `.gnd-planning/milestones/trace-tool-integration/notes/phase-2-blind-cases.json` | `c908aefef33cfdfaa8d5785c6dd2eab214172572aeaf4f10377045f3d9788897` |
| `.gnd-planning/milestones/trace-tool-integration/notes/phase-2-gate.md` | `78e3e7d017b927ea7f2409e253dd7bf7eeba9785643464acfb2f7d6793c60947` |
| `.gnd-planning/milestones/trace-tool-integration/notes/phase-2-spec.md` | `a48accfc63e6ff8bb5705d955bb7a2ad118ba82174679ab91560d5820e524506` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r2/FINDINGS.md` | `e7b8417d547ec31aa92c5aa019b97a9b3369926257b59e276f636953fd245d87` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/BRIEF.md` | `636e269d2670b3b7d1bf47519c5e46c2e6ea642ade29ea1a4ab526f90c93a44a` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/FINDINGS.md` | `e5c5a8600457d0ca3a9e9f4d2bbfec93cc7f86de9d6a500f31b7ae61b8bf93cb` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/brief.json` | `d1957d11d602e9bba72e0137a0170824061a4c2c70c145691003e305753c8bd1` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/diff.patch` | `627d287ff47d08505dc75055b75e37ae969fc193834002ddcbd542e6f48b6c17` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/review.md` | `ad301a995ecdff42a3fb137f1313c40dde7ad0ae3eed4a05e4fa0b1433896de6` |
| `.gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/run.json` | `ca75f3b3691e4bfbfa538dc59d53407c849aa310b8b9a08626391feae85c99e9` |
| `.gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md` | `385dcfe08783355e281878694e2d53cefef683748f501b128f506ba87db6dec5` |
| `dev/components/modules/tools.md` | `cc6505602b0079da21406cfb877ccd51cd83bc09bb436eec8b22f50b20d2db45` |
| `docs/assets/trace-evidence-flow.svg` | `ee79fdfe90913062a1ef0279febfadee2791cbbd8902664143db011478cc2c44` |
| `docs/compatibility.md` | `2224f86231be342d09f289cfadaefec2f679b44690c7c5dce2735d33fe2d172c` |
| `docs/guides/data-and-transitions.md` | `34c9da4afcb6b8c042ba98a25d887f5dca9cf3a128cddc88a2f8981090612773` |
| `docs/reference/capabilities.md` | `272af3fbc0a9e95d5acb904008f51bbe202efdea120a877294d495feeee6dff8` |
| `docs/reference/formats.md` | `f791b987b6ecd8eb1ec4272b7f337d30f7b74a14289d88ce90ae2618df8132da` |
| `docs/reference/python-api.md` | `2a26ee5a22221b5b7c3ba3330104a228bf229f60cb8ddc4716ced2c637d75846` |
| `docs/reference/trace-compatibility.md` | `7dc2019ac62fdba909b3724a95065d38e17b8eac720bd11d987186b595c8f511` |
| `docs/release-notes.md` | `824c71cae958fc7ba4c2fef822f6be747464dc7c832b560f2ce7512dbf163293` |
| `tests/fixtures/trace-compatibility/consumers.json` | `847f16bcbc73fcf88f3ba43b897621f8fad90ba84b316a92e99a4a7eeeb340ee` |
| `tests/fixtures/trace-compatibility/v1/legacy-report.json` | `e179d4ff31d3225dfd35ca75bee6d4c3df9ed41a8616bcb2d25e6812401f41dc` |
| `tests/fixtures/trace-compatibility/v1/pending.json` | `ada210f85e5c3e6d075170409a1a0d1b25147ba931f535bab11fa1f729d70d8c` |
| `tests/fixtures/trace-compatibility/v1/vectors.json` | `fe4b3aa0104f1127f7bdb1d804e466756f322607e4bb55daa6ba40ef10a5c399` |
| `tests/test_documentation_tutorials.py` | `0565ed52e101a49fcc66384b68fa6a096d27aa5b20e7c6cd10d5017c3ef0e789` |
| `tests/test_trace_tool_compatibility.py` | `584b410b20005f363226ea7357ab20950024dc72cb140bee471648b878fbb6ff` |
| `tests/test_trace_vectors.py` | `dc110c6cc6306dc4b711331050b7676ad1c941fe04fed77f70020a946aa5f253` |
| `tools/run_tutorials.py` | `10c79ce0a0d5621ff818f9af5f37e5fa6259b83f163d1ac6108909bfe9731165` |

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
