---
milestone: questions-feedback
station: phase-2
scope: phase-2
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-2
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-2 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-2 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 133, "tokens": {"fresh_input": {"known": 211963, "unknown_rows": 0}, "cache_read": {"known": 21941986, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 41325, "unknown_rows": 0}, "reasoning_output": {"known": 8834, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-2 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-2 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 33, "tokens": {"fresh_input": {"known": 74716, "unknown_rows": 0}, "cache_read": {"known": 2147551, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 6210, "unknown_rows": 0}, "reasoning_output": {"known": 506, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3b_specification_mode.py tests/test_rf1_cli_pins.py --tb=short
  exit: 0
  output: 572 passed in 778.07s (0:12:58)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 428.21s (0:07:08)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 478 passed in 588.68s (0:09:48)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 141 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base f2efa44cfe7c766772779e9e3df600b1fee24709 --strict
  exit: 0
  output: 'changed against f2efa44cfe7c766772779e9e3df600b1fee24709 (f2efa44): 128 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: claude --print --safe-mode --model glm-5.3 --permission-mode plan --output-format text --no-session-persistence --tools "" < p2r1/brief.txt
  exit: 0
- command: claude --print --safe-mode --model glm-5.3 --permission-mode plan --output-format text --no-session-persistence --tools "" < p2r2/brief.txt
  exit: 0
- command: coders check --base f2efa44cfe7c766772779e9e3df600b1fee24709 --pending <message>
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
- path: .gnd-planning/milestones/questions-feedback/notes/phase-2-spec.md
  sha256: 500a3307eb224a9ec9d9e2eec87ea3ca677bed961ce4ac6bb1cd3231cb071c44
- path: .gnd-planning/milestones/questions-feedback/notes/phase-2-ruling.md
  sha256: 39be76859d18633300419ead42b85ac7c695a8433978be2ad9614815eed3f39e
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-2-r1/FINDINGS.md
  sha256: 5a1414d56ff9273ead1ee382a757004572ba7620dbb742263d8513d65705be72
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-2-r1/brief.json
  sha256: ab52d3464365b00bec50e1adf2ff369705cac46743ab1fdb3281bd2b388727e1
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-2-r1/review.md
  sha256: 98d86e150928131105f2831f92d2a3d27901e5de87dbecc695fe18050647ffe9
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-2-r2/brief.json
  sha256: 54e9bf08d1fb315e863a894f5cbd991b8cb052285147231567979257698c16e5
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-2-r2/review.md
  sha256: 32a7bf14c5d4c738349eee3b3e5ed5c1f4304917b7068a3dcd01f5a627c0692d
- path: dev/components/COMPONENTS.md
  sha256: 1d261f90ce70c0bb5e80efb700caf8f32b399c5972285f1bbfbf9f075b82e8fe
- path: dev/components/graph.md
  sha256: 5ff88f7210afaf4ff565c7285feea58dc457bf077221f8b9cb6f01e65a400e88
- path: dev/components/modules/_root.md
  sha256: d728951847fb5d2aea6932b689683891f522452d8cef07e14efa7bc45e37ea69
- path: src/gnd/datafile.py
  sha256: 8868397b84e82e9b9964e68f97df7a07600206ef1e7860cc15880c537390d0e3
- path: src/gnd/needs.py
  sha256: 333a6879e2b5a8e7365d28ae8bd4ddde30426d7252fff7fb568a9099f053fe0f
- path: src/gnd/skills/gnd-orm-core/references/needs-format.md
  sha256: f97e3a02490db05ce4cf25717a55d2accd352a19e5b3376c2d3c94fc5b659906
- path: tests/fixtures/questions-feedback/phase-2/dynamic-query-successor.json
  sha256: 4a241bdca7da7d0b85fc19a1080294ca9cb9925168f5b079186cebc9b5f6fa92
- path: tests/support/pyrel_application_successors.py
  sha256: 63114aaf0fffb00988f33820b8b5ae53b30a57d04f3ce9beed57465af37ca27a
- path: tests/test_oq2a_needs_check.py
  sha256: 50c5765698ba0a70c1c668d5d79b32fbdfb07c95b6a1da0e42e0ce5441a0ed1d
- path: tests/test_oq_other_domain.py
  sha256: e13a64c05d8b5ed364bf7dc23604f4c24b5635de14537ac54c823da036239e75
---
# Phase 2 · evidence for storage probes

## Claim and what shipped

The [spec](notes/phase-2-spec.md) and [ruling](notes/phase-2-ruling.md)
cover the repaired needs check, opt-in string normalization, test controls
and format page. Probe construction now preserves equalities, isolates local
variables, checks tied fits and returns an explicit reason when proof exceeds
the available inputs or work limit. The public report shape and exits stand.
The owner permitted manual staged checks after the missing-hook result.
Reachability is disabled. Both measured turns had observed usage and no gaps.

## Gate output (verbatim)

The pinned base ran the original G1 selection with exit 0.
An independent export of f2efa44c running
`uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py --tb=short`
with the initial expanded controls exited 1. They caught false passes,
premature evaluation, variable capture, unsupported tags and missing
exhaustion evidence. In order the summaries were

```text
509 passed in 179.72s (0:02:59)
28 failed, 189 passed in 140.53s (0:02:20)
```

The early structure run exited 1 with two stale dynamic inventories and
the inherited reference failure. The complete rerun on final code after
registering the authenticated successor has one failing node under D7

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

The raw lint and structure exits, self-test, whole-tree comparison, final
focused and affected summaries are in the front matter. BASE is the detached
507ee843 checkout. Both inherited failures were independently reproduced in
002. The two deselections follow the project defaults.

## Coverage and findings

T1–T2 cover competing matches, repeated positions, private naming, literals,
filters, negation and additional clauses. A supported anti-join requires the
full projected witness to survive evaluation. Tests protect the existing
latest-period need. T3–T5 cover typed values, alias and tag refusals, disclosure,
composition, missing citations, separate model-owned references and ordering.
T6 covers both ledgers, naming, many-to-many joins, staffing and approvals.
T7 covers 256 atoms and scenarios, 1024 evaluations and 100000-step searches.
The 256-atom ceiling counts alternative bodies together.

[GLM findings and reproduction](notes/reviews/phase-2-r1/FINDINGS.md)
document the initially missed clause probe and six failing permutations.
The final round found no blocking defect. One reviewer is one reviewer.
GLM inspected the public diff on stdin without execution. Both retained
briefs reconstruct that input by joining their JSON lines. The controller
and coordinator executed the tests independently of the reviewer.

## Refactoring review

Executed. Shared bounded fitting and representative lookup replace separate
join searches. The opt-in data-file normalization reuses plain conversion and
bounded input. The population loader retains ownership of fixed references.
The catalog's suggested JSON writer, export binding and codegen manifest have
different contracts from the input reader and needs checks. No alternate
reader is required. Component and graph checks report no outstanding entries.

Product additions and deletions were 426 and 261. The tests and successor
registration added 590 and removed 45 lines. Generated query evidence added
468 lines. The format reference changed by +66 and −25 and component
documentation by +21 and −18. Review packets and planning notes are separate.

## Boundary

The bounded probes judge stored inputs. They do not establish answer
correctness. Unsupported expansions stay unchecked. Temporary attended
bindings omit citations, leaving original spans intact. Non-string keys
are outside the schema. No historical or live suite was selected.

## Open questions

P2-Q1. Phase 4 owns the repeated reference-loading cost when binding cases.
Measure the joint work budget before adding calls. Keep the dependency and
reference-context assumptions under inventory tests. D7 residuals remain
with maintenance under 002.
