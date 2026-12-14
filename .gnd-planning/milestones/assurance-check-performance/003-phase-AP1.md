---
milestone: assurance-check-performance
station: phase-AP1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: phase-AP1
date: 2026-12-13
gates:
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py -k test_measurement_routes --tb=short"
    exit: 1
    output: "2 failed, 28 deselected in 3.12s"
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short"
    exit: 0
    output: "35 passed in 33.17s"
  - command: "dvt-python skills/components/scripts/components_index.py changed --base a820acbd --strict # before inventory reread"
    exit: 1
    output: "changed against a820acbd (a820acb): 10 file(s) differ; 0 to fix, 0 warning(s), 4 to reread, 1 of them subsystem(s)"
  - command: "uv run python tools/measure_assurance_check.py --candidate --route direct --mode installed --count 200 --profile"
    exit: 0
    output: "\"roster_total\": 0"
  - command: "uv run python tools/measure_assurance_check.py --candidate --route direct --mode installed --count 30 --profile"
    exit: 0
    output: "\"roster_total\": 0"
  - command: "uv run python tools/measure_assurance_check.py --candidate --route direct --mode available --count 3 --profile"
    exit: 0
    output: "\"roster_total\": 6"
  - command: "uv run python tools/measure_assurance_check.py --candidate --route session --mode installed --count 200 --profile"
    exit: 0
    output: "\"roster_total\": 0"
  - command: "uv run python tools/measure_assurance_check.py --candidate --route session --mode installed --count 30 --profile"
    exit: 0
    output: "\"roster_total\": 0"
  - command: "uv run python tools/measure_assurance_check.py --candidate --route session --mode available --count 3 --profile"
    exit: 0
    output: "\"roster_total\": 6"
  - command: "review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1 --reviewer claude --wait"
    exit: 0
    output: "VERDICT: APPROVE"
  - command: "uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py tests/test_public_assurance_feedback.py tests/test_public_assurance_feedback_surfaces.py tests/test_v6_phase6_execution.py tests/test_v6_phase6_transport.py tests/test_v6_phase6_report.py tests/test_tp3_check_receipts.py tests/test_incremental_sessions.py tests/test_v61_phase2_api.py tests/test_public_exact_scope_guards.py tests/test_v62_phase4_assurance.py tests/test_public_transition_api_guards.py"
    exit: 0
    output: "510 passed in 315.40s (0:05:15)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 396.45s (0:06:36)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "uv run ruff check src/gnd/api.py src/gnd/checking_service.py src/gnd/assurance/core.py tests/test_assurance_check_measurement.py"
    exit: 0
    output: "All checks passed!"
  - command: "dvt-python skills/commit-checks/scripts/install.py --phase-readiness --root . --target main"
    exit: 1
    output: "not installed in this clone"
  - command: "dvt-python skills/components/scripts/components_index.py changed --base a820acbd --strict"
    exit: 0
    output: "changed against a820acbd (a820acb): 10 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "coders check --base a820acbd --pending ap1-message"
    exit: 0
    output: "check: 4 commit(s) checked after a820acbd, 0 refused"
slow_cadence:
  command: 'uv run pytest -q -m "evidence or census"'
  trigger: explicit owner request or separately scoped CI
  reason: the current behavior checks cover the affected paths without replaying unrelated history
