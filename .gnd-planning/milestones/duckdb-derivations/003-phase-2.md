---
milestone: duckdb-derivations
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "26 passed, 3 deselected in 20.83s"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "153 passed, 26 deselected in 31.27s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 11.66s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "450 passed, 27 deselected in 123.01s (0:02:03)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 301.02s (0:05:01)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 60 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 9329bbc4f32834c161fe7312e908946926890b1e --strict"
    exit: 0
    output: "changed against 9329bbc4f32834c161fe7312e908946926890b1e (9329bbc): 21 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 107.59s (0:01:47)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 0dabd0b56c71c728243a7dee5097a342160655a48cba271856741474302ed052
  - path: dev/components/graph.md
    sha256: 8ac2c35845d1a34abd61592592c240878f3a30432b160d0a69df82f5b1d3d161
  - path: dev/components/modules/_root.md
    sha256: 506401b6a549c17ea23fb60363f8e070cd8865d2ceb701561f4e804cbf0636f2
  - path: docs/reference/duckdb-derivations.md
    sha256: 7c2850efe35b01212850b0149a2b4a81f37320b828f588fd28676089bbaa00f8
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: ad1ec5be86d4f5871e44c103546cec776810a78d52e3dddfc2c4dc5ea3b2d3e7
  - path: src/gnd/derivation_backend_duckdb_numeric.py
    sha256: 3b46e63fd69d89afee10e5caf5ad1558ffd94535166f69c180c738b2f6739292
  - path: src/gnd/derivation_backend_process.py
    sha256: 6f9a40faf64e61092c2951124df25ee933942ab9c597b89edfaec3240cc9d12e
  - path: src/gnd/derivation_backends.py
    sha256: 68b385a32553fa58b0869e09904bfead3fb07d0dd5c914432f6120af6d6094c0
  - path: tests/fixtures/derivation_backends/duckdb/phase-2/dynamic-query-successor.json
    sha256: 3c58f93d19a54f5f30cf015a3bb0ba0394757982ccbff6f1fd50d70e2f45c4f9
  - path: tests/support/pyrel_application_successors.py
    sha256: b708118a107273a4cbcb54ab938fbf7477d4ef0c381122287a5706d30f6de412
  - path: tests/test_duckdb_derivations.py
    sha256: 796af5aaa5d56f77c7e80c43732294321e2c2847e8a10fdce2fbb3e88d90d48b
  - path: tools/gnd_layers.json
    sha256: a4413b1edd2bac77508b33e18f32f611cb9ff08102d146dddad54c903c156d07
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-2-gate.md
    sha256: cf8b6179b0175ff9ef3ee7406077426c2a203a331010eff033a1ba740e639d1c
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-2-spec.md
    sha256: 72327d3fd1dd70273b70265e616eb12d5b51c99042b8d6420378d9d73b2cfd24
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/additional.txt
    sha256: 9539397dff04edbd6e271e52db5924790629915cfec135a69af6ee57cc9946a7
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/affected.txt
    sha256: a22ed408edf926421f9154afb12e4ca7e5753a7483a1a6d28b257170165b96b2
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/base.txt
    sha256: 72b3fa7ae421c32c6c3a18081495420c6a3838cb2525e16e7f81742ab2eb80b8
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/catalog.txt
    sha256: 9cd10843789a6f852195defbb18e32c9380962134e38ebd55220c7c8cc06e6fd
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/consumers.txt
    sha256: 941b66a5cba4ce1953e5ebf170db8a3193a37ff4412e11c46d73cbda5ff831fe
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/cost.json
    sha256: 6e9e1c43d87be2c730b1a3260a681864da4082f6fcfa776d4deb388a8ad0e48c
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/direct.txt
    sha256: a388527aefaaa942c4b79f3d41dd612a99494eccaa268df7e0f14a95f355f890
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/guards.txt
    sha256: 01b56fcfab3fc157931b2c9244dd0d9867c955e0a9b6fbcebf02306c272978bc
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/native.txt
    sha256: 7fe2429984945ab728e912cfdc7f1925bcef19f97cec31e9ca913f16bc07be10
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-2/verification.json
    sha256: fc084e40e4a2acc5ef2424ee460ea8aafe6a6976560e6b573f2d842fdb9f0018
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-2-refactoring.md
    sha256: 16ce928fefe901d0eff654c8cddcf043b045505ccbcc5b105c48baf96d19b792
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/BRIEF.md
    sha256: d347a407c10c631de1a48fd111067d6e0d53af120c85d1e835a21c385cde465d
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: 7e5591c419e3ed0ec5465a5a901cd3297debc2b08823ed66fbf851ca05583c9b
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/brief.json
    sha256: 7644b8b036eef1e249ad6b46773c62788c4edbe2699d77fbed7f9f4216276e99
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/diff.patch.gz
    sha256: 5b47b6d23c57f95316cf697ab89953b6816b4169ff99152f026ba3e3136fd808
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/review.md
    sha256: d31f5d5f3b55a7bbfc21e2f010ff4a456a0ca56de5b8d732002f9d592d359741
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-2-r1/run.json
    sha256: 0ca1b3de4963f118ab0cc027f368b6799b9cd776fb261d3f5d4f81561620337c
