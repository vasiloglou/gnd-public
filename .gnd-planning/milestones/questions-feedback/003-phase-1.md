---
milestone: questions-feedback
station: phase-1
scope: phase-1
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-14'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-1
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-1 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-1 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 42, "tokens": {"fresh_input": {"known": 93200, "unknown_rows": 0}, "cache_read": {"known": 3163094, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 17005, "unknown_rows": 0}, "reasoning_output": {"known": 5307, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_questions_feedback_validation.py tests/test_validation_hints.py tests/test_model_validation.py tests/test_v62_phase4_validation.py tests/test_v62_phase4_aggregate.py tests/test_oq1c_date_aggregates.py tests/test_disclosure_mode.py --tb=short
  exit: 0
  output: 265 passed in 90.80s (0:01:30)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 195.75s (0:03:15)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 164 passed in 12.57s
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 125 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base b7c5a4d4 --strict
  exit: 0
  output: 'changed against b7c5a4d4 (b7c5a4d): 120 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run ruff check tests/test_questions_feedback_validation.py .gnd-planning/milestones/questions-feedback/evidence/d7.py
  exit: 0
  output: All checks passed!
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: claude --print --safe-mode --model glm-5.3 --permission-mode plan --output-format text --no-session-persistence --tools "" < p1r1/brief.txt
  exit: 0
- command: coders check --base b7c5a4d4 --pending <message>
  exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: Focused gates cover the changed contracts. Historical replays and exhaustive scans remain separate.
evidence:
- path: .gnd-planning/milestones/questions-feedback/notes/questions-feedback-plan.md
  sha256: f035c5f1a518167c78287ea9f8ebd4335ef10872a5426f906fcb65af26d2d37a
- path: .gnd-planning/milestones/questions-feedback/notes/plan-amendment-1.md
  sha256: 4c0dec6f02ca4ce424b3b19730e025fb6074715b7d485918148ff238f4931641
- path: .gnd-planning/milestones/questions-feedback/notes/phase-1-spec.md
  sha256: c892bdf0fe9d7dc4d67a091f5019fda6d4029e5c3d2470d7ea207f0d76a33267
- path: .gnd-planning/milestones/questions-feedback/notes/phase-1-ruling.md
  sha256: 4c6b1ec81a3ed1abd21040fde7d8f98310a7b2613bb40a7b3175fbd890709ea8
- path: tests/test_questions_feedback_validation.py
  sha256: f88b3cd7cf035b31d63f260d9172744fea0e2a996175231d09ffc6f43999fc14
- path: .gnd-planning/milestones/questions-feedback/evidence/d7.py
  sha256: 5c26f7bf28e4a684932c875156a427b867175304a8793fd8238ffd10b4a617f8
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-1-r1/brief.txt
  sha256: 20018fd89dc16c9ae5d4f6d3fb6058e5acc3ab70eae5d94a08006d4673201b34
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-1-r1/review.md
  sha256: e8dd51dd0dbc3bd32478035a4557cfd044040c650206d800f57f7d274ae08e99
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-1-r1/FINDINGS.md
  sha256: 5de7d84470c60c42266ec7cd9f9bd862fa0b022eaed652312b352cdda17061d8
---

# Phase 1 · validation repairs

## Claim and what shipped

The public tests verify the integrated PR 441 diagnostics and repairs under
[spec revision 2](notes/phase-1-spec.md) and its [delegated ruling](notes/phase-1-ruling.md).
The D7 comparison and controls implement [amendment 1](notes/plan-amendment-1.md).
No product or fixture edits. Phase base b7c5a4d4. The missing hook inspection
exited 1, with reachability disabled and the owner's phase 1 manual exception
in [intake](notes/auto-intake.md). Manual staged checks remain required.

## Gate output (verbatim)

On the pre-fix source exported from 02a68de19ab8c7a6c281bf374bdf14f876f8c089,
copying in only the new tests, `uv run pytest -q tests/test_questions_feedback_validation.py --tb=short`
exited 1. All four aggregate forms and both reading suggestions failed.

```text
6 failed, 5 passed in 10.71s
```

The current commands, exits and summaries appear in the front matter. BASE
is the clean detached checkout of 507ee843711a1874e13d95b96a9de3f4b17ac220.
The same predecessor link failed there in 002. In the full guard run the
only failing node was

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

Ruff and the guard suite retain their raw exit 1. D7 accepted zero added
occurrences. The two deselections follow project defaults. The usage checks
compare the same private turn before edits and after completion. The
separate verification turn is in the intake. No gaps were observed.

## Coverage and review

T1–T3 checked both clause forms, both comparison sides, refusal exit 3,
the API and both CLI renderings. Unfiltered 320 became 200 after filtering
samples, with no row after filtering the total instead. T4 repaired whole
role declarations. T5 used the integrated negative and alias tests. T6 checked
the full order of 10001 roles within two seconds. T7 verified a protected
result, the readable control and byte preservation. The observation-only
population supports the requested extension without proving a complete model.

[GLM review and dispositions](notes/reviews/phase-1-r1/FINDINGS.md)
cover the scope, limitations and sizes. One reviewer is one reviewer.
GLM inspected the diff without tools. The coordinator ran the checks.

## Refactoring review

None needed. The tests reuse the public CLI runner, document writers and
scenario corpus. D7 uses the existing scaffold reader for link extraction
and keeps its difference calculation outside the product. Its conservative
configuration check and the exact diagnostic text are documented costs.

## Boundary

The checks use synthetic models and make no claim about private inputs.
The prior lint and scaffold failures still need upstream repair. No broad
historical suite, release, publication or certification ran.

## Open questions

P1-Q1. Repository maintenance owns the inherited failures before release.
The coordinator will revisit nested configuration or changed Ruff output
if either arises during phases 2–7. Repeat D7 including the self-test at close.
