# Phase 1 · Compare expanded and summarized walks

Awaiting owner review · draft r1 · auto=false. Research after [runtime-monitor](../../runtime-monitor/notes/runtime-monitor-plan.md) demonstrates a repeated workflow or branching need. Symbolic work also needs finite input domains and faithful tool contracts.

## 2. Provenance

[Plan r1](bounded-workflow-verification-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Compare expanded and summarized walks | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Define the observation boundary and independently enumerate tiny examples. Include identical final states with different internal violations.

## 6. Design and evidence

Reuse semantics.transitions and examples.plan_apps as the concrete oracle. Inspect discover.solver in src/gnd/discover/solver_completion.py for optional binding checks. Keep discovery independent of runtime evaluation.

Apply [the proposed contract](bounded-workflow-verification-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Cap states, paths, time and memory before exploration. Preserve the concrete evaluator as oracle. No solver dependency for normal checks.

Use an expanded workflow with a required check and an otherwise identical workflow that skips the check before an internal call. Give both the same final population. Include a second workflow that opens an obligation and returns before completing it. Preserve the caller's ability to discharge the obligation later.

Compare preconditions, intermediate failures, emitted evidence, remaining obligations, frame changes and terminal outcome. Record the smallest pair a proposed summary conflates. Reject summaries that lose a required distinction even when all final invariants hold.

## 7. Decision

What finite bounds and contract assumptions make a symbolic experiment useful? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Require agreement on state, findings, obligations and visible witnesses. If no faithful useful summary exists, retain expanded walks and report the limitation.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_transition_corpus.py tests/test_transition_report.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Unrestricted plans, production solver integration, Dafny adoption or all-input claims. Later work on enumerate finite branches stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
