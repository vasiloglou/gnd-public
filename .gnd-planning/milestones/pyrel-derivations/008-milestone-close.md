---
milestone: pyrel-derivations
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
  - command: "python3 scripts/components_index.py changed --base 01fbebf1ba797419d70ecb37183062af57f7ced2 --strict"
    exit: 0
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/request.json --out \"$RUN\" --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize \"$RUN\" .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/synthesis.json --out .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/PANEL-REVIEW.md"
    exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: Focused checks cover this private scope
evidence:
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 760d46e45fc2a1c88530b304c64a62a82d1e2b75ccb1343b9221414fcc87c219
  - path: .gnd-planning/milestones/pyrel-derivations/notes/translation-refusals.md
    sha256: 18f4cba1efdb1f6dd80bb10f0b537464107ce0c4a80f18b2bbf716593152569f
  - path: .gnd-planning/milestones/pyrel-derivations/001-plan-gate.md
    sha256: 8aa53d1076fd004dd94c6cf94a3839f46742da8f0503ba20827e52841b6c8b0f
  - path: .gnd-planning/milestones/pyrel-derivations/002-phase-1.md
    sha256: 9f759a35ac1124e29ba267fb5de4f3cbf61da2db296e4ae2648c75ed65c17fdb
  - path: .gnd-planning/milestones/pyrel-derivations/003-phase-2.md
    sha256: e80c13b7845cdef9a6d50395f0fe55a74e560de72dd18722bd6db5531e32d54b
  - path: .gnd-planning/milestones/pyrel-derivations/004-phase-3.md
    sha256: c2d31dc9d0f0b680ee6652818c9cc8b25a6ed6aed19decf1165a868a6bcfaf38
  - path: .gnd-planning/milestones/pyrel-derivations/005-phase-4.md
    sha256: fce7e55f7690b2e3a28aff7bdd8091f6dff571f119a89c9f35847c789328dcf0
  - path: .gnd-planning/milestones/pyrel-derivations/006-phase-5.md
    sha256: 8e53a6faa570d05345045d454089e6109f442de203b86bc7bf5b0b2be71a25d6
  - path: .gnd-planning/milestones/pyrel-derivations/007-phase-6.md
    sha256: 5a8254c37631fd7d969ebe9b34d6c82ae3112523ad0ab966f3d437fd04a6d8f5
  - path: .gnd-planning/milestones/pyrel-derivations/notes/auto-intake.md
    sha256: dbe521373d7e369b6e7eaff86466a32056c6297d29279d7c1663625ff061a5fe
  - path: .gnd-planning/milestones/pyrel-derivations/notes/index.md
    sha256: cee475f587c2a7133aee873bb7db45b43973e5ef089d76a76ee6c1b39a425a1d
  - path: .gnd-planning/milestones/pyrel-derivations/notes/close-sweep.md
    sha256: 150b23751c20e9f092f2a6b2dc8283813096e5ebe51069d842409e538cef93f4
  - path: .gnd-planning/milestones/pyrel-derivations/notes/close-ruling.md
    sha256: 01979510a5ab7999f26dc4777a2428181d678b9536795048493665bcd6d7c7e6
  - path: .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md
    sha256: 1953e1be167a5b9c882238faab2bc1e71bbb786211a046472ae80ecedf51bfc8
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/measurements.json
    sha256: 8bc419453d29ea32f1ae8b8f1ed6cbb2f9019d76bdd4059135b36e2a71e4d439
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/observe.c.txt
    sha256: 36dfc7106a42174a1e38f14218b0fad5e24238f4c465a9f6594c80d0181ce913
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/peak-large.csv.gz
    sha256: 166cd5a081967161b7fd74e136103900203991f786ecb802d80248a239016274
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/peak-large.json
    sha256: 26cf177e07145cdafac469df7b4bef7a03de9651164a9e74476aad6feecaf643
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/peak-small.csv.gz
    sha256: f86c894019c59ece8a51b2d75e310959bf368d128c4ebf4cc1e8f50f4dbb8f6e
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/peak-small.json
    sha256: f88534116b48245ca38ebf05fb2bc3f8ccd5e39d3c5d4ef90aa614e150dbda38
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/stats-large.json
    sha256: d4fb5ef8e0af590aa7e570e234b73d24ce9c2e78934d872f0c95defa4d4cdae9
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/stats-small.json
    sha256: 97d2e93ec3d1d7048cc1a16f324054bf0ed780aea31231fb1bfeaa19030baa03
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/memory-r7/summary.py.txt
    sha256: 42ee48a5bbecea3261bd0b1121575b73ef87c129ec0ed3fa245c0a938e16d2e9
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/record-audit-r7.json
    sha256: 9bc6b3f7b36dd7154a5bf78495aa4d2e27949273562e93b2f4aa0f7ceb67b7bf
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md
    sha256: 9ee669f9389ce3841ecd016f11f69e46dd9005320ae134370c8cd5485eca9388
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/close/verification-r7.json
    sha256: 0a495b516371cc5584c83538dc9506d844b958440052549c0b592d79637f94bb
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/FINDINGS.md
    sha256: 2352fa8af71c55913d8377945ac1492d02959507fe6452d567e1a9e7614ca093
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/PANEL-REVIEW.md
    sha256: e3f807c7334be10399ba54df0d4ef7fbe1e525094e57541767f3550cf472d459
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/empty-joins.txt
    sha256: 78833a2f49c91b243ebf8468ffc2d96ef5d990037effb788c89097e78e76039a
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/request.json
    sha256: ba605160f36b9dc87d1c6f913d2ce9aa73b3ea322ace7c26bd4bba7ab92a11e8
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/responses/codex.json
    sha256: bf8e94f7ba566b41b8a053cf9c3a2ee99238d4d8d3b5c0c14f79f58d300021b8
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/responses/gemini.json
    sha256: 60d954118add51f9491aad5b3700ab4221b3d33e838bcf0a1efed6974ce59446
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/responses/glm.json
    sha256: 14b1b78164604f2aec64890a70912ff08a8130ef285e4fcc5a86d5e44e8368af
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/responses/kimi.json
    sha256: d4124e183a0005e48069513a0d7f0bea6d96e2f5e1370a0875c07092e826a97f
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/responses/qwen.json
    sha256: 6d956536b63c7d18be77feca1c4fe694ab7b93e3a28190969a3344d75e2af109
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/run-manifest.json
    sha256: 00c8faf7fba244bea9d750c9323697203a75724af8e1f8f0eaed733104e93097
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/scope.md
    sha256: f8e0b0fe18d4c69048d14013432678ac3f9aa68e2b30d319addb4cc29b3738c1
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/synthesis.json
    sha256: ba7de1c651e52098955da97e1af5aba978691a2931d3732aa2a531d6916b39db
