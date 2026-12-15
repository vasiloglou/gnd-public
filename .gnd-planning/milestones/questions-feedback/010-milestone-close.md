---
milestone: questions-feedback
station: milestone-close
scope: milestone-close
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: uv run pytest -q tests/test_questions_feedback_validation.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3c_restructure.py tests/test_oq2d_rule_forms.py tests/test_oq4a_question_rules.py tests/test_oq3d_acceptance.py tests/test_oq4b_scores.py tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_questions_feedback_workflow.py tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: "FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap\n1 failed, 1799 passed, 2 deselected in 689.71s (0:11:29)"
- command: uv run pytest -q tests/test_validation_hints.py tests/test_model_validation.py tests/test_v62_phase4_validation.py tests/test_v62_phase4_aggregate.py tests/test_oq1c_date_aggregates.py tests/test_rf1_cli_pins.py tests/test_yaml_comment_neighbor.py tests/test_reference_universe.py tests/test_v6_phase2_mandatory.py tests/test_v6_phase2_mandatory_disjunctive.py tests/test_subtype_universe.py tests/test_verify_cli.py tests/test_measure_score.py --tb=short
  exit: 0
  output: 511 passed in 41.39s
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 2044 passed, 1 deselected in 659.82s (0:10:59)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
  output: ''
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 284 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base 507ee843711a1874e13d95b96a9de3f4b17ac220 --strict
  exit: 0
  output: 'changed against 507ee843711a1874e13d95b96a9de3f4b17ac220 (507ee84): 284 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python scripts/test_affected.py --base 16be3dd4
  exit: 0
  output: 153 passed in 1.26s
- command: uv run pytest -q tests/test_oq4a_question_rules.py::test_set_evaluation_limit_counts_distinct_injected_values tests/test_oq4a_question_rules.py::test_equivalent_set_parameters_in_both_orders tests/test_oq4a_question_rules.py::test_structured_value_checks_all_fields_even_without_a_source tests/test_oq2a_needs_check.py::test_q2_a_root_with_includes_binds_whatever_its_files_and_rules_are_called --tb=short
  exit: 0
  output: 5 passed in 1.54s
- command: review_tool.py status .gnd-planning/milestones/questions-feedback
  exit: 1
  output: Legacy status does not recognize the custom phase reviews.
- command: uv run python tools/run_gnd_review_panel.py .venv/close-request.json --out .venv/close-panel --reviewer-timeout 2100 --overall-timeout 2250
  exit: 0
  output: '["codex", "gemini", "kimi", "glm"]'
- command: uv run gnd review finalize .venv/close-panel .venv/close-synthesis.json --out .venv/PANEL-REVIEW.md
  exit: 0
  output: '{"advisory":true,"agreed_concern_count":1,"command":"review finalize","divergent_concern_count":0,"gnd_version":"0.7.3","outcome":"quorum-established","prioritized_fix_count":1,"quorum_met":true,"report_path":".venv/PANEL-REVIEW.md","required_successes":3,"run_sha256":"346f65fad3763f2ba57bbbed8f92f1e31b90ab9f2b79ac86406dcddc43374f7d","schema_version":1,"successful_reviewer_ids":["codex","gemini","kimi","glm"],"synthesis_sha256":"d4b4418f9122d5fff0a8bbfb0431768f95dac1410a1183a14cd59cdf42c56226","tool":"gnd"}'
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < request.ndjson
  exit: 0
  output: See notes/reviews/supplement/review.md and input.json
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 287 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: 'ruling: owner amended .gnd-planning/milestones/questions-feedback/notes/questions-feedback-plan.md sha256 f035c5f1a518167c78287ea9f8ebd4335ef10872a5426f906fcb65af26d2d37a'
  exit: n/a -- ruling
