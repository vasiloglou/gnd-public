# Phase 5 · Complete work bounds and supervised cleanup

Retain the [plan](souffle-derivations-plan.md), [prior verification](phase-4-spec.md), [series gates](../../prepared-derivations/README.md#gates-for-every-phase) and private scope. The [seventh review](reviews/close-r7/FINDINGS.md) did not reach quorum. The two individual findings warrant repair on their own evidence.

## F1 · Clause identity

Before calculating work or rendering either a whole or a projected bundle, prove every selected source head has its complete normalized clauses exactly once, with original indices, group ownership and semantics. Reuse the shared representation and normalization. Refuse omitted, duplicated, substituted and misindexed clauses, including mismatched typed literals, without starting native execution. Reproduce the two directed edges and their reverse where the old private plan reported a bound of two and emitted four tuples. Retain valid alternate clauses and recursion. Preserve input ceilings, original verification, disclosure and refusal precedence. Keep public plan construction unchanged.

## F2 · Cleanup order

Wait for the supervised group to disappear before private directory cleanup within the original monotonic one-second allowance. Retain the separate five-second request deadline. Exercise a SIGTERM-resistant descendant that signals readiness before the leader exits without a frame. Test group disappearance, the bounded failure path, preservation of the original refusal, an unrelated process, timeout and ordinary success. A visible PID alone does not prove execution. Preserve the ungrouped path for other backends and coordinate shared supervisor integration separately.

Limit edits to the Soufflé adapter and projection, grouped supervisor path, focused tests and reference. The supervisor owns inventories and measurement. Keep the 64-bit 2.5 executable, full denominators and timing subsets. No registration or publication. Leave #443 open.

## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
