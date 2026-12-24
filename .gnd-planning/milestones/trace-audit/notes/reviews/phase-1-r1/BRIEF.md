# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Read notes/trace-interface.md (the contract; sections 1, 2 and 4 and the State checks part of section 3 are implemented here, trace rules themselves are not) and review the implementation. No reviewer has read these contract parts, so judge the design as well as the code: (1) state checks stop while a write is unsettled and resume when it is settled, also when it settles as failed; (2) start_state per call against state.complete for the whole log, and the choice of state.about; (3) read-only operations with effects: []; (4) load_trace_population and the private Model inside TraceModel; (5) the lines marked r4 under Changes. For each of the first three, write your own legal log over your own small model, not one from tests/fixtures/trace-audit, state the expected report from the contract before you run it, then run gnd check --pre --steps and compare. Try to make a version 7 model or a call log give exit 0 where the contract says 1, 3 or 4. The phase 2 files (notes/phase-2-spec.md, rule-cases.json, rule-labels.json) are an answer key for later work and out of scope.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. No reader other than validate, check and gnd.trace accepts a version 7 model, and none drops a rule or a result field silently
- C2. Schema 1 walks over models of version 1 to 6 give the same bytes as at commit 556b13c3
- C3. Any JSON value given as a log ends in exit 3 or a judged report, never in exit 70 or a traceback
- C4. No argument or result value of a log appears in a trace message, in issues or in the trace block
- C5. Every prefix of an accepted log is accepted, and start_state and step of a call do not change when the log grows
- C6. The answer key in tests/fixtures/trace-audit was committed before the reader (8740e552); one label was corrected later and the correction is right

## The change under review

