# Phase 5 · Round six repairs

Use the [effective plan](duckdb-derivations-plan.md), [previous requirements](phase-4-spec.md) and [series gates](../../prepared-derivations/README.md#gates-for-every-phase). Keep #443 open. No registration or publication.

## Selective exact filters

The original plan requires eligibility of a large source with one surviving binding. The [sixth round](reviews/close-r6/FINDINGS.md) reproduced refusal on 100,001 Decimal pairs (i, 100000) for i from 0 through 100000, filtered on equality. The reference and Integer control must return exactly the last pair. Prove the Decimal result on the native adapter and against Python. Include analogous legal Rational inputs and new role names. Demonstrate the same rule for compatible Boolean predicates and another ordering of clauses. Test zero and many surviving rows, pre-DISTINCT work refusal and successful reuse. Respect the existing candidate and output limits.

Handle exact operands without floating casts or text ordering. Preserve the 38-digit intermediate guard even on rejected rows, per-expression type checks, arithmetic failures, filter order and disclosure. Prove the safety of any SQL pushdown. If an expression cannot be pushed, stream or constrain evaluation without collecting unbounded results. Do not grant new numeric operations, change other engines or widen common deadlines. Only DuckDB private modules, their tests, reference and necessary measurement code are in scope.

The phase 4 record remains historical. The previous review gate failed with only two valid responses. Address the eligibility defect before a future close attempt.

## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
