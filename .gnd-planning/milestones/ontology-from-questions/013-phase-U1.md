---
milestone: ontology-from-questions
station: phase-U1
scope: phase-U1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/ontology-from-questions/notes/phase-U1-spec.md sha256 b8f82e182a233d7d3adffeb611beeaccde3a3642685be87be589bf0fe45aa5d3"
    exit: "n/a -- ruling"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py -k g1_"
    exit: 0
    output: "1 passed, 28 deselected in 6.09s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py -k g2_"
    exit: 0
    output: "1 passed, 28 deselected in 3.60s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py -k g3_"
    exit: 0
    output: "1 passed, 28 deselected in 4.46s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py -k g4_"
    exit: 0
    output: "11 passed, 18 deselected in 43.83s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py -k g5_"
    exit: 0
    output: "4 passed, 25 deselected in 4.04s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py -k g6_"
    exit: 0
    output: "1 passed, 28 deselected in 54.54s"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py"
    exit: 0
    output: "29 passed in 66.94s (0:01:06)"
  - command: "uv run pytest -q tests/test_oq1c_date_aggregates.py tests/test_oq0_regression_case.py tests/test_exact_numeric_aggregates_phase1.py tests/test_exact_numeric_aggregates_phase2.py tests/test_exact_numeric_aggregates_phase3.py tests/test_v62_phase4_validation.py tests/test_model_validation.py tests/test_public_aggregate_surface_corpus_controls.py --tb=short"
    exit: 0
    output: "244 passed, 5 xfailed in 227.78s (0:03:47)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 544.98s (0:09:04)"
  - command: "uv run ruff check src/gnd/extensions.py src/gnd/model/_validation.py tests/test_oq1c_date_aggregates.py tests/test_oq0_regression_case.py tests/test_packaged_skills.py"
    exit: 0
    output: "All checks passed!"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-U1-spec.md
    sha256: b8f82e182a233d7d3adffeb611beeaccde3a3642685be87be589bf0fe45aa5d3
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U1-r1/review.md
    sha256: 7a8bf10ff0be7362aa50a161e7963493bbc3116a7827eb3013e93e974ac70ebf
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U1-r1/FINDINGS.md
    sha256: df3383a4422c33d4b50e30a830cd813fa12f0a85953ce51314a48fde34a155fd
---

# Unit U1 (phase OQ1c): date aggregates and the normative home

## Claim

`min` and `max` in a structured derivation accept Date and DateTime inputs
and return one of the inputs unchanged; DateTime values are compared as
instants. `sum` and `avg` over them stay refused. The normative home and the
`gnd-model-from-text` skill say what the code does. Finding 10's strict
target passes without its mark.

One gate value differs from plan r4: a group that mixes values with and
without a UTC offset is reported `unchecked` and exits 4, where the plan
writes "refused, exit 3" (deviation D3 below, delegated, open to the owner).

## What shipped

- `src/gnd/model/_validation.py`: `analyze_aggregate` admits Date and
  DateTime for `min` and `max`; a Date or DateTime aggregate result binds
  only a head role of the same primitive.
- `src/gnd/extensions.py`: `_temporal_extreme` orders a group by the day or
  instant that the existing `gnd.values.canonical_scalar` reads. No new
  parser.
- `representation-format.md`: a table of input kinds per function, the tie
  and mixed-offset rules, the `round` paragraph, both refusal rows, both
  rounding rows, the `domain` exception and the primitive list.
  `docs/reference/formats.md` cites it.
- `gnd-model-from-text`: three statements replaced by a pointer to the home;
  money is `Decimal`.
- `tests/test_oq1c_date_aggregates.py` (new, 29 tests); the OQ0 module and
  ledger for the `met` target kind; the skill link inventory in
  `tests/test_packaged_skills.py` (three new links, regenerated).

## Gate output

The header holds each command with its exit and summary line. The focused
line, the guard list and the lint ran on the final bytes. The six per-gate
lines and the module line ran one edit earlier: a sentence of the home was
reworded after them, and the focused line covers the same tests after it.
Per plan gate:

| Plan gate (OQ1c) | Test selection | Result |
|---|---|---|
| 1. latest quarter is a `max`, joined back; Cobwell 2026-Q3 exits 1 | `-k g1_` | pass |
| 2. comparison-and-negation form pinned | `-k g2_` | pass |
| 3. `min` gives 2026-Q1 for all three | `-k g3_` | pass |
| 4. publication times by instant; copy without an offset | `-k g4_` | pass, with exit 4 in place of exit 3 (D3) |
| 5. four refusals of `sum` and `avg` | `-k g5_` | pass |
| 6. Q11 is one exact Decimal sum, 37850000 | `-k g6_` | pass |
| B5: X10 passes unmarked | OQ0 module, in the focused line | pass; the module now has 5 strict xfail targets |

The first guard-list run failed four tests, all inventories that the change
had to update: the skill link inventory (three new links) and the dynamic
read inventory (a subscripted annotation on the new helper, removed). The
first focused run after the review repairs failed one test that pins a
sentence of the home; the sentence was restored. The header's lines are the
runs after those repairs.

## Size against the estimate

| Part | Estimate | Result |
|---|---|---|
| Product code | 50 | 35 added, 1 removed |
| New test module | 260 | 374 |
| OQ0 module, ledger, link inventory | 40 | 23 added, 23 removed |
| Documentation and skill text | 90 | 70 added, 24 removed |
| Total changed lines | 440 | 550 (502 added, 48 removed) |

1.25 times the estimate; the stop line of A5 was 880. The test module is
where it grew: it was 295 lines before the review and 374 after it.

## Elapsed time

