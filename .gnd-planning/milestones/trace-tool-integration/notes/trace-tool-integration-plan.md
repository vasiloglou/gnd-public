# Integration with existing GND tools

Draft r4 · December 23, 2026 · [Milestone 20](https://github.com/vasiloglou/gnd-public/milestone/20) · [Issue #475](https://github.com/vasiloglou/gnd-public/issues/475) · [First phase](phase-1-spec.md). Draft r1 (December 13) is in history at 92096d86. Panel [round 1](reviews/plan-r1/FINDINGS.md) over r2 had two valid responses and [round 2](reviews/plan-r2/FINDINGS.md) over r3 had three. r4 repairs the round 2 findings and has not been reviewed. The owner delegated `auto=true` and selected the light panel on December 23, 2026 ([intake](auto-intake.md)). This draft is not a recorded plan gate.

Milestones 21 and 22 want to add trace rules, and 24 wants to explain them. Before any format changes, this milestone answers one question per existing GND tool: what does it do with an operation walk today, and what must it do when a model carries a trace rule? The answer is a compatibility contract with evidence for each tool, then shared test vectors and public documentation.

Terms used below:

- A **walk** is a pre-state, an ordered list of operation steps and an optional declared post-state. GND checks walks today.
- A **trace rule** is a rule over the order or history of several steps, such as "a cancellation needs an earlier read of the same reservation". Preconditions and dynamic rules judge one step, so they are not trace rules. No GND format has a trace rule at the baseline, and this milestone adds none.
- A **consumer** is a tool that reads a model or a walk and reports, transforms or acts on it.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use established readers, ModelIndex and registered family hooks. Preserve legacy inputs and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [contribution rules](../../../../CONTRIBUTING.md).

Two consumers that share a parser get two separate observations. Support is claimed only for a consumer that was run on the input in question.

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) items G1, G3, G7 and G9 and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate the work. [Issue #475](https://github.com/vasiloglou/gnd-public/issues/475) holds the completion criteria. The owner added the documentation requirement on December 23, 2026. Research suggestions carry no ruling over these bytes.

Existing evidence to build on: the CLI fixture in `tests/test_public_transition_trace.py`, the walks in `tests/test_public_transition_walks.py`, and the local adapter in `tests/test_exp_session_e2e.py`.

## 2. Contract

Each consumer gets one row with a stable ID. The row records: current input and output, owning module and symbol, schema version, default, refusal, migration, redaction, a negative case that was run, and two decisions: what the consumer does with a walk or with operations today, and what it does with an unknown rule.

| Walk decision | Meaning |
|---|---|
| supported | The consumer was run on a walk and gave the documented result. |
| refuses | The consumer rejects the walk or the operations with a stated code or exit. |
| operations only | The consumer reads or renders operations and takes no walk. |
| omits with notice | The consumer leaves operations out and names the omission in an output the row cites. |
| silent | The consumer accepts a model with operations and says nothing about leaving them out. |
| not applicable | The consumer reads neither walks nor models. |
| absent | The consumer does not exist at the baseline. |

| Unknown-rule decision | Meaning |
|---|---|
| refuses | The consumer rejects the model because of the unknown rule. The row records the code and the layer that raised it: shared loader, digest check or the consumer itself. |
| gap | The consumer accepts the model without naming the rule. Always a gap, whatever the reason. The row names the milestone that owns the repair. |
| refuses earlier | The consumer refuses every operation-bearing model, or no accepted control exists, so the key is never reached. The row cites the control's refusal. |
| not applicable, absent | As above. |

A refusal by the shared loader protects a consumer only until the loader learns the new field. Such a row therefore also states whether the consumer has a check of its own. A `silent` walk decision predicts that the consumer will drop trace rules once the loader accepts them.

| ID | Boundary | Question to answer with a run |
|---|---|---|
| B1 | gnd-formalize, gnd-model, `gnd coverage` | Does a policy span survive to the rule it supports? Is uncovered text shown, and is inferred provenance prevented? Does `gnd coverage --transition` accept the reports `gnd check` writes today, and keep their rule IDs? |
| B2 | gnd-populate, `gnd check --pre --steps [--post]`, `gnd.api.transition`, `gnd validate --trace` | Do CLI and Python agree on rule IDs, witnesses, exit, final state and error location for the same walk? Does `validate --trace` print the digests a walk must carry? |
| B3 | `EvaluationSession`, `CheckReceipt` | Is a stale or cross-model receipt refused? Is it clear that a receipt is reusable evidence and gives no permission to act? |
| B4 | `gnd exp run`, `gnd.exp.session_replay`, walk floors in the session contract | Can a denied proposal and an accepted retry be reconstructed offline from retained evidence? |
| B5 | Reports, `gnd verbalize`, `gnd why-not`, disclosure | Does each finding name its rule and source without exposing protected bindings? |
| B6 | `gnd evolve` preview, `gnd diff`, composition, migration | Is a changed operation signature flagged, and is a walk against the old model refused? Does `gnd diff` report two models that differ in one precondition? |
| B7 | Export targets `pyrel`, `pyrel --rules duckdb`, `pyrel --rules lqp`, `souffle`, `lean`, `ossie`, `ilp`, one row each; prepared operation checks (`check_operations_result`) per backend | For each: equal results, or an explicit refusal, or a silent drop? |
| B8 | gnd-build, code generation, conformance | Which operations appear in generated code, and does anything force them through a check? |
| B9 | gnd-experiment, gnd-review | Does a rejected attempt stay rejected, with its source reference, through review? |
| B10 | Python harness; prospective monitor and MCP adapter | Who dispatches today? What does the baseline lack? |

Phase 1 starts with a census: every module that calls a model loader is assigned to one of these rows, or excluded with a reason. Commands outside the table, such as `gnd witness` and `gnd replay`, are settled there.

A skill has no entry point of its own. Its row runs the `gnd` commands its `SKILL.md` directs and cites that text. Behaviour that depends on a language model is recorded as not measured.

Every consumer that loads a model also gets the **unknown-rule probe**, as separate runs so that one refusal cannot hide another:

- Control: the expense model, re-serialized without any new key. If a consumer refuses it, the row names the smallest model the consumer does accept and uses that instead.
- Model A: the control plus a synthetic top-level `trace_rules` key.
- Model B: the control plus the same key inside one operation. Walks against B use an `operations_digest` recomputed for B, so a digest mismatch cannot pass for a refusal of the rule.

A refusal counts only when the control passes and the stated cause is the unknown key. If model A or B fails for another cause, the probe is repaired and run again before a decision is written. A consumer that accepts only operation-free models gets model A on such a control and `refuses earlier` for model B. The probe does not propose a format. Milestone 21 owns the format.

Policy, rule and event identifiers must stay the same across consumers. Where one is lost, the row is a gap.

## 3. Baseline, dependencies and artifact homes

Baseline `92096d86` (GND 0.7.8). Draft r1 used c8223fcb. Since then milestone 31 added Python and PyRel operation checks over a prepared snapshot (`src/gnd/operation_backends.py`), which B7 must cover.

Phase 1 depends on nothing. Phase 2 needs the labelled cases from [trace-policy-coverage](../../trace-policy-coverage/notes/trace-policy-coverage-plan.md). Milestones 21, 22 and 24 consume the contract.

| Artifact | Home |
|---|---|
| Compatibility contract with evidence | `notes/tool-compatibility.md` |
| Normalized output samples | `evidence/phase-1/` in this milestone |
| Executable rows | `tests/test_trace_tool_compatibility.py` |
| Vectors and expected reports (phase 2) | `tests/fixtures/trace-compatibility/v1/`, run by `tests/test_trace_vectors.py` |
| Public guide (phase 2) | `docs/reference/trace-compatibility.md` |

Reuse `gnd.api`, `gnd.commands.checking`, `gnd.transition`, `gnd.model_verbalization`, `gnd.exp.session_replay` and `gnd.commands.export`. Recheck the defining code before naming an owner.

## 4. Obligations and phase ownership

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Map existing tools | Run the expense walk through CLI and Python, again with a malformed binding, and inspect B1 to B10. Publish the contract with samples and the executable rows. | **C1** · Every row has an owner, version, consumer, negative case and decision, with a file and symbol reference and a real output sample. A row marked absent instead cites the search that found no entry point. No row rests on a shared parser. |
| 2 · Vectors, migration and public docs | Publish versioned cancellation, read-after-write and legacy expense vectors with expected reports. Publish the public guide with support matrix, evidence-flow diagram, upgrade and rollback steps and explicit refusals. Update the affected reference pages. | **C2** · Legacy vectors run offline and match. Each future expectation is independently reviewed, has a named target test and stays pending until its milestone runs it. Each consumer that refuses today has a passing refusal test. Each gap has a test that pins today's behaviour and a pending refusal expectation with its owning milestone and target test. **C3** · The documentation checks in section 9 pass. |

dvt-obligation {"id":"C1","producer":"phase-1","consumer":"phase-2"}
dvt-obligation {"id":"C2","producer":"phase-2","consumer":"phase-2"}
dvt-obligation {"id":"C3","producer":"phase-2","consumer":"phase-2"}

## 5. Documentation and compatibility

The milestone cannot close without C3. Phase 2 owns the public guide, the changes to `docs/reference/capabilities.md`, `docs/reference/python-api.md`, `docs/reference/formats.md` and `docs/guides/data-and-transitions.md` that its findings require, and the list of affected skills. Page placement and checks follow [documentation.md](../../../../docs/development/documentation.md).

Phase records list the entries needed in `PROJECT.md`, `docs/index.md` and the `zensical.toml` navigation. The coordinating session adds them, because parallel milestones share those files. That session also owns the end-to-end tutorial.

No public format changes in this milestone. Old walks, reports and session evidence keep their versions.

## 6. Risks and controls

| Risk | Control |
|---|---|
| An export drops operations or rules without saying so | The unknown-rule probe and one operation-bearing export per backend; a silent drop is recorded as a gap |
| A row claims support by analogy | Each decision cites its own run |
| Samples leak local paths or bindings | Normalize paths and digest-check the samples; review them before commit |
| Pending expectations read as shipped behaviour | Vectors carry a status field; the public guide lists pending cases separately |

An experiment-claim census does not settle runtime behaviour, so none is used.

## 7. Exclusions

A trace rule format, evaluator, monitor, proxy or MCP adapter; requiring every backend to support traces; changing public formats; repairing the gaps found. Repairs go to the milestone named in the row, or to an issue proposal for the owner.

## 8. Execution and approval

`auto=true` covers the plan, spec and close rulings of this milestone. The maintained light panel reviews the plan and the close. The code quorum is three; this project's bar is four reviewers, so a gate needs four valid responses. One completed round per gate. Round 1 of the plan review failed its quorum; round 2 returned three. The coordinating session ruled out a third round.

Each phase diff gets one independent reviewer in a different tool, with an unseen legal input, and the record says it was one reviewer. Required private token capture follows the workflow; its setup needs the owner's own consent. Work is committed on the local topic branch. Pushing, pull requests, GitHub posts, merge, certification, releases and paid live-model experiments are not authorized.

dvt-plan-review {"driver":"claude","decision":"owner selected","rounds":[1,2],"budget":2,"stop":"Stop after round 2 whatever its result; below four valid responses the gate stays open"}

## 9. Verification

For each phase retain inputs, expected and observed results, commands, revision and discrepancies.

- Phase 1: `uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short`
- Phase 2 adds `tests/test_trace_vectors.py`, `uv run --group docs zensical build --strict`, `uv run python tools/check_docs.py site` and `uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short`.
- Both: `uv run python scripts/test_affected.py`, `uv run ruff check`, and the guard list in the project rules, because each phase changes files outside `.gnd-planning/`.

Close requires C1 to C3, the light panel, a separate ruling and a sweep of every open question.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Which consumers must support the first release and which may refuse trace rules explicitly?"],"requirements":{"docs":"uv run --group docs zensical build --strict","links":"uv run python tools/check_docs.py site","exit":"uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_documentation_tutorials.py tests/test_release_docs.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Decisions

| Question | Answer | Status |
|---|---|---|
| Which consumers must support the first release, and which may refuse trace rules explicitly? | The CLI commands that run a walk (`gnd check`, and `gnd validate`, whose `--trace` prints the digests a walk must carry) and the Python API must support trace rules. Every other consumer must refuse them explicitly until its own support is demonstrated. Silence is not a refusal. | Delegated on December 23, 2026, as the most conservative answer. Listed for the owner's review. |

"Must support" binds the milestones that add trace rules (21 and 22). Milestone 24 consumes the contract and adds none. Nothing at the baseline supports them.
