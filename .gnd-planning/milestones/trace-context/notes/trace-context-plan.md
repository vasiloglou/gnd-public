# Trace context

[Roadmap](../../../PROJECT.md#deferred-work-from-425-and-452) · [Issue #425](https://github.com/vasiloglou/gnd-public/issues/425) · 3 phases

**Draft, December 31, 2026.** Codex prepared this plan. Independent review has not run because no review instrument was selected. The owner has yet to rule on the plan and the decisions in §10.

Relate a proposed call to the right earlier events, identify evidence the tools never observed and track duties created by actual answers.

**First demonstration.** Preview `a01_late` at the transfer at step 130. The flown check at 140 cannot support it. Move a successful relevant check before 130 in a separate control. Only that prefix can satisfy the rule.

**Completion.** Classify the twelve remaining rule IDs individually, settle the three ordering and membership misses and stop the two unsupported eligibility allows. Demonstrate the full duty lifecycle. A documented observation gap remains a gap.

## 0. Binding design rules

Apply the [six project rules](../../../../.claude/skills/process-phase/references/project.md) to every phase. Make readers total on malformed input. Bound work as well as input size. Specify validation and refusal order. Share one evaluation path across callers. Keep one normative definition of each rule. Measure competing representations on the same boundary cases.

## 1. Scope, sources and authority

The baseline is GND `0c0e102e`. The table records existing behavior and inherited limits. The requirements below are proposals for this follow-up.

`gnd coverage` counts evidence for recorded claims. It cannot tell us which rule ran, why a call was allowed or whether a tool was invoked.

| Evidence | What it establishes | Phase |
|---|---|---|
| [Formula ledger](../../trace-policy-coverage/notes/formulas.tsv), A01, A03, A15–A18, A22–A24 and [policy map](../../trace-policy-coverage/notes/policy-map.md) | The fixture has formula labels even where the written policy lacks a link. A23 and A24 must stay attributable to that source. | TX1 |
| [Rule alternatives](../../trace-rule-alternatives/notes/trace-rule-alternatives-plan.md), deferrals and owner decisions | `tests/gate_airline.py` groups seven relation rules, four other alternatives and one answer-triggered duty. Eight collection rules belong to [trace collections](../../trace-collections/notes/trace-collections-plan.md). | TX1–TX3 |
| [Cabin ruling](../../trace-policy-coverage/006-cabin-ruling.md) and [flown ruling](../../trace-policy-coverage/007-flown-ruling.md) | Use original cabin. A recorded flown segment still matters after replacement. Neither authorization transfers to a new evidence supplier. | TX1–TX2 |
| [Trace interface](../../trace-audit/notes/trace-interface.md), earlier and later calls, and [monitor amendment](../../runtime-monitor/notes/phase-1b-amendment.md) | `semantics.trace` already supports prior alternatives and pending calls. `agent.tool_gate` consumes its findings. Keep both on one implementation. | TX1–TX3 |
| [Project workflow](../../../../.devtools/project.md) and [open questions](../../../open-questions.md) | Apply the review, compatibility and verification gates in §§5–9. Record any unresolved question at close. | Each phase and close |

## 2. Proposed contract

Evaluate the prefix visible at the decision. A witness needs a declared relation, the right entity, a successful result where required and a defensible order. Distinguish an existential match from a requirement on every qualifying prior event. State empty-domain behavior per rule. A later observation cannot repair a past decision.

An absent field in the tool interface is an evidence gap. The host may provide a typed observation bound to a subject, source and effective time. Preserve it in the log for replay. Incomplete evidence stays undecided when no independent ground decides the rule. Never read expected labels, infer the original cabin from the current one or attach the last flight seen to an unrelated certificate.

## 3. Dependencies and artifact homes

Use `src/gnd/model/_trace.py` and `trace_log.py` for typed relationships. Extend `trace_rules.py` for matching and pending duties, then `trace_service.py` and `gate_checker.py` for reporting and enforcement. The first ordered transfer uses shipped scalar events alone. Use the agreed collection representation for itinerary membership before finishing TX1. Insist on an explicit host contract for stronger TX2 claims. TX3 needs a declared trigger and a way to identify its beneficiary.

**First consumer.** The project uses incremental adoption by default. Review `transfer-prerequisites`, `related-observation`, `covered-eligibility`, `result-duty` with `gnd.trace_rules.TraceSession.preview` against `tests/fixtures/runtime_gate`. Use the `first` action to model the affected behavior in the existing project. Model each supported decision and its counterexample before changing the consumer. Flag unsupported modeling decisions for the owner.

## 4. Phases, deliverables and residuals

Phase 1 delivers the first usable result. Each later phase requires the preceding demonstration and its accepted record. Each phase opens with its proposed scope clause.

### Phase 1

**TX1 · Match the right history**

**Block a transfer before a required earlier check.** Start with A22 and A23. Test both the triggering lookup and the required earlier operation. Then cover A01 and A03 across itinerary changes, A24 flight membership, and A16 and A17 reservation, eligibility and passenger-count relationships. For A15 and A18 preserve the weak formula separately and withhold a strong certificate claim without a reservation or flight link. Record support or the precise missing key for every ID.

dvt-obligation {"id":"TX1","producer":"phase-1","consumer":"phase-1"}

### Phase 2

**TX2 · Supply missing observations**

**Expose the actual evidence for cancellation eligibility.** For `covered_eligibility`, bind cabin as booked, insurance coverage and the actual cancellation reason, plus elapsed time when needed. Keep `seen_unflown_first` separate from the overlapping `keyed_unflown` decision. Test multiple independent grounds and conflicting observations. Validate host coverage before the call.

dvt-obligation {"id":"TX2","producer":"phase-2","consumer":"phase-2"}

### Phase 3

**TX3 · Trigger and discharge duties**

**Track a duty from a successful result through session completion.** Model `flown_then_transfer` with an explicit cancellation context, the scoped flown answer and a later relevant transfer. No conversation-only trigger is presumed. Bind each duty to its trigger, define whether a transfer can discharge several duties and retain evidence on `finish`.

dvt-obligation {"id":"TX3","producer":"phase-3","consumer":"phase-3"}

## 5. Documentation and compatibility

TX1 owns relation syntax and evidence examples in the ORM representation reference and the matching schema copies. TX2 documents host observations, privacy and missing data. TX3 updates the [audit](../../../../docs/how-to/audit-tool-calls.md) and [gate](../../../../docs/how-to/gate-tool-calls.md) finish examples and compatibility table. Demonstrate refusal by unsupported consumers and unchanged v7 scalar behavior.

## 6. Risks and controls

Bound relationship fan-out, concurrent events, invalidations and outstanding duties. Test the last admitted item and the next. Uncertain order must stay explicit. Recompute after replay without leaking later facts. Retain counts for agreed decisions, missing evidence, unsupported predicates and allows with no applicable rule separately. Preserve all 66 policy cases as controls.

## 7. Out of scope

No conversational intent mining, fabricated entity links, paid trial or obligation to implement the conditional provenance, repair and bounded-workflow milestones. This work supplies observations without claiming their independent authenticity.

## 8. Execution, approval and review

Use `auto=false`. The plan and close each require the project’s four-reviewer panel and an owner ruling. Wait for explicit panel selection. After the plan gate, draft one spec at a time. Bind that phase’s proof commands in `dvt-proof` and obtain approval before implementation. Each phase needs a focused check, one independent review from a different tool with an unseen legal input, refactoring review and an evidence record. Check private token capture live and at completion. Missing capture holds advancement.

Propose a 60-minute checkpoint for the first focused demonstration after approval. If it fails, record the smallest failing input and reconsider scope. No implementation budget, paid calls, certification, publication or merge is authorized here.

## 9. Verification

These are proposed acceptance tests to add with their phases. No outcome below is claimed yet.

**TX1.** Block the transfer at 130 and accept its otherwise identical ordered control. `a22_transfer_first` at 25 and `a24_unknown_flight` at 60 block. Test two reservations with overlapping flights, an out-of-order answer, a failed lookup and a later replacement. Compare every applicable rule, even when another rule already blocks.

`uv run pytest -q tests/test_trace_context.py::test_transfer_before_check --tb=short`

**TX2.** Block the upgraded-cabin and uncovered-reason cases with sufficient facts and withhold permission on missing decisive evidence. For `policy_upgraded` and `a02_insured_uncovered`, compare the original labels with enriched and unenriched runs separately. Missing evidence can prevent dispatch without reproducing a block label. A genuinely eligible business booking still passes.

`uv run pytest -q tests/test_trace_context.py::test_eligibility_observations --tb=short`

**TX3.** A scoped positive answer creates a pending duty. A later matching transfer discharges it. Distinguish earlier or unrelated transfers, repeated results and missing answers. An unfulfilled duty fails at completed finish and stays unchecked on abort or budget exhaustion. Reconcile preview, committed events, audit and final reports across the 33 labels.

`uv run pytest -q tests/test_trace_context.py::test_result_duty_lifecycle --tb=short`

On beast-3 run `uv run python scripts/test_affected.py tests/test_trace_rules.py tests/test_trace_vectors.py tests/test_trace_audit.py tests/test_runtime_monitor.py tests/test_gate_journal.py` and compare `uv run ruff check` with the base. For changes outside planning, add the [project’s structure and inventory guards](../../../../.claude/skills/process-phase/references/project.md) and check the changed component descriptions and callers. Record the input revision, commands, outputs, elapsed work and remaining failures. At close reconcile every ID, all compatibility examples and open questions against the integrated revision.

## 10. Owner decisions and open questions

1. Which host can attest original booking facts, coverage, cancellation intent and a certificate’s target?
2. May a single transfer discharge more than one duty and under what correlation key?

Propose requiring an explicit key for each beneficiary and retaining unsupported status when it cannot be observed. Keep the printed formula, the stronger policy interpretation and the dispatch action distinct in the final ledger.

<details>
<summary>DVT declarations for review</summary>

dvt-mvp {"version":1,"outcome":"Block a transfer before a required earlier check.","core":["phase-1"],"requirement":"TX1","command":"uv run pytest -q tests/test_trace_context.py::test_transfer_before_check --tb=short","expected":"Block the transfer at 130 and accept its otherwise identical ordered control.","checkpoint":"first focused run"}

dvt-plan-review {"driver":"codex"}

dvt-objectives {"version":1,"revision":"trace-context-scope-v1","clauses":{"c1":"Block a transfer before a required earlier check.","c2":"Expose the actual evidence for cancellation eligibility.","c3":"Track a duty from a successful result through session completion."},"outcomes":[{"id":"TX1","clause":"c1","phase":"phase-1","behavior":"Block the transfer at 130 and accept its otherwise identical ordered control.","kind":"live-effect","observations":["effect","outputs"]},{"id":"TX2","clause":"c2","phase":"phase-2","behavior":"Block the upgraded-cabin and uncovered-reason cases with sufficient facts and withhold permission on missing decisive evidence.","kind":"live-effect","observations":["effect","outputs"]},{"id":"TX3","clause":"c3","phase":"phase-3","behavior":"A scoped positive answer creates a pending duty. A later matching transfer discharges it.","kind":"live-effect","observations":["effect","outputs"]}]}

dvt-prerequisites {"version":1,"outcome":"Block a transfer before a required earlier check.","input":{"revision":"0c0e102e68e0ba60b0f960a3c113b23e45f8472a","path":"tests/fixtures/runtime_gate","sha256":"ff766ad33a0375c9eff6bfb99a225055cc5fdefbc400386f445c560abeb7701f"},"command":"uv run pytest -q tests/test_trace_context.py::test_transfer_before_check --tb=short","edges":[],"adoption":{"mode":"incremental","decisions":["transfer-prerequisites","related-observation","covered-eligibility","result-duty"],"consumer":"gnd.trace_rules.TraceSession.preview","application":"first"}}

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which host can attest original booking facts, coverage, cancellation intent and a certificate’s target?","May a single transfer discharge more than one duty and under what correlation key?"],"requirements":{"TX1":"uv run pytest -q tests/test_trace_context.py::test_transfer_before_check --tb=short","TX2":"uv run pytest -q tests/test_trace_context.py::test_eligibility_observations --tb=short","TX3":"uv run pytest -q tests/test_trace_context.py::test_result_duty_lifecycle --tb=short"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Only on a separate owner request","reason":"Historical replay and exhaustive inventories are outside the focused phase checks."}}

</details>
