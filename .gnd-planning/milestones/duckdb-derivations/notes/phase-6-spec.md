# Phase 6 · Round seven repairs

Use the [effective plan](duckdb-derivations-plan.md), [previous requirements](phase-5-spec.md) and [series gates](../../prepared-derivations/README.md#gates-for-every-phase). Keep #443 open. No registration or publication.

## Derived relations, exact projections and proof budgets

Address the [seventh review](reviews/close-r7/FINDINGS.md) on the prior phase. Charge every qualifying binding at its own stage before removing duplicate output tuples. Every later stratum reads sets, including aggregate and term projections. Preserve exact identity, order of filtering and failure, empty inputs, over-key distinctness, output bounds and unavailable propagation. Reproduce the 315/316-proof join boundary and the false unavailable sum at 10,001. Include an aggregate projection with repeated results, different role names, and more than one distinct surviving tuple.

Retain public controls for 100,000 equal projected pairs with distinct proofs under the five-second deadline, and resource refusal at 100,001. Reuse the same prepared snapshot after a recoverable refusal. Keep 38-digit checks for rejected comparisons, mixed predicates and computed heads. Limit rounded Float outputs to final heads. Measure the effect of predicate ordering on a large input and do not claim results on unmeasured workloads. Retain phase 5 selectivity and all earlier acceptance tests. Record batch prefixes, per-stage costs and the two Python arms separately. The earlier close evidence answers the historical measurement questions. Preserve integrated parity, qualification and shared writer constraints for #443.

Only private DuckDB derivation modules, tests/test_duckdb_derivations.py, associated reference and driver are in scope. Prefer the existing typed codec and chunk ingestion after checking identity preservation. The examples compiler does not materialize native DuckDB relations. Do not edit shared dispatch, change timers or authorize registration. No retries or further reviews are included.

## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
