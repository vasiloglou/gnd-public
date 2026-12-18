---
milestone: duckdb-derivations
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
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
  - command: "python3 scripts/components_index.py changed --base b42fb5cc917f1205854240b3d856713e67b839ec --strict"
    exit: 0
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/request.json --out \"$RUN\" --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize \"$RUN\" .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/synthesis.json --out .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/PANEL-REVIEW.md"
    exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: Focused checks cover this private scope
evidence:
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/translation-refusals.md
    sha256: 45ad90732a15a6142019c17dd8c2de150fd875b62a2fe4c44d7bd01c270705dd
  - path: .gnd-planning/milestones/duckdb-derivations/001-plan-gate.md
    sha256: 989c964c7f1491eb57fbfcfe3198e124eb1fd67b78d3848aebcf16e040e489bd
  - path: .gnd-planning/milestones/duckdb-derivations/002-phase-1.md
    sha256: b40ab6e2c1568514171554058d04b620bdcafa72f09295d87df3593f97a720ca
  - path: .gnd-planning/milestones/duckdb-derivations/003-phase-2.md
    sha256: 690a13e9ce7a2b58111560c7bae5a691e947d0ed54a1e4ca11134f70bb5cc58c
  - path: .gnd-planning/milestones/duckdb-derivations/004-phase-3.md
    sha256: e36966ade656bfd64e18633be20942cb952d1ad718f1dab9d21902020430dc54
  - path: .gnd-planning/milestones/duckdb-derivations/005-phase-4.md
    sha256: d3bfb7a03522a36eac810d711af5e7cf0119e3265ae90bf2506ecb165f464701
  - path: .gnd-planning/milestones/duckdb-derivations/006-phase-5.md
    sha256: 007a5852c755eb260564e360d00cb124ebd420e896f18ae89a8d977d0ec86c1c
  - path: .gnd-planning/milestones/duckdb-derivations/007-phase-6.md
    sha256: 1cfc5dffb7e76bd366dbd973ccf6d701aab21443e99ca2f00b1095d5927a113d
  - path: .gnd-planning/milestones/duckdb-derivations/008-phase-7.md
    sha256: 781c33bd163c5c84a8fecee26a6fd293bc3b474158df2ce9fa5c87f29e3a266c
  - path: .gnd-planning/milestones/duckdb-derivations/notes/auto-intake.md
    sha256: 39bcecc4aa01725926f9fc05da1924b5b35991c468b1417fcf2c80a3f3932060
  - path: .gnd-planning/milestones/duckdb-derivations/notes/index.md
    sha256: c268fef00ab26bd95017e9336b636d810cadfafc5cd1490cec9fc65b4e40f80c
  - path: .gnd-planning/milestones/duckdb-derivations/notes/close-sweep.md
    sha256: 70d1087d5e7941156d12b4159a0dd201bde7071746c03ea06fbe7a854792257a
  - path: .gnd-planning/milestones/duckdb-derivations/notes/close-ruling.md
    sha256: 2b355ad54f6b95eb305fc7fe11a7c199fd8d9e281b8ea61d6779e3a63c4b6d4d
  - path: .gnd-planning/milestones/duckdb-derivations/notes/close-delta-r10.md
    sha256: f39c43e328a276a068b97dc041a794b58859e79bf21935e126965dd917295f33
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/close/record-audit-r10.json
    sha256: a45b38a6ebc71942acfa305958165328e9fdb1709cb23fb140db0970542a0160
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/close/results-r10.md
    sha256: b49a894f51c3c87013ea1a14d4bf7dea0ae5408c150f03c7bb57107001d06d2e
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/close/verification-r10.json
    sha256: 0e74808c64b95ba26b370fc7908a90c8bb54d4b4cd6211f48695da8ac3225fbb
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/FINDINGS.md
    sha256: 56612d4fe6eca7b8dd340fcef0965729a31a208c47f42be6729f90ee89ccb05f
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/PANEL-REVIEW.md
    sha256: 68e5f36e773f12ad03029343c9715d7778c3237a57f15a532f0155bcf9e03e4a
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/private-controls.txt
    sha256: 6565322913d848ad942de0995fb66320b79d5ca2b78ccad3c3043aef2f5e5eca
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/request.json
    sha256: 184e595c3927a7b8a20ed12ee2ef7422d3b56d6372fc48d5f5240adc8bbaae76
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/responses/codex.json
    sha256: 7b05f814cfa77dde3b008331b800fa3ff5737dbc60ee1f900363c7c0fc544438
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/responses/gemini.json
    sha256: de4ae290baf49bd3f5561efb7aa3668eaa21f0832053d071bcde1fda4f17403a
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/responses/glm.json
    sha256: e21320023018a066e228a3273c66cd5f2273cab6a1c6838d402b3798082493e4
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/responses/kimi.json
    sha256: a3d9bc86f5e5675244648a2af0d8e00b6257dcb8702d3ca5cb333de5746ed191
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/responses/qwen.json
    sha256: 52acc5dea7e9e50bc7a0a65d63a0545ebbea88e997d2736fa3706477215acdc5
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/run-manifest.json
    sha256: be106a0ff28df9f4cf867e84cc59e70d4daead89ef6c6917c7b9cb0ab905afd9
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/scope.md
    sha256: 9199f729ae0ee9e5a7309facb4a42b15d03196f0639ace4f1824fb4da6d7bd11
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/synthesis.json
    sha256: 8b203f02e33f263bb72ac81dc1507973a9f88db1a01f0bbcc410fbdd252f007b
