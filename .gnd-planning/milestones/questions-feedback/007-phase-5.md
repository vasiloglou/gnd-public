---
milestone: questions-feedback
station: phase-5
scope: phase-5
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-5
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-5 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-5 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 135, "tokens": {"fresh_input": {"known": 345129, "unknown_rows": 0}, "cache_read": {"known": 17158017, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 61648, "unknown_rows": 0}, "reasoning_output": {"known": 13739, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-5 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-5 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 68, "tokens": {"fresh_input": {"known": 129327, "unknown_rows": 0}, "cache_read": {"known": 7148100, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 18929, "unknown_rows": 0}, "reasoning_output": {"known": 5825, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-5 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-5 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 38, "tokens": {"fresh_input": {"known": 99114, "unknown_rows": 0}, "cache_read": {"known": 3166128, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 10178, "unknown_rows": 0}, "reasoning_output": {"known": 2226, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_oq3d_acceptance.py tests/test_oq4a_question_rules.py tests/test_oq2d_rule_forms.py tests/test_v6_phase2_mandatory.py tests/test_v6_phase2_mandatory_disjunctive.py tests/test_subtype_universe.py tests/test_verify_cli.py tests/test_disclosure_mode.py tests/test_rf1_cli_pins.py --tb=short
  exit: 0
  output: 507 passed in 68.41s (0:01:08)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 157.07s (0:02:37)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 1891 passed in 475.29s (0:07:55)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 232 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base b4ae3cc54f2555f708b7dbee1ceae262d81da24b --strict
  exit: 0
  output: 'changed against b4ae3cc54f2555f708b7dbee1ceae262d81da24b (b4ae3cc): 153 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p5r1/request.ndjson
  exit: 0
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p5r2/request.ndjson
  exit: 0
- command: coders check --base b4ae3cc54f2555f708b7dbee1ceae262d81da24b --pending <message>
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
- path: .gnd-planning/milestones/questions-feedback/notes/phase-5-spec.md
  sha256: 13ac53a889fa2c996d0e13127e561deca37fbdf7b45ed739eb154261e283a1bb
- path: .gnd-planning/milestones/questions-feedback/notes/phase-5-ruling.md
  sha256: 19cf61b3969da8b3dfc7d8cbfff920e51addbdeb4f76e0d0892bd2d9d59b2c96
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r1/FINDINGS.md
  sha256: 3ef901b5e5ac11237f5b550bcad566e817b716eaba35f2485a70843703b09ec2
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r1/brief.json
  sha256: a0f9ea242c9fd5620f086dd0f45068dff61bd4f7dd744e75f80dbe3228d606f4
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r1/diff.json
  sha256: f1cff2318ff2ba81dc98def33a61eb341fce5e8cfeb7563b315795a5ab1a408e
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r1/review.md
  sha256: b55e2b1da56b6e281aa081c0549ac9a28542053a938196b2240e60e5a68e4ae6
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r2/FINDINGS.md
  sha256: 4a6c1c35ccb62c5bf6d1a78474e02cd7108726ebdc830d5f208768d214cdcdc5
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r2/brief.json
  sha256: a13a9a61a935e24b4bd09f281ae25754d664799bf44b53c3ebb2f033e5db7ab0
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r2/diff.json
  sha256: 32f6207a04b84f3232c826ee505b0f6b2291979d55093f7eb4edf1a542b5af03
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-5-r2/review.md
  sha256: 41b75d3f50e3dca8de8b40c0b2d0073fc7d394219fc7d2eb0f005c42f53fd5e0
- path: dev/components/COMPONENTS.md
  sha256: a8e83d7cbb411b96f7a1dffa1a72c5e159efd9132a4836e3fde68567b3bf0846
- path: dev/components/graph.md
  sha256: a746ffa139de0587971173e9e1a8a09241bc746be07e57c7f02df9b8212f8956
- path: dev/components/modules/_root.md
  sha256: b9c07ea70e8e239f7b8262e8f1965c17b0193125fa563b3e5a004e825a8828d5
- path: dev/components/modules/commands.md
  sha256: b78dfbdc2efb48427b12a7f099d53a5c6f3904230c5cdb51a65033dbf4e9e057
- path: docs/agents/index.md
  sha256: 096b2aa32d08f5084eb756491ac53a707a843243442ded82655888d3981bd019
- path: docs/reference/disclosure.md
  sha256: 93a288f18a39a4818add1200959e2fe6cf05a41190fe5e11d1f7d45a162de9ec
- path: docs/reference/formats.md
  sha256: 7105247eb9941fa294a1b7ba109f9fcd65b176261ac9cb54cb30f95f1c674bff
- path: docs/release-notes.md
  sha256: b6c62641531ab8c4202e9f80180a94b3c161ddd97d085c99153f86ecf14264fd
- path: src/gnd/acceptance.py
  sha256: 6991e67d86bc3509c2cbd8c6fd97eafbf37630dbab2b0459889ce50bd1cdee0d
- path: src/gnd/cli.py
  sha256: 493232b97e03d9d8f9423f6d5367cbc8c7a419f2080117565bd7065225d69508
- path: src/gnd/commands/checking.py
  sha256: 8c33ec0c144a1f6edfcdadfb8d3bf5f00cf26c0475e3670288c808b0a99dff8a
- path: src/gnd/disclosure.py
  sha256: c53890d8d665ebfdaeaad3a1ee4b93236b42ab29412949296964a9aed6d12860
- path: src/gnd/policies/acceptance.orm.yaml
  sha256: e9a706ac473541f300c793889d14f6b783fe398b5f21342654fbff085b893d05
- path: src/gnd/skills/gnd-extract/SKILL.md
  sha256: ce32ae84637aa94ddb7d663f75b01cfaed39a89c664349f59d0afb09fd3b4f3a
- path: src/gnd/skills/gnd-orm-core/SKILL.md
  sha256: b7805b9e99cc814798f25677071f2d82791a380b369f4dcca85c6f71a445b2b0
- path: src/gnd/skills/gnd-populate/SKILL.md
  sha256: f4266e97a8c92b7a7602036863dce8f5e298db95d9e764cf2d6daf6741c35937
- path: src/gnd/skills/gnd-question-rules/SKILL.md
  sha256: ddb12a0d5da3b57c81b7ef0f506e8a82b80eff29841948a990f5abe2308d02bd
- path: src/gnd/skills/gnd-question-rules/references/acceptance-format.md
  sha256: 512892e855cbb96dc1d028fa32a0a05c3f7952b5078fadb0c96a2b893c406cb6
- path: tests/fixtures/questions-feedback/phase-5/dynamic-query-successor.json
  sha256: 343b43feb714e1d3f9f3b233283c0b190a146ab6ac313b7b12ba571a5b9daca5
- path: tests/support/pyrel_application_successors.py
  sha256: a0579e9c1d2b234bb5b900980597371d796712cd287e012c92fe530cef4cf684
- path: tests/test_disclosure_mode.py
  sha256: eae30a229c6a7ee5c63ec9d3f0ceadc31a99125e89ac69632dccfba6338f06d6
- path: tests/test_oq3d_acceptance.py
  sha256: 6f70f72adfe577f068498c5e75055b1061741cabd5ad7b5c6d18e6e6f51c89d8
- path: tests/test_packaged_skills.py
  sha256: 11be4061baa0804729e925f29646ee01ea44341a2b1d1a2bb559a24aca03f93a
- path: tests/test_rf1_cli_pins.py
  sha256: fc56becf42308c1ba557dafb3fbdff490a1be649f380c2bcfa63f0fe42003c71
- path: tests/test_rf5_commands.py
  sha256: 923ff95c78f42768cee51f6e3813fbb13bb5ef99133155c7a29310cd3346f131
- path: tools/gnd_entrypoints.json
  sha256: 9ebb5cae54f6daba49d923da44654e0b1727fe994e33a91edb6e3d6a7e5d6f01
- path: tools/gnd_layers.json
  sha256: f7999969dee0b5d888e0b8d791e311ee89c7d527ea05bef21ff859d3772cdbb0
---
# Phase 5 · Accepted populations

The [spec](notes/phase-5-spec.md) and [ruling](notes/phase-5-ruling.md)
cover T1–T6. Manual staged checks apply under the owner's missing-hook
exception. Reachability is disabled. Three measured turns completed.

## Evidence

All 27 initial controls failed before implementation, including 24 missing
command exits of 64. Both independently reloaded views now retain the
same 38 observations and pass 18 cases across 14 questions. Only C-X1,
C-X2 and C-X3 were excluded from the augmented population. The tool-hire
total changes from 27 to 18. Both modes withhold unsafe views.

An altered native policy changed the command's result. The adapter sent
integer IDs only. The 64-pass boundary and preflight products were checked.
7500 subtype entries passed and 8500 were refused before checking.
The installed wheel passed stable reapplication using isolated copies of
local dependencies. The uv version warning from Phase 4 remains.

Initial gates (477 direct and 1861 affected), then 494 and 1878, were
superseded by the final selections above. The sole inherited G2 node is

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

G7 covers it and inherited G4 under 002. All other gates passed.

## Review and refactoring

Gemini inspected both patches. [First findings](notes/reviews/phase-5-r1/FINDINGS.md)
and [repair findings](notes/reviews/phase-5-r2/FINDINGS.md) retain each
response, reproduction and disposition. Join the JSON lines arrays for
the brief and local patch read by agy. No remaining reproduced blocker.
One reviewer. The final cascade and role corrections passed 87 controls
in both orders and the local gates. No further review of those bytes.

Refactoring review executed. Native rules determine eligibility, using
the checker's actual verdicts and registered predicate for covered empty
relations. Python maps typed evidence, iterates and publishes. ILP loading,
needs checks and the rules command cannot establish a stable population.
Reuse bounded readers, CLI exits and extension selection. Product and maps
+597, policy +80, tests +1037/−9, generated successor +245, catalog
+142/−51, docs +131/−1. Workflow records separate.

## Open questions

P5-Q1. Conservative join charges may withhold large views. Preserve limits
during scoring. Filesystem maintenance owns the remaining post-check
edit window before future publication changes. No lock or release claim.
