# MQ1 · Reconcile the query inventory and pin raw lookups

The delegated November 28 gate covers this spec with the model-query plan amendment.

## Provenance

Draft of 2026-11-28 against main `28ff001d`, from [the plan, §§0–10](model-query-migration-plan.md). The [F3 record](../../refactoring-followups/005-phase-F3.md) and live policy distinguish exact expressions from their occurrence counts. No independent review has run on this spec.

## Obligations

| Source | Requirement | Discharge |
|---|---|---|
| Plan §§4,9, F3 | Enumerate every current exemption and multiplicity | Exact scan plus representation-class tally. |
| #305 and plan §§0,6 | Preserve strict/optional reads, diamond closure, annotations | Raw caller controls and existing explicit completeness case. |
| Plan §§5,7,10 | Select safe query consumers while preserving public names and layer direction | D1 and a per-row decision sheet. |

## Standing rules

Totality follows each raw caller’s admitted input and exception contract. The finite test inventory uses the existing AST walk, with no new runtime path. Pin missing-key refusal order, visit all policy rows once, and keep the effective policy as the sole exemption authority. Measure behavioral equivalence on discriminating inputs.

## Goal

Reconcile all live rows and occurrences with `assert_policy` and produce caller pins that would catch a changed selector. The focused suites exit 0.

## Design and reuse

| Capability | Index search terms and source checked | Decision |
|---|---|---|
| Snapshot or pure query | model snapshot / model queries. See model.query_index | Reuse ModelIndex and model_queries where their semantics match. |
| Inventory and controls | Source search for effective_policy and two_parent_closure | Reuse the exact scanner and committed RF6 regression. |

In `tests/test_rf6_query_policy.py`, use `effective_policy()`, `reads(sources())` and `assert_policy(found, policy)`. Record path, owner, expression, count, reason, representation and proposed disposition per row. Check 287/351 against the execution revision and explain drift. Start with `render_model_verbalization` and its helper reads in `src/gnd/model_verbalization.py`. Exercise ordered multiple roles, missing versus empty roles, and strict `declaration['fact_types']` versus optional `.get`. Where the public loader excludes a shape, test at its actual helper boundary and record reachability. Preserve caller output or exception including the observable order.

## Owner decisions

1. **D1 (open).** Keep snapshot, raw and IR groups distinct. Classifying by expression spelling alone can change ordering and missing-field semantics.
2. **D2 (open).** Keep unresolved rows individually visible until a matching query contract is demonstrated.

## Tests

Run `uv run pytest -q tests/test_rf6_query_policy.py tests/test_rf6_index.py tests/test_v62_phase6_verbalization.py --tb=short` expecting exit 0. Existing controls reject a missing/stale row and an extra occurrence. Exercise `test_two_parent_closure_with_committed_annotations`. Add a caller comparison whose expected text or error changes if roles are reordered or strict lookup becomes optional.

## Outside this phase

Routing implementation and exemption removal belong to MQ2.

## Size estimate

0 runtime lines, roughly 35–75 test lines plus one classified inventory.

## Approval instrument

The owner gates this prose and its listed controls before execution. Record the decision against the spec digest.

## Measured gates

Replay the literal policy and the distinct dynamic inventory with their damage tests. Retain all source positions, including repeated expressions in the same owner. Observe role order, duplicate reference IDs and strict missing fields through the public verbalization entry. Compare omitted, null and empty roles at the actual helper boundary. Pin that the two-parent closure includes both declared parents and their shared ancestry while committed annotations participate in the new snapshot digest.
