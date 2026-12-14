# Phase 1 · Map existing tools

Awaiting owner review · draft r1 · auto=false. Begin the inventory immediately. Phase 2 needs the labelled cases from [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md).

## 2. Provenance

[Plan r1](trace-tool-integration-plan.md), sections 0–10, dated December 13, 2026. Source baseline c8223fcb. No plan or spec review has run. No prior phase in this milestone.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§1–2 and §4 C1 | Map existing tools | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Compatibility, scope and risk | §§4, 6 and 9 |
| Plan §§8–10 | Evidence and unresolved decision | §§7–8 and 11 |

## 4. Standing rules applied

Handle absent or malformed observations explicitly. Bound repeated work separately from input size. Validate structure, identity and applicability before merits, preserving existing refusal order. Cover every supported kind through one reader. Keep normative behavior in the plan contract. Compare competing representations on the same labelled inputs. Record only redacted evidence.

## 5. Goal

Trace the existing expense fixture through CLI and Python. Inspect every boundary above. Publish notes/tool-compatibility.md with file and symbol evidence and current output samples.

## 6. Design and evidence

Reuse cli.api and cli.checking_command for public checks, model.verbalization for explanations, exp.session_replay for evidence reconstruction and cli.export_command for capability checks. Inspect src/gnd/api.py and src/gnd/exp/session_replay.py before assigning changes.

Apply [the proposed contract](trace-tool-integration-plan.md#2-proposed-contract) to the phase 1 boundary. Produce a case ledger with stable IDs, input references, independently expected results, observed results and disposition. Preserve counterexamples and separately identify unsupported paths. Prevent silent loss of rules on export. Keep the contract executable without network access and separate projected outcomes from observed ones.

Start at tests/fixtures/public-transition-trace/expense with the argument shapes in tests/test_public_transition_trace.py. Save normalized CLI and Python observations with versions and error locations. Repeat with a malformed binding. Record differences in transport separately from differences in rule outcomes. Inspect the local adapter in tests/test_exp_session_e2e.py for session replay.

For each consumer identify who reads the model, who supplies the result, who can dispatch and who persists evidence. Show the path from a source span to a finding and back. Mark gaps where an operation ID or witness is lost. List changes needed for installed skills and old reports separately. Return the support matrix and a diagram with implementation owners for phase 2.

## 7. Decision

Which consumers must support the first release and which may refuse trace rules explicitly? Preserve competing interpretations as separate cases pending a ruling. Do not infer a default from benchmark results.

## 8. Tests and acceptance

Give each row a named owner, version, consumer, negative case and compatibility decision. Mark unavailable functionality explicitly. No row may imply support from a shared parser alone.

Regression selection for the existing consumers is `uv run python -m pytest -q tests/test_public_transition_trace.py tests/test_exp_session_e2e.py`. Add focused cases for C1, including an input absent from the source examples. Record any unavailable measurement and its effect on readiness. Run affected checks and review the evidence for sensitive fields before recording the phase.

## 9. Out of scope

Implementing a proxy, requiring every backend to support traces or changing public formats during inventory. Later work on define migration and cross-tool checks stays in phase 2.

## 10. Size

One reviewable change covering C1 only. Use local fixtures, zero paid calls and no reserved evaluation split. Revisit scope before expanding into another consumer.

## 11. Approval instrument

The owner must rule separately on this spec after plan review and approval. Before execution bind the exact revision, driver, focused gates and slow cadence, and verify private token recording. No approval or implementation is recorded here.