evidence:
  - path: .gnd-planning/milestones/assurance-check-performance/001-plan-gate.md
    sha256: e2b6bf58ec46822a949c4fdfc985d70e3bb4957bd6cabb4253e95dae9e91d2f7
  - path: .gnd-planning/milestones/assurance-check-performance/002-phase-AP0.md
    sha256: 197c8399f1fd5f97e876350ddc9f02f10b64d85dd6b7d6918f7a83d3967651b9
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl
    sha256: 39de1aa85eb305e2de488abc9b5f4138c8df0e1bda01256567fc3b5e4ef20a4b
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP1/profiles.jsonl
    sha256: a61ba34f5cede90ba02deec3bbd3b9907159d032bc5b7d774ab67215a577dc82
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP1/readiness.json
    sha256: 73fcd566c2e18292949cf5f43b136b87375bb9489d3be4928e0189777de72c4a
  - path: .gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md
    sha256: 65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e
  - path: .gnd-planning/milestones/assurance-check-performance/notes/auto-intake.md
    sha256: f6e3588483c3087fb7585d7ec6974741a9680664d3a7c7328270b7b4e1d3712d
  - path: .gnd-planning/milestones/assurance-check-performance/notes/phase-AP1-ruling.md
    sha256: 136793765202f898bd6fdfaa35bddd1f01db244b4b6ea9e728a5512dae968723
  - path: .gnd-planning/milestones/assurance-check-performance/notes/phase-AP1-spec.md
    sha256: 915c992a27d8e500be102e52f3324083610d499371be946223c533e144f1828c
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/BRIEF.md
    sha256: 63526919e8313f03fd6a61543358b5a90cba15feea4cb88ecd9aa49e5b9d86db
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/FINDINGS.md
    sha256: 63adcf164ba63964b1f37427da0cc9589e17f306e4edfd39940cb79152a2ca05
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/brief.json
    sha256: e305762304943fd78ca652ff18fc952069627442d05e41024a98a5350d72bd7b
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/diff.patch
    sha256: 9e387bcb6e88ec3ffc6f21f747e091682edd8cce19951bc21f5bce57cc5a8bbc
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/review.md
    sha256: fb165c409462e2e55a17478631dfd0f95acbcb350cef0c54e298fc642c051dc4
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1/run.json
    sha256: 75356535f863cc70ade5f9ada56b3e6ab7c2370c6c3c5faf97e2ca7425baf65b
  - path: dev/components/COMPONENTS.md
    sha256: 100440c0bbfc1bd1174192e246490242bea05fecf6f8c420c3b32df9bc5672a8
  - path: dev/components/modules/_root.md
    sha256: 5425af272b6da66e516472b7d51873f1cd4fd31c297e55da3dd87eae68b9fdb1
  - path: dev/components/modules/assurance.md
    sha256: 802117dfd1e4fea9b1f1405d9ffefb31c6bf370a4cf1bd3f0d65d1a64a59e395
  - path: src/gnd/api.py
    sha256: 154b5c66ba7ea0f1259f3db54a5cb1ea6bfea1bb6f8d639d0b4240ce1fc1fc61
  - path: src/gnd/assurance/core.py
    sha256: bfca209003ea6dd1438e1815714aac93dc40e9377aa47596bf1c6e226f866a54
  - path: src/gnd/checking_service.py
    sha256: 42e698ed0e7c91973f5e780ff5ab61041afca9bc5a107fa6a80a98d9ab153568
  - path: tests/support/public_release_fixture.py
    sha256: 00eafe89ca88c40b2ab9dbea5029d1c121d9d36517c56521ef0d5dc45e0b06ef
  - path: tests/test_assurance_check_measurement.py
    sha256: 071b76dd8804b6f3de106f7c23c3835280b0088f0f09444d85cc53c1a6011667
  - path: tools/measure_assurance_check.py
    sha256: 2f901809939cdf30a623bc4dcd4ce647a1f84b660c38059906a5859bd2a82cd8
---

# Claim

The direct and session 200-call profiles each recorded zero producer walks without evidence. The positive controls retained three producer and three fingerprint walks for three warm calls per route.

## What shipped

At 1898ea85 api._check_unresolved requests a report. The service consults
the installed reader every time, derives the existing scope and discards the
execution before returning. Core skips only the unused producer identity
when the report has no available evidence. The default service path keeps
the existing order. No public parameter, new cache or reuse boundary.
The approved [spec](notes/phase-AP1-spec.md) and [ruling](notes/phase-AP1-ruling.md)
govern the change. Source added 20 and removed 7 lines, against 28 estimated.
Tests added 139 and removed 24, against 150 estimated. The three entries
and their subsystem were reread after the first strict check. Both strict
checkers then exited 0. Admission 5e504c5c9e269b1fe066d8c8d7a37ca367fb3e3b5ed6b4a4210e97adaf8fecc3
exited 0 with the existing advisory warning.

## Gate output (verbatim)

Selected output lines follow. Commands, exit codes and evidence hashes are in the header.

```text
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py -k test_measurement_routes --tb=short
2 failed, 28 deselected in 3.12s
exit 1
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short
35 passed in 33.17s
exit 0
$ dvt-python skills/components/scripts/components_index.py changed --base a820acbd --strict # before inventory reread
changed against a820acbd (a820acb): 10 file(s) differ; 0 to fix, 0 warning(s), 4 to reread, 1 of them subsystem(s)
exit 1
$ uv run python tools/measure_assurance_check.py --candidate --route direct --mode installed --count 200 --profile
"roster_total": 0
exit 0
$ uv run python tools/measure_assurance_check.py --candidate --route direct --mode installed --count 30 --profile
"roster_total": 0
exit 0
$ uv run python tools/measure_assurance_check.py --candidate --route direct --mode available --count 3 --profile
"roster_total": 6
exit 0
$ uv run python tools/measure_assurance_check.py --candidate --route session --mode installed --count 200 --profile
"roster_total": 0
exit 0
$ uv run python tools/measure_assurance_check.py --candidate --route session --mode installed --count 30 --profile
"roster_total": 0
exit 0
$ uv run python tools/measure_assurance_check.py --candidate --route session --mode available --count 3 --profile
"roster_total": 6
exit 0
$ review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1 --reviewer claude --wait
VERDICT: APPROVE
exit 0
$ uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py tests/test_public_assurance_feedback.py tests/test_public_assurance_feedback_surfaces.py tests/test_v6_phase6_execution.py tests/test_v6_phase6_transport.py tests/test_v6_phase6_report.py tests/test_tp3_check_receipts.py tests/test_incremental_sessions.py tests/test_v61_phase2_api.py tests/test_public_exact_scope_guards.py tests/test_v62_phase4_assurance.py tests/test_public_transition_api_guards.py
510 passed in 315.40s (0:05:15)
exit 0
$ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
937 passed, 2 deselected in 396.45s (0:06:36)
exit 0
$ uv run ruff check
Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
exit 1
$ uv run ruff check src/gnd/api.py src/gnd/checking_service.py src/gnd/assurance/core.py tests/test_assurance_check_measurement.py
All checks passed!
exit 0
$ dvt-python skills/commit-checks/scripts/install.py --phase-readiness --root . --target main
not installed in this clone
exit 1
$ dvt-python skills/components/scripts/components_index.py changed --base a820acbd --strict
changed against a820acbd (a820acb): 10 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
exit 0
$ coders check --base a820acbd --pending ap1-message
check: 4 commit(s) checked after a820acbd, 0 refused
exit 0
```

