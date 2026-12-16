---
milestone: duckdb-derivations
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "152 passed, 18 deselected in 28.08s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 22.12s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "449 passed, 19 deselected in 77.86s (0:01:17)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 196.65s (0:03:16)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 34 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 0867e9398c7e61f27ac4b5b7bc283cc48ae799a1 --strict"
    exit: 0
    output: "changed against 0867e9398c7e61f27ac4b5b7bc283cc48ae799a1 (0867e93): 20 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "18 passed, 2 deselected in 7.85s"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 78.74s (0:01:18)"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py::test_first_query --tb=short"
    exit: 0
    output: "1 passed in 0.15s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 0d0003fb20417bd21c2a7fe9918e6e01b7c60f077a357e57aae6c58eca430ba6
  - path: dev/components/graph.md
    sha256: 3498bbe75c90a9838b8df27f2a3442b8e9c190974095c95f5a5e4550cd7c44ce
  - path: dev/components/modules/_root.md
    sha256: 78f4f503ed77443a2ceebe69385feba37b738a1f8ba6b80fdd27179ad5f42c24
  - path: docs/reference/duckdb-derivations.md
    sha256: ab1bb034f2fbc431a235e4367f79c31d614adcf3544aaeb1b6c56cc1e4b7717a
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: c8d5d94ec0b941bc6a4bab95a923e8f2da710048adbbcfc755cbb314060f49cd
  - path: src/gnd/derivation_backend_process.py
    sha256: c8e764a2534b117917338f30b97d8f24bca774f9f35dab25e99771d42890ee80
  - path: src/gnd/prepared_derivations.py
    sha256: f0c9e94b16a4cda0e4527987a72c5ff2576ce621558dcac0ffd7a42f89ea27a9
  - path: tests/fixtures/derivation_backends/duckdb/phase-1/dynamic-query-successor.json
    sha256: e9b76a8fa947176c128256a846b2cba96bb0cecd54dae3590deb424bb9df7b3f
  - path: tests/support/pyrel_application_successors.py
    sha256: bd17b2dfd425ccb03f5ab28beb1eb8ee1e9d77e8cdbce68188ca536b7fde5fbd
  - path: tests/test_development_scaffold.py
    sha256: cff15e6cb064d62bcc54ee78f50b9a5c59f21ddbf8fbe54a2d649b8955ff68ae
  - path: tests/test_duckdb_derivations.py
    sha256: e13c0b248ae39ab943c435c66db3a143174b725a1ff091878a75f365e70bcdd6
  - path: tools/gnd_layers.json
    sha256: 860a5358d769db49c863baead58b592f54cc7979cf1c7dd334130c477a9f40ba
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-1-gate.md
    sha256: 0c14e587e9f81bf23debc98721c9deb32160ff6588b9b6f17821dfa7a0647548
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-1-spec.md
    sha256: 47427dfce6bf62faa8ea54a9c1af1af4dfe5dc47447a8521a74f8a32fc6b1836
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/additional.txt
    sha256: 6185e94ac0f5eff2175bbeba5cf4ecd9a6d08e8f7de03b9a0788b8a60f87980d
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/affected.txt
    sha256: 8944e4df7bb7d9dbf5555504a86092ffb90d17f8afafae54d34f98110202f0c6
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/base.txt
    sha256: 5ce99cc0041b225ff51bd8cd1a005e628079a19f4c3163c370842a24426fa81f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/catalog.txt
    sha256: f6ddc434f8a2f31a0c146c7f2a6b6614e34f5a630f4af044c9bcdf1842983ff1
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/consumers.txt
    sha256: e380580d8292cd16960ff4bcf9c5f170943d2b520709be51d497f8ce6323ca5c
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/core.txt
    sha256: 976ea3fe6dfa65b827ec05fc16bf49cec94d3fda3b2d6ad4719708e74a38b32d
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/cost.json
    sha256: d600fac1d70110b3c495ed9a97ec30d38c3b43a0881f55f12d9d6c7b6b798c9a
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/direct.txt
    sha256: 54c34db4cd0de1ac5a63a81d4143e0117d7471a0ad834f4c17d1386422fbdbb3
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/guards.txt
    sha256: 36001d0fe35ee26a787b58f71a9e323f2644642369ca31faf03439b92826229c
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/native.txt
    sha256: 1efe77ddc63984bc277996a5a928e6953a8f791beb84ce76528cc19227f09b26
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-1/verification.json
    sha256: f5c3a82aab53c965cde5fd199ec4ed266ebd48d6c9ff201235067a0ab51c9094
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-1-refactoring.md
    sha256: 00c2305e19ada3a97dde740da967e4b3721b89dc3986dc39df688f1538c64846
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/BRIEF.md
    sha256: 0e06e4dafae35881f8e92ceee61aa066722a071dc7583388c18e00a5354e45dc
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: f27313ee1af8a4f72ae636874fa408332e74e6c46969335bd5baaba5f0a70bdc
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/brief.json
    sha256: 020a7948741aafb8b763db8f14d7e8a5601c4c3354f9b1c1c2edd7d579c6847c
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/diff.patch.gz
    sha256: 429f9eb20a90b18aaecdc4a88cfeb8cca32c661b07c30cb3a678438b4b1a16c5
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/review.md
    sha256: 77d76c50d6186bc9aa2c7a7f6af9d843c8b8a1f278e095000dbc6a976804a49f
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-1-r1/run.json
    sha256: 37ba199ffdaf0fe5da78d2c9e7f106b82db3d74e20127fd7c2b843e6325fd225
