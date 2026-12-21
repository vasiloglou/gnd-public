# Row-moving restructuring • [#465](https://github.com/vasiloglou/gnd-public/issues/465)

## Design pass against 8547e96e

Extend the existing `evolve.consolidation` restructuring builder. It owns the transformation from a reviewed decision to typed evolution operations. The existing model loader, sample checker, blast radius, journal and run reader remain responsible for validation, publication, recovery and accounting. No new writer or run format.

**Identity.** The reviewer binds a zero-based row within a named source fact at the reviewed model digest to an explicit event key. Every populated removed or rewired fact must have one mapping and every row one assignment. Never join by position, value or citation order. A repeated participant can have distinct events. An empty mapping leaves the old row-free contract and decision identity intact.

**Conservation.** Partition source roles between those retained by a rewire and those projected into added facts. The displaced role must survive in a projection. For a removal every role must survive. Validate player types, role coverage and target ownership before moving data. Each projection supplies all non-event roles of a new fact. Coalesce repeated evidence for the same event and target only on agreement of typed values. A disagreement requires the reviewer to correct the mapping. Rewires keep their row order and citations. Carry redaction to new facts.

**Evidence.** Unattended validation requires one binding per output row. Bind by source row index. For a shared projected row retain all contributing citations on its fact, keep a single primary row binding and record the source-to-output row correspondence in the review and journal. The original source facts including sample bindings remain in the evolution operations.

**Acceptance.** Commit the explicit mapping to proposal identity even when two assignments produce identical candidate bytes. Validate the composed candidate, affected constraints and existing re-key obligations before saving a pending decision. Recover from the stored preview. Keep older decision payloads byte-compatible when no mapping was supplied.

## Regression matrix

| Boundary | Case | Expected result |
| --- | --- | --- |
| End to end | Two Acme offerings, reversed amount order, removed and rewired facts | O1 pairs 10 with 1, O2 pairs 30 with 2, correct dates and two Acme links |
| Citation identity | Scrambled source bindings, shared owner from several facts | Correct source spans on each output and all evidence recoverable |
| Coverage | Missing, repeated, out-of-range or unknown source, bad key | Exit 3 before publication and unchanged files |
| Projection | Lost role, wrong player, unknown destination, contradictory shared link | Refuse without staging a decision |
| Rules and ownership | Proposed, confirmed, dependent, imported and redacted declarations | Report dropped proposals, validate retained rules, protect ownership and redaction |
| Approval | Dry run, stale input, changed assignment, unaccepted preview | Inspectable read-only preview, exact acceptance only |
| Recovery | Interrupt before and after model publication, retry completed decision | One change, no row duplication |
| Run | Status, checkpoint, readiness, next document | Family consolidated, no reconciliation, further growth usable |
| Compatibility | Existing unpopulated restructures, populated re-key, old journal ids | Existing behavior retained |

## Verification on beast-3

The baseline grew both documents and rejected the new decision field. The implemented driver completed the same example through CLI preview, apply and an idempotent retry. In the end-to-end test a separate review confirms the proposed uniqueness of proceeds, records the reviewed gaps and passes the date-and-amount need before the next growth round.

The affected selector plus run, discovery, population, packaging, layer and query checks passed across 21 modules (1,023 tests). After strengthening the readiness assertion and adding a rewire-only case with a pinned include, the final issue suite passed all 40 cases. The suites overlap. Ruff and strict component checks passed.

Run the focused matrix with `uv run --frozen python -m pytest -q tests/test_restructure_rows.py tests/test_oq3c_restructure.py tests/test_consolidation_rekey.py tests/test_rekey_transitions.py` in the isolated beast-3 environment.