The work from `556b13c3` to the working tree at `8477e9f716e6`. Its diff is `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/diff.patch` | `8f8b1e09907dcbefb3c32bf972ab3d09886d2f951678d545a1538da05a3c906e` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/dynamic-query-successor.json` | `e966ade92ed712b78d661d429fb4e926626262633657374eee7e76c8361e0ec1` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/raw-view-successors.json` | `40695023ec4b893e50064aa29942480f442aa655302810d70386ed12257510e5` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/source-successors.json` | `f5412b395753da37d71d9e2dfde649104d3dc2aebe8196e903f19bef514a36a4` |
| `.gnd-planning/milestones/trace-audit/notes/phase-1-gate.md` | `6922fa6a767be626caf32b57dc40d958f2ebef8da63322d9fec6667c2aee9946` |
| `.gnd-planning/milestones/trace-audit/notes/phase-2-spec.md` | `0f48dfc1f853a466d99d0470cf1027e3bf881a4af0d87a43b33dc176a154a0f7` |
| `.gnd-planning/milestones/trace-audit/notes/trace-interface.md` | `45d6174d75cf29e1a929097b55436b80194441c945aa71f4d66809c6704007ba` |
| `dev/components/COMPONENTS.md` | `bada5285cfb7718b063ae43c824ad295f993a728a4d78960e4f15ea17992da0f` |
| `dev/components/graph.md` | `30bae937bf37e157446d0af8e12c959af6bc5b2a43deed9e58caa6d051568ccc` |
| `dev/components/modules/_root.md` | `329af81ee03d8d46fed473d52c12721e492cb7cecb8a325c2db9534761a51711` |
| `dev/components/modules/commands.md` | `8b4e1fd32e58ce3f13c4b21e441aa46578c96a0716a84de53ef2987abaf1ba85` |
| `dev/components/modules/conformance.md` | `24e34dcce41d633de3ce7b1d2bb0da2ba0e68d09d0ad58c99ff7cd899ec48795` |
| `dev/components/modules/export.md` | `b68309907ebb15dce94a40a6f1e65f188c1e5edf68be1d565cb47d1532729fab` |
| `dev/components/modules/model.md` | `33e471673330169cd5d1c85052c3ab03ca534feb230e767426495ef7034dbf2f` |
| `dev/components/modules/witness.md` | `56d849d58516ffed572f5e4c6eedb5c7e0682f461202e9beaf48f95af2e08996` |
| `src/gnd/acceptance.py` | `6a4ba59ce14c062d77146ae173a21800aa2b5f5219e2919aaa75194f87001bf9` |
| `src/gnd/api.py` | `6d8c8f50d2f4c1857929196b70f50c1671f73b4d1a665feb66838ed55a84a58a` |
| `src/gnd/checking_service.py` | `b9eee4251ab47883ef126a2cf54aaacc0790cbf7a5d2bd8808d6ed3dcb847a55` |
| `src/gnd/commands/checking.py` | `7e7b90e65f2d1665ed955198fe91555cf617b490c1e47c0012806850f1cbbaab` |
| `src/gnd/conformance/service.py` | `3ffa601014bbc0232c9887564a1d5391aed07d8df80d78a58857a47b5023babe` |
| `src/gnd/disclosure.py` | `2b1a5db07ed2a309a014d62c4b4628a54a588ffcab51ef1d3b4e304be45a069c` |
| `src/gnd/errors.py` | `557e1359c622ff6e90f9cd946aae6416a97313d7a0606868a1b2ecc484264388` |
| `src/gnd/export/include_roots.py` | `3154c0cbec1cb8e510c6a6f009e1f3a19f528de1680887b883762c7ea706a1ab` |
| `src/gnd/model/__init__.py` | `023e3c903b2e0923a644406f6a1c567c8f43e7dbad4c8c105ccf4497fd7174cf` |
| `src/gnd/model/_includes.py` | `724a69256005da0f877b1d726ca0a278b21867582a8bb2a55e2dcee10ae4f44a` |
| `src/gnd/model/_trace.py` | `d9c7288f7deaa9b175f3c38a65451a52a2358953e3518b958a4837f5b150fedf` |
| `src/gnd/output.py` | `c9521a7d649f139aa93589e6c570f61774645a3a52f2bd193269a261e25bdb3f` |
| `src/gnd/questionrules.py` | `993d9a806cf9f04d161590f787447ea7da5e5a54bca904182479623600ea528f` |
| `src/gnd/report.schema.json` | `b583afdb91071670a8917b88b9498affd08de7b512c92c6c5b24d685ec113e4c` |
| `src/gnd/schema/call-log.schema.json` | `e073db15c8e8b6061ca1bbb6b42c2c6f3ad945826cd44ce14a758bbe7645ef1d` |
| `src/gnd/schema/orm-meta.schema.json` | `35150d361340f4be01494c4970adb497a5fd4ccd7e59ab6d07246bca1fb453e7` |
| `src/gnd/skills/gnd-model-from-text/scripts/validate_model.py` | `fa7430fa21441d4241902625694820e5a0271687c39b16aa0f4caf31fc635fcf` |
| `src/gnd/skills/gnd-orm-core/references/call-log.schema.json` | `e073db15c8e8b6061ca1bbb6b42c2c6f3ad945826cd44ce14a758bbe7645ef1d` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `35150d361340f4be01494c4970adb497a5fd4ccd7e59ab6d07246bca1fb453e7` |
| `src/gnd/trace.py` | `c94eead896614799c51d18fdffe28b8c64ccf636ea75875fb34120446da29f18` |
| `src/gnd/trace_log.py` | `386725c02b2590beac88c38f5aba6dec7571bd98103e7a9fdfa562524e32a795` |
| `src/gnd/trace_service.py` | `5a521776a7cf237915c8aa856704b043d686af45ddd89f31bd72e7489a821f5f` |
| `src/gnd/transition.py` | `b2ed8cb1374c5f4537b75aa6d3b024a57cba61944951a3d9d0bb18d75b410560` |
| `src/gnd/witness/service.py` | `2ad929e8efb2b7adcdd7e3cf0c0cfc1e7859e39df19582751a61f2c024ea24e2` |
| `tests/fixtures/trace-audit/cases.json` | `650db91894ff055dd3752823b77bb252675a1d156fe1f4a373183eca9374f5bd` |
| `tests/fixtures/trace-audit/labels.json` | `7c293169a029e536e69a7805c4d24709771de7d7c4b0205fd4667352c681ce04` |
| `tests/fixtures/trace-audit/rule-cases.json` | `5470a747552b902f0fde73cfa7cf30684749f794d6f5482f8add5fc01fb4a371` |
| `tests/fixtures/trace-audit/rule-labels.json` | `1c1cdf031e15fd7273f4787400d6d4baf4b497446bdbce6a6f50c925c12265a1` |
| `tests/fixtures/trace-compatibility/consumers.json` | `177beedd412ba21bc116ab6f977c034be227c63e72ee67d294630dfeead08cf4` |
| `tests/fixtures/trace-compatibility/v1/pending.json` | `9cab57038d0d598e16f5c62a73569ab4f2e9232318d1063fdcd40fbc9b95c521` |
| `tests/support/pyrel_application_successors.py` | `9f6aea888347cfde460ed04a7faf153b4dd9f146d475edc052358e3aa7784746` |
| `tests/support/rf9_ci_sources.py` | `7fd2fa3bdf715ef447d34169885c31d7b677d50ee7ccdaf7bb730906a2af3bdd` |
| `tests/test_disclosure_mode.py` | `4b10644ca4cd8244b6eb55280f7e16eebe55322441ddaae81605ded1fe059033` |
| `tests/test_model_v2.py` | `128dadaa5d6842c11a47063cd1345b2a66da521d806d5999cdfea047ad0268f6` |
| `tests/test_packaged_skills.py` | `f3a47d6dc31b58d2af978260f316d949f2024104e7b438f3a94df059e1ea6168` |
| `tests/test_rf6_packages.py` | `abd1ecc5c9aef450effc866546a588698fb54d7f6a3af3795d6e12ca14f1d1ae` |
| `tests/test_rof4_accept_identities.py` | `8423865b8ec93c6805216becd8a8d010742429ccf4aaee9e6a0d8fdda62d63e2` |
| `tests/test_schema_sync.py` | `6eaa9814d9bd7b826eb24cf4d996836c5fa9e85f07288848e1b20af34847c5da` |
| `tests/test_trace_audit.py` | `d2a43d72060b186cd4f1c52f60e343fc84a4031bd6a7e70532def43834752b7e` |
| `tests/test_trace_tool_compatibility.py` | `4157101ee779ebc17072b7bda63754da2d55df4a30a7fa683c135647ee8d5111` |
| `tools/gnd_entrypoints.json` | `bdaea55a24858e485b7c4bbd908feb31bedf2825136fe8f96cfe8f9d077f3e20` |
| `tools/gnd_layers.json` | `f468cba7458364decd2a522b41043aaa7a1cd381e6c00d4f67d68c291d929cae` |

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
