# Phase 6 · Prove recursive and Integer work bounds

Retain the [amended plan](pyrel-derivations-plan.md), [phase 5 measurements](../evidence/phase-5/repair/results.md) and [series protocol](../../prepared-derivations/README.md#gates-for-every-phase). Address the [sixth panel](reviews/close-r6/FINDINGS.md) using the [reproductions](reviews/close-r6/follow-up.md).

## F1 · Asserted edges

Require a proven asserted base edge for the supported recursive shape. Reject derived and semiderived input before native evaluation, including private inconsistent plans where provenance cannot be proved. Membership in the base map alone is insufficient. Exercise direct and alternate linear orders, renaming, empty, singleton, cycle, asserted and derived copies, overlapping contributions and a chain whose conservative work exceeds 100,000. Preserve complete supported typed results, cell limits and repeated request behavior.

## F4 · Empty interval intersections

Ensure a disjoint Integer join never feeds inverted ranges into signed arithmetic or aggregate proofs. Prove the result empty or refuse conservatively. Test disjoint inputs at both signed endpoints, repeated variables, valid touching intervals, aggregates and genuine overflow. Retain all existing tests. Do not enable new feature classes.

## Scope

The private adapter, focused tests and reference may change. Do not modify shared dispatch, the tutorial environment, emitter, deadlines or resource limits. The supervisor owns inventory regeneration and verification. Recheck both runtime pins, keep all 200 questions per scale, name omissions from the fixed 20 and retain the first and subsequent five and three paired timings on the dedicated interpreter. State when the installation compatibility probe ran and limit fast-path observations to the measured format. Preserve every miss.

## Verification

Run the frozen commands on the candidate. Require zero unexpected skips, mismatches or new findings. Also run affected tests, issue 171 guards, strict component checks against main and the phase base, changed consumer and layer checks. Apply the exact historical Ruff exception only. Preserve prior measurements and report benchmark eligibility and failures. Pending independent diff review prevents phase completion. A later close requires four valid reviews on the then-current evidence.

    uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
