# Phase 2 · Exact DuckDB aggregates

## Inputs and boundaries

Apply [r3](duckdb-derivations-plan.md) in full, [plan decision](../001-plan-gate.md), [phase one](../002-phase-1.md) and [series gates](../../prepared-derivations/README.md#gates-for-every-phase). Keep #443 open. Preserve all C1 controls, exact content binding and private processing. No publication, release or historic evidence changes.

## Binding C2 obligations and independent answers

DuckDB 1.5.5. Remain private through C3. C2.1 counts two samples with values 7 and 7, three proofs, filter count two, sum 14, min and max 7, absent domain group zero. Deduplicate over tuple and value in SQL, then post-filter. Bound actual work before deduplication. C2.2 proves Decimal 0.1 + 0.2 = 0.3 and exact average of 0,0,1 = 1/3. Preserve 9007199254740993. Check sign and cancellation and both sides of each width bound. Refuse unsupported precision explicitly. Verify floor modulo for -5 and 3 yields 1, zero-divisor unavailability, rounded projection ties and unsupported Float division. C2.3 exercise typed wire identity, malformed exact representations and unavailable head propagation to its dependent alongside one complete independent result. Reject unsupported approximate paths before returning rows. Apply r3 §2 controls and preserve the worker deadline and C1 lifecycle.

Use ModelIndex and the existing primitive resolver, single-purpose parsers and typed source clauses. Enforce total bounded validation in one policy home, keep disclosure and admission before execution and compare against independent literal answers and Python. Keep zero new layer allowances. Update capability documentation and module inventories. No silent fallback.

## Verification

Run the two commands below with zero unexpected skips and no disagreement. Also run affected tests, issue 171 guards, the strict component index against main and the phase base and manual staged checks. Reproduce the identical Ruff baseline. Rerun on any change to inputs, configuration or code. Require discriminating negative controls, independent GLM-5.4 diff review within 900 seconds and a separate refactoring decision. No historical replay.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [200, 1000], "tests": [180, 800], "fixtures": [0, 180], "generated": [0, 180]}
