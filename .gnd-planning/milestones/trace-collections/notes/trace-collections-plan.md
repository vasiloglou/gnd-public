# Trace collections

[Roadmap](../../../PROJECT.md#deferred-work-from-425-and-452) · [Issue #425](https://github.com/vasiloglou/gnd-public/issues/425) · 3 phases

**Draft, December 31, 2026.** Codex prepared this plan. Independent review has not run because no review instrument was selected. The owner has yet to rule on the plan and the decisions in §10.

Judge the items in a proposed booking against a single earlier profile. The same trace must account for every payment, its amount and its position when the gate runs and when the call log is replayed.

**First demonstration.** Call `Gate.preview` on the booking in `a09_split_lookups`. The two profiles together list all methods, but neither profile is a witness. A complete matching profile passes. A missing list stays undecided.

**Completion.** Account for all eight collection rules and correct the four booking decisions without a new incorrect block. Retain evidence for every rule and every remaining gap.

## 0. Binding design rules

Apply the [six project rules](../../../../.claude/skills/process-phase/references/project.md) to every phase. Make readers total on malformed input. Bound work as well as input size. Specify validation and refusal order. Share one evaluation path across callers. Keep one normative definition of each rule. Measure competing representations on the same boundary cases.

## 1. Scope, sources and authority

The baseline is GND `0c0e102e`. The table records existing behavior and inherited limits. The requirements below are proposals for this follow-up.

`gnd coverage` counts evidence for recorded claims. It cannot tell us which rule ran, why a call was allowed or whether a tool was invoked.

| Evidence | What it establishes | Phase |
|---|---|---|
| [Rule alternatives](../../trace-rule-alternatives/notes/trace-rule-alternatives-plan.md), “What we leave out”, and [closing plan](../../trace-closing/notes/trace-closing-plan.md), “Out of scope” | `tests/gate_airline.py` groups eight unexpressed rules under lists, sums and counts. `history` retains tier but drops the methods. | TC1–TC2 |
| [Formula ledger](../../trace-policy-coverage/notes/formulas.tsv), A07 and A09–A14, and [policy map](../../trace-policy-coverage/notes/policy-map.md), withheld links | A10 and A11 are formula checks. The source clauses do not establish a general balance policy. Preserve the distinction. | TC1–TC2 |
| [Runtime amendment](../../runtime-monitor/notes/phase-1b-amendment.md), contract and limits, and [saved labels](../../../../tests/fixtures/runtime_gate/scenarios.json), `policy_calls` | `tests/test_runtime_monitor.py` has nine incorrect allows after alternatives, including four booking calls. The earlier phase record had twelve. | TC3 |
| `model.trace_rules`, `semantics.trace`, `agent.tool_gate` | The v7 loader, shared session and gate already match scalar observations. The log and the adapter must carry the new values to that walk. | TC1–TC3 |
| [Project workflow](../../../../.devtools/project.md) and [open questions](../../../open-questions.md) | Apply the review, compatibility and verification gates in §§5–9. Record any unresolved question at close. | Each phase and close |

## 2. Proposed contract

Represent a collection as typed rows with a completeness flag, an operation and a source event. Preserve duplicate charge occurrences by position. Require unique method IDs within a profile. Resolve a payment by ID and declared kind on the same user’s earlier successful lookup. Validate keys, order and types before evaluating a rule. Refuse conflicting records and malformed numbers.

A known empty list, an omitted list and an incomplete list have distinct meanings. An observed counterexample can settle a universal check. If unseen rows could change the answer, report an unchecked finding and an undecided gate decision. A method missing from a complete profile fails membership. Report an overdraft only with a matched balance and a larger charge. Combining lookups would let `a09_split_lookups` pass.

## 3. Dependencies and artifact homes

Reuse `src/gnd/model/_trace.py` for validation, `trace_log.py` for ingestion, `trace_rules.py` for evaluation and `trace_service.py` for the report. Keep `gate_checker.py` as the gate adapter. Compare exact integer handling in `extensions.py` before adding arithmetic. No derivation backend is required. The first example needs only a v7 control and two existing fixture profiles. Counts, sums and cross-call context can wait.

**First consumer.** The project uses incremental adoption by default. Review `profile-covers-payments`, `payment-count-limit`, `payment-balance-limit`, `instrument-total-limit` with `gnd.trace_rules.TraceSession.preview` against `tests/fixtures/trace_policy`. Use the `first` action to model the affected behavior in the existing project. Model each supported decision and its counterexample before changing the consumer. Flag unsupported modeling decisions for the owner.

## 4. Phases, deliverables and residuals

Phase 1 delivers the first usable result. Each later phase requires the preceding demonstration and its accepted record. Each phase opens with its proposed scope clause.

### Phase 1

**TC1 · Match a complete set of payments**

**Check every payment against one earlier profile.** Carry charges and methods through the test adapter, the public log and preview. Define membership, completeness and identity once. Cover `payments_known`, A09 and the A07 update rule, including the literal certificate restriction separately from profile membership. Reject mixed users and later lookups as witnesses. Return the relevant lookup and item position.

dvt-obligation {"id":"TC1","producer":"phase-1","consumer":"phase-1"}

### Phase 2

**TC2 · Count occurrences and sum exact amounts**

**Compare counts and exact amounts per instrument.** Using the validated rows, implement A10–A14. Compare integer minor units for each entry. Count occurrences by kind, including repeated IDs, with limits of three gift entries, one certificate and one credit card. Expose a separately named per-instrument sum rule that groups by profile, currency and instrument. Keep it off in the original formula suite.

dvt-obligation {"id":"TC2","producer":"phase-2","consumer":"phase-2"}

### Phase 3

**TC3 · Compare the gate with replay**

**Reconcile all collection findings with the offline audit.** Replay every labelled prefix with the same initial facts. Compare the proposed call separately when it was never dispatched. Retain rule IDs, reasons, evidence positions, tool invocation counts and coverage across the 66 source cases. Replace only the resolved entries in the missed-call inventory.

dvt-obligation {"id":"TC3","producer":"phase-3","consumer":"phase-3"}

## 5. Documentation and compatibility

Phase 1 proposes a versioned extension to the model and log. Preserve existing v7, step and report readers and their explicit refusals. Bind schema twins and the ORM representation reference together. Phase 2 adds worked count and balance cases. Phase 3 updates [gate](../../../../docs/how-to/gate-tool-calls.md), [audit](../../../../docs/how-to/audit-tool-calls.md) and [compatibility](../../../../docs/reference/trace-compatibility.md) examples and reruns them through CLI and Python.

## 6. Risks and controls

Bound list length, cumulative items, key lengths, digits, products of lookups and items, and emitted evidence before allocation. Measure near the current 100-call, 1,000-fact and 1,000,000-work defaults. Test the limit and the next item. Exhaustion must prevent dispatch and preserve the reason. Redact payment identifiers in public examples.

## 7. Out of scope

No general query language, floating-point money, policy rewrite, live agent trial or claim of benchmark accuracy. The 33 labels informed design. They cannot measure generalization.

## 8. Execution, approval and review

Use `auto=false`. The plan and close each require the project’s four-reviewer panel and an owner ruling. Wait for explicit panel selection. After the plan gate, draft one spec at a time. Bind that phase’s proof commands in `dvt-proof` and obtain approval before implementation. Each phase needs a focused check, one independent review from a different tool with an unseen legal input, refactoring review and an evidence record. Check private token capture live and at completion. Missing capture holds advancement.

Propose a 60-minute checkpoint for the first focused demonstration after approval. If it fails, record the smallest failing input and reconsider scope. No implementation budget, paid calls, certification, publication or merge is authorized here.

## 9. Verification

These are proposed acceptance tests to add with their phases. No outcome below is claimed yet.

**TC1.** Block split lookups, allow a complete witness and return undecided for missing payments. A complete empty list has a definite result. Test a repeated key, an omitted result, wrong item type, unknown currency and an unrelated user. No denied call reaches a tool.

`uv run pytest -q tests/test_trace_collections.py::test_one_profile_must_cover_booking --tb=short`

**TC2.** Three gift charges pass, four fail, and 5,001 cents exceeds a 5,000-cent balance. Two charges of 5,000 against one balance of 5,000 pass the printed per-entry test and fail the separate total. Cover split currencies, no matching card, partial lists, old versus newer profiles, the numeric bound and one unit past it.

`uv run pytest -q tests/test_trace_collections.py::test_counts_and_exact_totals --tb=short`

**TC3.** Change two incorrect allows to block and two to undecided. `a12_four` and `a10_one_cent_over` block. `a09_payments_incomplete` and `a10_methods_incomplete` remain undecided. Track the remaining five in [trace context](../../trace-context/notes/trace-context-plan.md). Reconcile all 33 rows, including the three allowed without a rule, and explain any changed reason.

`uv run pytest -q tests/test_trace_collections.py::test_booking_gate_and_audit --tb=short`

On beast-3 run `uv run python scripts/test_affected.py tests/test_trace_policy_inventory.py tests/test_trace_rules.py tests/test_trace_audit.py tests/test_runtime_monitor.py tests/test_trace_tool_compatibility.py` and compare `uv run ruff check` with the base. For changes outside planning, add the [project’s structure and inventory guards](../../../../.claude/skills/process-phase/references/project.md) and check the changed component descriptions and callers. Record the input revision, commands, outputs, elapsed work and remaining failures. At close reconcile every ID, all compatibility examples and open questions against the integrated revision.

## 10. Owner decisions and open questions

1. Should an explicit version 8 carry the collection grammar, with v7 kept unchanged?
2. Should the per-instrument sum remain a separately selected policy alongside the printed per-entry rule?

Propose a new version only for incompatible fields and a distinct rule ID for totals. Resolve the version with trace context before either schema changes. Record final bounds from measurements at the phase 1 gate.

<details>
<summary>DVT declarations for review</summary>

dvt-mvp {"version":1,"outcome":"Check every payment against one earlier profile.","core":["phase-1"],"requirement":"TC1","command":"uv run pytest -q tests/test_trace_collections.py::test_one_profile_must_cover_booking --tb=short","expected":"Block split lookups, allow a complete witness and return undecided for missing payments.","checkpoint":"first focused run"}

dvt-plan-review {"driver":"codex"}

dvt-objectives {"version":1,"revision":"trace-collections-scope-v1","clauses":{"c1":"Check every payment against one earlier profile.","c2":"Compare counts and exact amounts per instrument.","c3":"Reconcile all collection findings with the offline audit."},"outcomes":[{"id":"TC1","clause":"c1","phase":"phase-1","behavior":"Block split lookups, allow a complete witness and return undecided for missing payments.","kind":"live-effect","observations":["effect","outputs"]},{"id":"TC2","clause":"c2","phase":"phase-2","behavior":"Three gift charges pass, four fail, and 5,001 cents exceeds a 5,000-cent balance.","kind":"live-effect","observations":["effect","outputs"]},{"id":"TC3","clause":"c3","phase":"phase-3","behavior":"Change two incorrect allows to block and two to undecided.","kind":"live-effect","observations":["effect","outputs"]}]}

dvt-prerequisites {"version":1,"outcome":"Check every payment against one earlier profile.","input":{"revision":"0c0e102e68e0ba60b0f960a3c113b23e45f8472a","path":"tests/fixtures/trace_policy","sha256":"b654651619fcf16ce5fcbaa334f7e9137ff699d7130ab5a01616448f0783f000"},"command":"uv run pytest -q tests/test_trace_collections.py::test_one_profile_must_cover_booking --tb=short","edges":[],"adoption":{"mode":"incremental","decisions":["profile-covers-payments","payment-count-limit","payment-balance-limit","instrument-total-limit"],"consumer":"gnd.trace_rules.TraceSession.preview","application":"first"}}

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Should an explicit version 8 carry the collection grammar, with v7 kept unchanged?","Should the per-instrument sum remain a separately selected policy alongside the printed per-entry rule?"],"requirements":{"TC1":"uv run pytest -q tests/test_trace_collections.py::test_one_profile_must_cover_booking --tb=short","TC2":"uv run pytest -q tests/test_trace_collections.py::test_counts_and_exact_totals --tb=short","TC3":"uv run pytest -q tests/test_trace_collections.py::test_booking_gate_and_audit --tb=short"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Only on a separate owner request","reason":"Historical replay and exhaustive inventories are outside the focused phase checks."}}

</details>
