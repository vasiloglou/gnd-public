# Per-call value provenance

Draft r1 · December 13, 2026 · [Milestone 23](https://github.com/vasiloglou/gnd-public/milestone/23) · [First phase](phase-1-spec.md). Plan review has not run. The owner requested planning only and has not selected the formal panel. Plan and spec rulings remain open.

Conditional on a policy needing origin and a trusted carrier. Distinguish the correct call and field from an equal value obtained elsewhere. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Issue G2 and paper Appendix C.2.1. The illustrative refund rule is excluded from the 24 Airline rules. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

Use two lookups of different reservations returning equal amounts. Supply the correct reference, the wrong one, a bare literal and a forged reference. Reference a session, call, field path and version. Record whether the harness or an untrusted caller supplied the link. Distinguish relational equality from observed copying. Limit the initial claim to direct copies.

## 3. Dependencies and artifact homes

Conditional on [runtime-monitor](../../runtime-monitor/notes/runtime-monitor-plan.md), a policy requiring actual origin and a harness able to attest it.

Baseline at c8223fcb. Reuse exp.session_evidence in src/gnd/exp/session_records.py and semantics.transitions for identity and replay. A literal scalar conveys no origin. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Establish feasibility | Document a real source clause and a trusted capture path in notes/origin-study.md. Run the equal-amount cases without altering the kernel. | C1 · Show two indistinguishable scalar histories requiring different answers and independently verifiable origin evidence. If either is absent, record a stop recommendation and return for disposition. |
| 2 · Check direct references | Add opt-in references and replay across the offline and online readers. Retain source identity through redaction. | C2 · Correct reference passes, proven wrong source fails, and unavailable origin is indeterminate. Reject tampering and cross-session reuse. Show parity after serialization, repeated lookups and a relevant intervening write. |

## 5. Documentation and compatibility

Phase 2 documents the adapter trust model, limits and changes to the integration matrix. Record user-visible changes in their canonical homes. Verify generated discovery links and packaged examples if touched. Keep the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026) current.

## 6. Risks and controls

Treat self-reported lineage as untrusted. Keep secret values out of public evidence. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Generic taint analysis, reconstruction of model reasoning and attribution from equality.

## 8. Execution and approval

Keep auto=false. Use the maintained four-reviewer plan and close bar when selected. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_exp_session_evidence_compat.py tests/test_public_transition_trace.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Who may attest direct copies, and which transformations stay unsupported?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_exp_session_evidence_compat.py tests/test_public_transition_trace.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

Who may attest direct copies, and which transformations stay unsupported? Record the answer before relying on it. No open question or authority transfers from another milestone.
