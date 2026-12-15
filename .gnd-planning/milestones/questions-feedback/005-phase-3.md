---
milestone: questions-feedback
station: phase-3
scope: phase-3
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-3
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-3 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-3 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 99, "tokens": {"fresh_input": {"known": 188428, "unknown_rows": 0}, "cache_read": {"known": 13530291, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 32181, "unknown_rows": 0}, "reasoning_output": {"known": 6446, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3c_restructure.py tests/test_oq3b_specification_mode.py tests/test_yaml_comment_neighbor.py --tb=short
  exit: 0
  output: 337 passed in 161.58s (0:02:41)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 224.41s (0:03:44)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 747 passed in 387.87s (0:06:27)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 162 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base 1de94a18a116a6373d0169c3a1fe737130cb39e2 --strict
  exit: 0
  output: 'changed against 1de94a18a116a6373d0169c3a1fe737130cb39e2 (1de94a1): 135 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: claude --print --safe-mode --model glm-5.3 --permission-mode plan --output-format text --no-session-persistence --tools "" < p3r1/brief.txt
  exit: 0
- command: coders check --base 1de94a18a116a6373d0169c3a1fe737130cb39e2 --pending <message>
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
- path: .gnd-planning/milestones/questions-feedback/notes/phase-3-spec.md
  sha256: 7eeae9d9a873388c75680c479871620fdf9994a2ddfbe32dd183045ddf4787ed
- path: .gnd-planning/milestones/questions-feedback/notes/phase-3-ruling.md
  sha256: 644eab4473aae4aa854ee7f8cb42d3c3e7d8e52c0778adf62207df59a80a63a9
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-3-r1/FINDINGS.md
  sha256: 3e9085a1837d47b5b2c14d5e27e887f86e6681ac080a4c5b7fd04593d980919f
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-3-r1/brief.json
  sha256: 83a720bfaac0fa362f4ad33b6f2e79ab3a0c37b78548b3ab4d17f9f0f0334ca4
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-3-r1/review.md
  sha256: 832f22117a51f0b5a2f8ac1140bd84b51ad0993d0d97ecc582da47288a09100d
- path: dev/components/COMPONENTS.md
  sha256: 8897fd17714400e782e764a702d472ea46bee1a198f3d4b6608d065794f68799
- path: dev/components/graph.md
  sha256: c054c04d5b9364045a055e39d5122cc18dfce2272617f40a42d860708b436fe5
- path: dev/components/modules/_root.md
  sha256: 3751dc9e70cc6f0a3fe328e06ae98b3b8d9ac447cebdf787e28eb50443acc06a
- path: src/gnd/decisions.py
  sha256: 2b767023ec801d631cf1ea70f186cbaa994dca9ecdf8fc3da6e3e56f61322546
- path: src/gnd/runrecord.py
  sha256: 56d417ba19517ee5b6144c98597431d91cc01a0c9518e7711b5646f1095b16ae
- path: src/gnd/skills/gnd-ontology/references/run-format.md
  sha256: 7a9e84f297852a05ca2ba1a11b1f27bf04d0b60fc2cac21c58515f7d762c64fb
- path: src/gnd/skills/gnd-orm-core/references/catalogue-format.md
  sha256: 1f5481535b2311ec855062cea228ecdc600eab0999009df740e7e388976906e0
- path: src/gnd/skills/gnd-orm-core/references/decisions-format.md
  sha256: ac5d07a89fb3c10f2029fbaa9b55103e7fc07d706c6a54f4700df226b5b5f29d
- path: tests/fixtures/questions-feedback/phase-3/dynamic-query-successor.json
  sha256: 4c99e1b43a6f870524f58972f0db0b1df90bf6c41f67ecfd5c99a2f33e487bb1
- path: tests/support/pyrel_application_successors.py
  sha256: 96fa9b6751536bf29d1bc55d6566b22878e9c0cc9b07cb6cfbc2f32cf1d94c3a
- path: tests/test_oq1b_catalogue.py
  sha256: 7f235e64c9b324217762b2c28cac2318f500192ad2df19d690152dd31be1b80d
- path: tests/test_oq1d_run.py
  sha256: 0af585cd388d7f9564005b919248d792ea78a92bb8cd03740aee6fccad947a3a
- path: tests/test_oq2b_gap_report.py
  sha256: 8e5a4d6df1d3cc59ee01c3df31e944c7cad2d10849238151fd0e7b170f214a61
- path: tests/test_oq2c_decisions.py
  sha256: 4502ea73698a644461a3d239d2f9419596c40601a18dfdbb3f440b6840628dbc
- path: tests/test_oq3b_specification_mode.py
  sha256: 82bf268621788b0fc010b2872964a9ea4f3b3dad14a106f069531c093a8f9bc0
- path: tests/test_oq3c_restructure.py
  sha256: 71df6eb62d37094f03efc8d4c441a9dd1e23d4eedd86ca01ae190315c31c6b76
- path: tests/test_yaml_comment_neighbor.py
  sha256: bad63e6373a3f8a5ce03dbc8d80cbd257465ee73560eb8f802440e52c10ea1e4
---
# Phase 3 · recoverable decisions and readiness

The [spec](notes/phase-3-spec.md) and [ruling](notes/phase-3-ruling.md)
cover T1–T7. Manual staged checks apply under the owner's exception for
the missing hook. Reachability is disabled. Controller entry and completed
checks passed.

## Evidence and boundaries

Before repair, the restart controls failed at four positions, interruption
on a later pin failed, and all six unknown-identity and six damaged-recovery
cases failed. Forged logs and concurrent edits could succeed. Pin bytes,
family ownership and unchecked outcomes failed their independent controls.
The final direct and affected results above cover the repaired behavior,
log-only rejections, confirmation rules, the CLI growth cycle, attribution,
catalogue identity, ownership, kept and protected dependencies, disclosure
and the held exits. The sole inherited G2 failure remains

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

G7 uses the pinned detached base and the amendment recorded in 002 for
that node and raw G4. All other selections passed. No historical replay.

Measured guarded comment processing at 60, 120, 240, 480 and 1024 KiB took
0.092, 0.179, 0.426, 0.748 and 1.735 seconds respectively. Over-limit
input was refused. The 28 MiB recovery took 0.83 seconds.

## Review and refactoring

[GLM dispositions](notes/reviews/phase-3-r1/FINDINGS.md) cover the full
inspection and two additional local fault injections. One reviewer passed
the diff. Join the brief's lines to reproduce stdin. Refactoring review
executed. Fresh writes and resumed publication share the same guard.
Reuse the provenance table and existing readiness counts. Reject the
suggested experiment case decision and evolution report reader because
their formats and lifecycles differ from this transaction and checkpoint.

Runtime +224/−73, tests +504/−9, documentation +56/−20, components
+24/−21 and generated successor inventory +235. Workflow notes separate.

## Open questions

P3-Q1. Repository maintenance owns the slower shared scanner measurement
(0.748 s at 480 KiB versus a historical 0.12 s). Compare on a common
machine before attributing a regression. No shared scanner change here.
P3-Q2. Filesystem maintenance owns partial temporary siblings on ENOSPC
and clearer post-commit cleanup guidance on concurrent edits. Preserve
unverified bytes. Review before the next staging or recovery change.
Inherited D7 debt remains with the owner named in 002.
