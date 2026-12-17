# Phase 7 · Output budgets and type admission

Apply the [plan](duckdb-derivations-plan.md), [prior controls](phase-6-spec.md), [series gates](../../prepared-derivations/README.md#gates-for-every-phase) and [ninth review](reviews/close-r9/FINDINGS.md). The owner amended C3 on December 17. This milestone qualifies the private experiment only. Public registration and integrated parity are deferred to #443. Keep the registry disabled and #443 open. Preserve the distinction between the engine setting and measured process memory.

## F1 · Return budgets

Separate requested heads from dependency work and preserve request order. Charge every intermediate proof under the existing limit while transferring only requested, deliverable rows. Never send overflow prefixes. Distinguish empty success, unavailable and output-limit. Preserve validated payloads, canonical values, disclosure, genuine return caps, cumulative caller limits, five-second deadline and reuse. Exercise both one-row reproductions at both limits, mixed requested intermediates, aggregate, recursion, zero, exact and one-over limits and malformed reply controls. Retain the direct private legacy contract where applicable.

## F2 and F3 · Admission

Conservatively preflight projections, grouping and operations against actual roles and bindings. Reject unsupported aggregate operands and post-filters without regard to input size, including empty inputs. Convert malformed private role maps into controlled refusals before SQL. Keep admitted exact domains and valid comparisons, order and failures. Add adversarial variants and supported controls.

Keep edits to DuckDB private modules, tests and reference, plus minimal shared request and response plumbing required because Plan currently carries the whole closure alone. Preserve other engines and interfaces. Serialize shared edits with #443 integration and rerun checks there. Keep 1.5.5 and both workload denominators.

## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