- command: 'ruling: delegated (auto=true) approved .gnd-planning/milestones/questions-feedback/notes/close-delta.md sha256 f390fb2b9ee9240f7312c2896116a9cecc20dfaba767f16dbc4c773a9ced8cbf'
  exit: n/a -- ruling
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: Focused checks cover current contracts. Historical replays and exhaustive scans are separate.
evidence:
- path: .gnd-planning/milestones/questions-feedback/001-plan-gate.md
  sha256: 301702880c98f54e77ee6f934a6a3fc004d42366a5759b58229e00963590b22c
- path: .gnd-planning/milestones/questions-feedback/002-plan-gate.md
  sha256: dc4088d18b7ee252be02a74ffdca4578e68d0c85c8ebff7eb4ac635203b4af8d
- path: .gnd-planning/milestones/questions-feedback/003-phase-1.md
  sha256: 416118d5727aad967d58dfb47abbdade89e92bc2ac9704ed04972fd015dad282
- path: .gnd-planning/milestones/questions-feedback/004-phase-2.md
  sha256: eefa252e29718dfb2ff203e968f294d547cee1d92d4ab9afb85325dcb6037069
- path: .gnd-planning/milestones/questions-feedback/005-phase-3.md
  sha256: da9a3164edaebdec36ebd6b146d7647fbb6a3325acc00cafe3f3b7c8e6e7a1a9
- path: .gnd-planning/milestones/questions-feedback/006-phase-4.md
  sha256: 10dff72518dccc9b8791a99f2af901640bd605e1654f2dbd23de53dc93d9ac9f
- path: .gnd-planning/milestones/questions-feedback/007-phase-5.md
  sha256: fcb5bd08ab577002241c0629fc22e4c028fbdbbf7d9d5611cb14533ca6e15817
- path: .gnd-planning/milestones/questions-feedback/008-phase-6.md
  sha256: 6e734b31eae144c4e6030aa18d023af79e45e53cdacec759e5f54286e6559663
- path: .gnd-planning/milestones/questions-feedback/009-phase-7.md
  sha256: b601cab42bd25bb1e551f96673678c192e0541ff2a4ba2bad20680682cfb0736
- path: .gnd-planning/milestones/questions-feedback/notes/questions-feedback-plan.md
  sha256: f035c5f1a518167c78287ea9f8ebd4335ef10872a5426f906fcb65af26d2d37a
- path: .gnd-planning/milestones/questions-feedback/notes/plan-amendment-1.md
  sha256: 4c0dec6f02ca4ce424b3b19730e025fb6074715b7d485918148ff238f4931641
- path: .gnd-planning/milestones/questions-feedback/notes/auto-intake.md
  sha256: 8b04d46ff196c29a61dc4ee3184bfde377bb4a075e83c9f716b6d407f125e9da
- path: .gnd-planning/milestones/questions-feedback/notes/integrated-results.md
  sha256: 6c7ef66c331a5d6bb55a2e6e9aa574d362ac959a4992f9afa038f5560ee52bd0
- path: .gnd-planning/milestones/questions-feedback/notes/close-delta.md
  sha256: f390fb2b9ee9240f7312c2896116a9cecc20dfaba767f16dbc4c773a9ced8cbf
- path: .gnd-planning/milestones/questions-feedback/notes/close-review.md
  sha256: 4bb0f719fab1a538290184af42f30ce4f8975215035ba52736bef478b9e7f90a
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/supplement/input.json
  sha256: a0a4ca99aefb95674682b6194b210a31940b7dc9aa73ab2e596f4f0f1a2ce59d
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/supplement/review.md
  sha256: d4207052c0b0894776c758e5e9112bf8cf42dd91bf73ca1acb62b0b975588c58
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/supplement/FINDINGS.md
  sha256: 18059160b93a6da670068e602c1914e85e0bddd24101895e83e1eb38c3b3e230
- path: .gnd-planning/milestones/questions-feedback/evidence/d7.py
  sha256: 5c26f7bf28e4a684932c875156a427b867175304a8793fd8238ffd10b4a617f8
- path: .gnd-planning/milestones/questions-feedback/README.md
  sha256: e00e116df4aa2f1c7bae1ed6e82ec611fb893146316f0ecab0279bf1bd93ef7a
