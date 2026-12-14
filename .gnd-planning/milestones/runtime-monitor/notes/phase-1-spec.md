# Phase 1 · Enforce a call lifecycle

Awaiting owner review · draft r1 · auto=false. Requires [trace-audit](../../trace-audit/notes/trace-audit-plan.md) replay semantics and [trace-tool-integration](../../trace-tool-integration/notes/trace-tool-integration-plan.md) test vectors.

## 2. Provenance

[Plan r1](runtime-monitor-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Enforce a call lifecycle | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Exercise a deterministic fake tool with a dispatch counter, failure injection and recorded receipts. Separate proposal, dispatch, result and completion findings.

## 6. Design and evidence

Adapt cli.api in src/gnd/api.py and semantics.transitions in src/gnd/transition.py. Compare full replay with optional receipt reuse. See transition-check-performance/006-milestone-close.md and incremental-evaluation/012-milestone-close.md under milestones. Neither establishes live latency.

Apply [the proposed contract](runtime-monitor-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Default to withholding permission on unresolved mandatory checks. Never claim rollback after an external effect. No performance target until measured.

Use two harnesses sharing a fake effect counter. Submit identical previews, race dispatch, then attempt reuse with altered arguments and a changed trace. Persist the committed history and a separate record of denied attempts. Restart between dispatch and result delivery. An uncertain write must remain unresolved across restart and must never trigger a blind retry.

Exercise success, confirmed failure before effect, unknown effect and a completed call with an invalid result. For each capture pre-state identity, counter delta, committed prefix, resulting verdict and permitted next action. Replay from the original pre-state without invoking the tool.

## 7. Decision

Which result-dependent calls may run under explicit post-execution audit? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Observe zero dispatches for denied, stale, duplicated, altered or mandatory indeterminate requests. Race two consumers of one authorization and observe exactly one call. Match offline replay for every committed prefix.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_public_api.py tests/test_public_transition_api_guards.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Production proxy deployment, parallel scheduling and claims of safety for arbitrary executors. Later work on run the tool integration contract stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
