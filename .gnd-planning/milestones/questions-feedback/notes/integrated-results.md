# Integrated verification · questions-feedback

The tested commit is `9640ed547d192270ea4693f63eb0eca0fe5c773c`. BASE is the clean detached
`507ee843711a1874e13d95b96a9de3f4b17ac220` checkout. [Amendment 1](plan-amendment-1.md)
replaces the initial D7 gate. The raw exits stand. Compare diagnostics and
links individually. No other exception applies.

The exit command is the exact §9 selection. The extra command runs every
other direct phase module once. These and the affected selection overlap.
Their totals cannot be added. Historical and live runs were outside scope.

### exit · exit 1

```text
uv run pytest -q tests/test_questions_feedback_validation.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3c_restructure.py tests/test_oq2d_rule_forms.py tests/test_oq4a_question_rules.py tests/test_oq3d_acceptance.py tests/test_oq4b_scores.py tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_questions_feedback_workflow.py tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
1 failed, 1799 passed, 2 deselected in 689.71s (0:11:29)
```

### extra · exit 0

```text
uv run pytest -q tests/test_validation_hints.py tests/test_model_validation.py tests/test_v62_phase4_validation.py tests/test_v62_phase4_aggregate.py tests/test_oq1c_date_aggregates.py tests/test_rf1_cli_pins.py tests/test_yaml_comment_neighbor.py tests/test_reference_universe.py tests/test_v6_phase2_mandatory.py tests/test_v6_phase2_mandatory_disjunctive.py tests/test_subtype_universe.py tests/test_verify_cli.py tests/test_measure_score.py --tb=short
511 passed in 41.39s
```

### affected · exit 0

```text
uv run python scripts/test_affected.py
2044 passed, 1 deselected in 659.82s (0:10:59)
```

### lint · exit 1

```text
uv run ruff check
Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
```

### freshness · exit 0

```text
uv run python scripts/components_index.py --check

```

### index · exit 0

```text
uv run python scripts/components_index.py changed --base main --strict
changed against origin/main (507ee84): 284 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
```

### pin · exit 0

```text
uv run python scripts/components_index.py changed --base 507ee843711a1874e13d95b96a9de3f4b17ac220 --strict
changed against 507ee843711a1874e13d95b96a9de3f4b17ac220 (507ee84): 284 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
```

### self · exit 0

```text
uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
D7 controls passed
```

### d7 · exit 0

```text
uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
Ruff base=116 candidate=116 added=0
links base=8 candidate=8 added=0
```

## Record identities

| Path | SHA-256 |
|---|---|
| [questions-feedback-plan.md](questions-feedback-plan.md) | `f035c5f1a518167c78287ea9f8ebd4335ef10872a5426f906fcb65af26d2d37a` |
| [plan-amendment-1.md](plan-amendment-1.md) | `4c0dec6f02ca4ce424b3b19730e025fb6074715b7d485918148ff238f4931641` |
| [001-plan-gate.md](../001-plan-gate.md) | `301702880c98f54e77ee6f934a6a3fc004d42366a5759b58229e00963590b22c` |
| [002-plan-gate.md](../002-plan-gate.md) | `dc4088d18b7ee252be02a74ffdca4578e68d0c85c8ebff7eb4ac635203b4af8d` |
| [003-phase-1.md](../003-phase-1.md) | `416118d5727aad967d58dfb47abbdade89e92bc2ac9704ed04972fd015dad282` |
| [004-phase-2.md](../004-phase-2.md) | `eefa252e29718dfb2ff203e968f294d547cee1d92d4ab9afb85325dcb6037069` |
| [005-phase-3.md](../005-phase-3.md) | `da9a3164edaebdec36ebd6b146d7647fbb6a3325acc00cafe3f3b7c8e6e7a1a9` |
| [006-phase-4.md](../006-phase-4.md) | `10dff72518dccc9b8791a99f2af901640bd605e1654f2dbd23de53dc93d9ac9f` |
| [007-phase-5.md](../007-phase-5.md) | `fcb5bd08ab577002241c0629fc22e4c028fbdbbf7d9d5611cb14533ca6e15817` |
| [008-phase-6.md](../008-phase-6.md) | `6e734b31eae144c4e6030aa18d023af79e45e53cdacec759e5f54286e6559663` |
| [009-phase-7.md](../009-phase-7.md) | `b601cab42bd25bb1e551f96673678c192e0541ff2a4ba2bad20680682cfb0736` |

## Phase evidence at the recorded revisions

The independent reconstruction matched all 229 evidence hashes against
the original phase commits and all 12 review inputs and returns against
local captures, including the incomplete phase 4 read. Reconstruct each
review input from the brief and any separate diff under notes/reviews.
The legacy review status command exited 1. It treats these custom JSON
briefs as unrun legacy rounds. There is no legacy approval claim. These
were single reviewers using the tools selected by the owner.

| Phase | Commit | Direct | Affected | Reviewer |
|---|---|---|---|---|
| [1](../003-phase-1.md) | f2efa44c | 265 passed in 90.80s (0:01:30) | 164 passed in 12.57s | GLM |
| [2](../004-phase-2.md) | 1de94a18 | 572 passed in 778.07s (0:12:58) | 478 passed in 588.68s (0:09:48) | GLM |
| [3](../005-phase-3.md) | 42707b10 | 337 passed in 161.58s (0:02:41) | 747 passed in 387.87s (0:06:27) | GLM |
| [4](../006-phase-4.md) | b4ae3cc5 | 599 passed in 251.91s (0:04:11) | 1802 passed in 479.55s (0:07:59) | Gemini via agy |
| [5](../007-phase-5.md) | 2e489c8e | 507 passed in 68.41s (0:01:08) | 1891 passed in 475.29s (0:07:55) | Gemini via agy |
| [6](../008-phase-6.md) | 5f93955e | 695 passed in 204.59s (0:03:24) | 2032 passed, 1 deselected in 537.58s (0:08:57) | Gemini via agy |
| [7](../009-phase-7.md) | 9640ed54 | 535 passed in 250.01s (0:04:10) | 2044 passed, 1 deselected in 576.97s (0:09:36) | Gemini via agy |

### Reading the integrated selection

- `test_oq3d_acceptance.py::test_independent_replays` independently
  reloads both views. The same module checks policy authority, coverage,
  cascades, re-evaluation and disclosure.
- `test_oq4b_scores.py::test_planted_and_clean` checks the six fractions
  and counts. The two-cell, typed multiplicity, native authority,
  attachment and changed-input controls exercise their boundaries.
- `test_questions_feedback_workflow.py` checks actual and substituted
  rows, failures while ready, separate checkpoint holds and both examples.
  The offline wheel and clean installed runs are phase 7 evidence.
- The raw scaffold failure is covered only by the D7 comparison. The
  comparator holds check definitions fixed, checks the pinned base,
  compares diagnostic and broken-reference multisets and runs the
  scaffold's bootstrap checks. Its self-test includes substitutions in
  already failing files. These checks leave predecessor records intact.
