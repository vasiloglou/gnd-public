# Review brief: a phase's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Do the no-change refusal and digest-bound verifier meet A1–B5, preserve refusal precedence, and retain existing integrity checks?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. A valid no-op refuses before radius construction, including cancelling operations.
- C2. Byte-identical roots verify across spellings while changed includes, headers, projections and ambiguous indexes refuse.

## The change under review

The work from `20457ea6` to the working tree at `e4d7b31ce2dd`. Its diff is `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF4-r1/diff.patch` | `b06c2be501305dea2cc7057e10a75b24410c5437e6f6efaa08e41ec0faa06d44` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/cli-successors.json` | `78c07325ce431793614be9871cf5bf718684605a2baf414760c110c7b37a1bd6` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/dynamic-query-successor.json` | `ca513a100f2ec53567c9ca41bb194258ff76e8aac5c1b4665e069c77a11065be` |
| `.gnd-planning/milestones/extraction-growth-feedback/evidence/GF4/local-verification.md` | `7dfae3a380a590028b18fc3ce188bce3f4ae385b2db1cb4ca734929a85dbad50` |
| `dev/components/COMPONENTS.md` | `7fe0837340bdfc152f65b934e216870273b8f9ef7d488185dc4b901384f0c93c` |
| `dev/components/modules/evolve.md` | `fdec17123852d2a82f9a84561826c76a904ed7e05cd8e9ea79bb582886cb857f` |
| `dev/components/modules/extract.md` | `2ed08c5c4841e262f45fa48d3625183a19a5e202cbe5494e7b647a33f00965d3` |
| `src/gnd/evolve/service.py` | `a0e1edcc6b5cd30791c8cd5c9785f47ea4ec045d6fa234876354591c1bd5e858` |
| `src/gnd/export/verification_service.py` | `e5c1e3e488e5eeda1b202941fe456cf39dfb2538026d317beeec2d455fbacff2` |
| `src/gnd/extract/service.py` | `2a6b713dd2273090d8403b662a7a37b2c77aad5c5551c66dc41174211f6a461d` |
| `src/gnd/skills/gnd-extract/references/extraction-contract.md` | `40e90ffbeebda601949afe5193a4c78a46dd7214e347924bab6cbb4c94685d4d` |
| `src/gnd/skills/gnd-model-evolve/references/evolution-contract.md` | `1ee2a7fe7aee24bde402392fb52835bf84c5b8bfd10f602efbaf536b5a3015ca` |
| `tests/support/pyrel_application_successors.py` | `ce2793850b820c97f5a44d89e678b3bb96ea790acda92cac412014549cda12ac` |
| `tests/test_growth_feedback_repairs.py` | `e75daef5f574106d4fa45ffec2a0fdd42aebdae499796fc08475a11bd3369aad` |
| `tests/test_lx1_flattening.py` | `0a25138c5a07c6789dde8aa682127baf7d6f8f344e6aebe1811100505b2ada19` |
| `tests/test_rf5_commands.py` | `8dffa1fad993a0f9069adcf027a1f1b01b9420b69febe32873d4a4d0074da8ef` |
| `.gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF4-spec.md` | `8a542b5da38a4452489281b1e1eec4354321624cb31a443d3a42aadbbd875c24` |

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
