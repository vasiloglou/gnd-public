---
milestone: questions-feedback
station: phase-6
scope: phase-6
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-6
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-6 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-6 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 148, "tokens": {"fresh_input": {"known": 313495, "unknown_rows": 0}, "cache_read": {"known": 21326089, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 61185, "unknown_rows": 0}, "reasoning_output": {"known": 12717, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-6 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-6 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 82, "tokens": {"fresh_input": {"known": 167217, "unknown_rows": 0}, "cache_read": {"known": 10589779, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 25463, "unknown_rows": 0}, "reasoning_output": {"known": 8566, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-6 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-6 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 41, "tokens": {"fresh_input": {"known": 121459, "unknown_rows": 0}, "cache_read": {"known": 3762066, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 11741, "unknown_rows": 0}, "reasoning_output": {"known": 2600, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_oq4b_scores.py tests/test_oq3d_acceptance.py tests/test_oq4a_question_rules.py tests/test_oq1d_run.py tests/test_measure_score.py tests/test_oq3b_specification_mode.py tests/test_rf1_cli_pins.py tests/test_disclosure_mode.py --tb=short
  exit: 0
  output: 695 passed in 204.59s (0:03:24)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 180.05s (0:03:00)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 2032 passed, 1 deselected in 537.58s (0:08:57)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 254 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base 2e489c8e2517145f5108b4bf84692ffe1e3ab5c3 --strict
  exit: 0
  output: 'changed against 2e489c8e2517145f5108b4bf84692ffe1e3ab5c3 (2e489c8): 161 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p6r1/request.ndjson
  exit: 0
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p6r2/request.ndjson
  exit: 0
- command: coders check --base 2e489c8e2517145f5108b4bf84692ffe1e3ab5c3 --pending <message>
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
- path: .gnd-planning/milestones/questions-feedback/notes/phase-6-spec.md
  sha256: a36732b918a6a6201e625e3ffe5d2e77da5f7ed52d65f93f775853b3b3e8bd35
- path: .gnd-planning/milestones/questions-feedback/notes/phase-6-ruling.md
  sha256: 3de6fd4def857aae78316a40bacc27321606a1b63c7eb34b0cd6853ab13c6d8f
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r1/FINDINGS.md
  sha256: f3672b097e4c1ada27b10ba4687d7fce9fdd9e449615c7341cb475636085bf29
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r1/brief.json
  sha256: 190058aa790a0dd96fc2a92afc8c4b2fc77bc9916be8283dbcb0401019a7f5e4
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r1/diff.json
  sha256: da266fa012a8beb686d760697c21150b006877dd9b7edc533c44d4232fabf6c1
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r1/review.md
  sha256: 02e345edec21b44a8b21b177558480ae29d1358e1de9821c9a28ca377599f4d4
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r2/FINDINGS.md
  sha256: b8f4cf7d28af6608f209ac022d97a683e6eebeaf3a91edcc9a310ad05eb7cb28
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r2/brief.json
  sha256: cc456e7ae8b357fe9e6d4bcbea3e3ed56ce9e43722d82c0b43b43c29cbb50a54
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r2/diff.json
  sha256: 7a0a037a2385bb343cb2dfc2835ae94a3eb74272ade2cd6193452d2a8f57ef98
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-6-r2/review.md
  sha256: a17e0d92ff049996e4f9c1f79a2d886f50a41e6136d57698da4cc079c3528cd5
- path: dev/components/COMPONENTS.md
  sha256: 5a9b19e382e0406c572427df5eaeec1197f66c28868eeb415910a893503618da
- path: dev/components/graph.md
  sha256: 5832d980a1c15fb1d1b25fc5fb497e6aeeab0ac130a988a4b84b467cd037460c
- path: dev/components/modules/_root.md
  sha256: bc070309ea5ebcacad9c37a30a173231c357f3ba83176527212f846bcf8c0ea0
- path: dev/components/modules/commands.md
  sha256: 06544c31cee053952dd3c418579cc613e44184aa45290e141a497e301a4bd97a
- path: docs/agents/index.md
  sha256: d208884da30b4570403b93ff3eadf01fb4b8e31104959511e3f018803a67311f
- path: docs/reference/disclosure.md
  sha256: ffbac325e79323c3cc025b6ff3e6bc15403ebd6a2ab3044dd2a2077e9fbb0b2a
- path: docs/reference/formats.md
  sha256: db5de2d32cd408d78634df0359f42f236124e2130c9ca19dbcd5f4ef255b2c57
- path: docs/release-notes.md
  sha256: ad4cde906db7709a471b488c8df919778e57c5b5ae16110352a696f89e18da4b
- path: src/gnd/cli.py
  sha256: 48db2417abb22b9df927370d1e6f16922ebfd5f9546a2d9fd6166bc19fff3cdb
- path: src/gnd/commands/checking.py
  sha256: 9d95c88464d26b02e17e8a9e7ca5930286585dadbc4e1353cd0b2140ba166f51
- path: src/gnd/commands/ontology.py
  sha256: 964a9a40bd01bfaa8aca9449f6f15e9c83e8bff7d22bb6461fdb1e8b8e113302
- path: src/gnd/disclosure.py
  sha256: 3f4f817c04486630c2d5911bb754d8a53f5cd4f0bcc9493dd09fa9eaf2da25ac
- path: src/gnd/policies/readiness.orm.yaml
  sha256: 2ef4a60fae42a9eaeb3871b488f060d00ada71f0358241c1add31bf99218a394
- path: src/gnd/policies/scoring.orm.yaml
  sha256: 798e07587f30ac4585683a68f2b27ce7c3b63bb859a94d8ea1270e4c87f2d5cb
- path: src/gnd/question_values.py
  sha256: 8d943329fd2d52e99f35f9eed73523c12af1ca2dbf0324a71b1cd27b71bc9c91
- path: src/gnd/questionrules.py
  sha256: d1756c255c42ae91062a793141ddbe1b4bd8adb50ea29778b064eea745b7d7a9
- path: src/gnd/runrecord.py
  sha256: 6a5cd4c8a93cf71dc8f80e3551c146761a67b595aeab4b77e0dd5f9e7e72962a
- path: src/gnd/score_facts.py
  sha256: 44dbda20717b211df0b51a0dbba961db996dcce5ea50bfaa1fd0eaa8ffa249a6
- path: src/gnd/score_policy.py
  sha256: ceab827787ed23bf132f79b6d3243bf1d5919094cb8e8d3c80c09b555b1be9b3
- path: src/gnd/scoring.py
  sha256: f12f88e2b67c78895a723836a4525b4f6dc6d10f7add39bb45c1e43c851ccb7d
- path: src/gnd/skills/gnd-ontology/references/run-format.md
  sha256: 53a9e417c4f8d31efb65bddc4e6320217e637cd0eef30a05b31d2b4a8fb60e2a
- path: src/gnd/skills/gnd-orm-core/SKILL.md
  sha256: 9f89fcbcb85773b271c29fb53c0c84294d8aa9a5aba9d17275c0be502c2beb55
- path: src/gnd/skills/gnd-question-rules/SKILL.md
  sha256: 503f095524676401007437cd38547d637abb4a7ba9da9818d865ee02a6cead38
- path: src/gnd/skills/gnd-question-rules/examples/hires.scoring.yaml
  sha256: 3833d0455a2755afd48364697074dfd14724b2dc25108cd1b966cbab692c4d12
- path: src/gnd/skills/gnd-question-rules/references/scoring-format.md
  sha256: 28e113760113a354101e9cfc42e3b8ea1872c24451a222c01fa2afea2d1557ab
- path: tests/fixtures/questions-feedback/phase-6/dynamic-query-successor.json
  sha256: 5f3774e0bbd3ade44fc73f4f284f80db11e7a63b22c2eb82c176202d9f675b02
- path: tests/support/pyrel_application_successors.py
  sha256: 666c1641344d295646805cac1699d4f464bd12beafd6725d060c5986c6bdea60
- path: tests/test_disclosure_mode.py
  sha256: a2862698ab8aeb195f484e3742ed4d38e345c403c3f6f6d2829fa259e464a0dd
- path: tests/test_oq4b_scores.py
  sha256: 35ab01cb294bf2c5d20ad9a7608fcd3b72402a7e6c0f780908639221f2c8042c
- path: tests/test_packaged_skills.py
  sha256: 220d1642db5868f52537445a9a691a4159eeec8e893730a5231bd7b12b2a1e3b
- path: tests/test_rf1_cli_pins.py
  sha256: 93a4f90b8d111926f69c11df07af98bbee126b8f816546786193f3fc0a96cb92
- path: tests/test_rf5_commands.py
  sha256: 4e636b2245a08d68a0717bc80ea74d59639b46e6fab5d0ab4f3a72149b534219
- path: tests/test_rof4_accept_identities.py
  sha256: 5248a2114933070f7c305b0cd9c500d36ce567a4fa613b0e0497b859e7afc99b
- path: tools/gnd_entrypoints.json
  sha256: 70d00c5650f1c03fc98a25ac763906e31b6207a1c1a47565728a791d79d06115
- path: tools/gnd_layers.json
  sha256: 298c4a4e39da146d0f26a88916c5a5bf941793e91d7caabc4d9da30e87bc8d36
---
# Phase 6 · Scores and readiness

[Spec](notes/phase-6-spec.md), [ruling](notes/phase-6-ruling.md).
Manual staged checks under the missing-hook exception, reachability
disabled. Three measured runs completed.

## Outcomes

All 16 original controls failed before implementation. The score command
was absent (64) and substituting native evidence did not affect readiness.
Both decisions now run through packaged GND models. The wheel reproduced
the clean and planted scores and the historical attachment. The previous
uv warning persists.

| Score | Planted counts | Exact | Clean |
|---|---|---|---|
| Recall | 36/38 | 18/19 | 1 |
| Precision | 36/38 | 18/19 | 1 |
| Source cells with one measure | 36/38 | 18/19 | 1 |
| Needs rejoined | 13/15 | 13/15 | 1 |
| Cases with rows | 18/18 | 1 | 1 |
| Answers right | 16/18 | 8/9 | 1 |

Q04/Q11 and N04/N11 discriminate execution from accuracy. The independent
two-cell control scores 1/2. Typed membership, raw extraction, duplicates,
multiple projections, both bases, both modes and attachment changes are
covered. Scores cannot clear a hold. The native selection accepted 10000
and refused 10001 rows. The 257th set exceeded 256. A 320-by-320 join
with one output now counts its intermediates.

Initial G2 exposed an extra exact comparison. Register readiness in
the ROF4 inventory with a byte-change control. The final inherited G2
node remains

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

Raw G4 and G2 are compared under amendment 1. No other exception.

## Refactoring review

Executed. Reuse the evaluator, acceptance and case bindings. GND derives
credited sets and readiness. Python maps dynamic typed descriptions to
integer relations, verifies identities and serializes fractions. The
catalog's snapshot, applicability, experiment and evolution operations
do not define those decisions. Existing constraint and example scores
use different units. Keep the needs parser at its existing layer.

[Initial](notes/reviews/phase-6-r1/FINDINGS.md) and
[repair](notes/reviews/phase-6-r2/FINDINGS.md) dispositions retain the
single reviewer's reads. Join the lines arrays to recover each stdin brief
and its patch. No remaining reproduced blocker. The final key-graph and
byte checks have local regression and gate evidence only.

Product and maps +789/−44, GND models +179, tests +1191/−9, successor
+336, catalog +196/−68 and documentation +186/−2. Workflow separate.

## Open questions

P6-Q1. Run maintainers own future score freshness beyond the available
model and needs bindings. Retain historical labeling until all inputs
can be verified. File snapshots cannot detect every intervening edit
reverted before recheck.
