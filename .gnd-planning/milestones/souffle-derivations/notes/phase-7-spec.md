# Phase 7 · Bound typed admission before work refusal

Apply the [plan](souffle-derivations-plan.md), [prior gate](phase-6-spec.md), [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) and [round ten ledger](reviews/close-r10/FINDINGS.md). Preserve private registration and do not close #443.

## F1–F3 · Proof and refusal

Use validated source declarations and the renderer's existing eligibility and range analysis. Before conflicting join and compile work refusal, reject unsupported filter types, out-of-range Integer intermediate operations, fractional Number cells and retained unsupported guarded constraints inside the verified input envelope. Reuse support checking and renderer proofs without running native work or accepting an unproved result. Maintain bounded input and proof-work limits. Exercise negative signed-minimum, positive signed-maximum, add/sub/abs/neg and data-dependent intermediate overflow, valid boundary controls, fractional Number and guarded disjunction at one and 9,000 archive rows. Preserve unsupported-feature versus resource-limit and genuine over-budget supported work.

Before the shared compile budget, make selected primitive and filter eligibility available for the Soufflé adapter through a narrow optional plan capability seam. Retain other backend behavior. Use source role identity and explicit primitive resolution for every selected relation and head, including empty base rows. Reject malformed private role tuples in a controlled way. Test over-1,024-clause String comparisons, supported compile-limit controls, empty forged role maps and positive validated controls. Avoid changes to public registration or shared supervisor. Coordinate any shared dispatch changes under #443.

## Verification

Run the existing frozen commands, focused affected selection, issue 171 guards, independent native and measurement tests, layer and policy checks and strict component checks. Retain the identical Ruff baseline only. Keep all 200 cases at each scale, the pinned 64-bit Soufflé 2.5 executable and fixed timing set. Verify frozen inputs and outcomes. Observe process-tree memory and count at both scales with the external sampler, label observed maxima, separate cumulative counters and limitations, and annotate timing conditions. Supervisor owns inventories and evidence. One independent repair review and four valid opinions from a full close panel are required.
    uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
