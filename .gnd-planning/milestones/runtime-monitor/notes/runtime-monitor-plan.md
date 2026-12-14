# Runtime monitor and replay parity

Draft r1 · December 13, 2026 · [Milestone 22](https://github.com/vasiloglou/gnd-public/milestone/22) · [First phase](phase-1-spec.md). Plan review has not run. The owner requested planning only and has not selected the formal panel. Plan and spec rulings remain open.

Gate a proposed call before dispatch, account for its actual outcome and compare every prefix with offline replay. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Issue G7, paper Table 3 and Appendix A.5. The cumulative experiment lacks a monitor-only arm. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

Start with a serial harness and one trace per session across turns. check_next previews without mutation. Bind the decision to model, session, trace revision, operation and arguments. Consume a single authorization atomically before dispatch. Commit records the observed result. Never substitute a pre-state check receipt for dispatch authorization. A denial leaves committed history unchanged. A timeout with uncertain effects blocks further writes pending reconciliation. A postcondition failure records the external effect and halts dependent dispatch. finish reports outstanding obligations.

## 3. Dependencies and artifact homes

Requires [trace-audit](../../trace-audit/notes/trace-audit-plan.md) replay semantics and [trace-tool-integration](../../trace-tool-integration/notes/trace-tool-integration-plan.md) test vectors.

Baseline at c8223fcb. Adapt cli.api in src/gnd/api.py and semantics.transitions in src/gnd/transition.py. Compare full replay with optional receipt reuse. See transition-check-performance/006-milestone-close.md and incremental-evaluation/012-milestone-close.md under milestones. Neither establishes live latency. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Enforce a call lifecycle | Exercise a deterministic fake tool with a dispatch counter, failure injection and recorded receipts. Separate proposal, dispatch, result and completion findings. | C1 · Observe zero dispatches for denied, stale, duplicated, altered or mandatory indeterminate requests. Race two consumers of one authorization and observe exactly one call. Match offline replay for every committed prefix. |
| 2 · Run the tool integration contract | Run the integration matrix from source text through reports and replay. Compare ungated and monitor-only executions with identical inputs and budgets. Use SpecGuard as a comparator only where aligned traces are available. | C2 · Publish observed results per tool, unsupported paths, false blocks, missed violations, unknowns, raw and compliant success, sample sizes and p50/p99 latency. Require zero unexplained label mismatches on deterministic cases. Separate recorded and generated inputs. |

## 5. Documentation and compatibility

Phase 2 updates the integration guide with actual support and migration results, a Python example and recovery instructions. Record user-visible changes in their canonical homes. Verify generated discovery links and packaged examples if touched. Keep the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026) current.

## 6. Risks and controls

Default to withholding permission on unresolved mandatory checks. Never claim rollback after an external effect. No performance target until measured. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Production proxy deployment, parallel scheduling and claims of safety for arbitrary executors.

## 8. Execution and approval

Keep auto=false. Use the maintained four-reviewer plan and close bar when selected. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_public_api.py tests/test_public_transition_api_guards.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Which result-dependent calls may run under explicit post-execution audit?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_public_api.py tests/test_public_transition_api_guards.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

Which result-dependent calls may run under explicit post-execution audit? Record the answer before relying on it. No open question or authority transfers from another milestone.