The owner accepted only the pre-existing 116 Ruff diagnostics verified in a
throwaway checkout of e41250cf. The full output matches SHA-256
`a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`
byte for byte. The raw log is private and outside Git. The owner authorized
manual checks for the missing hook. Source scope and exclusions remain
unverified under the advisory policy. No component rule file is configured.

## Implementation coverage

Entry and completed checks exited 0 for each listed driver turn. The private
journal uses phase-1 for AP1. The command was `usage_capture.py check --repo . --milestone assurance-check-performance --phase phase-1 --harness codex --session SESSION`,
then the same command with `--completed RUN`. Session and run IDs, traces
and the journal stay outside history. All listed counters have zero unknown
rows and no trace issues. Reasoning output is included in output. These
figures exclude orchestration and independent reviewers.

| Turn | Observations | Fresh input | Cache read | Cache write | Output | Reasoning |
|---|---:|---:|---:|---:|---:|---:|
| ap1-work | 24 | 48369 | 2993920 | 0 | 10762 | 3156 |
| ap1-index | 7 | 16153 | 1058048 | 0 | 1537 | 34 |

## Measurements

The [six profiles](evidence/AP1/profiles.jsonl) record measured calls
only. Exclude one first call and one warm-up per process. Independent 30
and 200 call runs recorded a per-call mint with zero producer, fingerprint
or full-load walks on both ordinary routes. The entire report matched the
baseline digest, including all 61 uncovered scope IDs. The available control
kept one fingerprint, one producer and zero full loads per measured call.
Substituting the earlier production roster digest in a copy of that control's
report reproduced the earlier full report hash. Original rows are unchanged.

The tests compare full reports to fresh execution across different populations
and nested changes with restored mtime. Explicit receipts, extensions, transition
and CLI check keep producer work. Session feedback uses the report only.
Live transport retains its own producer identity check and process binding.
An additional manual probe patched production_identity after successful
evidence lookup to return a different valid digest or raise OSError. Both
routes withheld assurance, matched the default service and recovered after
restoration. No semantic decision or uncovered count changed. This was an
exploratory local probe outside history.

Initial affected tests and guards during development exited 0 with
510 passed in 259.79s (0:04:19) and 937 passed, 2 deselected in 298.01s (0:04:58).
The header lists the reruns on the final source and tests. The inventory
reread changed only component descriptions during the reruns.

## Independent review

[Claude Code](notes/reviews/phase-AP1-r1/review.md) approved the diff
through 47c9911e after 15 model/population pairs, including admission and
bands 0, 1, 2 and 4. The [ledger](notes/reviews/phase-AP1-r1/FINDINGS.md)
records why the optional wording change was declined. No second round.
The reviewer relied on recorded profiles and did not exercise the derivation
surface or concurrent mutations. The parent also checked the cost-chain-counted
derivation pair in both states against the full service, exit 0. Both routes
matched all fields in band 1 with three derivations. The status check exited 0.

## Refactoring review

No further refactor needed. Reuse the same mint, scope and certification
policy on both paths. One dispatch flag records whether execution is consumed
and the core owns producer selection. No duplicate identity function,
new model query, import home, mutable shared cache or shim change.

## Boundary

A single Claude Code review supplies one reading. The synthetic installation
authenticates test data with no proved rows. There is no stronger atomic
filesystem guarantee on concurrent mutation. Each claim still needs matching
fresh producer and evidence identities. Neither profiles nor the two
deselected cases establish a wall-time result, publication or certification.

## Open questions

AP2 owns the paired timing thresholds, public example and the remaining cost
of positive evidence. Retain AP0's two standalone tool limitations for close.
