# Composite workflows and bounded verification

Draft r1 · December 13, 2026 · [Milestone 25](https://github.com/vasiloglou/gnd-public/milestone/25) · [First phase](phase-1-spec.md). Plan review has not run. The owner requested planning only and has not selected the formal panel. Plan and spec rulings remain open.

Research only. Compare composite contracts with expanded walks and enumerate bounded paths before considering symbolic tool outcomes. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Issue G4, G5 and G6, [solver follow-up](https://github.com/vasiloglou/gnd-public/issues/425#issuecomment-7571072981), paper §4.3 and Appendix A.3. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

Study one repeated cancellation workflow and a second workflow with different state effects. Specify preconditions, effects, frames, evidence invalidation, outstanding obligations and terminal outcomes. Compare expanded walks to the proposed summary. Hidden internal violations must survive summarization. A bounded search describes only the stated input domain and depth.

## 3. Dependencies and artifact homes

Research after [runtime-monitor](../../runtime-monitor/notes/runtime-monitor-plan.md) demonstrates a repeated workflow or branching need. Symbolic work also needs finite input domains and faithful tool contracts.

Baseline at c8223fcb. Reuse semantics.transitions and examples.plan_apps as the concrete oracle. Inspect discover.solver in src/gnd/discover/solver_completion.py for optional binding checks. Keep discovery independent of runtime evaluation. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Compare expanded and summarized walks | Define the observation boundary and independently enumerate tiny examples. Include identical final states with different internal violations. | C1 · Require agreement on state, findings, obligations and visible witnesses. If no faithful useful summary exists, retain expanded walks and report the limitation. |
| 2 · Enumerate finite branches | Explore guards, halting and accepting paths under declared bounds. Record which paths reach a violation and replay their inputs. | C2 · Match a hand-enumerated oracle including unreachable states, overlapping guards, uncovered inputs and truncation. Report incomplete exploration as indeterminate. Quantify any need for symbolic results. |
| 3 · Evaluate bounded Z3 only by separate decision | If justified, compare a bounded encoding with exhaustive tiny cases. Preserve retract-before-assert, frames, typed domains and model assumptions. | C3 · Replay each counterexample concretely. Require agreement on exhausted domains, classify unsupported cases, timeout and unknown as indeterminate. A documented decision against the solver can discharge the research question at owner review. |

## 5. Documentation and compatibility

Final research phase records bounds, replay commands, cost comparison, limitations and a recommendation. Record user-visible changes in their canonical homes. Verify generated discovery links and packaged examples if touched. Keep the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026) current.

## 6. Risks and controls

Cap states, paths, time and memory before exploration. Preserve the concrete evaluator as oracle. No solver dependency for normal checks. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Unrestricted plans, production solver integration, Dafny adoption or all-input claims.

## 8. Execution and approval

Keep auto=false. Use the maintained four-reviewer plan and close bar when selected. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_transition_corpus.py tests/test_transition_report.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["What finite bounds and contract assumptions make a symbolic experiment useful?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_transition_corpus.py tests/test_transition_report.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

What finite bounds and contract assumptions make a symbolic experiment useful? Record the answer before relying on it. No open question or authority transfers from another milestone.