- path: src/gnd/policies/acceptance.orm.yaml
  sha256: e9a706ac473541f300c793889d14f6b783fe398b5f21342654fbff085b893d05
- path: src/gnd/policies/readiness.orm.yaml
  sha256: 2ef4a60fae42a9eaeb3871b488f060d00ada71f0358241c1add31bf99218a394
- path: src/gnd/policies/scoring.orm.yaml
  sha256: 798e07587f30ac4585683a68f2b27ce7c3b63bb859a94d8ea1270e4c87f2d5cb
---
# Questions feedback · local milestone close

## Claim

All seven phases delivered the approved local workflow. An author can
check stored inputs, resolve a held run, compute answers over an accepted
view and measure errors independently. The packaged GND policies derive
acceptance, score credit and readiness. Python validates typed data, calls
the evaluator, limits work, iterates and handles persistence.

## Gate output (verbatim)

The front matter preserves the selected commands, exits and summary lines
for product commit `9640ed547d192270ea4693f63eb0eca0fe5c773c`. See the
[integrated results](notes/integrated-results.md) for the three overlapping
selections. Only planning evidence changed afterward.

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
1 failed, 1799 passed, 2 deselected in 689.71s (0:11:29)
511 passed in 41.39s
2044 passed, 1 deselected in 659.82s (0:10:59)
Ruff base=116 candidate=116 added=0
links base=8 candidate=8 added=0
```

The [plan ruling](001-plan-gate.md) and [amendment ruling](002-plan-gate.md)
bind [r3](notes/questions-feedback-plan.md) and [D7](notes/plan-amendment-1.md).
The integrated guard and lint commands both exited 1. The D7 comparison
and its substitution controls exited 0 against the unchanged detached
base `507ee843711a1874e13d95b96a9de3f4b17ac220`. The historical scaffold
references and lint occurrences remain. No new occurrence was waived.

## Review and ruling

The [full GND panel](notes/close-review.md) returned four valid reviews
from six attempts. Gemini recommended approval. Codex, Kimi and GLM
raised one shared concern about incomplete independent coverage. Claude
hit its weekly limit and Qwen exceeded its 600-second limit. The panel
reviewed the proposal before this follow-up. Its recommendations remain
unchanged.

On December 15, 2026, the owner replied “approved” to the request for one
targeted Gemini review beyond the phase review budget. That exception
covered the phase 4 port and the final phase 5–6 repairs. The
[supplement and dispositions](notes/reviews/supplement/FINDINGS.md)
resolve Codex QF-CLOSE-REVIEW-01, Kimi qf-close-001 and GLM
phase4-diff-review-unmet. Gemini approved all three scopes. All 20
file reads and terminal markers matched. The four hardening suggestions
did not establish a product defect. The separate local controls returned

```text
5 passed in 1.54s
```

**Delegated close ruling, December 15, 2026.** Acting under the
[owner's auto delegation](notes/auto-intake.md), I approve local close
of questions-feedback for product commit
`9640ed547d192270ea4693f63eb0eca0fe5c773c` on the evidence and residuals
recorded here. This ruling applies to the proposal identified in the
front matter with the review gap resolved above. The owner's latest
approval authorized the extra review. The close decision is delegated.
It confers no merge or release authority.

## Open-questions sweep

The [reviewed proposal](notes/close-delta.md) gives the detailed answers
and carryovers from [028](../ontology-from-questions/028-close.md).
The supplemental disposition above supersedes its P4-Q2 review status.

| Plan question | Disposition |
|---|---|
| Computed answers and stored inputs | [003](003-phase-1.md) and [004](004-phase-2.md) verify diagnostics and storage probes. [006](006-phase-4.md) checks complete typed results against independently supplied rows. [009](009-phase-7.md) shows wrong answers while ready in both examples. |
| Uncertainty | [005](005-phase-3.md) and [008](008-phase-6.md) require nonempty passing needs and clear checkpoints. Unchecked is a subset of nonpasses. [007](007-phase-5.md) withholds unsafe or inconclusive views. Both reloaded views retained 38 observations and passed all 18 cases over 14 questions. |
| Score units | [008](008-phase-6.md) counts matches over expected and extracted observations, one measure per document and full line reference, rejoined needs or questions, cases returning rows and cases matching exactly. The planted run produced 36/38, 36/38, 36/38, 13/15, 18/18 and 16/18. All clean ratios were 1. |
| Predecessor | PA6-Q3 closed in 003. E-Q1–5, R2-Q1–3, U2-Q1/Q4/Q6/Q9 and U5-Q3 are bounded by 004. U3 gates and Q2/Q3/Q5, U4-Q1–3 and U5-Q1/Q2/Q5 are addressed by 005. PA6-Q2, U6, U1-Q6 and OQ0-Q1 are covered by 006–008. U7-Q1–3 and offline U4-Q4/U5-Q4 are covered by 005–009. PA5-Q1/Q2 and PA6-Q1 are historical. The owner retains live selection. |
| Inherited failures | 001 Q1, 002 and P1-Q1 are discharged for this milestone by D7. Repository maintenance retains lint and the eight references in seven predecessor documents before release. |

| Record | Resolution or named follow-up |
|---|---|
| P2-Q1 | 006 shares reference snapshots and bounds repeated reads and joint work. |
| P3-Q1, U3-Q4 | Scanner maintenance will compare timings on the same machine before parser changes. |
| P3-Q2, P5-Q1 | Filesystem maintenance owns disk-full siblings, concurrent edits and cleanup before further recovery or publication changes. Preserve unknown bytes. Conservative work limits still withhold large views. |
| P4-Q1 | Core evaluator maintenance owns wire-value and typed-key join semantics before changing equality. |
| P4-Q2 | See supplemental review above. The original review limitations remain recorded. |
| P6-Q1 | Run maintenance must verify all evaluation inputs before claiming fresh scores. Attachments remain historical. |
| P7-Q1 | Release maintenance retains uv-build compatibility before the next packaging change. |

Existing DateTime, exit policy, near-name, parser promotion, test cost and
tooling work stays with the owners identified in the predecessor sweep.
No further change to the product plan follows from this review.

## Refactoring review

003 needed no product refactoring. 004 shared bounded probe fitting, 005
shared recovery guards and 006 reused extension selection. 007–008 share
native policy evaluation and typed bindings. 009 uses existing public
commands and bounded readers. The close changes only evidence. No
additional structural refactor was deferred.

## Boundary

This is local acceptance only. No publication, merge, release, certification,
full default suite, historical campaign or live host exercise is claimed.
The [close panel](notes/close-review.md) and supplemental review are
advisory. The original review traces are private. The legacy status
helper cannot read these custom packets. An independent local audit
verified 229 file hashes at the seven original commits and matched the
12 original review packets and responses, including the partial read.

## Open questions

**Release size.** Release maintenance must restore the 13 MiB unpacked
wheel budget before delivery. The distribution lane is separate from
the milestone gates. With uv 0.10.10, offline wheels from archived
`src`, `pyproject.toml`, `PYPI.md`, `LICENSE` and `NOTICE` gave these sums
of ZIP member sizes.

| Inputs | Bytes | Difference from limit |
|---|---:|---:|
| Pinned base | 13,661,330 | +29,842 |
| Tested product | 13,851,148 | +219,660 |
| Upstream a0c606c2 | 13,615,531 | −15,957 |
| Tested product with only the upstream report schema substituted | 13,805,349 | +173,861 |

The measured product wheel matches the phase 7 build at SHA-256
`42e1350287feca5a5f85dd826fceb91d27e8bd48633c00f0e6f4588951fea353`.
The last row is a disposable experiment. The branch and pinned comparison
remain unchanged. The release owner should check both wheel paths with
the distribution test before publishing.
