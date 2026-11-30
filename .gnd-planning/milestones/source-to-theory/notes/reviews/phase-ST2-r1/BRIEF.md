# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review this single-document authoring diff and its frozen experimental evidence. Check the product contract, independent grading evidence, session isolation, packaging and the reported failed structural control. Give concrete findings with observable consequences; keep known failed acceptance separate from implementation defects.

## The change under review

The work from `513cb933` to the working tree at `513cb9330c69` with uncommitted changes. Its diff is `.gnd-planning/milestones/source-to-theory/notes/reviews/phase-ST2-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/source-to-theory/notes/reviews/phase-ST2-r1/diff.patch` | `c92e44e9d9de726a5b35d546ff592b8d67e4e196d68411b70da37247e30f9cb1` |
| `.gnd-planning/milestones/source-to-theory/st2/README.md` | `987e44d55130bd815a33c1a372c6ccbbdea9d86a8e64e826d2309951e8843bed` |
| `.gnd-planning/milestones/source-to-theory/st2/read_packet.py` | `5538e09de366d99362d6c1b90bfd0fe1f2a860d5db240d80f217c64c37312fc1` |
| `.gnd-planning/milestones/source-to-theory/st2/st1-prompt-snapshot/guide.txt` | `246f21b161e95cb4b8c3c5fc349278dc46be4c728b1eb3b11187721d9b06c9e5` |
| `.gnd-planning/milestones/source-to-theory/st2/st1-prompt-snapshot/reader.txt` | `a31acbbc04f4c210488d403acbfe9e67285eca670ecfcb9dfce65cbc05b46d07` |
| `.gnd-planning/milestones/source-to-theory/st2/synthetic-evidence.zip` | `6bce475ce047ea81cd580fb6a3a2dffb3b1fa9fc2cd6c461300677f3a0a1b214` |
| `.gnd-planning/milestones/source-to-theory/st2/trial-grades.json` | `458e51d9ba31871550c40155dfb1663c96bf933d32e70f2a166b5f86cd9f0a98` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/audit.json` | `e83d1cd81f5c9f8f54d002ad6595c1a52dae5891c57a82e30d5cfa87ef8ad16e` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/base-lint.txt` | `e4914c5b7b8b4500d59f70060323070ab2ab2ec4eca5593a2ba426e4187885ba` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/base.txt` | `ef53e3aabc9f3310bd37291115b709b1910e6ca4f0812172d4a0f31e74c75b65` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/compression-control-probes.json` | `28a511651db1a6eaa6eaf40840b6acee24af33238759504183003c99840cb698` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/compression-control-tokens.json` | `b0854d170efe3c3bb9a6ce987efab36226e0683145926eda0a5b6574e954fffa` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/controls.txt` | `11823a29de313690150d9a505b8e515d0502f180e779a4eaa3bc0aeb65b35d11` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/doctor.txt` | `36dbadca5822821f5c6b099fe04b45e720216be20837f61244a427b4544cef40` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/focused.txt` | `077da1768f5055dd230d1a8ceb35d9d203eace7086487a83fe07785b4bf0a132` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/guards.txt` | `a37d86c3af81fcbc6e7410e2b474d4ab8ccd1623ea91212be79d29887a994f00` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/install-proof.json` | `abdf8d30dd30a68d138f8ed76871d6a382c58aae722b1262716feea0a5925536` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/install.txt` | `69a255947b1e2e20b9081e12667f69976b68c1a64fcf4538b63402e554711129` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/invocation.txt` | `973d182bd37bf6817775eea1d46d3e0d2f13f0a0f57868c9c2e5d4202c6a0a94` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/lint.txt` | `e4914c5b7b8b4500d59f70060323070ab2ab2ec4eca5593a2ba426e4187885ba` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/session-budget.json` | `d333b7376697137a605310ec98d489259427aaf97dbe174622dec1419f906d1b` |
| `.gnd-planning/milestones/source-to-theory/st2/verification/walkthrough-tokens.json` | `51ee4a786176ad24aa2f82337fad49197698140422098259aa5f9e43b486f092` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/ledger.json` | `21201485653d413788b748bb2563c89820c0884e3451341c6b46ccf2cfd0e2e9` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/model.json` | `0abc2376af987e84bcccefb7fd3c84fbacc1dff8a46bb16651f309729adb7c4e` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/population.json` | `f54de45ddcec005041cf6c6798196f06954b30daea206c5b1a8b464dc879caf8` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/rows.jsonl` | `619a14e2874041f3e1d05e0609bfe6508299a042d6b5d1fbb3121057a20676b1` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/schema.txt` | `5070a5b843c19413cc15155f2b321f0ab3a5a314d2a54e26e41432796bbff089` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/source.txt` | `af33664fbb810689e7173dda69ec8c546f5e0bf8b27d8967cbc2be6dcd3248b5` |
| `.gnd-planning/milestones/source-to-theory/st2/walkthrough/witness.json` | `aaf257951ae134e978cb9d0eca0041c6ec607c26c64802d6af4239c09af9a73d` |
| `src/gnd/skills/gnd-authoring/SKILL.md` | `2872b58f5c10bf2073ba0add8d621be985b2d9cadb5402d817f3abafa43d3644` |
| `src/gnd/skills/gnd-authoring/review.md` | `fb5f711500a30f96f150964aa0c70fb01fac07088ee7799b3611fd91d3a4481d` |
| `src/gnd/skills/gnd-model-from-text/SKILL.md` | `1c1efc59b29572d7adc0ad753f23024100e779d65530afd2b4d804c0f7293ec8` |
| `src/gnd/skills/gnd-orm-core/SKILL.md` | `e2bc88099a5c32e1af1814a0a21a027dc8c22a1faafc2a1678a476819f5e888b` |
| `tests/test_packaged_skills.py` | `f395dd0753f85e7f767203d07fc6afab1326fc631ffe4c24b33b421c0f8b4010` |
| `tests/test_source_to_theory_examples.py` | `351366a0963afd9cc58d4000f8bc916df1e8d97ed19431dfcc352a13f762c3f7` |
| `.gnd-planning/milestones/source-to-theory/notes/phase-ST2-spec.md` | `5c7b5d6d9d4577b50df161a5896d927d041712ffc2442f41dc58e7c434142700` |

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
