# Phase 3 · Recursive DuckDB execution and performance qualification

## Inputs and boundaries

Apply [r3](duckdb-derivations-plan.md) in full, [plan decision](../001-plan-gate.md), [phase one](../002-phase-1.md), [phase two](../003-phase-2.md) and [series gates](../../prepared-derivations/README.md#gates-for-every-phase). Keep #443 open. Preserve all C1 and C2 controls, exact content binding and private processing. No publication, release or historic evidence changes.

## Binding C3 obligations and independent answers

DuckDB 1.5.5. C3.1 require binary linear transitive closure in native SQL with duplicate elimination. A diamond a→b, a→c, b→d, c→d yields a→d once and five pairs total. A two-node cycle gives four pairs including both self pairs. Add an isolated vertex, repeated proofs, reversed atom order, a higher negative stratum, empty and mixed inputs. Refuse unsupported recursion and one iteration short with no prefix. Enforce the five-second worker deadline, bounded memory, work, wire, cells, cleanup and snapshot isolation. Check C2 mixed failure order and per-group setup costs.

C3.2 freeze the original §9 generator, IDs, closure and version. Report all 200 questions at 6200 and 620000 rows, 73 fact types, fixed timed 20, five and three paired repeats respectively. Compare typed answers against expected_answers and Python. Keep each refusal and omission visible. Compare warm batches, fresh end-to-end, prepared and repeated Python for identical supported questions. Record actual timings for ingest, compile, execute and decode, raw samples, settings, process counts and cumulative memory. Only claim acceleration for a lower median warm batch. Show crossover or report none.

C3.3 preserve the reserved-name contract pending integrated qualification. Use an explicitly scoped adapter registration for public API parity. Document installation, version refusal, disclosure, capability matrix and examples. Retain current checker behavior and deterministic refusals without the optional runtime. Zero default activation before the qualification ruling.

Use ModelIndex and the existing primitive resolver, single-purpose parsers and typed source clauses. Enforce total bounded validation in one policy home, keep disclosure and admission before execution and compare against independent literal answers and Python. Keep zero new layer allowances. Update capability documentation and module inventories. No silent fallback.

## Verification

Run the two commands below with zero unexpected skips and no disagreement. Also run affected tests, issue 171 guards, the strict component index against main and the phase base and manual staged checks. Reproduce the identical Ruff baseline. Rerun on any change to inputs, configuration or code. Require discriminating negative controls, independent GLM-5.4 diff review within 900 seconds and a separate refactoring decision. No historical replay.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [200, 1000], "tests": [180, 800], "fixtures": [0, 180], "generated": [0, 180]}
