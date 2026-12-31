# Verified runtime gate

[Roadmap](../../../PROJECT.md#deferred-work-from-425-and-452) · [Issue #452](https://github.com/vasiloglou/gnd-public/issues/452) · 3 phases

**Draft, December 31, 2026.** Codex prepared this plan. Independent review has not run because no review instrument was selected. The owner has yet to rule on the plan and the decisions in §10.

Show, for a declared trace fragment and an identified tool wrapper, why a proposed call may run and how the gate preserves that guarantee across updates and failures.

**First demonstration.** Use the shipped `gated_agent` example. Propose cancellation of R1 before a flown check. Observe a block and zero calls to the cancellation tool. Record a successful check for the same current itinerary with `flown: false`. Preview again, then dispatch once with that permit.

**Completion.** Supply a checked decision theorem, an invariant for initialization and committed steps and a mediation argument tied to the executable wrapper. Cover stale permits, incomplete writes and session finish. Identify every remaining trust assumption.

## 0. Binding design rules

Apply the [six project rules](../../../../.claude/skills/process-phase/references/project.md) to every phase. Make readers total on malformed input. Bound work as well as input size. Specify validation and refusal order. Share one evaluation path across callers. Keep one normative definition of each rule. Measure competing representations on the same boundary cases.

## 1. Scope, sources and authority

The baseline is GND `0c0e102e`. The table records existing behavior and inherited limits. The requirements below are proposals for this follow-up.

`gnd coverage` counts evidence for recorded claims. It cannot establish which code ran or which theorem covers it.

| Evidence | What it establishes | Phase |
|---|---|---|
| [Gated agent model](../../../../src/gnd/examples/gated_agent/model.orm.yaml), `check_before_cancelling` and [walkthrough](../../../../docs/how-to/gate-tool-calls.md) | `model.trace_rules` validates the earlier matching result and current itinerary. `semantics.trace` evaluates the prefix. `agent.tool_gate` distinguishes preview from dispatch. | VG1 |
| [Monitor amendment](../../runtime-monitor/notes/phase-1b-amendment.md) and [record](../../runtime-monitor/notes/phase-1-record.md), “Offline check” | The journal binds initial facts. A log alone cannot attest their identity. Some process failures were outside the recorded offline comparison. | VG2–VG3 |
| [Audit contract](../../trace-audit/notes/trace-interface.md), partial order and completion, and `tests/test_gate_journal.py` | Unknown order, current facts, pending duties and reconciliation affect the claim. `gate_checker.py` also strengthens some raw verdicts in `_strict`. | VG1–VG3 |
| [Verified decision runtime](../../verified-decision-runtime/notes/verified-decision-runtime-plan.md) and [policy refinement](../../policy-refinement/notes/policy-refinement-plan.md) | Reuse their target identity and correspondence methods. Their approval predicate does not establish a theorem about a trace. | VG3 |
| [Project workflow](../../../../.devtools/project.md) and [open questions](../../../open-questions.md) | Apply the review, compatibility and verification gates in §§5–9. Record any unresolved question at close. | Each phase and close |

## 2. Proposed contract

Define a small formal state with policy identity, starting facts, ordered observations, current itinerary, open calls, pending duties and permit freshness. For a well-formed proposed cancellation, require an earlier successful check on the same reservation with an unflown result and an itinerary still current. Specify uncertainty and mandatory failure separately. Preview is read-only. Only an allowed proposal with a fresh matching permit can reach the wrapped tool.

Prove the named trace rule independently of the implementation, then relate it to the gate’s stronger decision. Explain stricter checks for vacuity and assumed prior values, advisory findings and uncovered facts. A successful rule alone cannot promise dispatch when another gate condition fails. State the no-bypass assumption, the host’s observation obligations and which effects lie outside the wrapper.

## 3. Dependencies and artifact homes

Use `src/gnd/trace_rules.py`, `trace_service.py`, `gate_checker.py` and `gate.py` as the executable path, with the public `gated_agent/airline.py` wrapper. There is no existing Lean trace export for this claim. Start with a small independently stated semantics and a checked instance for the shipped rule. VG1 needs the current log and example alone. VG2 depends on the VG1 prefix relation. VG3 requires a demonstrated refinement and runtime binding for this fragment.

**First consumer.** The project uses incremental adoption by default. Review `cancel-after-current-check`, `commit-gate-state`, `dispatch-permit`, `unresolved-write`, `finish-duty` with `gnd.gate.Gate.preview` against `src/gnd/examples/gated_agent`. Use the `first` action to model the affected behavior in the existing project. Model each supported decision and its counterexample before changing the consumer. Flag unsupported modeling decisions for the owner.

## 4. Phases, deliverables and residuals

Phase 1 delivers the first usable result. Each later phase requires the preceding demonstration and its accepted record. Each phase opens with its proposed scope clause.

### Phase 1

**VG1 · Judge a proposed call**

**Prove the cancellation precondition and exercise it through preview.** Separate the policy predicate from the enforcement decision. Prove soundness of allow for the supported well-formed prefixes and characterize refusal, undecided and block. Compare the executable preview, the independent specification and the public audit on the same proposed call. Count tool effects separately from verdicts.

dvt-obligation {"id":"VG1","producer":"phase-1","consumer":"phase-1"}

### Phase 2

**VG2 · Preserve state on commit**

**Establish the initial relation and preserve it over committed events.** Prove initialization from bound policy and covered facts, then the step relation over success, known failure and unknown outcome. Show that preview cannot mutate committed history and that the next decision uses the updated facts. Relate the journal header, events and replayed state.

dvt-obligation {"id":"VG2","producer":"phase-2","consumer":"phase-2"}

### Phase 3

**VG3 · Prove mediation and recovery**

**Require every wrapped effect to consume an authorized, fresh permit.** Bind the proof to an executable decision and its actual wrapper. Show that stale, replayed, altered, foreign-session or concurrently consumed permits cannot create a second invocation. Exercise an unknown write, recovery, authoritative reconciliation and all finish modes. Prove the abstract safety property and distinguish it from any tested or trusted wrapper step.

dvt-obligation {"id":"VG3","producer":"phase-3","consumer":"phase-3"}

## 5. Documentation and compatibility

VG1 names the fragment and shows paired calls in the [gate guide](../../../../docs/how-to/gate-tool-calls.md). VG2 documents the state relation and replay inputs in the [audit guide](../../../../docs/how-to/audit-tool-calls.md). VG3 publishes a claim table covering proven behavior, tested integration and trusted host assumptions. Preserve the existing public API and versioned formats unless separately ruled.

## 6. Risks and controls

Use adversarial traces that differ by one binding or one event. Bound exploration, observations, proofs and lock time. A bounded search can find counterexamples but cannot replace induction. Keep the existing deadline and work limits in the implementation comparison. Check the exact theorem, axioms and compiled module identity with the independent audit procedure. Treat missing linkage, exhaustion or tool failure as inconclusive. Never send a real external tool call in the demonstration.

## 7. Out of scope

No claim of exactly-once remote effects, liveness, unmediated tools, arbitrary Python safety or general workflow verification. [Collections](../../trace-collections/notes/trace-collections-plan.md) and [context](../../trace-context/notes/trace-context-plan.md) need their own settled semantics and proof extensions before entering this fragment.

## 8. Execution, approval and review

Use `auto=false`. The plan and close each require the project’s four-reviewer panel and an owner ruling. Wait for explicit panel selection. After the plan gate, draft one spec at a time. Bind that phase’s proof commands in `dvt-proof` and obtain approval before implementation. Each phase needs a focused check, one independent review from a different tool with an unseen legal input, refactoring review and an evidence record. Check private token capture live and at completion. Missing capture holds advancement.

Propose a 60-minute checkpoint for the first focused demonstration after approval. If it fails, record the smallest failing input and reconsider scope. No implementation budget, paid calls, certification, publication or merge is authorized here.

## 9. Verification

These are proposed acceptance tests to add with their phases. No outcome below is claimed yet.

**VG1.** Block with zero effects before the check and permit a single cancellation after a matching current result. Test R2, a stale itinerary, a flown answer, an unrelated success, overlap, failure, missing result and a later check. Respect the exact v7 rule. Do not silently add the stronger historical flown rule from the broader Airline policy.

`uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_verified_cancellation_preview --tb=short`

**VG2.** Reopening the journal reconstructs the same supported prefix and invalidates permissions based on superseded facts. Substitute starting facts, change the itinerary, reorder an event, duplicate a call ID and interrupt a write. Check that a failed tool cannot supply a successful witness. Separate unknown effects from known failures.

`uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_committed_prefix_invariant --tb=short`

**VG3.** No denied or stale attempt reaches the tool. A pending unknown write blocks further changes until reconciliation. Inject crashes before and after the tool, journal aliasing, timeout and conflicting completions. Check races with a shared counter. Completed unmet duties fail. Abort or budget exhaustion preserves unchecked obligations. Show dispatch, audit and journal evidence for each path.

`uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_mediation_and_recovery --tb=short`

On beast-3 run `uv run python scripts/test_affected.py tests/test_gate_journal.py tests/test_runtime_monitor.py tests/test_trace_rules.py tests/test_trace_audit.py` and compare `uv run ruff check` with the base. For changes outside planning, add the [project’s structure and inventory guards](../../../../.claude/skills/process-phase/references/project.md) and check the changed component descriptions and callers. Each proof-marked test requires a separately selected local Lean lane. Missing tools, skipped cases and timeouts leave that claim open. Record the input revision, commands, outputs, elapsed work and remaining failures. At close reconcile every ID, all compatibility examples and open questions against the integrated revision.

## 10. Owner decisions and open questions

1. Which wrapper and trusted tool boundary should the mediation claim cover?
2. Is the v7 cancellation rule the complete first fragment, and which completion duties should be added next?

Begin with the example wrapper and a single cancellation rule. For completion add one explicitly scoped duty. Withhold any broader enforcement claim if only the abstract machine has been proved.

<details>
<summary>DVT declarations for review</summary>

dvt-mvp {"version":1,"outcome":"Prove the cancellation precondition and exercise it through preview.","core":["phase-1"],"requirement":"VG1","command":"uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_verified_cancellation_preview --tb=short","expected":"Block with zero effects before the check and permit a single cancellation after a matching current result.","checkpoint":"first focused run"}

dvt-plan-review {"driver":"codex"}

dvt-objectives {"version":1,"revision":"verified-runtime-gate-scope-v1","clauses":{"c1":"Prove the cancellation precondition and exercise it through preview.","c2":"Establish the initial relation and preserve it over committed events.","c3":"Require every wrapped effect to consume an authorized, fresh permit."},"outcomes":[{"id":"VG1","clause":"c1","phase":"phase-1","behavior":"Block with zero effects before the check and permit a single cancellation after a matching current result.","kind":"live-effect","observations":["effect","outputs"]},{"id":"VG2","clause":"c2","phase":"phase-2","behavior":"Reopening the journal reconstructs the same supported prefix and invalidates permissions based on superseded facts.","kind":"live-effect","observations":["effect","outputs"]},{"id":"VG3","clause":"c3","phase":"phase-3","behavior":"No denied or stale attempt reaches the tool. A pending unknown write blocks further changes until reconciliation.","kind":"live-effect","observations":["effect","outputs"]}]}

dvt-prerequisites {"version":1,"outcome":"Prove the cancellation precondition and exercise it through preview.","input":{"revision":"0c0e102e68e0ba60b0f960a3c113b23e45f8472a","path":"src/gnd/examples/gated_agent","sha256":"d460e0e0427a82cb3f40fe8983f2dec160f2e7e48ea6c870802b4363732783e7"},"command":"uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_verified_cancellation_preview --tb=short","edges":[],"adoption":{"mode":"incremental","decisions":["cancel-after-current-check","commit-gate-state","dispatch-permit","unresolved-write","finish-duty"],"consumer":"gnd.gate.Gate.preview","application":"first"}}

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which wrapper and trusted tool boundary should the mediation claim cover?","Is the v7 cancellation rule the complete first fragment, and which completion duties should be added next?"],"requirements":{"VG1":"uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_verified_cancellation_preview --tb=short","VG2":"uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_committed_prefix_invariant --tb=short","VG3":"uv run pytest -q -m proof tests/test_verified_runtime_gate.py::test_mediation_and_recovery --tb=short"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Only on a separate owner request","reason":"Historical replay and exhaustive inventories are outside the focused phase checks."}}

</details>
