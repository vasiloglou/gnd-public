# Offline trace audit and completion obligations

Draft r1 · December 13, 2026 · [Milestone 21](https://github.com/vasiloglou/gnd-public/milestone/21) · [First phase](phase-1-spec.md). Plan review has not run. The owner requested planning only and has not selected the formal panel. Plan and spec rulings remain open.

Audit recorded results, matching earlier events, freshness and end obligations with three-valued findings. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Issue G1, G3 and G10. Paper §3 and Appendix A.5 distinguish a tentative step from a completed call. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

Record call identity, order, operation, typed arguments, completion, declared result fields and availability. A failed lookup supplies no positive evidence. Check the key and relevant version of an earlier witness. Invalidate that witness on a relevant mutation, preserving unrelated observations. Compare explicit state facts against a minimal temporal predicate before expanding syntax.

A complete history without a required witness fails. Missing data that can change the answer is indeterminate. Pending future work is lifecycle state until finish. Define normal completion, abort and budget exhaustion separately. Reject unclassified forms explicitly.

## 3. Dependencies and artifact homes

Requires [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md) gap evidence and [trace-tool-integration](../../trace-tool-integration/notes/trace-tool-integration-plan.md) compatibility contract.

Baseline at c8223fcb. Adapt semantics.transitions and check.constraint_families in src/gnd/transition.py and src/gnd/constraint_families.py. Keep existing report readers in src/gnd/report.py compatible. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Record and replay observations | Specify the versioned walk reader and result projections. Reuse existing parser and transition ordering. Report an offending event without leaking its payload. | C1 · Replay legacy fixtures unchanged. Reject duplicate IDs, unknown result fields and inconsistent status. Distinguish a missing value from false and an empty collection. |
| 2 · Evaluate history and completion | Implement only the measured history fragment. Add verbalization, family hooks and coverage. Exercise the compatibility vectors for CLI and Python. | C2 · Match independent labels for earlier, stale, wrong-key and absent evidence. A read of B cannot discharge a write to A. Cover repeated versions, interruption and repeated finish. Publish any unsupported rule forms. |

## 5. Documentation and compatibility

Phase 2 owns grammar, report schema, authoring examples and explicit backend limitations. Record user-visible changes in their canonical homes. Verify generated discovery links and packaged examples if touched. Keep the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026) current.

## 6. Risks and controls

Bound work on repeated keys and long histories. Compare indexed results with simple exhaustive evaluation on small generated histories. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Live execution, arbitrary temporal formulas and causal inference from equality.

## 8. Execution and approval

Keep auto=false. Use the maintained four-reviewer plan and close bar when selected. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_public_transition_trace.py tests/test_transition_report.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Which mutations invalidate each kind of evidence and which read discharges a repeated write?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_public_transition_trace.py tests/test_transition_report.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

Which mutations invalidate each kind of evidence and which read discharges a repeated write? Record the answer before relying on it. No open question or authority transfers from another milestone.
