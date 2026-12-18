# Phase 6 · Preflight before work

Apply the [plan](souffle-derivations-plan.md), [prior gates](phase-5-spec.md), [series controls](../../prepared-derivations/README.md#gates-for-every-phase) and [round nine](reviews/close-r9/FINDINGS.md). No changes to registration, exporter semantics, the supervisor, limits or #443.

## F1 · Support and private-plan identity

Prove structural filter eligibility before resource accounting on both projection paths. Reuse the renderer or its existing source of truth. Keep input and disclosure policy and verification intact. Preserve bounded Integer arithmetic and supported count shapes. Check label integrity against the actual clauses and recursion. Refuse private substitutions without exposing data. Verify the one-row and 9,000-row archive inputs, a different unsupported operand, forged tags, supported controls and legitimate resource failure. Preserve two denominators of 200 cases and all frozen digests and reason counts on the admitted benchmark corpus. Restrict changes to the Soufflé adapter, projection, needed shared eligibility helpers, tests and reference. The supervisor regenerates affected inventories and owns evidence.
## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
