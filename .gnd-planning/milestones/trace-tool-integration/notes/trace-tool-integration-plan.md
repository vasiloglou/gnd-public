# Integration with existing GND tools

Draft r1 · December 13, 2026 · [Milestone 20](https://github.com/vasiloglou/gnd-public/milestone/20) · [First phase](phase-1-spec.md). Plan review has not run. The owner requested planning only and has not selected the formal panel. Plan and spec rulings remain open.

Map the journey from policy text through authoring, CLI and Python checks, sessions, reports and exports. Test one workflow across supported tools and verify explicit refusals elsewhere. Completion requires evidence for each criterion below or an explicit owner disposition of a conditional stop, followed by separate close review and ruling.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks where applicable. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate this proposal. Owner request for tool integration and issue G1, G3, G7, G9. See the public CLI fixture in tests/test_public_transition_trace.py and offline adapter in tests/test_exp_session_e2e.py. Gemini 4 Neon and Claude Fable 5.2 reviewed the research inputs independently. Their suggestions carry no ruling over these bytes.

## 2. Proposed contract

For each boundary record the current input and output, proposed extension, owning component, schema version, default, refusal, migration, redaction and test. Mark each supported, unchanged, explicitly unsupported or undecided. Keep the same policy, rule and event identifiers across consumers.

| Boundary | Question and acceptance example |
|---|---|
| gnd-formalize, gnd-model, gnd coverage | Follow a policy span through the claim ledger to an approved rule. Show uncovered text and prevent inferred provenance. |
| gnd-populate, gnd check --pre --steps, api.transition | Run the same pre-state and walk through both readers. Compare rule IDs, event witnesses, bands, final state and error location. Preserve old walks. |
| EvaluationSession, check receipts, proposed Monitor | Separate reusable pre-state evidence from one-use permission to dispatch. Check stale and cross-model replay. |
| gnd exp run and session replay | Use a local fake adapter. Reconstruct a denied proposal, an accepted retry and an unfinished obligation. Preserve closed feedback and legacy evidence versions. |
| Reports, verbalization, why-not and review skills | Explain a wrong reservation without exposing confidential bindings. Give each finding a navigable source. |
| gnd evolve preview, composition and migration | Change an operation signature. Flag broken references and invalidate affected evidence. |
| DuckDB, Lean, PyRel and Soufflé | Record support per backend. Demonstrate equivalent results or an explicit unsupported result before any success claim. |
| gnd-build, code generation and conformance | Trace a generated application through its checks. Show which operations must pass through the monitor and how unsupported rules surface in generated artifacts. |
| gnd-experiment and gnd-review | Preserve session evidence and source references through a review. Verify that a rejected attempt stays rejected. |
| Python harness and prospective MCP adapter | Identify the sole dispatch owner, ordering, recovery after timeout and the trust boundary for tool results. Keep transport optional. |

Use one cancellation case from source to replay, one unrelated read-after-write case and the legacy expense fixture. Publish the matrix before changing interfaces. Phase 2 supplies the test contract to downstream owners. The runtime milestone runs it against delivered tools.

## 3. Dependencies and artifact homes

Begin the inventory immediately. Phase 2 needs the labelled cases from [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md).

Baseline at c8223fcb. Reuse cli.api and cli.checking_command for public checks, model.verbalization for explanations, exp.session_replay for evidence reconstruction and cli.export_command for capability checks. Inspect src/gnd/api.py and src/gnd/exp/session_replay.py before assigning changes. Component ownership is advisory and unverified. Recheck the defining code before implementation. Keep phase evidence under this milestone and regression fixtures with their consuming tests.

## 4. Obligations and phase ownership

Each row implements the section 1 source through the contract in section 2. Phase numbers are local and sequential.

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Map existing tools | Trace the existing expense fixture through CLI and Python. Inspect every boundary above. Publish notes/tool-compatibility.md with file and symbol evidence and current output samples. | C1 · Give each row a named owner, version, consumer, negative case and compatibility decision. Mark unavailable functionality explicitly. No row may imply support from a shared parser alone. |
| 2 · Define migration and cross-tool checks | Publish versioned test vectors, expected reports, an upgrade and rollback guide, and a diagram of the call and evidence paths. Assign audit and monitor checks to the respective plans. | C2 · Run legacy vectors offline and independently review future expected results. Each proposed extension has a target test and each excluded consumer a refusal test. Future vectors stay pending until exercised by the delivery milestones. |

## 5. Documentation and compatibility

Phase 2 owns the compatibility guide, diagram, skill impact list, packaged examples and rollback checklist. Record user-visible changes in their canonical homes. Verify generated discovery links and packaged examples if touched. Keep the [series roadmap](../../../PROJECT.md#trace-policies-and-runtime-enforcement--december-13-2026) current.

## 6. Risks and controls

Prevent silent loss of rules on export. Keep the contract executable without network access and separate projected outcomes from observed ones. This is framework work. A census of experiment claims cannot establish runtime behavior. Use observations at the actual boundary.

## 7. Exclusions

Implementing a proxy, requiring every backend to support traces or changing public formats during inventory.

## 8. Execution and approval

Keep auto=false. Use the maintained four-reviewer plan and close bar when selected. Each phase requires a separate spec ruling, private token capture and completed-run check, focused tests, independent diff review with an unseen legal input, refactoring review and a record. Use a topic branch and PR. Publication, certification and merge remain separate decisions.

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies against its section 4 criterion. Run `uv run python -m pytest -q tests/test_public_transition_trace.py tests/test_exp_session_e2e.py` for existing consumers plus `uv run python scripts/test_affected.py`. These regressions alone cannot demonstrate new behavior. Pin new test selectors and budgets at the relevant spec gate. Close requires the whole evidence table, residual owners and a question sweep.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Which consumers must support the first release and which may refuse trace rules explicitly?"],"requirements":{"exit":"uv run python -m pytest -q tests/test_public_transition_trace.py tests/test_exp_session_e2e.py"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Owner decision pending

Which consumers must support the first release and which may refuse trace rules explicitly? Record the answer before relying on it. No open question or authority transfers from another milestone.
