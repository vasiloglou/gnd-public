# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Final check after Opus r2 approved with two wording findings. Does the help explain that labelled lists contain only strings, and do the published include-location instructions and regression match the emitted files? Report any remaining material GF1 defect. Focus this pass on the four files revised for F1 and F2.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. Both r2 findings were documentation/CLI wording items. Check the final wording and new include-location case against the approved GF1 behavior.

## The change under review

The work from `b89afca1` to the working tree at `9ea134be29c2` with uncommitted changes. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r3/diff.patch`.
- new: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/cli-successors.json (not tracked yet, so not in the diff: read it whole)
- new: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/dynamic-query-successor.json (not tracked yet, so not in the diff: read it whole)

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF1-r3/diff.patch` | `3d097417e38d36e042b3daaac3469137eaebad2b5defc68c7bdc42a53c3c5470` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF1-spec.md` | `1e3a143ecf75a68d6f5ebbba888caea7c9b4d62f5fe809b637953149abd80044` |
| `dev/components/COMPONENTS.md` | `77aca125cd50575d42906e9a0ff69fc7170d151e37e4a9449214974bbe864ea3` |
| `dev/components/modules/extract.md` | `ecc3de161aae5e8d4777785a23e3e61318e37437e6d93d8da54efd10a21c38d7` |
| `src/gnd/commands/extract.py` | `c2df3d1884cd667fb980cb71342f60af5a6bacd0411e0413215a3762e4c9e808` |
| `src/gnd/extract/guidelines.py` | `fc3bdc74df6dfd9a031eea7fdbebd0d4b88f97b4d49e8c7f359658bfeca3c558` |
| `src/gnd/extract/service.py` | `8a4f6eea656486104092db4959773f20416d1abbd221b2154d55306fa846cbcf` |
| `src/gnd/skills/gnd-extract/SKILL.md` | `5ac76c2b7ff3b1e0b615a4a5d27324f5ac327b2b6d7631c30ef9c66d1be896f4` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `8c352fe77d66c37fb33c6883f6a63ebf4307f9fd3e4b7c54179edf088cdd3836` |
| `tests/support/pyrel_application_successors.py` | `8bda233655ea6a10eab5984d10c0655b9c5fe03c9489c9c8b49fe9195eccdae5` |
| `tests/test_extract_value_lists.py` | `143ce43f76f8a5bac55bc08c7bdc5e5b184743b80b79bf61241c78b298f9d833` |
| `tests/test_rf1_cli_pins.py` | `dad3e89fe5cc4598f4f020296b3862631060739fbc575c77f746f3447c539ac0` |
| `tests/test_rf5_commands.py` | `ce363ea7ae276d5ebc033f83dfbe6ae58977d61f5dc28ad261aa9597c4dd4d66` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/cli-successors.json` | `0e11403398478158125de29df8dfe5cb5c314ba7df3d7ec7c50a33295d3939bc` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF1/dynamic-query-successor.json` | `790bc5b15f12d086c0fd5a70033f899de3647e2e987fb188fe918eeb7fdb75d9` |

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
