# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the F1 through F3 repairs and historical guard repairs resolve the reproduced cases without regressions?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Every item disclosed survives type-wide list intersection. Blind scoring rejects a case declaring disclosure. Both historical guards detect changes.

## The change under review

The work from `d47ef765` to the working tree at `7ad1e3a0222a`. Its diff is `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r3/diff.patch`.
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG2-spec.md (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r3/diff.patch` | `f2be2d7f67dab3055ee227d1721cd1753aa7b8a9b5d60dd768ac5d3c6e4f4c0e` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1/cli-successors.json` | `aeae36a51ae878e00fd30767234d2a5fd05cc7a0626d242b987d7ed6233269f9` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1/dynamic-query-successor.json` | `148e1261371c2f0d4538e3465b065b88958438b2eb2a3217e0f4a16b1243469a` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1/publication-query-reconciliation.json` | `8b5af684e056263aacd123c9463460a52a5b4816282f5b546430dce049eae177` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG1-spec.md` | `42efd95ba62b704fd4dc506de42e8e1193a597237ae139629e758923cf61b421` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/BRIEF.md` | `a2888632f54725e0d62c70ae302d6bd3a9eebd0d0156e68eb2d77303d1191358` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/FINDINGS.md` | `a94816605711d0e37b896d87a5829d3207a3a1aca0db238a7541b158986c73b1` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/brief.json` | `fd5e392658fb5425725f8e9df801aa7ee951ab9d6c8203e1fa96c4a5f792fe98` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/diff.patch` | `80459768a6036a0122608060a014534ec688d59e693678b1df0075aaf76aa494` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.log` | `561f20baa4bde02e53c064791fffb662c00bc2e1e99e3c4df835e1d622b21667` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.md` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/run.json` | `b7d8ce231009082f8f0cc6eb6b87f5ec98f0b151f1b89d3feed9f4a9ca88ecd3` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/BRIEF.md` | `67af0841b0e2549c393e915d6f4e15391c18a18dfe90294e93728fe5e6b07262` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/FINDINGS.md` | `0b51074452222c9ac86e4f5c26f5d7f412be9170a0df1b5844e5904e958f2151` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/brief.json` | `9237e068f23fe6487b0a7a8c2312302c4fab711adc550bb31810baac53b001cd` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/diff.patch` | `5df0bf5d4b8ebfcec712172044f2b3b1b139b5e3fb8f6f78aea44862ad0ef21e` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/review.log` | `2b9ce27d4d25a46dd0f5af6c3160b912248251dabc24e63e7013db65d8caa1d7` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/review.md` | `5d04bcd6f62043319a4c7c3b93553a2337a8e9788a6e5ab0dd6fb75d2ea1bc02` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/run.json` | `270f80d19eee8569e08c4fe1ac08688ba2ad32d13dfafd23e4c7416d82dd437c` |
| `dev/components/COMPONENTS.md` | `52950873efd8f1127e1e8ca15b7c73a5f6fa778003346ddca08e35169299b973` |
| `dev/components/modules/extract.md` | `039f6bdebc45af96776da02ee2c491c893a0ed9df6f89a488d1870829b2cd240` |
| `src/gnd/extract/guidelines.py` | `b10daa3aaf9f71d193d0e40f58f5654d91fd9d559b3a365742c9c178081db7f2` |
| `src/gnd/extract/manifest.py` | `745466d1b64dc5496eff6438d405fa1a09da08985dcd0525a118396547caf929` |
| `src/gnd/fidelity/service.py` | `5baa25db6ba63c2f3c686c1c6a9c48a397aa7af865bf8222e944103b8177c055` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `a17a15a867dac6f34100966030cc2dac3c16716c3bf56bd490c3acb79d2aeffb` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `d171a316a2dc79bc5fba03ae62e20204b6662f38c7506e7d1df727216ffe51db` |
| `tests/support/pyrel_application_successors.py` | `6a8a771a02ee6c167e73503f9702d0f30f81fccecb0e82a269c4cda8e81085a2` |
| `tests/test_development_scaffold.py` | `c572ebefb2b96d6a9bcdb97cd364427262c5ac57cb5c07ef57dbc9a07cb57aa7` |
| `tests/test_extract_value_lists.py` | `21806b44fb93070719cb3dba1d8d0686ceb721323fd50fa53815c66fcaf00c69` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG2-spec.md` | `607d0ae1b2cc7b8e78a0fd1f438fe1fdfdd54dde60f1c261985afab1af03f1e5` |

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
