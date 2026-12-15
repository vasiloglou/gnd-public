---
milestone: ontology-from-questions
station: checkpoint-review
scope: checkpoint-review
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: owner chose \"Yes, one more round (Recommended)\" at the checkpoint (record 017)"
    exit: "n/a -- ruling"
  - command: "codex exec --ephemeral -c model_reasoning_effort=\"high\" --sandbox read-only --color never --skip-git-repo-check -o review.md - < BRIEF.md"
    exit: 0
    output: "CHANGES_REQUESTED, 24 findings"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g1_"
    exit: 0
    output: "1 passed, 128 deselected in 4.88s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g2_"
    exit: 0
    output: "2 passed, 127 deselected in 4.61s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g3_"
    exit: 0
    output: "1 passed, 128 deselected in 9.70s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py -k g4_"
    exit: 0
    output: "1 passed, 128 deselected in 9.97s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py"
    exit: 0
    output: "130 passed in 57.96s"
  - command: "uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq1c_date_aggregates.py tests/test_oq0_regression_case.py tests/test_exact_numeric_aggregates_phase1.py tests/test_exact_numeric_aggregates_phase2.py tests/test_exact_numeric_aggregates_phase3.py tests/test_v62_phase4_validation.py tests/test_model_validation.py tests/test_public_aggregate_surface_corpus_controls.py tests/test_rf1_cli_pins.py tests/test_oq_other_domain.py --tb=short"
    exit: 0
    output: "529 passed, 5 xfailed in 109.33s (0:01:49)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 177.36s (0:02:57)"
  - command: "uv run ruff check src/gnd/cli.py src/gnd/commands/checking.py src/gnd/disclosure.py src/gnd/extensions.py src/gnd/model/_validation.py src/gnd/needs.py tests/support/oq_regression.py tests/support/oq_regression_build.py tests/support/pyrel_application_successors.py tests/test_disclosure_mode.py tests/test_oq0_regression_case.py tests/test_oq1c_date_aggregates.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_packaged_skills.py tests/test_rf1_cli_pins.py tests/test_rf5_commands.py"
    exit: 0
    output: "All checks passed!"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/BRIEF.md
    sha256: ea1b677102b39645a179746725b8f80e3f0597c5fe9115efca571650844053fc
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/diff.patch
    sha256: 1903c8efc54460511fc0bfe26c609516be204066f43d0e2239478cb1828e1f57
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/review.md
    sha256: 80ba3c3e645b09dd21fd07f93a5b7add9a7b009043c1c1f328d76de8792ada4a
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/checkpoint-U1-U2-r2/FINDINGS.md
    sha256: 2da2e45872d299f3b8193a3a26fe390ce7cebf730a5e8290a8eba88be8a8701a
---

# Second checkpoint review of U1 and U2, and its repairs

## Claim

One more Codex round read the bytes of U1 and U2 as repaired after the first
checkpoint review. It found 24 defects. Twenty-one were classed blocking and
are fixed, each with a regression test; three are deferred. Both gates of U2
and every earlier test still pass. The bytes as repaired here have not been
reviewed, and no further round runs.

## Gate output (verbatim)

The owner's ruling, as record 017 quotes it: "Yes, one more round
(Recommended)": one Codex round over the repaired bytes only; fix blocking
findings with failing-first tests; defer the rest; no third round.

The reviewer's first line was `CHANGES_REQUESTED`. Its text is
[review.md](notes/reviews/checkpoint-U1-U2-r2/review.md). The test results
are in the header, from one run after the last repair. The four gate lines
ran before the last test was added, so they count 129 tests and the module
line 130.

## Findings by class

The table of all 24, each with its class, disposition and test, is
[FINDINGS.md](notes/reviews/checkpoint-U1-U2-r2/FINDINGS.md).

| Class | Count | Findings |
|---|---|---|
| Blocking, fixed | 21 | 1 to 10, 12 to 17, 19 (product); 20 to 23 (tests that passed on wrong behaviour) |
| Hardening, deferred | 2 | 11 (the part rename in the test projection, U2-Q1), 24 (page tests) |
| Completeness, deferred | 1 | 18 (a model with includes is refused) |

