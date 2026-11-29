# Consolidation work limits

The November 28 light plan panel covered the proposal at the digest recorded in the delegated gate.

A caller can distinguish an incomplete search from a completed empty search. Budgets retain finite item and pair ceilings and explicit overrides. Help and the consolidation skill explain partial results and exits.

## 0. Binding design rules

Parse structured reports with their readers, enforce resource budgets before additional work, and preserve visible refusal order. Apply the [project rules](../../../../.codex/skills/process-phase/references/project.md).

## 1. Scope, sources and authority

[Issue #349](https://github.com/vasiloglou/gnd-public/issues/349) and CG2's [phase record](../../cross-document-growth/005-phase-CG2.md) establish the predecessor contract. The ordinary CLI with the conforming unattended fixture consumes 189 items and four pairs and returns one group. At zero items the same call returns zero groups, exit 0 and empty stderr. The reporter measured 15,510,386 items on the 200-document model.

## 2. Proposed contract

A caller can distinguish an incomplete search from a completed empty search. Budgets retain finite item and pair ceilings and explicit overrides. Help and the consolidation skill explain partial results and exits.

## 3. Dependencies and homes

Keep `discover_candidates(model, *, max_items=…, max_pairs=…)` as the charged traversal. Measure a sparse model and a dense collision case before choosing defaults. Count work once and expose only bounds that can be computed inside the selected budget. Preserve stable group identities, evidence ordering and completed reports. Coordinate the CLI handler, parser defaults and decision loop. Source homes are `src/gnd/evolve/candidates.py`, `src/gnd/discover/service.py`, `src/gnd/commands/discover.py` and `src/gnd/evolve/consolidation.py`.

## 4. Phase and gates

| Phase | Source | Deliverable and acceptance |
|---|---|---|
| [CW1](phase-CW1-spec.md) | #349 and predecessor contract | Deliver the proposed public behavior and satisfy §9. |

## 5. Documentation and compatibility

Explain defaults, work counters, ranking of incomplete results and the partial exit status at the CLI and in the user skill.

## 6. Risks and controls

A fixture with zero groups can conceal both limit exhaustion and a legitimately empty search. Use a fixture with a known positive unlimited result and a separate empty control.

## 7. Outside scope

Candidate quality evaluation, changing the merge decision protocol, and a claim about the unavailable 200-document input.

## 8. Execution and review

Use the chosen light GND plan and close panel and one independent Claude Code phase review. Record the delegated gates, affected public checks, refactoring review and close evidence. Merge and releases have separate owner gates.

## 9. Verification and close

Run `uv run pytest -q tests/test_consolidation_candidates.py tests/test_consolidation_loop.py --tb=short`. Require item-only and pair-only exhaustion at zero and one short, complete at the measured exact budget, partial with zero and several groups, true empty, bad model and negative limits. Compare public stdout/stderr/exit with structured API reports. Verify README examples and help print actual defaults. Record synthetic calibration separately from the unavailable reporter corpus. Run the ordinary project guards and Ruff on changed code. At close bind the public example, test results and owner disposition.

## 10. Decisions

Prefer a documented distinct partial exit band compatible with repository exit conventions. Decide at the gate whether existing scripts require a warning-only transition. Select finite defaults using the calibration and retain user-supplied caps. Report estimated remaining work only if its cost and accuracy are defensible.

## Proposal for the selected light plan review

RI1 is accepted at 9473a9d1. Its release gate is independent of discovery. The [calibration](../evidence/CW1/calibration.jsonl) measured deterministic sparse and shared-prefix value types. With 1,729 sparse types, discovery completed at 414,993 items and 33,996 pairs. A 512-type shared-prefix case completed at 2,642,848 items and 130,816 pairs. With the same prefix and 1,729 types, a one-million-pair ceiling stopped the walk after 17,042,670 items. Try 20,000,000 items and 1,000,000 unique comparisons as finite defaults. Compare dense evidence emission separately before accepting the resource tradeoff. The reporter measured 15,510,386 items but did not report its pair count.

Allocate exit 19 for a discovery interrupted by either budget. Preserve the JSON fields and complete report bytes. Print the limiting counter and the fact that later groups may outrank those seen. The decision driver should refuse to select a group on incomplete discovery and expose the same exit at its command-line boundary. Keep completed, replayed and decision-count outcomes distinct. No second traversal or remaining-work estimate is needed. Verify exact caps, group multiplicity, output streams and refusals.

## Delegated decisions after plan review

D1 adopts 20,000,000 item charges and 1,000,000 unique compared pairs with explicit nonnegative overrides and distinct exit 19 for exhausted discovery. Each pair costs once across trigram buckets, and each bucket visit still incurs item work. The JSON complete flag, reason, observed work and groups already convey completion to structured consumers. The CLI preserves stdout JSON and adds a warning on stderr when incomplete. Stream ranked output to avoid a full second serialized copy. The initial traversal charges one item even for an empty model. Exact caps complete if the traversal has no remaining charge. Partial groups are sorted by the same score and ID rule as complete groups, and unseen groups can rank ahead.

Store the defaults with the candidate traversal, import them at the consolidation parser registration point, and allocate the exit in gnd.exits with the public CLI registry and disjointness checks. The decision loop carries cumulative charges across completed journal entries. It must stop before selecting a group on a partial result and return exit 19 only for item/pair discovery exhaustion. Test two successive decisions against the same cumulative budget and retry with a higher budget. Preserve the established completion, replay and decision-count outcomes.

The positive emitting calibration at 256 similarly named types returned 32,640 groups and 16,002,898 serialized bytes. The sparse and shared-prefix measurements justify a larger finite search. Dense outputs can grow substantially. The private reporter's pair count and complete peak memory remain unknown. The largest measured dense collision case still stops on the pair limit; explicit overrides remain available. Document the counters, ranking, exit, retry and cumulative budget in the CLI reference, --help and the packaged gnd-consolidate skill. Verify the original conforming fixture, true empty, missing/invalid model, negative caps, exact or one-short budgets, and incomplete searches both with and without groups.
