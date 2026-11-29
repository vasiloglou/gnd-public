# CW1 · Consolidation work limits

Approved under the November 28 scoped delegated ruling.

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

## Effective acceptance controls

D1 adopts 20,000,000 item charges and 1,000,000 unique compared pairs with explicit nonnegative overrides and distinct exit 19 for exhausted discovery. Each pair costs once across trigram buckets, and each bucket visit still incurs item work. The JSON complete flag, reason, observed work and groups already convey completion to structured consumers. The CLI preserves stdout JSON and adds a warning on stderr when incomplete. Stream ranked output to avoid a full second serialized copy. The initial traversal charges one item even for an empty model. Exact caps complete if the traversal has no remaining charge. Partial groups are sorted by the same score and ID rule as complete groups, and unseen groups can rank ahead.

Store the defaults with the candidate traversal, import them at the consolidation parser registration point, and allocate the exit in gnd.exits with the public CLI registry and disjointness checks. The decision loop carries cumulative charges across completed journal entries. It must stop before selecting a group on a partial result and return exit 19 only for item/pair discovery exhaustion. Test two successive decisions against the same cumulative budget and retry with a higher budget. Preserve the established completion, replay and decision-count outcomes.

The positive emitting calibration at 256 similarly named types returned 32,640 groups and 16,002,898 serialized bytes. The sparse and shared-prefix measurements justify a larger finite search. Dense outputs can grow substantially. The private reporter's pair count and complete peak memory remain unknown. The largest measured dense collision case still stops on the pair limit; explicit overrides remain available. Document the counters, ranking, exit, retry and cumulative budget in the CLI reference, --help and the packaged gnd-consolidate skill. Verify the original conforming fixture, true empty, missing/invalid model, negative caps, exact or one-short budgets, and incomplete searches both with and without groups.
