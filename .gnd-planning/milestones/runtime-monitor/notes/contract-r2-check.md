# Milestone 21's contract r2, read for the gate

December 23, 2026 · contract at 1f559986 on `claude/trace-audit-393092`, `trace-interface.md`. Read only; nothing was run. The plan is not yet amended: the contract is still under review.

**Result.** Every "must" is answered yes, some under another name. One rule must change before the gate can recover from a timeout.

## Needs a change in milestone 21

**N1 · State checks stop for good after one unsettled call.** Contract section 3, "State checks": at the first call not settled before the next `call` event, "these checks stop there". Two ordinary sessions run into this:

| Session | What the contract gives | What the gate needs |
|---|---|---|
| A lookup without effects times out. The agent repeats it, gets an answer and cancels (`lookup_times_out`) | The state counts as unknown from the first lookup on, so the cancellation is `unchecked` | A call whose operation declares no effects cannot change the state, so checks go on |
| A write times out. A lookup shows what happened. The host settles the write. The next write is requested | The lookup came before the settlement, so checks stopped there. Every later write is `unchecked` until the session ends | Once the `unknown` is settled, checks resume for calls sent after that point |

Looking up what happened is exactly how a timeout gets settled, so the second row is the normal path. The gate would stay safe, but each timeout would end the useful session. Findings already made need not change.

## Changes to our plan, at the plan gate

| Contract | Effect here |
|---|---|
| Models with trace rules load with `load_trace_model`; the check needs a starting population | `Gate.open` takes a policy and a population |
| `awaiting-result` is a `pending` entry | Our `needs-result` reads `pending`, not `unchecked`. An open `requires-later` duty is also `pending` and must not block |
| `not_applicable` replaces `vacuous` for trace rules | `no-rule-applies` needs every trace rule there **and** no precondition or snapshot rule that applied |
| `max_work` does not bound the state checks | Only the deadline catches a slow state check, after it has finished. The gate stays safe but can be slow. Limit the population size and measure |
| A snapshot rule over a computed relation keeps exit 4 (X4 deferred) | Read rule verdicts and never the exit code, as planned |
| Trace rules cannot count, or offer alternatives | The 33 policy rows use snapshot rules over facts. Those reports do not name the call they are about. Phase 1 runs the rows it can express with operations and lists the others as unsupported |
| `budget-exhausted`, `call_id`, `bindings` | Spelling in the spec and in the test adapter |
| The refusal in `gnd exp run` ships with milestone 21 | R1 becomes a test and documentation |

E2, E5, F1, F3 and F4 are all yes, so no fallback in plan section 3 is needed.
