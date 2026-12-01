# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Which legal inputs refute the String vocabulary selection, blind fidelity or compatibility claims?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Opt-in vocabulary preserves type scope, blind extraction and independent verification.

## The change under review

The work from `d819a40a` to the working tree at `d47ef76514fd`. Its diff is `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/diff.patch`.
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/BRIEF.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/FINDINGS.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/brief.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/diff.patch (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.log (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.md (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/run.json (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/diff.patch` | `5df0bf5d4b8ebfcec712172044f2b3b1b139b5e3fb8f6f78aea44862ad0ef21e` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/evidence/EG1/cli-successors.json` | `df6c95f156d494886dda4efdb03ea348c5bc5e45cbe32af4749f53400ced24d6` |
| `dev/components/COMPONENTS.md` | `53e53f3b838653c848c1a4f15f63def7c85227f80af33ba01db313c9d3095b93` |
| `dev/components/modules/commands.md` | `2e293e127bb65f9301b2627fe6120f317f038c92df11e11e5c0ea47fa536ef55` |
| `dev/components/modules/extract.md` | `1020312dd438ede5271defb174e3255f8b823325d626ec94b3a5bd8802105be7` |
| `src/gnd/commands/extract.py` | `6254613577961dcefea8fc890bdd9767e87e6903460f9fbaf40d0ecac24953c1` |
| `src/gnd/extract/guidelines.py` | `b9a5503e9534c4482d49b39aee0b9152e24b3031217cca32a6df5b9e22882bb1` |
| `src/gnd/extract/service.py` | `57c0e56ae885c38570c22703ee68093edf2a186a4fdafb42b561aaff4e0b2996` |
| `src/gnd/fidelity/service.py` | `e98e287c6a854d48b4b2725544776fcfd7a7daac7b4d4a7da91fc9750de9163b` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `6e6e70e3816d17e50e10e12eae32f06d1220ab2fecf68d509812f6eb225389f5` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `97092a9d0419a6f54b97f824c210f80d98a617bb1eea31d9a02e81f5961f51f8` |
| `tests/fixtures/models/polarity_codes.orm.yaml` | `29345cbc0acf2220fff045b28257eed195cdc744092aeda41659c175afde314a` |
| `tests/test_extract_value_lists.py` | `637d57ac0b11920eae0215c14dab0ac520ebc3eec185459ddf351159824d4ebc` |
| `tests/test_rf1_cli_pins.py` | `7c4eb863993fc00a8b2e446e8fc1c870dad974d3ad87c58ecceb83f5ec46e184` |
| `tests/test_rf5_commands.py` | `fe38e86a74119a0fb26f4ca982c8d3dcf659939e1b2f2afe29abd4fc311dd911` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/BRIEF.md` | `a2888632f54725e0d62c70ae302d6bd3a9eebd0d0156e68eb2d77303d1191358` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/FINDINGS.md` | `a94816605711d0e37b896d87a5829d3207a3a1aca0db238a7541b158986c73b1` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/brief.json` | `fd5e392658fb5425725f8e9df801aa7ee951ab9d6c8203e1fa96c4a5f792fe98` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/diff.patch` | `80459768a6036a0122608060a014534ec688d59e693678b1df0075aaf76aa494` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.log` | `561f20baa4bde02e53c064791fffb662c00bc2e1e99e3c4df835e1d622b21667` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.md` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/run.json` | `b7d8ce231009082f8f0cc6eb6b87f5ec98f0b151f1b89d3feed9f4a9ca88ecd3` |
| `.gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG1-spec.md` | `b419d5a85bf81005603a51da9f8d6e090ff6d4899cb1e905f7fc2d249adb7484` |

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
