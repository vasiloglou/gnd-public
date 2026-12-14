# Phase 1 · Record and replay observations

Awaiting owner review · draft r1 · auto=false. Requires [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md) gap evidence and [trace-tool-integration](../../trace-tool-integration/notes/trace-tool-integration-plan.md) compatibility contract.

## 2. Provenance

[Plan r1](trace-audit-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Record and replay observations | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Specify the versioned walk reader and result projections. Reuse existing parser and transition ordering. Report an offending event without leaking its payload.

## 6. Design and evidence

Adapt semantics.transitions and check.constraint_families in src/gnd/transition.py and src/gnd/constraint_families.py. Keep existing report readers in src/gnd/report.py compatible.

Apply [the proposed contract](trace-audit-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Bound work on repeated keys and long histories. Compare indexed results with simple exhaustive evaluation on small generated histories.

Specify the envelope version and allowed fields before adding a reader. Use the ordered position for sequence and the call ID for identity. Treat unknown future versions as explicit refusals. Preserve the old steps document as a first-class input. Compare normalized reports with the legacy baseline including failure location and post-state.

For a typed boolean projection try true, false, absent, explicit null and a string spelling of false. Apply the declared type and nullability. Also test two invocations of the same operation with distinct IDs and identical results. Both must survive replay as separate observations.

## 7. Decision

Which mutations invalidate each kind of evidence and which read discharges a repeated write? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Replay legacy fixtures unchanged. Reject duplicate IDs, unknown result fields and inconsistent status. Distinguish a missing value from false and an empty collection.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_public_transition_trace.py tests/test_transition_report.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Live execution, arbitrary temporal formulas and causal inference from equality. Later work on evaluate history and completion stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
