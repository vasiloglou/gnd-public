# Policy refinement

[Roadmap](../../../PROJECT.md#deferred-work-from-425-and-452) · [Issue #452](https://github.com/vasiloglou/gnd-public/issues/452) · 3 phases

**Draft, December 31, 2026.** Codex prepared this plan. Independent review has not run because no review instrument was selected. The owner has yet to rule on the plan and the decisions in §10.

Show exactly when the source policy, the Lean export and the decision made by an application agree. Keep the proof of the translation separate from the proof of a caller’s behavior.

**First demonstration.** Take `approved_requested` in the release governance model. State its source meaning independently as set inclusion. Prove that the generated predicate accepts exactly those well-typed populations where every approved release is requested. Reverse the inclusion and produce a counterexample.

**Completion.** Retain a checked correspondence for the declared subset, one additional supported family and a replayable application path whose trust assumptions and unsupported outcomes are explicit.

## 0. Binding design rules

Apply the [six project rules](../../../../.claude/skills/process-phase/references/project.md) to every phase. Make readers total on malformed input. Bound work as well as input size. Specify validation and refusal order. Share one evaluation path across callers. Keep one normative definition of each rule. Measure competing representations on the same boundary cases.

## 1. Scope, sources and authority

The baseline is GND `0c0e102e`. The table records existing behavior and inherited limits. The requirements below are proposals for this follow-up.

`gnd coverage` counts evidence for recorded claims. It cannot establish which code ran or which theorem covers it.

| Evidence | What it establishes | Phase |
|---|---|---|
| [Existing proof](../../formal-verification/notes/formal-verification-plan.md), §§1–3 and [close](../../formal-verification/003-milestone-close.md) | `examples.governance_decision_proof` establishes equality with a generated predicate. The independent claim about source semantics is still open. | PR1 |
| [Generated definitions](../../../../src/gnd/export/lean.py), `Outcome`, `holds` and the lowering branches | `export.lean_lowering` distinguishes satisfied, violated, vacuous and unchecked. `holds` maps satisfied and vacuous to true. A Boolean loses distinctions. | PR1–PR2 |
| [Lean guide](../../../../docs/runtimes/lean.md#what-this-proof-does-not-cover), translation, inputs, deployed code and reasons | `export.lean_bundle` validates bytes. `export.lean_compile` compiles them. Neither alone proves the translation or the application. | PR2–PR3 |
| [Verified decision runtime](../../verified-decision-runtime/notes/verified-decision-runtime-plan.md), VD1–VD2 | The planned mapping and invocation evidence is a dependency for the application claim only. | PR3 |
| [Project workflow](../../../../.devtools/project.md) and [open questions](../../../open-questions.md) | Apply the review, compatibility and verification gates in §§5–9. Record any unresolved question at close. | Each phase and close |

## 2. Proposed contract

Start with a narrow translation validator. Give the source rule an independent interpretation in terms of release IDs, approved records and requested records. Relate those records to the carrier and the selected Lean projections. Check the actual generated definition against that interpretation. A second walk over the same generated names could reproduce a faulty selector on both sides.

For each supported family specify the fragment, side conditions, status relation and witness or counterexample. Require agreement on all statuses in scope. A vacuous pass cannot count as a satisfied nonempty example. Treat unsupported inputs, incomplete information and proof failures separately. Diagnostics and localized prose have no equality claim unless independently specified.

## 3. Dependencies and artifact homes

Keep independent statements and proofs beside the [decision proof](../../../../src/gnd/examples/release_governance/decision-proof/README.md). Inspect `src/gnd/export/lean.py`, `lean_io.py` and `lean_types.py` for the selected source map and translation. Compare the Python checker and `semantic_spec.py` on discriminating inputs. The repaired model already supplies the first theorem. PR1 needs neither a new runtime nor more families. PR3 waits for an identified, replayable caller from VD2.

**First consumer.** The project uses incremental adoption by default. Review `subset-correspondence`, `mandatory-role-correspondence`, `application-verdict` with `release_governance.policy_refinement` against `src/gnd/examples/release_governance/approval-proof`. Use the `first` action to model the affected behavior in the existing project. Model each supported decision and its counterexample before changing the consumer. Flag unsupported modeling decisions for the owner.

## 4. Phases, deliverables and residuals

Phase 1 delivers the first usable result. Each later phase requires the preceding demonstration and its accepted record. Each phase opens with its proposed scope clause.

### Phase 1

**PR1 · Prove the direction and selection**

**Prove source correspondence for the exported approval subset.** Freeze source IDs, role order, carrier and decoding relation independently of the implementation. Prove the equivalence for the particular generated artifact, including empty approval, and audit its exact statement. Compare all 32 × 32 approval/request set pairs on five IDs. Address list permutation and duplicate rows by proof. The finite table alone covers only sets.

dvt-obligation {"id":"PR1","producer":"phase-1","consumer":"phase-1"}

### Phase 2

**PR2 · Extend one family and preserve statuses**

**Distinguish full outcomes for a second constraint family.** Add a mandatory-role example with empty extent, a missing required fact and complete coverage. State the distinct unknown or refused cases at the correct boundary. Compare the applicability preconditions, extent membership and outputs with the independent reference. If a state is unreachable in the fragment, prove or explicitly bound that claim.

dvt-obligation {"id":"PR2","producer":"phase-2","consumer":"phase-2"}

### Phase 3

**PR3 · Connect a real consumer**

**Trace a source decision through the exact application path.** Compose PR1 and PR2 where applicable with VD2’s validated input relation, invocation and result decoding. Use the example consumer for the subset first. Enumerate the supported families per caller. Bind the actual call site, dispatch choice and output translation, and identify any fallbacks.

dvt-obligation {"id":"PR3","producer":"phase-3","consumer":"phase-3"}

## 5. Documentation and compatibility

PR1 extends the [Lean guide](../../../../docs/runtimes/lean.md) with the exact theorem and a false converse. PR2 supplies the status and family support matrix. PR3 documents input assumptions, receipt identity and the caller’s fallback behavior. Keep existing proof results and bundle compatibility separate from new evidence. Run new examples in the selected tutorial lane.

## 6. Risks and controls

Use a reviewer-owned source statement with no candidate dependency. Audit the compiled statement and transitive axiom set with the existing Lean 4.34.0 procedure and `leanchecker`. No extra premises may require the very policy being proved. Bound source size, enumeration, elaboration and replay time. Preserve a failed proof as inconclusive until a checked counterexample exists. A compiler or parser assumption stays visible even if every tested pair agrees.

## 7. Out of scope

No theorem about all of GND, an arbitrary Python interpreter, the entire exporter, generated binaries, every explanation or future deployments. Trace enforcement has its own [gate plan](../../verified-runtime-gate/notes/verified-runtime-gate-plan.md).

## 8. Execution, approval and review

Use `auto=false`. The plan and close each require the project’s four-reviewer panel and an owner ruling. Wait for explicit panel selection. After the plan gate, draft one spec at a time. Bind that phase’s proof commands in `dvt-proof` and obtain approval before implementation. Each phase needs a focused check, one independent review from a different tool with an unseen legal input, refactoring review and an evidence record. Check private token capture live and at completion. Missing capture holds advancement.

Propose a 60-minute checkpoint for the first focused demonstration after approval. If it fails, record the smallest failing input and reconsider scope. No implementation budget, paid calls, certification, publication or merge is authorized here.

## 9. Verification

These are proposed acceptance tests to add with their phases. No outcome below is claimed yet.

**PR1.** The checked theorem and all 1,024 set pairs agree. A reversed selector has a concrete separating population. Use the wrong role, a permuted map and an omitted ID as adversarial cases. Explain when a consistent renaming preserves meaning and when evidence must expire. Record which source parsing and code generation steps remain trusted.

`uv run pytest -q -m proof tests/test_policy_refinement.py::test_exported_subset_refines_source --tb=short`

**PR2.** Identify vacuity, a missing witness and satisfaction separately. No unsupported or unchecked input silently passes. Remove one required role or use an incompatible type. Expose a wrong normalization even if the Boolean result agrees. Keep counterexamples by family, identify every unsupported family and rerun PR1.

`uv run pytest -q -m proof tests/test_policy_refinement.py::test_mandatory_outcome_refinement --tb=short`

**PR3.** An accepted and a rejected record reach the named implementation with the proved interpretation. A swapped adapter loses the claim. Inject a stale bundle, bypassing branch, wrong status decoder and wrong but usually agreeing function. Report each verified edge, tested edge and trusted edge. Restrict any production claim to a separately identified and inspected deployment.

`uv run pytest -q -m proof tests/test_policy_refinement.py::test_application_refinement_chain --tb=short`

On beast-3 run `uv run python scripts/test_affected.py tests/test_decision_proof.py tests/test_public_lean_export_successors.py tests/test_public_v71_lean_integrity.py` and compare `uv run ruff check` with the base. For changes outside planning, add the [project’s structure and inventory guards](../../../../.claude/skills/process-phase/references/project.md) and check the changed component descriptions and callers. Each proof-marked test requires a separately selected local Lean lane. Missing tools, skipped cases and timeouts leave that claim open. Record the input revision, commands, outputs, elapsed work and remaining failures. At close reconcile every ID, all compatibility examples and open questions against the integrated revision.

## 10. Owner decisions and open questions

1. Is an artifact-specific translation proof the right first target, and is a mandatory role the next family?
2. Which application entry point and trusted steps may the final claim name?

Propose one artifact first and an explicit status relation for each additional family. Require a newly checked statement for broader inputs. Withhold any production label until its actual caller is identified and verified.

<details>
<summary>DVT declarations for review</summary>

dvt-mvp {"version":1,"outcome":"Prove source correspondence for the exported approval subset.","core":["phase-1"],"requirement":"PR1","command":"uv run pytest -q -m proof tests/test_policy_refinement.py::test_exported_subset_refines_source --tb=short","expected":"The checked theorem and all 1,024 set pairs agree. A reversed selector has a concrete separating population.","checkpoint":"first focused run"}

dvt-plan-review {"driver":"codex"}

dvt-objectives {"version":1,"revision":"policy-refinement-scope-v1","clauses":{"c1":"Prove source correspondence for the exported approval subset.","c2":"Distinguish full outcomes for a second constraint family.","c3":"Trace a source decision through the exact application path."},"outcomes":[{"id":"PR1","clause":"c1","phase":"phase-1","behavior":"The checked theorem and all 1,024 set pairs agree. A reversed selector has a concrete separating population.","kind":"live-effect","observations":["effect","outputs"]},{"id":"PR2","clause":"c2","phase":"phase-2","behavior":"Identify vacuity, a missing witness and satisfaction separately. No unsupported or unchecked input silently passes.","kind":"live-effect","observations":["effect","outputs"]},{"id":"PR3","clause":"c3","phase":"phase-3","behavior":"An accepted and a rejected record reach the named implementation with the proved interpretation. A swapped adapter loses the claim.","kind":"live-effect","observations":["effect","outputs"]}]}

dvt-prerequisites {"version":1,"outcome":"Prove source correspondence for the exported approval subset.","input":{"revision":"0c0e102e68e0ba60b0f960a3c113b23e45f8472a","path":"src/gnd/examples/release_governance/approval-proof","sha256":"2e04543f9de3609df809ce814e2faa00ff667470c4f378466e6a7e37256ca48a"},"command":"uv run pytest -q -m proof tests/test_policy_refinement.py::test_exported_subset_refines_source --tb=short","edges":[],"adoption":{"mode":"incremental","decisions":["subset-correspondence","mandatory-role-correspondence","application-verdict"],"consumer":"release_governance.policy_refinement","application":"first"}}

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Is an artifact-specific translation proof the right first target, and is a mandatory role the next family?","Which application entry point and trusted steps may the final claim name?"],"requirements":{"PR1":"uv run pytest -q -m proof tests/test_policy_refinement.py::test_exported_subset_refines_source --tb=short","PR2":"uv run pytest -q -m proof tests/test_policy_refinement.py::test_mandatory_outcome_refinement --tb=short","PR3":"uv run pytest -q -m proof tests/test_policy_refinement.py::test_application_refinement_chain --tb=short"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Only on a separate owner request","reason":"Historical replay and exhaustive inventories are outside the focused phase checks."}}

</details>
