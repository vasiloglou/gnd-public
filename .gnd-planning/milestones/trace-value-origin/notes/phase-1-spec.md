# Phase 1 · Establish feasibility

Awaiting owner review · draft r1 · auto=false. Conditional on [runtime-monitor](../../runtime-monitor/notes/runtime-monitor-plan.md), a policy requiring actual origin and a harness able to attest it.

## 2. Provenance

[Plan r1](trace-value-origin-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Establish feasibility | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Document a real source clause and a trusted capture path in notes/origin-study.md. Run the equal-amount cases without altering the kernel.

## 6. Design and evidence

Reuse exp.session_evidence in src/gnd/exp/session_records.py and semantics.transitions for identity and replay. A literal scalar conveys no origin.

Apply [the proposed contract](trace-value-origin-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Treat self-reported lineage as untrusted. Keep secret values out of public evidence.

Capture A.amount and B.amount with equal values, distinct call IDs and independent source references. Hold the downstream refund scalar fixed and vary only the reference. Repeat with two versions of A and a reference from another session. Compare the information available to the adapter with the information available in plain logs.

Require an explicit provenance clause, a trusted emitter, a binding between the actual argument and the reference and an account of who can forge it. If this cannot be demonstrated, describe the strongest supported relational claim and stop before adding trace syntax.

## 7. Decision

Who may attest direct copies, and which transformations stay unsupported? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Show two indistinguishable scalar histories requiring different answers and independently verifiable origin evidence. If either is absent, record a stop recommendation and return for disposition.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_exp_session_evidence_compat.py tests/test_public_transition_trace.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Generic taint analysis, reconstruction of model reasoning and attribution from equality. Later work on check direct references stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