---

# PyRel · local milestone close

Six phases completed under [delegated acceptance](notes/close-ruling.md). The [original gate](001-plan-gate.md) and [runtime amendment](notes/pyrel-derivations-plan.md) identify the private scope. The candidate uses relationalai 2.5.0 and DuckDB 1.5.6. Public registration remains disabled.

## Exit criteria

C1 executed the isolated worker, checked input provenance and rejected invalid results. C2 verified the [rule matrix](evidence/close/results-r7.md) against Python. At each scale 168 of 200 matched, 30 were unsupported and two exceeded work limits. Of the fixed 20, 15 ran. Median fresh times were 1.6853 and 3.8265 seconds against Python at 0.2587 and 2.3592. No speedup. Cold installation is outside these totals.

## Review and disposition

[Round seven](notes/reviews/close-r7/PANEL-REVIEW.md) returned five complete independent opinions. Two approved and three requested revisions. The threshold is four valid opinions. [Follow-up](notes/reviews/close-r7/FINDINGS.md) resolved memory and timing evidence, reproduced the empty-input refusal and recorded the accepted conservative limit. This follow-up had no additional panel. The [verification ledger](evidence/close/verification-r7.json) covers the unchanged application bytes. Tests ran on beast-3. Counts overlap. The only accepted nonzero check was byte-identical Ruff output with the 116 historical findings. The optional rules inventory is absent and ownership remains advisory.

## Open questions

[All record questions](notes/close-sweep.md) are answered or assigned to the integration maintainer under #443. No PR, merge, certification or GitHub closure follows.

## Gate output

    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    24 passed, 102 deselected in 30.56s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    1 passed in 2.29s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    201 passed, 78 deselected in 9.17s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 5.69s
    exit 0

    $ uv run python scripts/test_affected.py
    620 passed, 25 deselected in 80.36s (0:01:20)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 150.09s (0:02:30)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 209 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 01fbebf1ba797419d70ecb37183062af57f7ced2 --strict
    changed against 01fbebf1ba797419d70ecb37183062af57f7ced2 (01fbebf): 14 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 49.85s
    exit 0

    $ uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/request.json --out "$RUN" --reviewer-timeout 600 --overall-timeout 900
    Valid seats codex, qwen, gemini, kimi, glm · manifest 00c8faf7fba244bea9d750c9323697203a75724af8e1f8f0eaed733104e93097
    exit 0

    $ uv run gnd review finalize "$RUN" .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/synthesis.json --out .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/PANEL-REVIEW.md
    {"advisory": true, "agreed_concern_count": 0, "command": "review finalize", "divergent_concern_count": 3, "gnd_version": "0.7.4", "outcome": "quorum-established", "prioritized_fix_count": 3, "quorum_met": true, "report_path": ".gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r7/PANEL-REVIEW.md", "required_successes": 3, "run_sha256": "00c8faf7fba244bea9d750c9323697203a75724af8e1f8f0eaed733104e93097", "schema_version": 1, "successful_reviewer_ids": ["codex", "qwen", "gemini", "kimi", "glm"], "synthesis_sha256": "86130264d43f91e6b0c0197c1c8551073199a9e89fb88879caba88693b56b845", "tool": "gnd"}
    exit 0
