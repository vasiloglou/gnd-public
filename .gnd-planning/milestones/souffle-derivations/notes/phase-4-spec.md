# Phase 4 · Round six repairs

Use the [effective plan](souffle-derivations-plan.md), [previous requirements](phase-3-spec.md) and [series gates](../../prepared-derivations/README.md#gates-for-every-phase). Keep #443 open. No registration or publication.

## Failed workers and projection safety

Continue the unfinished third phase without declaring it complete. Its checks remain mandatory. Resolve [the two independent findings](reviews/phase-3-r1/FINDINGS.md) and the [sixth round](reviews/close-r6/FINDINGS.md). Reproduce a supervised adapter exiting with code 7 before its first frame. On macOS this must return execution-failure instead of PermissionError. Reap the leader without abandoning grandchildren. Prove cleanup of partial, stalled and normal workers within the original deadline and separate one-second allowance, without disturbing an unrelated process or concealing a live group.

Align executable admission, including harmless whitespace, rejection of wrong version or bit width, and identity pinning. Investigate three additional blocking claims with valid inputs. Test count helper and same-component recursion bounds, row, cell and byte overflow with a small surviving result, closure over objects and unselected population data. Reject any transformation that loses selected constraints or cross-boundary obligations. Demonstrate unsupported-feature precedence over resource-limit where the shared contract demands it. Preserve legitimate recursion, aggregate and isolation behavior. Reproduce before changing any rule. Record any counterevidence.

Limit production changes to the private bridge, its projection and exporter runtime, the shared one-shot process supervisor for Soufflé, focused tests, driver and docs. Do not change the persistent DuckDB session or PyRel path. Label projected workloads, direct process and memory observations and omissions. Do not infer a tree peak or acceleration from unsupported cases. Earlier phase and review records remain historical.

## Verification

Run the following frozen checks, affected tests, issue 171 guards, impacted consumers and strict components and layer tests on the candidate. Preserve the identical Ruff output only. Keep all 200 cases on both scales with the original timing subset, versions and limits. Preserve red and green outcomes. Any new failure, missing mandatory case or unverified change blocks completion. A distinct independent repair review and four valid reviews on the eventual close candidate are outstanding.

    uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