---

# DuckDB · local milestone close

Seven phases completed under the [delegated ruling](notes/close-ruling.md). The [original gate](001-plan-gate.md) and the owner's [private C3 amendment](notes/phase-7-spec.md) limit acceptance to DuckDB 1.5.5, with explicit test registration.

## Exit criteria

C1 verified native execution, filtering, joins, union, covered negation and reuse. C2 compared typed exact aggregates and domain counts with the reference under bounded arithmetic. C3 exercised the qualified recursive fragment, the public parity corpus and the [two-scale comparison](evidence/close/results-r10.md). Every one of the 200 synthetic heads matched at each scale. On the fixed 20, warm medians for DuckDB and Python were 0.032759 and 0.017161 seconds at 6,200 rows, then 0.039677 and 0.567156 at 620,000. The second workload alone supports a warm speedup claim.

## Review and decision

[Round ten](notes/reviews/close-r10/PANEL-REVIEW.md) and the [disposition ledger](notes/reviews/close-r10/FINDINGS.md) inform a separate local decision. The project requires four valid opinions from one panel. Follow-up evidence is distinct from the reviewed packet. The [verification ledger](evidence/close/verification-r10.json) covers the unchanged application bytes. Focused checks ran on beast-3. Counts overlap. Only the identical historical 116 Ruff findings were accepted. Ownership remains advisory and the optional rules inventory is absent.

## Open questions

The [question sweep](notes/close-sweep.md) records limitations and the integration maintainer’s responsibilities under #443. No public registration, PR, merge, release or remote issue closure.

## Gate output

    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    105 passed, 9 deselected in 77.92s (0:01:17)
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.17s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    159 passed, 105 deselected in 22.91s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.12s
    exit 0

    $ uv run python scripts/test_affected.py
    456 passed, 106 deselected in 59.80s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 187.48s (0:03:07)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 278 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base b42fb5cc917f1205854240b3d856713e67b839ec --strict
    changed against b42fb5cc917f1205854240b3d856713e67b839ec (b42fb5c): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 73.55s (0:01:13)
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 3.19s
    exit 0

    $ uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/request.json --out "$RUN" --reviewer-timeout 600 --overall-timeout 900
    Valid seats codex, qwen, gemini, kimi, glm · manifest be106a0ff28df9f4cf867e84cc59e70d4daead89ef6c6917c7b9cb0ab905afd9
    exit 0

    $ uv run gnd review finalize "$RUN" .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/synthesis.json --out .gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/PANEL-REVIEW.md
    {"advisory": true, "agreed_concern_count": 1, "command": "review finalize", "divergent_concern_count": 3, "gnd_version": "0.7.4", "outcome": "quorum-established", "prioritized_fix_count": 4, "quorum_met": true, "report_path": ".gnd-planning/milestones/duckdb-derivations/notes/reviews/close-r10/PANEL-REVIEW.md", "required_successes": 3, "run_sha256": "be106a0ff28df9f4cf867e84cc59e70d4daead89ef6c6917c7b9cb0ab905afd9", "schema_version": 1, "successful_reviewer_ids": ["codex", "qwen", "gemini", "kimi", "glm"], "synthesis_sha256": "82581a9c5f054670154096fc33937bc04d05fffd15ffb67fd7c787ad774eab9a", "tool": "gnd"}
    exit 0
