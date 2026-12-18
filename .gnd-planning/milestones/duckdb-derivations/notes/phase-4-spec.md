# Phase 4 · Repair duckdb close findings

This supplemental phase follows the [approved plan](duckdb-derivations-plan.md), the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) and all earlier phase records. Keep the previously approved plan and its exact version, refusal, deadline and coverage requirements. Preserve [the independent findings](reviews/close-r5/FINDINGS.md). Supersede historical results only with evidence on new bytes. No publication, integration, certification or closure of #443.

## Cases and independent answers

Protect selective SQL evaluation on a prepared snapshot. A covered 100,001-row Integer input with a single matching binding must be eligible. A genuinely oversized candidate stream must still be refused before DISTINCT. Preserve repeated evaluation without reloading, deterministic disclosure and the reserved name. Bound numeric intermediates including nested scalar operations and filters at 38 decimal digits on both numerator and denominator. For Decimal x = 10^19 reject x*x minus x*x before cancellation with the documented safe reason. An exactly representable control at the limit succeeds. Demonstrate the same invariant on Rational terms.

Compare mixed preflight and execution failures in both orders to the common refusal contract. Include legal nonaggregate Boolean, Decimal and Rational comparisons and String joins. Test ordinary refusal followed by successful reuse and cleanup of temporary tables. Keep process limits and memory enforcement intact. Force memory, cells, work, wire and caller limits at equality and overflow. Compare typed and public results against Python for exact aggregates, unavailable dependencies and independent successes. Report measurement units, raw process and memory observations and limitations. DuckDB owns the snapshot session code only. The one-shot shared worker belongs to the separate Soufflé repair.

## Disposition checklist

Reproduce before repair. Retain the red and green commands. Document any unconfirmed finding or remaining prerequisite. No changes to shared admission without integrated verification.

- F1 Separate input storage from intermediate work limits and test a selective filter over more than 100,000 rows.
- F2 Exercise multiple simultaneous refusal causes before any SQL work and compare the returned reason to the shared contract.
- F3 Prove intermediate bounds through cancellation and comparisons or narrow the stated precision guarantee.
- F4 Demonstrate the equality and overflow cases, memory cleanup and Python differential controls required by C2 and C3.
- F5 Test successful reuse after ordinary refusal and release every temporary table on failure.
- F6 Exercise legal nonaggregate filters across declared types and enforce the supported subset consistently.
- F7 Tie the full driver invocations and ledgers to the measurement requirement separately from smoke checks.
- F8 Report worker peak memory and process counts with sampling limitations.
- F9 Link the earlier join refusals to their repair and regression control.
- F10 Retain the approved byte comparison and recheck the baseline on each revision.

## Verification

Run the frozen commands on the candidate. Require zero unexpected skips, mismatches or new findings. Also run affected tests, issue 171 guards, strict component checks against main and the phase base, changed consumer and layer checks. Apply the exact historical Ruff exception only. Preserve prior measurements and report benchmark eligibility and failures. Pending independent diff review prevents phase completion. A later close requires four valid reviews on the then-current evidence.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
