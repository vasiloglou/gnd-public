# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

This is an ordinary correctness review of a data validation library: it checks JSON models and JSON logs of business operations against business rules. Second and last round for phase 1. The first round reported eight defects (notes/reviews/phase-1-r1/FINDINGS.md); commit bfafa517 repairs them. For each repair, decide whether it is general or fits only the reported example, by running one new valid example of your own. Then check the correctness of: (1) verdicts about one call when another call in the log failed or has no result yet; (2) error reports for logs with unusual text or numbers: a clear message and exit 3 is expected; (3) the documented rule that only validate, check and gnd.trace accept model version 7; (4) whether a model of version 1 to 6 gets the same result when its version is changed to 7, in gnd check as well as gnd validate; (5) contract r5, the new part One reason per finding in section 3: is any sentence ambiguous or in conflict with the rest of section 3? The evaluator for section 3 does not exist yet; notes/phase-2-spec.md, rule-cases.json and rule-labels.json are its answer key and may be read as examples.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. A call that failed or is unsettled changes no verdict about another call
- C2. Every log or proposed call ends in exit 3 or a judged report, never in an internal error
- C3. Trace messages name calls and fields and do not repeat argument or result values
- C4. Only validate, check and gnd.trace accept a version 7 model; every other command says that it does not support it
- C5. A model of version 1 to 6 without includes, reference populations or fact_type_constraints gets the same validation issues and the same check verdicts when its version is changed to 7
- C6. Schema 1 walks over models of version 1 to 6 give the same bytes as at commit 556b13c3

## The change under review

