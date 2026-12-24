# Milestone 21's contract r4, read for the gate

December 23, 2026 · [pinned copy](inputs/trace-interface-r4.md) of `trace-interface.md` at cec3e3bf. Read only; nothing was run. The reading of r3 is in Git at 22fb8902.

**Result.** r4 changes no verdict rule and nothing in it stops the gate. It does not answer the one open request below. Our one objection (N1, state checks stopping for good after a timeout) is accepted: judging resumes once the write is settled, and lookups declared with `effects: []` never stop it.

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

## Seen in milestone 21's branch

December 23, 2026, in a scratch copy, not a promise of its contract. The contract is now r6; r5 and r6 change reasons and no verdict. Part 1a stays on the pinned r4. `TraceModel.trace_rules` is a public property there and gives each rule's `id`, `type` and `modality`. That would answer request 2 and half of request 1. **Still missing: each operation's `id` and whether it declares effects or preconditions.**

## Open requests

**1. A public list of rules and operations.** Found by the plan panel. The gate must know which trace rules exist to notice that a report misses one, and which operations declare effects to refuse a false `read_only` entry. Contract r4 keeps the model inside `TraceModel` private. Requested: read-only access to each trace rule's `id`, `type` and `modality`, and each operation's `id` and whether it declares effects or preconditions. Part 1b cannot start without it. It would also settle request 2.

**2. The type of a pending rule**, asked twice.

A `pending` entry has `rule`, `about` and `reason`, but not the rule's `type`. The gate must tell a duty (never blocks) from a rule about the call's own result (blocks), and for a proposed call both wait for a result. The model inside a `TraceModel` is private, so the gate cannot look the type up. **Please add `type` to `pending` entries**, as findings have. Without it the gate treats every pending rule as `needs-result`, which blocks every call that starts a duty.

First asked for r3, asked again on December 23, 2026 after r4. Two scenarios depend on it: `duty_open_does_not_block` and `duty_never_met`.