---

# Phase 1 · Private DuckDB snapshot

Adopt C1 under auto=true for the private DuckDB 1.5.5 adapter. The default name remains reserved. [Plan decision](001-plan-gate.md), [spec](notes/phase-1-spec.md), [decision](notes/phase-1-gate.md) and [refactoring](notes/phase-1-refactoring.md) bind the work.

The first and second requests use two physical input batches containing seven rows in total. The covered anti-join leaves two rows and a later projection reverses the roles. The independent native tests exercise different snapshots, strict Boolean typing, Integer comparisons in both directions, unsupported shapes, exact role identity, duplicate proofs, row limits, partial work, termination and close. The first attempt at the comparison control incorrectly expected three to exceed three and one to meet three. The corrected hand answers exclude both. The 18 native cases passed. No acceleration or full parity claim.

One reviewer is one reviewer. The [GLM-5.4 review](notes/reviews/phase-1-r1/review.md) read the original patch. The [ledger](notes/reviews/phase-1-r1/FINDINGS.md) identifies repaired controls and rejected concerns. Review scope excludes later repairs. The retained patch uses gzip without a timestamp. The #27 link guard uses the shared pinned original directory. Existing checker inputs and historical packet bytes stay unchanged.

## Controller reconciliation

The first implementation stopped without a measured completion. Its charge and gap remain recorded. The owner explicitly authorized one recovery. The rechecked audit and installed settlement bound it to this worktree. Live capture was checked by the controller before edits. Completed checks returned 31 observations for recovery, 11 for repair and 5 for the additional comparison correction, with no trace issues. The original controller paused at record because the additional correction superseded its proof. Reconciled all four work hashes and the latest observed proof against the private ledger. No replacement review. Manual staged checks apply for the absent hook. Only the byte-identical 116-finding Ruff baseline is accepted.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `ed5f9e2945c38ee991b2baa2b08b1c11362f14be` and the tested candidate was `769b95981c2c8ad60d842c26a18cdf6a7fbc689d`. The original and applicable spec digest was `47427dfce6bf62faa8ea54a9c1af1af4dfe5dc47447a8521a74f8a32fc6b1836`. The ruling digest was `0c14e587e9f81bf23debc98721c9deb32160ff6588b9b6f17821dfa7a0647548`. [Paths and counts](evidence/phase-1/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 0–1800 | 541 | 0.30 |
| tests | 0–1800 | 635 | 0.35 |
| fixtures | separate | 95 | n/a |
| generated | 0–0 | 29 | undefined |

## Verification


    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    152 passed, 18 deselected in 28.08s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 22.12s
    exit 0

    $ uv run python scripts/test_affected.py
    449 passed, 19 deselected in 77.86s (0:01:17)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 196.65s (0:03:16)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 34 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 0867e9398c7e61f27ac4b5b7bc283cc48ae799a1 --strict
    changed against 0867e9398c7e61f27ac4b5b7bc283cc48ae799a1 (0867e93): 20 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    18 passed, 2 deselected in 7.85s
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 78.74s (0:01:18)
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py::test_first_query --tb=short
    1 passed in 0.15s
    exit 0

## Open questions


C2 owns exact numerics and unavailable propagation. C3 owns recursion, performance and the qualification decision. Keep #443 open.