54 minutes of wall time, from reading the amendment at 22:37 to the last
gate result at 23:31, by the machine's clock. The guard list ran in full
three times, at 12.5, 9.5 and 9 minutes each (the project rules say "about
two minutes"), partly beside other work; the Codex round took 4 minutes.

## Deviations from the spec and the plan

| ID | Deviation | Why |
|---|---|---|
| D3 | Gate 4's mixed-offset copy exits 4 (`unchecked`, reason `aggregate:mixed-offset`), not 3 | measured: every failure met while an aggregate is evaluated is `unchecked` today (`term:exact-value-too-wide` exits 4), and exit 3 is a refused input file. Both DateTime forms are valid values. Delegated ruling in the spec; the owner may overrule (U1-Q1) |
| D4 | The gate-1 target is two derived fact types over the derived `firm_reported_period_ending`, with `over: [$p]`, not "the same binding as G0.5's case 4" | measured: on the repaired model `over: [$o]` is refused (`semantic:aggregate-over-unbound`) because `observation` has an external reference and so no primitive. X10 keeps the original binding on the grown model |
| D6 | The ledger has a third target kind, `met` | B5 says the owning phase removes the mark; OQ0's structural tests required a mark on every test target |
| -- | A prototype of the product change existed before the spec was ruled | it was written to probe what a mixed set does at the command line; the spec says so under S6 and S7 |
| -- | The reason `aggregate:invalid-temporal` exists in code and has no test | it guards a value the population loader already refuses; it is not reachable through the command line |

## Review

One Codex round, one reviewer, prompt on stdin; verdict CHANGES_REQUESTED,
nine findings, all reproduced. Detail in
[FINDINGS.md](notes/reviews/phase-U1-r1/FINDINGS.md).

| Class | Count | Findings |
|---|---|---|
| Blocking, fixed | 6 | F2 (product: a result could enter a head role of another primitive), F5 (home still contradicted the code in three places), F6, F7, F8 (tests that passed on wrong behaviour), F9 (a check of the open half of finding 10 was dropped) |
| Earlier defect, not fixed | 2 | F1 (a `semiderived` aggregate exits 70, also for Integer), F3 (a `where` comparison orders DateTime values as text) |
| Hardening, not fixed | 1 | F4 (the specific reason is in the message, not in `reason_code`) |
| Completeness | 0 | |

"Earlier defect" is a class this record adds to A4's three: wrong product
behaviour that the unit did not introduce and that reaches beyond it. F2's
regression test failed before the fix. F6 and F7 strengthened tests of code
that was already right, so they passed when added.

No second round ran. **The repaired bytes are unreviewed.**

## Refactoring review

Nothing refactored. The new helper reuses `canonical_scalar`; no second
date or time reader was written. No shim, no moved name.

## Boundary -- what this unit does NOT establish

- Exporters and other consumers are not gated. Probed once: `gnd export
  souffle` and `gnd export pyrel` each exit 3 on the repaired model with a
  Date `max` bound; neither emits a program. The cause of each refusal was
  not isolated. Lean and `why-not` were not run.
- A `where` comparison over DateTime values, with or without an aggregate,
  still compares text (F3).
- A claim that writes the result's instant in another text form does not
  match (spec D1).
- The repository-wide lint is not a unit gate (A7).
- Nothing was pushed. No certification, publication or merge.

## Open questions

| ID | Question | Owner |
|---|---|---|
| U1-Q1 | Accept exit 4 for a mixed-offset group (D3), or require exit 3 as plan r4 writes, which needs a new refusal route out of evaluation | the owner |
| U1-Q2 | F3: `where` comparisons order DateTime values as text and can return wrong rows with exit 0. Repair in this milestone (which unit), or file it against `main` | the owner; most serious row |
| U1-Q3 | F1: a `semiderived` fact type with any aggregate exits 70 (lineage missing). Earlier defect; file it | the owner |
| U1-Q4 | The head type check accepts any variable for a String, Date, DateTime or Binary role (an Integer aggregate result validates into a Date role). U1 closed it for Date and DateTime aggregate results only | the owner; candidate issue |
| U1-Q5 | F4: give `aggregate:` reasons their own `reason_code`, visible under redaction | hardening; the close |
| U1-Q6 | An aggregate cannot be `over` an entity with an external reference (D4). U2's bindings aggregate over observations of the repaired model and will meet this | U2's spec |
| U1-Q7 | The guard list takes 9 to 12.5 minutes on this machine, not two; it dominated the unit's wall time | the owner, with OQ0-Q3 |
| U1-Q8 | The checkpoint review of 2026-12-14 read this unit's repaired bytes with U2. Its one finding on them (F3: a Date or DateTime result entered a head role that has no primitive) is fixed; its findings and their classes are in [record 015](015-phase-U2.md) and `notes/reviews/checkpoint-U1-U2-r1/FINDINGS.md`. Tests of this unit on models outside the regression case were added then (`tests/test_oq_other_domain.py`) | recorded; nothing open |

The repaired bytes of this unit are reviewed with U2 at the checkpoint
after U2 (plan amendment 2, section B2); that round's findings are in U2's
record.

## Refuted premises

| Premise | Where | Measured |
|---|---|---|
| A mixed-offset set "is refused, exit 3" | plan r4, OQ1c gate 4 | evaluation failures are `unchecked`, exit 4 (D3) |
| The target is "the same binding as G0.5's case 4" on the repaired population | plan r4, OQ1c gate 1 | that binding is refused on the repaired model for its `over` variable (D4) |
| The guard list "takes about two minutes" | project rules | 545 s, 570 s and 754 s here |

No plan bytes were changed. The repairs to the plan are for the close.

## Token capture

Off, by the owner's amendment of 2026-12-13. The two hooks are still in the
worktree's local settings file: this session does not edit its own
configuration on another session's message.