---

# Phase 2 · Exact DuckDB aggregates

Adopt C2 for private DuckDB 1.5.5 under auto=true. See [plan](001-plan-gate.md), [spec](notes/phase-2-spec.md), [decision](notes/phase-2-gate.md) and [refactoring](notes/phase-2-refactoring.md). Keep #443 open.

Native controls cover count two and sum 14 across duplicate proofs, domain zero, exact 0.3 and 1/3, signed width boundaries, cancellation, modulo and per-head failure propagation. The 10,001-proof join reaches reference unavailability before distinct aggregation. A Rational mean of decimal inputs 0.1 and 0.2 is 3/20. A Decimal target for this path is unsupported. The protected fixture retains disclosure checks. Public comparison uses separate unrestricted data.

[Independent static review](notes/reviews/phase-2-r1/review.md) requested changes. The [ledger](notes/reviews/phase-2-r1/FINDINGS.md) distinguishes confirmed failures, added controls and two C3 follow-ups. The retained patch is gzip compressed. Review applies only to the earlier candidate. Initial API failures exposed a mandatory third payload field. After restoring the original wire shape a Rational input still reached an injected adapter. Explicit capability admission fixed that regression. Ruff sorted a test import.

## Controller reconciliation

Measured implementation, repair and the additional preflight correction returned 89, 21 and 7 observations respectively with no trace issues. The last turn supersedes the original repair proof. Verified the three work hashes and the current completed proof against the controller ledger. Manual staged checks apply under the approved hook exception. Only the byte-identical 116-finding Ruff baseline is accepted.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `6dfaa0b539ccc6b8f285ff923d7dd5ae7747a98d` and the tested candidate was `6af6dcf88533f355343bb19e8eb2ba6ddd5cd3be`. The original and applicable spec digest was `72327d3fd1dd70273b70265e616eb12d5b51c99042b8d6420378d9d73b2cfd24`. The ruling digest was `cf8b6179b0175ff9ef3ee7406077426c2a203a331010eff033a1ba740e639d1c`. [Paths and counts](evidence/phase-2/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 200–1000 | 661 | 0.66 |
| tests | 180–800 | 675 | 0.84 |
| fixtures | separate | 137 | n/a |
| generated | 0–180 | 44 | 0.24 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    26 passed, 3 deselected in 20.83s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    153 passed, 26 deselected in 31.27s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 11.66s
    exit 0

    $ uv run python scripts/test_affected.py
    450 passed, 27 deselected in 123.01s (0:02:03)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 301.02s (0:05:01)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 60 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 9329bbc4f32834c161fe7312e908946926890b1e --strict
    changed against 9329bbc4f32834c161fe7312e908946926890b1e (9329bbc): 21 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 107.59s (0:01:47)
    exit 0

## Open questions


C3 owns mixed failure ordering, per-group setup cost, recursive plans and the performance and qualification decisions. Four valid close reviews remain mandatory.
