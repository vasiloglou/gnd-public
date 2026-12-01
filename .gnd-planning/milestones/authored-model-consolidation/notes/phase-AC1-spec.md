# AC1 — YAML sample locators at consolidation intake

Owner-approved (o), 2026-11-30. The [owner gate](../001-plan-gate.md) records the approved prose and decisions AC1-D1 and AC1-D2.

## Provenance

Draft derived from [milestone sections 2, 4 and 9](authored-model-consolidation-plan.md), issue #378 and the CLI reproduction at ec8bf7bc. No independent review has run on this draft.

## Obligations

| Source | Obligation | Discharge |
|---|---|---|
| #378 and milestone AC1 | Accept validated YAML integer coordinates through the normal intake path | T1 and T2 |
| Unattended provenance validation and load_bundle | Preserve locator type, bounds and span ownership | T2 and T3 |
| Cross-model and work-limit closes | Preserve JSON evidence, subject binding, refusal and bounded discovery | T1 and existing candidate suite |
| Plan sections 5 and 8 | Update reader guidance and provide inspectable test evidence | Reference edit and phase record |

## Standing rules

Use the parsed row value in load_bundle. The test supplies legal YAML through the round-trip reader. Keep explicit bool rejection, check bounds against the owning fact, and retain each cited span. Preserve the caller's primitive resolver and use existing model/index reads. There is no new runtime module, wire field, family dispatch or allowance. The candidate regression tests exercise the public entry point.

## Goal

On the issue fixture, gnd validate and gnd consolidate candidates A B --inventory both exit 0. Malformed or out-of-range coordinates still fail input validation or inventory with exit 3.

## Design

| Capability | Search and existing home | Decision |
|---|---|---|
| Read zero-based row coordinates | Component searches for sample locator and load_bundle, then direct lookup in gnd.evolve.consolidation_inputs and gnd.model._unattended | Adapt the existing load_bundle(paths, envelope=None) check. Follow the validator's integer-subclass and boolean treatment. |
| Compare occurrence evidence | Existing inventory response and tests/test_consolidation_candidates.py | Reuse the emitted occurrence table and public CLI. |

A sample entry has the shape `{"row":0,"span":{…}}`. Check mapping structure, integer value excluding bool, span structure, then existing bounds against the source samples. For unattended models, preserve the validator’s single-span-per-sample rule. Row numbers index the owning fact’s sample population across all cited documents. Audit other exact-int checks reached by YAML model values. Record input origins before changing another check. JSON-only version and approval fields keep their existing contracts. Document the accepted row shape in the cross-model input reference.

## Decisions

| ID | Proposed ruling for owner | Consequence |
|---|---|---|
| AC1-D1 | Match the model reader's integer semantics for source coordinates only | Valid parser-produced integers proceed. Coercing strings, floats or booleans would accept invalid locators. |
| AC1-D2 | Compare semantic inventory evidence by local source coordinate | Byte-bound root aliases may differ across serializations. Comparing raw output hashes would test another contract. |

## Tests

Use tests/test_consolidation_candidates.py. Run with uv run pytest -q tests/test_consolidation_candidates.py and retain the summary and first failing reproduction.

- T1. Validate YAML with its document, then inventory two YAML roots, their JSON equivalents and a mixed pair. Expect exit 0, complete inventories and identical per-source local fact, row and span values after root identity normalization.
- T2. Use two roots, one asserted fact and two sample rows per root, each row with its own valid citation. Cite different documents for the two rows in A. Expect four occurrences for these facts and exit 0. Map each actual origin digest to its fixture root, then compare the multiset of (root, local fact, row, span_index, document_sha256, start, end, excerpt_sha256). Each span_index is zero. Verify the digest-to-root map separately for each encoding.
- T3. Independently try missing row, true, false, quoted zero, fractional row, negative integer, index equal to row count malformed span and repeated citation for the same unattended row. Expect exit 3 and no partial or successful inventory and no ledger or destination side effect. Record whether rejection occurs at model validation or bundle intake.

## Phase boundary

Publication constraints, derived declarations, and model-wide parser changes belong outside AC1.

## Size

Estimated 2–12 production lines, 45–100 test lines and one reference paragraph. Record actual diff size at phase close.

## Approval instrument

The owner gates this prose spec and decisions AC1-D1 and AC1-D2 after the milestone plan gate. The phase record will cite the approved revision.

## Implementation findings

On the approved baseline all three encoding combinations in the two-document fixture returned exit 3 for a valid row. After correcting bundle intake alone, inventory listed the occurrences, but the qualified-reading evidence counted only one of the two documents. The nomination reader separately applied exact Python type checks to the row and span offsets. The single-model decision driver also refused the same parsed row while checking citation transfer in a reviewed merge. Each failure was exercised before correcting its reader. The three readers now reuse the model validator’s integer predicate. Wire versions, approval indices and journal counters come from JSON controls and retain their exact-type contracts.

The original issue fixture now yields exit 0 and both row-zero citations in YAML and JSON. The public candidate suite passes all 32 cases. The combined candidate, cross-model, publication, nomination, widening and single-model suites pass all 203 tests. The reviewed merge control verifies both original citations after row renumbering. The malformed unattended fixtures exit 3 during source validation and produce no inventory or files.

Refactoring review found an existing integer predicate in the model validator and reused it at every affected source locator read. No new runtime modules or public schema changes were needed. The component index strict check against ec8bf7bc and Ruff on the changed runtime and regression tests both exit 0.

The ordinary phase guards reported `1 failed, 879 passed, 2 deselected in 133.77s (0:02:13)`. The sole failure, test_reference_closure_and_declared_bootstrap, also fails on unmodified ec8bf7bc because the archived source-to-theory closure-results.md resolves 001-plan-gate.md from the wrong directory. Both of this milestone’s retained plan digests and their original link bases are registered in the existing guard inventory. The [independent diff review](reviews/phase-AC1-r1/review.md) and [findings ledger](reviews/phase-AC1-r1/FINDINGS.md) record the subsequent owner-selected Opus review.
