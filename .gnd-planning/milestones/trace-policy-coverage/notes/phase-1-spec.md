# Phase 1 · Inventory and independent labels

Awaiting owner review · draft r1 · auto=false. Ready for review. No predecessor.

## 2. Provenance

[Plan r1](trace-policy-coverage-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Inventory and independent labels | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Create notes/policy-map.md and a machine-readable case inventory. Freeze labels from the policy before running either checker. Record the second reader’s disagreements.

## 6. Design and evidence

Reuse semantics.transitions in src/gnd/transition.py and measure.coverage in src/gnd/coverage.py. The existing walk checks intermediate states. A coverage report cannot establish that a later operation used a particular observation.

Apply [the proposed contract](trace-policy-coverage-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Keep ambiguous labels out of accuracy denominators and report their count. Record a decision or retain both branches.

Key formula entries by domain and printed ordinal. Key policy entries by revision and span. Require explicit links for many-to-many mappings and reasons for unmatched entries. Mark the illustrative refund outside the 98. Distinguish an unobservable user intent from a missing result field. A second reader labels cases from text without the first reader's output. Retain both labels on disagreement.

| Change from an eligible cancellation | Expected finding |
|---|---|
| Prior successful check on the same unchanged itinerary | Witness present |
| Check belongs to another reservation or occurs later | Witness absent |
| Matching check recorded without its output | Outcome unresolved |
| A segment was flown | Cancellation disallowed, transfer obligation recorded |
| Cabin changed to qualify | Policy interpretation required |

## 7. Decision

Should cancellation eligibility use original or current cabin after an upgrade? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Reconcile 24 Airline, 33 Retail and 41 Toolathlon entries with the PDF. Every Airline clause has a disposition. Detect a duplicate ordinal and a missing span even when totals agree.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Grammar changes, live agents and benchmark claims. Later work on current gnd baseline stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