The work from `556b13c3` to the working tree at `e80d921e4a24`. Its diff is `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r2/diff.patch`.
- new: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/BRIEF.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/FINDINGS.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/brief.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/diff.patch (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/review.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/run.json (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r2/diff.patch` | `a8aa9de4ebfa988a713cd0ec62c785a77d023ab8661de1aa8e01831df01abd5a` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/definition-successors.json` | `807680bdcd94fb31831f8f2ad396b6edca0d308dc410c8c2bfce626678282854` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/dynamic-query-successor.json` | `4534c5181fec18c0c900909581a5e2172aa33427e12d1df37346340a1fc4a243` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/raw-view-successors.json` | `40695023ec4b893e50064aa29942480f442aa655302810d70386ed12257510e5` |
| `.gnd-planning/milestones/trace-audit/evidence/phase-1/source-successors.json` | `f5412b395753da37d71d9e2dfde649104d3dc2aebe8196e903f19bef514a36a4` |
| `.gnd-planning/milestones/trace-audit/notes/phase-1-gate.md` | `6922fa6a767be626caf32b57dc40d958f2ebef8da63322d9fec6667c2aee9946` |
| `.gnd-planning/milestones/trace-audit/notes/phase-2-spec.md` | `0f48dfc1f853a466d99d0470cf1027e3bf881a4af0d87a43b33dc176a154a0f7` |
| `.gnd-planning/milestones/trace-audit/notes/trace-interface.md` | `2d615194e87668eed45127bfcddf5308cd4c87ae90c2bacf0014500b3649f58f` |
| `dev/components/COMPONENTS.md` | `799e09fc914223b80f201e9ab2ea5fec0602974cbb9538a0cdcea46e196e7a18` |
| `dev/components/graph.md` | `89f9fbbf2e52bde7fe4e35363d3cbb15728bdf5dac2d4001afa5e89e5d925e43` |
| `dev/components/modules/_root.md` | `d63c7a09d91d8326beee49b6ae21e9caa42ee7873983b02197de3e5a38775a02` |
| `dev/components/modules/commands.md` | `8b4e1fd32e58ce3f13c4b21e441aa46578c96a0716a84de53ef2987abaf1ba85` |
| `dev/components/modules/conformance.md` | `24e34dcce41d633de3ce7b1d2bb0da2ba0e68d09d0ad58c99ff7cd899ec48795` |
| `dev/components/modules/examples.md` | `9b3432770710cdc4db88fe1b65465a34e2368b000070d971055425603f3cc13a` |
| `dev/components/modules/export.md` | `b68309907ebb15dce94a40a6f1e65f188c1e5edf68be1d565cb47d1532729fab` |
| `dev/components/modules/model.md` | `ee1f7b22f0efec5c1c2669b1f964865667195040166fd7ec41478efacb943858` |
| `dev/components/modules/witness.md` | `56d849d58516ffed572f5e4c6eedb5c7e0682f461202e9beaf48f95af2e08996` |
| `docs/reference/trace-compatibility.md` | `c618e207161d75cd8720c0f7488e1496450d5fc2819d4caa90877c1081a266e0` |
| `src/gnd/acceptance.py` | `6a4ba59ce14c062d77146ae173a21800aa2b5f5219e2919aaa75194f87001bf9` |
| `src/gnd/api.py` | `6d8c8f50d2f4c1857929196b70f50c1671f73b4d1a665feb66838ed55a84a58a` |
| `src/gnd/checking_service.py` | `b9eee4251ab47883ef126a2cf54aaacc0790cbf7a5d2bd8808d6ed3dcb847a55` |
| `src/gnd/commands/checking.py` | `7e7b90e65f2d1665ed955198fe91555cf617b490c1e47c0012806850f1cbbaab` |
| `src/gnd/conformance/service.py` | `3ffa601014bbc0232c9887564a1d5391aed07d8df80d78a58857a47b5023babe` |
| `src/gnd/disclosure.py` | `2b1a5db07ed2a309a014d62c4b4628a54a588ffcab51ef1d3b4e304be45a069c` |
| `src/gnd/documents.py` | `b2f0901ae78b0f949c39fae03973bc3f3c894883b7eaaa03fd35ed7c776a65cf` |
| `src/gnd/errors.py` | `557e1359c622ff6e90f9cd946aae6416a97313d7a0606868a1b2ecc484264388` |
| `src/gnd/examples/plan_apps/core.py` | `0d45a5ffd190b1a3999db59203495e86caa89a71cafed4798a88e8a596b5cac4` |
| `src/gnd/export/include_roots.py` | `3154c0cbec1cb8e510c6a6f009e1f3a19f528de1680887b883762c7ea706a1ab` |
| `src/gnd/model/__init__.py` | `5a4313f85f7c2f656d94ac9f722c05a19f9db7ebec566b0d79b75011b65f4879` |
| `src/gnd/model/_includes.py` | `724a69256005da0f877b1d726ca0a278b21867582a8bb2a55e2dcee10ae4f44a` |
| `src/gnd/model/_trace.py` | `c61794e74455cee2fb43b14e1b8df9e557bb78ab9844e82b59410b149fa66740` |
| `src/gnd/model/_validation.py` | `a83f8ddd6802549cf8c18d13f56773f42af38dc18b9d9aae24f5486d35729f42` |
| `src/gnd/output.py` | `c9521a7d649f139aa93589e6c570f61774645a3a52f2bd193269a261e25bdb3f` |
| `src/gnd/questionrules.py` | `993d9a806cf9f04d161590f787447ea7da5e5a54bca904182479623600ea528f` |
| `src/gnd/report.schema.json` | `b583afdb91071670a8917b88b9498affd08de7b512c92c6c5b24d685ec113e4c` |
| `src/gnd/schema/call-log.schema.json` | `d993ef4138b54b0dc779d442db95c65b97c57b56c15f57e31ea9adca325669aa` |
| `src/gnd/schema/orm-meta.schema.json` | `35150d361340f4be01494c4970adb497a5fd4ccd7e59ab6d07246bca1fb453e7` |
| `src/gnd/skills/gnd-model-from-text/scripts/validate_model.py` | `fa7430fa21441d4241902625694820e5a0271687c39b16aa0f4caf31fc635fcf` |
| `src/gnd/skills/gnd-orm-core/references/call-log.schema.json` | `d993ef4138b54b0dc779d442db95c65b97c57b56c15f57e31ea9adca325669aa` |
| `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` | `35150d361340f4be01494c4970adb497a5fd4ccd7e59ab6d07246bca1fb453e7` |
| `src/gnd/trace.py` | `c94eead896614799c51d18fdffe28b8c64ccf636ea75875fb34120446da29f18` |
| `src/gnd/trace_log.py` | `d250131da4ae544ceb2ed482329745923436c4825083c6670985858b63a675b0` |
| `src/gnd/trace_service.py` | `bc1a5689b8639eb5eb99bf0c84ad1d61718c109dddca102af30473d0b066e37c` |
| `src/gnd/transition.py` | `d0fe0f3f64ae1ffee6fa991966ff3acf2edcc60156e85d66c6be74fdee529a4a` |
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
| `tests/test_li0_witness_wire.py` | `9721293d056ba1b01ccf5e50ee7769b6c682eb85ec5fb354d116ae615dfaca23` |
| `tests/test_model_v2.py` | `128dadaa5d6842c11a47063cd1345b2a66da521d806d5999cdfea047ad0268f6` |
| `tests/test_packaged_skills.py` | `f3a47d6dc31b58d2af978260f316d949f2024104e7b438f3a94df059e1ea6168` |
| `tests/test_pyrel_export_validation.py` | `0e901fbabeb823ef00ec08b4b841ef6c2d3a4ef3b99d5924e1670967dc84eefd` |
| `tests/test_rf6_packages.py` | `53dfbf8ed49c527dbbdae6efd097838a79ee23c7126bcd9569b72755ea9bc243` |
| `tests/test_rof4_accept_identities.py` | `8423865b8ec93c6805216becd8a8d010742429ccf4aaee9e6a0d8fdda62d63e2` |
| `tests/test_schema_sync.py` | `6eaa9814d9bd7b826eb24cf4d996836c5fa9e85f07288848e1b20af34847c5da` |
| `tests/test_trace_audit.py` | `1c291f37818fde1c617e9ab2da3694de42e242b34e6be9c219f9f098f91e511a` |
| `tests/test_trace_tool_compatibility.py` | `4157101ee779ebc17072b7bda63754da2d55df4a30a7fa683c135647ee8d5111` |
| `tests/test_v61_phase2_api.py` | `ae7c156d5e5f339188b1e4041ade4feeea9c6fe6e06c380e90814ce9f46d7fbe` |
| `tools/gnd_entrypoints.json` | `bdaea55a24858e485b7c4bbd908feb31bedf2825136fe8f96cfe8f9d077f3e20` |
| `tools/gnd_layers.json` | `f468cba7458364decd2a522b41043aaa7a1cd381e6c00d4f67d68c291d929cae` |
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/BRIEF.md` | `e9e2ec085126fbb88dcb99259819b2b92aa4a411814ba25f4d2c3e8fd66f45fc` |
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/FINDINGS.md` | `014e63abde315bae5b18ce6aa484063c689338bce96f9afbb8e810ad9720cf7e` |
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/brief.json` | `293c71b3011d7e736861ad129a0ab7ad40493955260f5f881b553b2283959067` |
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/diff.patch` | `8f8b1e09907dcbefb3c32bf972ab3d09886d2f951678d545a1538da05a3c906e` |
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/review.md` | `eda9d85143ed9976b5d72d214106b88f7858d9d713bf37d599557fdb41908a05` |
| `.gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/run.json` | `0efda0a4c5e1ad2e0bfae39d64d183c5e4466d89e86fb163efc09051a2f94a04` |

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
