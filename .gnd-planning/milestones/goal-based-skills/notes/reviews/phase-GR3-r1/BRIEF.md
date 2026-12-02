# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review the six canonical workflows, legacy mode handoffs, provenance and model selection, fixture history and package compatibility. Identify concrete regressions and check new parsing against legal inputs. Live blind routing evaluation is pending.

## The change under review

The work from `7eb71329` to the working tree at `7eb71329a18d` with uncommitted changes. Its diff is `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR3-r1/diff.patch`.
- new: .gnd-planning/milestones/goal-based-skills/evidence/GR3-discovery/input.txt (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/goal-based-skills/notes/reviews/phase-GR3-r1/diff.patch` | `304c0f2279c85096c00b7843210ac8a09406b1e2610cd208f8323e380e7216d4` |
| `.gnd-planning/milestones/goal-based-skills/notes/phase-GR3-spec.md` | `33fb3fa19f5c17d9183945861505d206a5815a63b2607e8bdb409c2116968a1e` |
| `src/gnd/skills/gnd-adopt/SKILL.md` | `11267aaa9ea9cf2e9f0113432210a7eb871286436741d4b876a0ce7efa76e1ae` |
| `src/gnd/skills/gnd-build/SKILL.md` | `ebdb003c5227ff9cc68d8662b1172fe41687561953db3fe9cd6b4adafc3a43b7` |
| `src/gnd/skills/gnd-change/SKILL.md` | `0dbc555d6b05b35841f8e27b9310cb457cc9d619a97f652e53c3d5f9de005542` |
| `src/gnd/skills/gnd-codegen/SKILL.md` | `8877bfbb3109c7f649a8ac51a5f8ea0d034287db92e36eee30b5bde2dbc97429` |
| `src/gnd/skills/gnd-conformance/SKILL.md` | `66cbc4c5c0b475ae2ee1361728e2a4a27ee65035e10e2a0cd1af7543e66ba19a` |
| `src/gnd/skills/gnd-dev-session/SKILL.md` | `6e493d590be321119850367a8e7bc3d3e90bdd8c484f9508eaf7678bb3f43140` |
| `src/gnd/skills/gnd-experiment/SKILL.md` | `a3cec68df35250f616131ac12f68f6c3d975368e5626def9b7c4586a6d23d381` |
| `src/gnd/skills/gnd-export/SKILL.md` | `fe7a97687cfb0bb3690083d74d83e35718a2908880009464ec4f478a8663bb5a` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `bd12dfb2a0f410f92cbe91afb2ad5e69a75ae0fa2879dbfbd04f31d559f5ab4f` |
| `src/gnd/skills/gnd-induce/SKILL.md` | `353047300e40a3147412406f437ed9827d4a1cfb0bfb7ae27ec5471da2ccc465` |
| `src/gnd/skills/gnd-judge-fact-types/SKILL.md` | `938205dec99830960d2ac3178ab443b689aa0c2cbdbd9f5332b58e6feaddd09a` |
| `src/gnd/skills/gnd-learn/SKILL.md` | `0bfc91e1b9bc9b7f2b1cd971d2f26bbe773cd790630099b8bcb373a736a4e436` |
| `src/gnd/skills/gnd-model-evolve/SKILL.md` | `f6538cca1d940ba3dcb5b87138783cf3b5506ed8c5d6ab9120e92e11da93e63f` |
| `src/gnd/skills/gnd-model-from-code/SKILL.md` | `7a0e7b38a2d8a00359224146c3d87590817ff88502d83b99288ec9b883bca224` |
| `src/gnd/skills/gnd-model-from-text/SKILL.md` | `a4c2e11c5d253247d5067bbe6477988b426d254cc4a3108ae0c116e49a68eea5` |
| `src/gnd/skills/gnd-model-from-text/USAGE.md` | `6b64b31e656473d7f0ce2a20858283e67d7a7f20b320a63985cdf70c9148791d` |
| `src/gnd/skills/gnd-model-from-text/references/csdp-workflow.md` | `bf21abb40a6b4860f9e740c7ebd76fcc9c8fbf5b9476df12c297211405cffb2b` |
| `src/gnd/skills/gnd-model-multivalued/SKILL.md` | `b8cf93b2755d0ef1a82a43bf4c1978e366f62a3f164778e02d840c0b103dd919` |
| `src/gnd/skills/gnd-model/SKILL.md` | `e01700365d3dde91c3a4c9f9c349b384f66d7a54c8e1b751e03f87bc3f9ac94f` |
| `src/gnd/skills/gnd-new-project/SKILL.md` | `b2bb272309a034b6433ff393eaee6c693990fa94d5757911fc9f78ae79c919c5` |
| `src/gnd/skills/gnd-ontology/SKILL.md` | `e9774ce51f5420932433b48d0839cb1a09374d6df73ec2200321fd0f02ece1b7` |
| `src/gnd/skills/gnd-orm-core/SKILL.md` | `ef9f9e05576ae33f10aca80ef1a112d242853ee91fd985bef969e65f069f8747` |
| `src/gnd/skills/gnd-orm-core/references/provenance-and-modality.md` | `a9be1696ad1777c80f71e9e46b40b4e19bf9ff71fb778185196e93f7a3543775` |
| `src/gnd/skills/gnd-render-doc/SKILL.md` | `0f8baeb58b24d0d69ae100be7102ef014a89dc21a3cfcc107ffa1b90a40f385a` |
| `src/gnd/skills/gnd-review-panel-light/SKILL.md` | `bd1f419db76bfae81cac52e342348168eae209e83faa1ad7d00d68ec1ca03542` |
| `src/gnd/skills/gnd-review-panel/SKILL.md` | `348d281cb3c7e301dabdc0f43f09593851744e06dc511f63a3e4f16dfafbff48` |
| `src/gnd/skills/gnd-review/SKILL.md` | `039e8a064fafbb78840dcdef6dd4fd021e5184a3ba6c136da90af453bb58ec67` |
| `src/gnd/skills/gnd-solve/SKILL.md` | `dcf5985073764dfe8532d080ffaa69e9c34ed9507a41dee29fc3fd96ac9c6ddf` |
| `src/gnd/skills/gnd-update-review-panel/SKILL.md` | `9a87c89fb793d04a79848050379fdf3a3e3b0c211911919c9405f9f139e1d351` |
| `src/gnd/skills/gnd/SKILL.md` | `52dad8ce8cc7adc4c5a6fc2325b334d208c2a89920aedc0cb674cdcfa05949aa` |
| `tests/test_induce_skill.py` | `3b839ee45b93fc5cb4badac63302e518121ac982b25b05ff53f6a9edd6b33155` |
| `tests/test_judge_fact_types_skill.py` | `290f6e439a1ae1dd82b63d8f400a92b528cf8479b9346074b96b51fa3af4a6eb` |
| `tests/test_model_multivalued_skill.py` | `e33ce647d82429d176b947ada92edc40a18974d700410c32f6cc977bb9536d8e` |
| `tests/test_packaged_skills.py` | `a90ea22ba1622359504b54620e2aa1f74d6b61c93704c4a7f2e01861b9d4c842` |
| `tests/test_skill_prose_sync.py` | `6a47c3fffacb478bee3e6aacd9edc9afd7c50616b9730facfe0cd85d9ed6b4bd` |
| `.gnd-planning/milestones/goal-based-skills/evidence/GR3-discovery/input.txt` | `4ceb6eb416bcaa1ced45b7bcd24845a865e15f5b6c0c0835cab3b6a8511dd857` |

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
