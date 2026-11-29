# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Review typed row generation, runtime decoding, input compatibility, native loader semantics and static typing. Try legal atypical models and bound all commands. No attack simulation or vulnerability reproduction.

## The change under review

The work from `741aa5f1` to the working tree at `14ea97b99dea`. Its diff is `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA3-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/model-and-population-authoring/notes/reviews/MA3-r1/diff.patch` | `be6dcaf53dfc912e1b4e5285ce77f3be76c04d6036bc0d84d1c918a5e728c015` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA3/invalid.py` | `62b991a8a386bb1126faa686bb65901c6cb7da42518fc148950fe2b20afa9cf1` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA3/mypy-invalid.txt` | `77b423ec7aebde0be8de3a085b665a4ff957ff70b749dbe148ee90f46ef8e222` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA3/mypy-valid.txt` | `5d4b6d285b77932e3d08212c3b4974d0a803f98ec60408ac6ccf6a063fa6c19e` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA3/regeneration.json` | `cc990673225e66f05a88c2135759670616637da278672a6633da0d4d985a637d` |
| `.gnd-planning/milestones/model-and-population-authoring/evidence/MA3/valid.py` | `5c76c3dcbaf8a128a5b9ed25b4d2360125ba4eb5a85ed4bc15b7016e5fd0c38a` |
| `dev/components/COMPONENTS.md` | `402612a8883a66f2a1fd4a1ce16c75583d1e519c47174cdb17517293eded3af9` |
| `dev/components/graph.md` | `3bcd540a3c101b3ea7fe75dea22d1db7854b1f149eb88f891ddcc57d2b35d233` |
| `dev/components/modules/codegen.md` | `a3c6332a8e94280900eefc61d60acd317acfdc17f13cea0fbabc9b2cc8ac88b2` |
| `dev/components/modules/commands.md` | `bc1d825416eb7fc14de0d1bf8217f303b3aa1a612b8cd31f2be029b121cb76cd` |
| `docs/reference/formats.md` | `7eca9e004d656ad2d6caaec21cf3edcbc57925a743deab701f30da2f94822d4d` |
| `src/gnd/codegen/emit.py` | `a1ad92c39e8c347b99aa3deaa5dd885ffa3c9d8e0709f0036c3e95c5d9afab71` |
| `src/gnd/codegen/service.py` | `f3cf82a0643d2874d184cdd58b154e8645434115a4158a789419636bc135895d` |
| `src/gnd/codegen/typed_rows.py` | `d94cc2dab9707cdc85a26adb7c653b1c056a0eddb390dfc7694d82ecc41949f2` |
| `src/gnd/commands/codegen.py` | `cb565dab4c0ca9933e134b3569ea9531825496851f6e364e9534f4a9238d265c` |
| `tests/fixtures/typed-populations/events.orm.yaml` | `61cd4ecfee3fc06adfc6c173ceba83b215870d37a1b1867c6726f547ce85a467` |
| `tests/test_rf1_cli_pins.py` | `9ecdc96c535333e630488d51f69c952d71ef2902d89400fb39ac66ee3380e5ac` |
| `tests/test_typed_populations.py` | `a0189084f0a57bc0a398772d24b640f7e2660f6241ebad3e0b02f1b613626029` |
| `tools/gnd_layers.json` | `0e748ce41f1259e51e3eee7b15dedbc2060317cb40489d8585c35187dd336ed0` |
| `.gnd-planning/milestones/model-and-population-authoring/notes/phase-MA3-spec.md` | `5f179d2ae0b61be6d2f2a010efd6314917c7be63bfb3c537f3ad8351582e6a9f` |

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
