# CW1 · Consolidation work limits

Awaiting owner review.

## Provenance

The [plan](consolidation-work-limits-plan.md) and #349 describe the behavior at 28ff001d. This draft has received no review.

## Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Issue #349 | A caller can distinguish an incomplete search from a completed empty search. Budgets retain finite item and pair ceilings and explicit overrides. Help and the consolidation skill explain partial results and exits. | Public command cases below |
| Plan §§0,5,6,9 | Preserve caller and resource contracts | Comparison and failure controls |
| Plan §10 | Decide the exact boundary before edits | Record D1 against the approved bytes |

## Standing rules

Exercise the public reader over normal and malformed input. Bound work before iteration or parsing. Pin first refusal with two competing conditions. Keep one walk and one normative contract in the named source. Use the public fixtures to decide representation and resource questions.

## Goal

A caller can distinguish an incomplete search from a completed empty search. Budgets retain finite item and pair ceilings and explicit overrides. Help and the consolidation skill explain partial results and exits.

## Design and reuse

Keep `discover_candidates(model, *, max_items=…, max_pairs=…)` as the charged traversal. Measure a sparse model and a dense collision case before choosing defaults. Count work once and expose only bounds that can be computed inside the selected budget. Preserve stable group identities, evidence ordering and completed reports. Coordinate the CLI handler, parser defaults and decision loop. Source homes are `src/gnd/evolve/candidates.py`, `src/gnd/discover/service.py`, `src/gnd/commands/discover.py` and `src/gnd/evolve/consolidation.py`. Component searches for “consolidation” and “candidate groups” lead to the existing discovery service and the CG2 reader.

## Decisions

D1 (open). Prefer a documented distinct partial exit band compatible with repository exit conventions. Decide at the gate whether existing scripts require a warning-only transition. Select finite defaults using the calibration and retain user-supplied caps. Report estimated remaining work only if its cost and accuracy are defensible.

## Tests

Run `uv run pytest -q tests/test_consolidation_candidates.py tests/test_consolidation_loop.py --tb=short`. Require item-only and pair-only exhaustion at zero and one short, complete at the measured exact budget, partial with zero and several groups, true empty, bad model and negative limits. Compare public stdout/stderr/exit with structured API reports. Verify README examples and help print actual defaults. Record synthetic calibration separately from the unavailable reporter corpus.

## Outside this phase

Candidate quality evaluation, changing the merge decision protocol, and a claim about the unavailable 200-document input.

## Size

Estimate 35–90 runtime lines and 50–100 test lines plus CLI documentation.

## Approval instrument

Gate this prose against the fixture outcomes and record the decision and digest before implementation.
