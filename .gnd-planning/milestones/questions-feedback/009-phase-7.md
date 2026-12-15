---
milestone: questions-feedback
station: phase-7
scope: phase-7
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-7
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-7 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-7 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 72, "tokens": {"fresh_input": {"known": 179527, "unknown_rows": 0}, "cache_read": {"known": 9633246, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 31892, "unknown_rows": 0}, "reasoning_output": {"known": 4240, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-7 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-7 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 97, "tokens": {"fresh_input": {"known": 131146, "unknown_rows": 0}, "cache_read": {"known": 9803512, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 22885, "unknown_rows": 0}, "reasoning_output": {"known": 3659, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_questions_feedback_workflow.py tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_oq1d_run.py tests/test_oq4a_question_rules.py tests/test_oq4b_scores.py tests/test_packaged_skills.py tests/test_install.py tests/test_doctor_uninstall.py --tb=short
  exit: 0
  output: 535 passed in 250.01s (0:04:10)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 185.22s (0:03:05)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 2044 passed, 1 deselected in 576.97s (0:09:36)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 280 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base 5f93955eacce1af833fc702cd09d12a0bef14b6a --strict
  exit: 0
  output: 'changed against 5f93955eacce1af833fc702cd09d12a0bef14b6a (5f93955): 149 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p7r1/request.ndjson
  exit: 0
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p7r2/request.ndjson
  exit: 0
- command: coders check --base 5f93955eacce1af833fc702cd09d12a0bef14b6a --pending <message>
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
- path: .gnd-planning/milestones/questions-feedback/notes/phase-7-spec.md
  sha256: 321715f09cf4f481f0b387ed8f6fcee08c1bfb2d2a44a1e78af850fe0372934a
- path: .gnd-planning/milestones/questions-feedback/notes/phase-7-ruling.md
  sha256: 33640ff1adec83f2908b6c6a5e04faa120ebde69b7376ea165f9413c911aea25
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-7-r1/FINDINGS.md
  sha256: 1e28508df2e3a3623841441fc72d254b42e7baf126f9759271686840914f0497
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-7-r1/brief.json
  sha256: 5732495c45103df2f71db80885b94a67858b6452b653b3465f6953d9235559c2
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-7-r1/review.md
  sha256: 42584b4e8e0cfbb4227d53d81b509c6d2b40c34cb723bc7bdba07568c094bf08
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-7-r2/FINDINGS.md
  sha256: a5d558295c2be57044dbf318a60bc85489dcf10d8f8f7d1d07f5be502565d9a9
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-7-r2/brief.json
  sha256: 3a4c2abcfe07f746b244a332193ab2c48231918d44845134c0ec0190be244b34
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-7-r2/review.md
  sha256: f9ea9fa71a1925de2fac031c959bb0be457c873e51c421bfde284a9ac4a7b0cc
- path: dev/components/COMPONENTS.md
  sha256: cbf74b6ab0e86de3300400935d5e55d9026bc12f3d60940abe6873ae54efe46f
- path: dev/components/graph.md
  sha256: 90c4f58e1368a09aa29da38c018a5a43a46c6183171a72d40d96147f946f9439
- path: dev/components/modules/skills.md
  sha256: 22aec3aa09562ec2927edbd31298180049c6d8a2a5aec2091da5dd2907656f2e
- path: docs/agents/index.md
  sha256: e38e1d7e339cd6e88ddb5b7ee8d80ed9e051d525adc904232f3ad1e071a35c5e
- path: docs/how-to/build-a-model-from-questions.md
  sha256: bc4f9f436fcf926d9516c9b5f7e08aa42eba347a2d103cdb37394ea023ddea69
- path: docs/release-notes.md
  sha256: 4072d652ce54a2876e1635356bfbb6cf86dabc05305471fe20dfa1255cff13c7
- path: src/gnd/skills/gnd-ontology/SKILL.md
  sha256: 8ee5245efa6e11bc0e49f40e3f88d24b1c4e4af36791591bae70f4a3b937956c
- path: src/gnd/skills/gnd-ontology/examples/hire/questions.cases.json
  sha256: 19fe3389304bf2f418905ff4f6e2fd4a3ab9ded77adac9196dc41210c581e4ad
- path: src/gnd/skills/gnd-ontology/examples/hire/questions.rules.yaml
  sha256: 6ae8512d387330ba80c29e611216db561822ad9e97f6bd4e97cffc63174fe1b8
- path: src/gnd/skills/gnd-ontology/examples/hire/raw.pop.json
  sha256: 7be2f40174f139b0ca883b215efb0e9c80f263b7d3ab529c4596a498537c7493
- path: src/gnd/skills/gnd-ontology/examples/marina/computed.needs.json
  sha256: a82cbc963e1ba2532ec2b1b483772141105efec85eed992b3414abcea927010d
- path: src/gnd/skills/gnd-ontology/examples/marina/gap.reply.json
  sha256: ba5bf3f334232686b8ca51891cece67b4cf790c6c6fc9015b637446cb0ebfbcb
- path: src/gnd/skills/gnd-ontology/examples/marina/questions.cases.json
  sha256: 884960ff2f71085bc4d0c6a2d944968607ec7f38cb1744f480dc120b9bc267ef
- path: src/gnd/skills/gnd-ontology/examples/marina/questions.rules.yaml
  sha256: f3bedf9001a069688711e9774db6cd33820cb5a88ca14c9db14eaa7af842e473
- path: src/gnd/skills/gnd-ontology/examples/marina/raw.pop.json
  sha256: a7a9d50f045d980cf84f330b6c38ac7cf6ac329d3c16125ac2dc66394095a8e4
- path: src/gnd/skills/gnd-ontology/examples/marina/register.md
  sha256: 4c82208257d993ad4d096bce0984651487a77e74b8f812b380e7f35861aedb92
- path: src/gnd/skills/gnd-ontology/examples/marina/register.reply.json
  sha256: a6bdb73042377ea1613440f301dbb38f07ff30ab2b5d21cd16f76d9097e566de
- path: src/gnd/skills/gnd-ontology/examples/marina/requests.md
  sha256: 7af67d105dacb8553308d34c47c603118a79634729f27e712f51e93bb04316db
- path: src/gnd/skills/gnd-ontology/examples/marina/requests.reply.json
  sha256: b328f78fbb6ddb6ad9df1ec24402211ac1bf715cd8fce9c3b67cfc53c9fb9bc7
- path: src/gnd/skills/gnd-ontology/examples/marina/rows.needs.json
  sha256: 2a53c40ffe159313c844c7720c7b2ab840fa1f22d13dfcc56ae3eff26814a5fe
- path: src/gnd/skills/gnd-ontology/examples/marina/scoring.yaml
  sha256: 08b4b02c4508066a5bff2cbd549b3da4e2ef2204512a7090156dece4a56d91e4
- path: src/gnd/skills/gnd-ontology/examples/specification_replay.py
  sha256: d7a5f10930bd1d5f3ed5f9e10b299f93bbbeca9a5e3cd22cf042852254c269ec
- path: src/gnd/skills/gnd-ontology/references/run-format.md
  sha256: fa0b803632c9d635be53841f61fb844fb9df04bd6ceec6bb7b46bef90a4b9dad
- path: src/gnd/skills/gnd-question-spec/SKILL.md
  sha256: c818d870c926b75a0fcfe34fe59b03a0a0e3e2c4891701838b2e5f27dd56142f
- path: tests/fixtures/questions-feedback/phase-7/dynamic-query-successor.json
  sha256: d4f99ca82842f9c87c856ae6045d8e9e8013786d64dd6b908de3490370055c60
- path: tests/support/pyrel_application_successors.py
  sha256: aa6c257e7833bac3d3edd1368d53f1a0746018f12ab4b0de8e6bef2184e156b9
- path: tests/test_packaged_skills.py
  sha256: 423425840048f89c2de797e86c2c36477cab75867267f9a46004fdfe7b5956c3
- path: tests/test_questions_feedback_workflow.py
  sha256: 95c6424146dfd8c92614eba2b61ef3e72642c1624d95cdaf6598b9743f9c349d
---
# Phase 7 · Offline author workflow

[Spec](notes/phase-7-spec.md), [ruling](notes/phase-7-ruling.md).
Two measured implementation runs completed. Manual staged checks under
the missing-hook exception. Reachability disabled.

## Outcomes

Seven new checks failed before implementation. Ten passed after the first
change. The first [review](notes/reviews/phase-7-r1/FINDINGS.md) led to
five reproductions. The expanded suite failed five and passed seven before
repair, then passed all twelve in 62.63 s. A combined run selected global
0.7.1 and failed seven console checks. With the worktree 0.7.3 executable
first, 243 passed in each order (96.20 s and 97.59 s).

Marina started at needs 4 and readiness 1. Growth kept the unresolved
document held with no model change. Amendment, decisions, resolution,
family keeps and recorded review cleared the run with corrected stored
needs. Missing or stale evidence kept readiness at 1 despite six perfect
scores. A wrong answer still exited 1 after clearance, correct answers
exited 0 and readiness stayed unchanged. Distinct vessels were 4 and 2,
with 3/3 and 4/3 under berth changes. Tool hire produced 2 and 1.

Clean wheel install and doctor passed with 36 skills per root. The old
command added 55 files to the installation. Both revised replays kept
the installed tree byte-identical. The new check detected an intentionally
damaged installed copy. Customer readiness output stayed identical.
The [repair read](notes/reviews/phase-7-r2/FINDINGS.md) found no remaining
issues in the patch. Static review and execution are separate evidence.

G2 had one inherited failure under amendment 1

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

G4 retained the inherited diagnostics. D7 found zero new failures.

## Refactoring review

Executed. Keep the example on public commands with bounded processes
and existing readers. A run record, evolution preview, type judgement
or structural check cannot replace an end-to-end replay through the
installed CLI. Native policies and answer evaluation are unchanged.
The replay checks complete rule identities and independent expected rows.

Replay +268/−92, tests +318/−2, catalog +58/−31, docs and examples
+396/−58, successor +23. Workflow review evidence +3566 separately.

## Open questions

P7-Q1. Release maintenance retains the uv-build compatibility warning
before the next packaging change. Keep live exercises separate. The
offline result makes no claim about live host replies.
