# Review brief: a unit's diff

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

This diff makes the `min` and `max` aggregates of structured derivations accept Date and
DateTime inputs, repairs the documentation that describes aggregates, and retires one
strict xfail target of an earlier test module. Is the product behaviour right for every
legal input of its class, and does each test fail when the behaviour it names is wrong?

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. `min` and `max` over a Date or DateTime `of` term return one of the group's input texts, chosen by calendar day or by instant and never by text order; `sum` and `avg` over them are still refused at validation with `semantic:aggregate-input-type`.
- C2. When several inputs of a group denote one instant the result is the text that sorts first, whatever the row order; a group mixing values with and without a UTC offset yields no rows and the relation is unavailable with reason `aggregate:mixed-offset` (exit 4 from `gnd check`).
- C3. No existing aggregate behaviour changed: Integer, Decimal, Rational, Float and Number aggregates, `count`, and every other refusal behave as before.
- C4. Every other consumer of an aggregate's analysis or result (redaction, applicability, verbalization, exporters, why-not, evolve, synth) either handles a Date or DateTime aggregate result correctly or refuses it; none emits a wrong value.
- C5. `representation-format.md` now states what the code does for every input kind of every aggregate function, and nothing in it or in the `gnd-model-from-text` skill still contradicts the code.
- C6. Each test of `tests/test_oq1c_date_aggregates.py` would fail if the behaviour in its name were wrong, and the edits to `tests/test_oq0_regression_case.py` and the ledger weaken no check for the findings that are still open.

## Standing check: code fitted to its examples

Read each new regular expression, string split, slice and special-case branch as a claim
that it covers its input class. Build a legal input of that class that the tests and
fixtures lack, run it, and report a wrong result as a finding that names the input.

## The change under review

The work from `4ffe7f0a` to the working tree (the spec commit `66add61a` plus uncommitted
changes). Its diff, without the planning folder, is `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U1-r1/diff.patch`.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U1-r1/diff.patch` | `cf44aa0645c061f91f1491ee127c1d79b3f8e0590901d8bf5e8e55ecef4a585e` |
| `.gnd-planning/milestones/ontology-from-questions/notes/phase-U1-spec.md` | `b8f82e182a233d7d3adffeb611beeaccde3a3642685be87be589bf0fe45aa5d3` |
| `docs/reference/formats.md` | `b5be9676bf4f9eb76d51d36211e242be10239e20d34ee6ef2f3828a2e4425ba1` |
| `src/gnd/extensions.py` | `520d4d06a78dd47e718d1b130f6c8d115629145da45cf99cff4f61a0e880d125` |
| `src/gnd/model/_validation.py` | `f02713ea909c0798402f6c92c6f5b480eaaed799414ddb9c1a0708a7a51919ad` |
| `src/gnd/skills/gnd-model-from-text/SKILL.md` | `730c7c3c759843f9f8a6566756f72c3e1134d23d30f71e36a6155ee08974ca92` |
| `src/gnd/skills/gnd-model-from-text/references/csdp-workflow.md` | `6f78dc70542ded5c4b83a3f71c9ae62d2211476afba79c588409a7b6adee0fae` |
| `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md` | `5d723fafe06d6cc0074eda22984daa3835530faa812de6d34fe2c0b4fa9bbce0` |
| `src/gnd/skills/gnd-orm-core/references/representation-format.md` | `0a0999449676eb4fbbb54f1b2143c0a7ad2374ee7d09c48652e2695b60de0c9e` |
| `tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml` | `c04f85870e260a2562dbede852cb57d41076bbb55d908cbfbadc159a1f54053f` |
| `tests/test_oq0_regression_case.py` | `b3bd4fd5f2b5e3c2e7c673ae62f50f21f5f93c5fb4d1c04009ebdc88e0628f28` |
| `tests/test_oq1c_date_aggregates.py` | `3ecba16669c8068994b67df6ebbd96266ae743da499b33f854d0adc1ed558385` |

You may read anything else in the repository that helps you answer. You may run
`uv run gnd ...` and `uv run pytest -q <file>` on small inputs; write scratch files only
under a temporary directory outside the repository, and change no file of the repository.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each
finding give: a severity (High, Medium or Low); the file and line; the concrete input
or command that shows it, with the output you observed; and what a fix must do. Say
plainly when you did not run something. Do not report style.
