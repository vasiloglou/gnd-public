# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the EP2 implementation meet the approved input-boundary spec and preserve valid inputs and public refusals? Review the staged diff, inventory and controls. Use ordinary valid inputs to check boundary and parser coverage.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Physical cap, first crossing, stable errors, generated portability and explicit residuals.

## The change under review

The work from `3c4799ff` to the working tree at `3c4799ff727c` with uncommitted changes. Its diff is `.gnd-planning/milestones/input-and-evidence-portability/notes/reviews/phase-EP2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/input-and-evidence-portability/notes/reviews/phase-EP2-r1/diff.patch` | `1b745cf340ea4e0080ff6907e9d099e8f509df34ee0f41badd4462e8417e29f5` |
| `.gnd-planning/milestones/input-and-evidence-portability/evidence/EP2/cli-successors.json` | `053b0c0073d5293d66bdedf9704eede9f164e251986139a99d9c8b81361487b5` |
| `.gnd-planning/milestones/input-and-evidence-portability/evidence/EP2/intake_census.py` | `bbd7e0b6c070649fa8bef8119c0a8efab3c1390a8126b03d783fc1b4072d31a7` |
| `.gnd-planning/milestones/input-and-evidence-portability/evidence/EP2/parse-sites.tsv` | `e6116539ca80fb0eee329c6129f6930486d37b4a3255bb17beb41434971d5470` |
| `.gnd-planning/milestones/input-and-evidence-portability/evidence/EP2/reconstruct-successor.json` | `2d35b95db48dc00246ae04503faf95860c35ac8811648e56a24b414db83e434e` |
| `.gnd-planning/milestones/input-and-evidence-portability/notes/EP2-reader-inventory.md` | `b3846a05c10fb8de0d86976248d0525a3198f8327b6fc13941109a92a2655769` |
| `dev/components/COMPONENTS.md` | `b7c2d0cacf90ebe371c7e7e72e03b668f9e9caa99d5855075b9493eb8ca98694` |
| `dev/components/graph.md` | `5bd3b01d71263bbe489e4ff29ee42fb988130908375e5c6069a96f4a1ec9eb6f` |
| `dev/components/modules/_root.md` | `2fd54a5e50873b39eaa5c00612dabea2e3381d65872d8f3d9a35d24de7356a22` |
| `dev/components/modules/codegen.md` | `73df45b4ef0715b43ee7f6c68680b8e9bc6dd4ad031b292cf3d44634cb403caf` |
| `dev/components/modules/commands.md` | `e3fd1e6c2bfc79e70caf8e977eb96dca375356430745c8f97b549907971eafef` |
| `dev/components/modules/exp.md` | `c4810ca80b83260125fc6f3ea9e7bd6313e6ff2f517b9e5c1b7fa40cf6781678` |
| `dev/components/modules/export.md` | `4da78a045754d7b9b86f1360f5fa1357b30ba3abdfb178d2d1203acf4d79ef8c` |
| `dev/components/modules/model.md` | `7eeb4d6435de8000df637672d141f66ea7af8e8f25cf0aab32910ac46be7b506` |
| `dev/components/modules/recovery.md` | `90b21a3fea8e1a52a111cde60233f85de983ee9316355311feced0ed12b8ce30` |
| `dev/components/modules/skills.md` | `95900d1c60478287d0220f47e1f31485fd507feebcb80b494a6ab495592758f0` |
| `dev/components/modules/synth.md` | `65395f1b9e4b487df772fcbed3f88d816b330abc36d6488f7879bea5d906b12b` |
| `src/gnd/architecture.py` | `0717e87c40e130943455d10074baee117fa1cf1fe82efb4cd321727ceedd4843` |
| `src/gnd/codegen/manifest.py` | `484323dd1af6d849fba4bae55b84f540f09d7de9b43b4244c74b0b63f256327c` |
| `src/gnd/commands/exp.py` | `da46121381524accd0ff5f15d071ed7a0b0adb0cfb92708bc7fcf8434ab1fe83` |
| `src/gnd/coverage.py` | `89b9dfa1a1a149ed601282bde6d4e21b141c28e0c26862f178480d908840b568` |
| `src/gnd/exp/close.py` | `b55f96e060b3eaec7107f8a1c9257a67e6e2f2ae0f7312f91e65ddb1258e82f9` |
| `src/gnd/exp/frontmatter.py` | `01b1245b9888dfaa1d63239cfc196340088b3e0137d0d66edb2e390f49abbf7a` |
| `src/gnd/exp/session_replay.py` | `e1f30db615e1351c0b15721f78105c2a6bbcea059b474b7cc31c8caa4631ab3b` |
| `src/gnd/export/pyrel_rules.py` | `761ffde8f87d8ed628f15f9bf5607c910cb7f4f642ed975a22eb1f155fc54e6e` |
| `src/gnd/extract/manifest.py` | `bca0bae6880351200836b77abd14d52e6894730f9482de0f84081dfee9cc0a44` |
| `src/gnd/fidelity/doccheck_service.py` | `390514159dac2825a8b628788d34845732d9dcd27032afadd8a0bce3cc4fa590` |
| `src/gnd/fidelity/service.py` | `c5760e320839fd936c267720bf431dccb75f6469816415059d1b74a4f94580c4` |
| `src/gnd/input_policy.py` | `7ad055793171f00d8e9c27a1ec42456b2e1269cae778eaed454afa9660b7aaff` |
| `src/gnd/install.py` | `1286b6b3b3deceb51f8ef2dd4cd8b3b162e91056b28db91c58a5a63a1c6e3e0a` |
| `src/gnd/measure/service.py` | `37e646e05757f6c415b9af9f3609114e0695b3075e6acd6252ccb9ed3c3f19db` |
| `src/gnd/model/_validation.py` | `ed4cc624b3dccf1e227cee407ee6fa05023689791b54542a05130249c05ffced` |
| `src/gnd/rai_import.py` | `b1d92069fd960303ca133eff7b9e2d45dad8a59132617284f0f09c881f030ca1` |
| `src/gnd/recovery/inventory.py` | `1e8cadfd4e2752a6944e5a9c44621b0f0917f5ea3c8845c7d45395572aa182c7` |
| `src/gnd/review/service.py` | `4f3cf9be4c11db24126ad0c7486456b11954d78ee9fcad9380eea93cd999e5f1` |
| `src/gnd/safefs.py` | `b6212e74b4a0813b8b4802dfd37f8b04e4352a7a05d9706a57199523c342ac5b` |
| `src/gnd/skills/gnd-adopt/scripts/verify_migration.py` | `f6b99ebaef6088542d699421bc41c6508e9a6a67990629a502ff246136dc6578` |
| `src/gnd/skills/gnd-model-from-text/scripts/validate_model.py` | `3fd97ae186c042e4703c38569e4c97b60d8d508c9bec47be2dced294c3e38357` |
| `src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py` | `a65392cfea0b1df8bbab890c29ed6ef594d205fd4701c37c737cacbd2aa6291d` |
| `src/gnd/synth/corpus_service.py` | `6eb1e2f8fdbe4b9b0af289b74c1370ca3163a0a5670fb72dd5cb6d5d16bf870f` |
| `src/gnd/synth/service.py` | `d75e6f5cc5698e796136b2344e2cd420b7c76331829f527da7656a713ab9f6e0` |
| `tests/support/rf8_sources.py` | `8485349cf3f1dac8069cf50323b3dd9b440318c626b87649914cf848b8de192e` |
| `tests/test_portable_input_acquisition.py` | `fc36b298702e82f94f1f6f64358604a25d0ec9b17255a41876c220b0b5267b3d` |
| `tests/test_rf5_commands.py` | `913d367578adfa316f07f87f9854b59422fc879600da4436c286dbf7d924d0ff` |
| `tests/test_rf8_structure.py` | `568704bd0c8676e57b34d7e7cc6215f14a0ad644874c41c4b10d0f042b21612b` |
| `.gnd-planning/milestones/input-and-evidence-portability/notes/phase-EP2-spec.md` | `74ed8c1a7e9a87b428bc211af95b410b6406428a1d0863a01dcca1f9c7793b3d` |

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
