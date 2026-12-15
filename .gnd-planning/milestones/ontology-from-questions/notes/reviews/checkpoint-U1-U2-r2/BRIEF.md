# Review brief: the repairs to units U1 and U2 (second round)

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

A first review round found 21 defects in two units: U1 (Date and DateTime `min` and `max`
in derivations) and U2 (the needs-file format `gnd-needs-v1` and `gnd needs check`). The
author repaired the ones classed blocking and then ran the check on models from other
domains, which led to two more repairs. Those repairs have not been reviewed, and they
rewrote the instance builder and the uniqueness chase of `src/gnd/needs.py`. Are the
repairs right for every legal input of their class, did any of them break behaviour that
was right before, and does each new test fail when the behaviour it names is wrong?

## Claims to test

For each, try to show where it is false: a claim is met only if you looked for the case
that breaks it and did not find one.

- R1. Each first-round finding that `FINDINGS.md` of round 1 marks fixed is fixed for its whole input class, not only for the reviewer's example: F1 (no value of a `redact` role is printed or read, in any disclosure mode, with or without `--population`), F2 (unfolding ends), F3 (U1: a Date or DateTime aggregate result needs a head role of that primitive, resolved), F4 (reader total), F5, F6, F7 (no dependence on part order), F8 (value-constrained parts), F9 and F10 (a population `gnd check` refuses is refused), F11 (no dependence on atom order), F12, F13, F14, F15, F17 b and c.
- R2. The rewritten instance builder (`_Fresh`, `_unfolded`, `_reference_rows_fit`, `_instance`, `_bound_rows`, `_chase`) and the clause join (`_every_clause`) do what `needs-format.md` says. Look for a small legal model and needs file where a binding that is sound by the page's rules fails, or an unsound one passes, or the result depends on the order or spelling of atoms, parts, clauses or variables.
- R3. The change to neighbours (a neighbour keeps its own value where it holds a part of another name; question constants rank first) agrees with the page and does not make two needs with the same meaning fail.
- R4. Rewriting the model document with `exclude_unset` changes no model: no key the author wrote is lost, for any model version, and reference rows are still inlined correctly.
- R5. `gnd needs check` never exits with a traceback or hangs, and exits only 0, 1, 3, 4, 66 or 74.
- R6. Each test added since round 1 (names starting `test_r`, the new `test_t6_` cases, `test_t6_the_size_cap_is_exact`, the strengthened gate, projection and page tests, the new U1 tests, and `tests/test_oq_other_domain.py`) would fail if the behaviour in its name were wrong.

## Standing checks

Code fitted to its examples: read each new regular expression, string split, slice and
special-case branch as a claim that it covers its input class. Build a legal input of
that class that the tests and fixtures lack, run it, and report a wrong result as a
finding that names the input.

Rules fitted to one case: name any rule that works only for the shapes of the regression
case under `tests/fixtures/ontology-from-questions/regression/` (its names, its sizes,
the order of its parts or atoms, its primitives). Report it as High.

## The change under review

`.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/diff.patch`: the difference between the bytes the first round read and the
committed bytes, without the planning folder and without one generated inventory file.
The first round's report and its dispositions are in the two files listed first below.
Do not re-report a first-round finding that is marked deferred (F16, F17 d, F21, the
second read of reference files) unless a repair made it worse.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/diff.patch` | `1903c8efc54460511fc0bfe26c609516be204066f43d0e2239478cb1828e1f57` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/review.md` | `46dead429b07ac9e01bb30663e55ee46a6debd954b28fa3ede9dc2fb343253b8` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r1/FINDINGS.md` | `953a54028d5164e3f568046bad08bb325020424a33a709689984a7e7c2a81700` |
| `src/gnd/needs.py` | `865a7b05711d74815d5ccf19f3ec44a3d130b5c298e6b26bfcdeb10d8a6e432d` |
| `src/gnd/model/_validation.py` | `89976ba26bae99f2d39694c2730bf22e217c8e8e9ad585a7863a7082231d67a1` |
| `src/gnd/commands/checking.py` | `a3fd79a244eb7c7b3b8bd6d9494303b6f2296cbe17899f886ba6a8a6c7e03140` |
| `src/gnd/skills/gnd-orm-core/references/needs-format.md` | `d29e1191ebb6cded8743768e0630026fe41933e322976d2aa333ad6f69961286` |
| `docs/reference/disclosure.md` | `e1086c0081d8ed9518771afab5235a54c3b51264d39c8f3294b933b98bdf7e75` |
| `tests/test_oq2a_needs_check.py` | `9d7f8a83b89ab11503719619857ced33729c0673546c1478d58c5baebd65272b` |
| `tests/test_oq1c_date_aggregates.py` | `60bc225671cf811916c31529b062acc8317a36c6546b29cde4c0ddf26167cb12` |
| `tests/test_oq_other_domain.py` | `1600669e70ca85830b4a433519b66bdf4c823974e15dd1fe4e79ed243700f2bb` |
| `tests/fixtures/ontology-from-questions/other-domain/staffing.needs.yaml` | `164623db4567e78037027ae05e6d7a8471bae4eb1b4ecc32e7f4911f6bf0cbc9` |
| `tests/fixtures/ontology-from-questions/other-domain/approvals.needs.yaml` | `872222a45edfaf7ea9b5e9faad03e3b9ab9dbd9e022f26a56fe5c71aa5f51db3` |
| `tests/support/oq_regression.py` | `e5330a4714982e1af45017c3b4ce258223d073d9a53a4fcf50e1d31e0f668b7c` |

You may read anything else in the repository. You may run `uv run gnd ...`,
`uv run python` and `uv run pytest -q <file>` on small inputs; write scratch files only
under a temporary directory outside the repository, and change no file of the repository.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each give:
a severity (High, Medium or Low); the unit; the file and line; the concrete input or
command that shows it, with the output you observed; whether it is new in the repairs or
was there before them; and what a fix must do. Say plainly when you did not run
something. Do not report style.
