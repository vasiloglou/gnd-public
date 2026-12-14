# Phase 1 · Design the controlled comparison

Awaiting owner review · draft r1 · auto=false. Independent experiment after [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md) and the session boundaries in [trace-tool-integration](../../trace-tool-integration/notes/trace-tool-integration-plan.md). Requires eligible failures and permission for any live evaluation.

## 2. Provenance

[Plan r1](trace-repair-feedback-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Design the controlled comparison | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Inventory eligible recordings and replay with a local adapter. Freeze task-level partitions, outcome definitions, prompt variants, retry and token ceilings, stopping rule and minimum useful gain before evaluation.

## 6. Design and evidence

Reuse exp.session_runtime, exp.session_evidence and exp.session_replay. src/gnd/exp/session_records.py already defines BestAttemptIdentity and RecurrencePair. tests/test_exp_session_rank.py and tests/test_exp_session_recurrence.py pin ties and recurrence.

Apply [the proposed contract](trace-repair-feedback-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Use synthetic data for development. Treat six historical examples as pilot cases only. Default live budget is zero.

Use the existing recurrence and best-attempt fixtures as controls. Vary candidate identity while preserving the failure signature, then vary the signature on the same candidate. Compare the stored recurrence outcome to the proposed escalation trigger. Never change the underlying ranking to make a hint appear effective.

Assign entire tasks to development or evaluation before treatment. Keep a run manifest with seed, model, stopping rule and budget by arm. Replay the same failure under open and closed disclosure. A hidden source value must appear in neither the remedy nor its rendered explanation.

## 7. Decision

What improvement, sample size and spend would justify enabling hints? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Show stable ranking on ties, unchanged closed bytes and redaction, correct recurrence on repeated failures and no leakage across task splits. Record missing data and stop if a powered comparison is infeasible.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Changing acceptance, default disclosure, ranking semantics or automatically executing a partial plan. Later work on measure repair and report failure stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
