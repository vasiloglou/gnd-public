# Repair feedback and partial results

Draft r1 · December 13, 2026 · [Milestone 24](https://github.com/vasiloglou/gnd-public/milestone/24) · [First phase](phase-1-spec.md). Plan review has not run. The owner requested planning only and has not selected the formal panel. Plan and spec rulings remain open.

Experiment with sourced hints in open sessions. Preserve rejection and existing evidence when reporting the best incomplete attempt. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Issue G8 and G9. The six reported band-1 failures motivate a pilot but do not establish a treatment effect. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

Keep the existing best-attempt identity and terminal disposition. Attach unmet rule IDs only through a versioned diagnostic surface. Use provenance-bearing hints only in open feedback. Compare current feedback, hints alone, then hints with escalation on repeated normalized failures. Replay verifies output construction. Measuring repair requires new attempts.

## 3. Dependencies and artifact homes

Independent experiment after [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md) and the session boundaries in [trace-tool-integration](../../trace-tool-integration/notes/trace-tool-integration-plan.md). Requires eligible failures and permission for any live evaluation.

Baseline at c8223fcb. Reuse exp.session_runtime, exp.session_evidence and exp.session_replay. src/gnd/exp/session_records.py already defines BestAttemptIdentity and RecurrencePair. tests/test_exp_session_rank.py and tests/test_exp_session_recurrence.py pin ties and recurrence. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Design the controlled comparison | Inventory eligible recordings and replay with a local adapter. Freeze task-level partitions, outcome definitions, prompt variants, retry and token ceilings, stopping rule and minimum useful gain before evaluation. | C1 · Show stable ranking on ties, unchanged closed bytes and redaction, correct recurrence on repeated failures and no leakage across task splits. Record missing data and stop if a powered comparison is infeasible. |
| 2 · Measure repair and report failure | Run only authorized matched attempts. Report paired compliant completions, repeated violations, costs, disclosure checks and uncertainty. | C2 · Count all assigned tasks including exhaustion. Require the prespecified improvement with no new unauthorized acceptances or leaks before recommending rollout. A null result is publishable internally. Exhaustion always remains failure. |

## 5. Documentation and compatibility

Phase 2 documents feedback modes, adverse outcomes and how to inspect an incomplete attempt. Record user-visible changes in their canonical homes. Verify generated discovery links and packaged examples if touched. Keep the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026) current.

## 6. Risks and controls

Use synthetic data for development. Treat six historical examples as pilot cases only. Default live budget is zero. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Changing acceptance, default disclosure, ranking semantics or automatically executing a partial plan.

## 8. Execution and approval

Keep auto=false. Use the maintained four-reviewer plan and close bar when selected. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

dvt-close {"phases":["phase-1","phase-2"],"questions":["What improvement, sample size and spend would justify enabling hints?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

What improvement, sample size and spend would justify enabling hints? Record the answer before relying on it. No open question or authority transfers from another milestone.