Eight of the blocking findings (3, 4, 5, 7, 8, 12, 14, 19) were defects that
the first round's repairs introduced; the reviewer marks each as new. Two
more (2, 15) were earlier defects with a new mechanism. The reviewer found no new defect in U1's
product code and confirmed both gates and gate 4's gold-row comparison.

Of the regression tests, 24 cases were written and seen to fail before any
fix. `test_s8` (one read of the population) and `test_s17` (a constant and
its literal agree) were written after their fix; finding 17 stopped
reproducing once finding 7 was fixed.

## What changed

- `src/gnd/needs.py` (955 to 1,102 lines). Protection is decided before any
  instance is built. Every need is read against the model before any is
  checked. An instance is made consistent with itself under alethic
  uniqueness, and two free variables can become one. A second instance
  avoids the values the first holds, with no state shared between
  scenarios. The clause join lays each later clause over the body so far by
  the largest consistent match of atoms. Neighbour sharing is decided over
  every part at a place. The reader takes YAML scalars by their type, does
  not expand model authoring keys, and refuses any document its parser
  cannot build. The population is read once. The unfolding limit counts
  atoms and finds a rule that leads back to itself on its path. Reference
  rows are tried most constrained first, and a reached search limit is
  reported as such.
- `needs-format.md`: the page now says what the code does about head
  literals, protection, the clause join, the order of parts, refusals and
  the search limit.
- Tests: `tests/test_oq2a_needs_check.py` gains `test_s1` to `test_s19` and
  tighter assertions in six older tests; `tests/test_oq_other_domain.py`
  compares exact rosters and whole row collections.
- The generated inventory of dynamic reads was regenerated.

## Size

Hand-written product code, tests and page for U2 are now 2,724 lines against
the spec's 1,250: 2.18 times, up from 1.85 at the checkpoint. Amendment 1,
A5, stops a unit that passes twice its estimate before its gates are green.
The gates were green before this round; the lines were added by repairs the
owner ordered. The rule did not stop the run, and the figure is reported
here for the owner.

## Deviations

| ID | Deviation | Why |
|---|---|---|
| D16 | The needs reader imports the model package's document parser by its private name (`gnd.model._parsing._parse_model_document`) | The public wrapper expands model authoring keys, which was finding 13. The structure tests of the guard list pass. A public name for the unexpanded parser is a hardening item (R2-Q4) |
| D17 | A derived fact type whose first clause leads back to itself is refused with its own message, where the page before named only the size limit | Finding 14 needed the limit to count atoms; a cycle is then found on the path |

## Refuted premises

| Premise | Where | Measured |
|---|---|---|
| A repair round removes defects | amendment 1, A4, by implication | The first round's repairs introduced eight of the second round's blocking findings |
| The module's run takes about four minutes (U2-Q7) | record 015 | 58 seconds in this run; the same tests ran in 180 seconds before. The machine's load differed; neither figure is a benchmark |

## Refactoring review

`_Fresh` lost its shared counter of turns. `_every_clause` was rewritten and
no longer carries a union-find; `_merged` still does. Nothing moved or was
renamed; no shim.

## Boundary -- what this round does NOT establish

- The repaired bytes are unreviewed. Two rounds found 19 and 21 blocking
  defects; there is no reason to think the module is now free of them.
- The clause join and the reference search are bounded searches. Past
  100,000 steps the check says `unchecked`; it does not claim a result.
- Findings 11, 18 and 24 stand as the reviewer wrote them.
- Local branch only. Nothing has been pushed.

## Open questions

| ID | Question | Owner |
|---|---|---|
| R2-Q1 | The needs check refuses a model that uses includes | the successor milestone's plan |
| R2-Q2 | Page tests that tolerate contradictory text (finding 24) | hardening; the successor milestone |
| R2-Q3 | Keep the made-up-instance method, or replace it by one with a stated completeness argument | the owner, at the successor's plan |
| R2-Q4 | A public name for the model document parser without authoring-key expansion (D16) | hardening; the successor milestone |
