# Review brief: the needs check after its second repair round (third round, entry to unit U3)

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

`gnd needs check MODEL NEEDS` (format `gnd-needs-v1`, module `src/gnd/needs.py`) has been
reviewed twice. Each round classed about twenty findings blocking, and eight of the second
round's came from the first round's repairs. The second round's repairs have not been
reviewed. Later work will read this check's results as readiness evidence. Are the second
round's repairs right for every legal input of their class, did any of them break
behaviour that was right before, and does each new test fail when the behaviour it names
is wrong?

## Claims to test

For each, try to show where it is false: a claim is met only if you looked for the case
that breaks it and did not find one.

- R1. Each second-round finding that `FINDINGS.md` of round 2 marks fixed is fixed for its whole input class, not only for the reviewer's example.
- R2. The instance builder and the checks (`_Fresh`, `_unfolded`, `_reference_rows_fit`, `_instance`, `_chase`, `_every_clause`, `_merged`, `_result_fact_type`, the neighbour and shared-part scenarios) do what `needs-format.md` says. Look for a small legal model and needs file where a binding that is sound by the page's rules fails, or an unsound one passes, or the result depends on the order or spelling of atoms, parts, clauses, needs or variables.
- R3. Protection: no value of a role with a `redact` disclosure is built, read or printed, in any disclosure mode, with or without `--population`.
- R4. `gnd needs check` never exits with a traceback or hangs on a file within the size cap, and exits only 0, 1, 3, 4, 66 or 74. Every search has a bound that is reached as `unchecked`, never as a wrong `pass`.
- R5. The reader (`load_needs`) is total: any byte string within the cap gives a parsed file or exit 3.
- R6. Each test added in the second round (names starting `test_s`, and the tightened `test_r5`, `test_r7`, `test_r15`, `test_r17`, `test_t1`, `test_g3`, the size-cap test, and `tests/test_oq_other_domain.py`) would fail if the behaviour in its name were wrong.

## Standing checks

Code fitted to its examples: read each new regular expression, string split, slice and
special-case branch as a claim that it covers its input class. Build a legal input of
that class that the tests and fixtures lack, run it, and report a wrong result as a
finding that names the input.

Rules fitted to one case: name any rule that works only for the shapes of the regression
case under `tests/fixtures/ontology-from-questions/regression/` (its names, its sizes,
the order of its parts or atoms, its primitives). Report it as High.

## The change under review

`.gnd-planning/milestones/ontology-from-questions/notes/reviews/entry-U3-needs-r3/diff.patch`: the difference between the bytes the second round read and the committed
bytes, without the planning folder. The second round's report and its dispositions are the
two files listed after it. Do not re-report a finding that round 2's `FINDINGS.md` marks
deferred (11, 18, 24) unless a repair made it worse. All fixture material is made up.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/entry-U3-needs-r3/diff.patch` | `72668bc8f4162e478b83e10ad4e925916adc27edd5e812fcc4b0326003121a08` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/review.md` | `80ba3c3e645b09dd21fd07f93a5b7add9a7b009043c1c1f328d76de8792ada4a` |
| `.gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/FINDINGS.md` | `2da2e45872d299f3b8193a3a26fe390ce7cebf730a5e8290a8eba88be8a8701a` |
| `src/gnd/needs.py` | `ce174ed96a3e41e86f6b0f9aec7b4403df28e23dba018ec0e39aff68093ae121` |
| `src/gnd/commands/checking.py` | `a3fd79a244eb7c7b3b8bd6d9494303b6f2296cbe17899f886ba6a8a6c7e03140` |
| `src/gnd/skills/gnd-orm-core/references/needs-format.md` | `653ac0e3e2147d13746d2795ad4c716f709a7f3b16b6f5dacb44f3717ef9eb23` |
| `tests/test_oq2a_needs_check.py` | `c55bb91afa717938b6361e313467c12a80ebb7f3ea865ed41d84f523043e5920` |
| `tests/test_oq_other_domain.py` | `be66f2cb871d6a85a445ad863ffc5a83733a70f6e01aa826229af2c92e288c1c` |
| `tests/fixtures/ontology-from-questions/other-domain/staffing.needs.yaml` | `164623db4567e78037027ae05e6d7a8471bae4eb1b4ecc32e7f4911f6bf0cbc9` |
| `tests/fixtures/ontology-from-questions/other-domain/approvals.needs.yaml` | `872222a45edfaf7ea9b5e9faad03e3b9ab9dbd9e022f26a56fe5c71aa5f51db3` |
| `tests/support/oq_regression.py` | `e5330a4714982e1af45017c3b4ce258223d073d9a53a4fcf50e1d31e0f668b7c` |

You may read anything else in the repository. You may run `uv run gnd ...`,
`uv run python` and `uv run pytest -q <file>` on small inputs; write scratch files only
under a temporary directory outside the repository, and change no file of the repository.

## What to return

A verdict line, `APPROVE` or `CHANGES_REQUESTED`, then numbered findings. For each give:
a severity (High, Medium or Low); the file and line; the concrete input or command that
shows it, with the output you observed; whether it is new in the second round's repairs
or was there before them; and what a fix must do. Say plainly when you did not run
something. Do not report style.
