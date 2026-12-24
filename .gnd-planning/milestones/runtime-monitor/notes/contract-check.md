# Milestone 21's contract r4, read for the gate

December 23, 2026 · [pinned copy](inputs/trace-interface-r4.md) of `trace-interface.md` at cec3e3bf. Read only; nothing was run. The reading of r3 is in Git at 22fb8902.

**Result.** r4 changes no verdict rule and nothing in it stops the gate. It does not answer the requests below; r7 does. Our one objection (N1, state checks stopping for good after a timeout) is accepted: judging resumes once the write is settled, and lookups declared with `effects: []` never stop it.

| New in r4 | Effect here |
|---|---|
| `issues_total` beside the list of issues | The gate names the first issue and the total |
| The inner report can be version 11 | The gate reads the fields it needs from any version the contract names, and answers `check-failed` for another |
| `effects` is `none` for a proposed read | Not read by the gate |
| Unchanged, and missed here until the plan panel: the inner step reports change rules, `create-freshness`, `retract-target` and `intermediate-unloadable` beside preconditions | All alethic entries of the call's step decide, whatever their kind |
| `reference_populations` with a call log is refused with `trace:unsupported-section` | `Gate.open` refuses such a model |
| The order of reasons under `state.about` is fixed | Not read by the gate |

| Since r3 | Effect here |
|---|---|
| Models with trace rules load with `load_trace_model`, starting facts with `load_trace_population` | `Gate.open` takes both |
| `start_state` on the proposed call; `state.complete` for the whole log | The gate reads the first and never the second |
| `requires-earlier` and preconditions are fixed when a call is sent. `result-matches-state` and `requires-later` are `pending` for a proposed call | The first two decide. A pending `result-matches-state` is `needs-result`. A pending `requires-later` never blocks, once its type is sent |
| `trace:precondition-inputs-uncovered` appears only when such a call is proposed | `undecided`, with the fact type named. New scenario |
| `trace:helper-inputs-uncovered` depends on the starting facts only | `Gate.open` checks the empty log, so the host learns at the start |
| `not_applicable` replaces `vacuous` for trace rules | `no-rule-applies` needs every trace rule there, and no precondition or state rule that applied |
| `max_work` does not bound the state checks | Size limits before the check, the deadline after it |
| Pending work gives exit 4, as does a computed relation | The gate never reads the exit code |
| An outcome after `end` revises nothing | `reconcile` after `finish` records and changes no finding |
| A partial history gives few passes | The gate always writes a complete history, which a call outside the gate makes untrue |
| Trace rules cannot count, or offer alternatives | Phase 1 runs the policy rows it can express and lists the others as unsupported |
| The refusal in `gnd exp run` ships with milestone 21 | R1 is a test and documentation |

## Contract r7 answers both requests

December 23, 2026 · Read at dad6e4f7 on `claude/trace-audit-393092` (`trace-interface.md`, SHA-256 `6c69d7e168f4fdbb621bbb75e97447a7410fbe0549fc97ea4b43a7ec3770680e`). Checked in that commit's code and report schema; nothing was run. Not merged here, and part 1a stays on the pinned r4.

| r7 | Effect on 1b |
|---|---|
| `TraceModel.trace_rules`: each rule's `id`, `type` and `modality` | Fills the gate's rule list. A pending duty never blocks |
| `TraceModel.declared_operations`: `id`, `effects`, `preconditions` | Fills the gate's operation list |
| `type` is required on `pending` entries | Can be compared with the rule list |
| No verdict changed since r4. r5 and r6 fix the choice of reasons | 1b compares the gate's list of reasons with r7, and pins r7, before any code |
| No list of snapshot rules and change rules | Not requested. The gate notices a snapshot rule that disappears between two states of one report. It cannot notice one that is missing from the whole report, or a missing change rule. This is a known limit, like a precondition that holds |

## A first look with the real evaluator

December 23, 2026 · In a scratch copy of milestone 21 at 114ce5b9, with a throwaway connection to the unchanged `gate.py`. This is not part 1b and shows no criterion. Milestone 21 says its evaluator is not reviewed yet and a verdict may still change.

The reader understood nine trace-rule reports. Ten small sessions gave the decisions of the plan: no check, a flown flight, a missing field, a flight moved after the check, a timeout that is later settled, a rule about the call's own result with and without `audit_after`, an open duty, and two sets of incomplete starting facts. No tool ran without `allow`.

Two points to settle before 1b:

1. **`api.transition` does not take `max_work`.** The contract gives it only to `check_trace` and `TraceSession`. Our spec says that it is always passed. Until that changes, the default of 1,000,000 applies and the `max_work` setting has no effect. Requested from milestone 21: accept it in `api.transition`.
2. **Uncovered status facts.** When the operation with the precondition also changes the uncovered fact, the refusal was `transition:frame-coverage`, not `trace:precondition-inputs-uncovered`. The gate answers `undecided` / `check-failed`; the scenario `precondition_facts_not_covered` expects `undecided` / `missing-evidence`. Both stop the call. The label or the gate's list of coverage refusals needs a written decision in the 1b amendment.

Part 1b waits for the coordinating session to bring the evaluator to this branch, and for the owner's answers on review and size.

## Requests, both answered in r7

**1. A public list of rules and operations.** Found by the plan panel. The gate must know which trace rules exist to notice that a report misses one, and which operations declare effects to refuse a false `read_only` entry. Contract r4 keeps the model inside `TraceModel` private. Requested: read-only access to each trace rule's `id`, `type` and `modality`, and each operation's `id` and whether it declares effects or preconditions. Part 1b cannot start without it. It would also settle request 2.

**2. The type of a pending rule**, asked twice.

A `pending` entry has `rule`, `about` and `reason`, but not the rule's `type`. The gate must tell a duty (never blocks) from a rule about the call's own result (blocks), and for a proposed call both wait for a result. The model inside a `TraceModel` is private, so the gate cannot look the type up. **Please add `type` to `pending` entries**, as findings have. Without it the gate treats every pending rule as `needs-result`, which blocks every call that starts a duty.

First asked for r3, asked again on December 23, 2026 after r4. Two scenarios depend on it: `duty_open_does_not_block` and `duty_never_met`.
