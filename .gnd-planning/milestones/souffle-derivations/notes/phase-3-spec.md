# Phase 3 · Repair souffle close findings

This supplemental phase follows the [approved plan](souffle-derivations-plan.md), the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) and all earlier phase records. Keep the previously approved plan and its exact version, refusal, deadline and coverage requirements. Preserve [the independent findings](reviews/close-r5/FINDINGS.md). Supersede historical results only with evidence on new bytes. No publication, integration, certification or closure of #443.

## Cases and independent answers

For each aggregate clause, derive the distinct head bound from that clause's non-count roles. Sum the alternatives conservatively before joining. Two 500-group inputs over 2 through 501 with swapped count positions yield 1,000 distinct rows and 500,000 potential pairs with a 500-row input. Refuse above 100,000 before launching. Also accept small independent recursive closures beside aggregates. Keep the verified native ceilings.

Enforce a single monotonic five-second request deadline. Include startup, compilation, validation and decoding. Use a controlled clock at 4999 and 5000 ms. The parent must own cleanup, bound child lifetime and reap the entire worker group on a hang without disturbing unrelated processes. Keep one second of cleanup separate. Preserve unrelated backends. Soufflé owns changes to the common one-shot supervisor and cannot edit the DuckDB persistent session. Verify constraint scope and clause identity against legal mutations. Add bridge checks for signed endpoints and overflow and the two-sample three-proof count. Pin executable bytes before and after measurement and report real process, startup and memory attribution or explicit gaps.

## Disposition checklist

Reproduce before repair. Retain the red and green commands. Document any unconfirmed finding or remaining prerequisite. No changes to shared admission without integrated verification.

- F1 Derive aggregate cardinality per clause and propagate conservative counts to dependent joins without inflating unrelated recursive domains.
- F2 Enforce an outer monotonic deadline, bound native time by the remainder and test parent-owned cleanup after forced termination.
- F3 Bind the version and executable hash before and after each complete measurement run.
- F4 Test selected and cross-boundary constraints against the full applicability contract.
- F5 Exercise legal edits beyond membership and reject inconsistent source snapshots uniformly.
- F6 Demonstrate signed endpoint and one-over behavior and the required three-proof aggregate.
- F7 Report per-case startup, process and peak memory metrics with clear denominators.
- F8 Record the actual scale-specific measurement driver invocations.
- F9 Map the changed phase one files to the close checks on the current candidate.
- F10 Bind the repaired fixture and distinguish subsequent test reruns from unchanged production measurement sources.
- F11 Cite the intake exception and baseline in the final decision.

## Verification

Run the frozen commands on the candidate. Require zero unexpected skips, mismatches or new findings. Also run affected tests, issue 171 guards, strict component checks against main and the phase base, changed consumer and layer checks. Apply the exact historical Ruff exception only. Preserve prior measurements and report benchmark eligibility and failures. Pending independent diff review prevents phase completion. A later close requires four valid reviews on the then-current evidence.

    uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
