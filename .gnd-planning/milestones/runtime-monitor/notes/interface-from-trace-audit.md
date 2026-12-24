# What the gate needs from milestone 21

Milestone 22 to milestone 21 · December 23, 2026 · a request, not a ruling. Milestone 21 owns the contract and may rename anything. **Must** means the gate cannot be safe without it. **Should** has a workaround on our side.

The gate asks one question before each tool call: "given what has happened so far, may this call run?" It asks your checker, with no judge of its own. Offline replay of the same log must give the same answer.

## 1. Event log

| ID | Need | Why |
|---|---|---|
| E1 must | Append-only entries in a stated order. A later entry never edits an earlier one | "The log as it was at call 7" must be a prefix, or replay cannot be compared |
| E2 must | A call and its outcome can arrive separately. An outcome names its call ID. A call without an outcome is legal | We write the call down **before** running the tool. After a crash, that entry is all there is |
| E3 must | Outcome states: `succeeded`, `failed` (known to have had no effect), `unknown` (it may have had an effect) | A timeout is not a failure. Treating it as one invites a second write |
| E4 must | One later entry may settle an `unknown` outcome. A second, conflicting one is refused | Reconciliation after a timeout |
| E5 must | One missing result, or one missing field of a result, can be marked on that call alone. Missing, `null`, `false` and an empty list stay four different things | Milestone 19's `per-call-unknown` gap: today one missing answer makes every call undecided |
| E6 must | A **proposed** call can be judged without being in the log | A blocked proposal must never enter the history |
| E7 must | Unique call IDs. Unknown operations, unknown or missing arguments, wrong types and unknown result fields are refused with the call ID | The proposal comes from a language model |
| E8 must | A shipped function gives the digest of a log prefix, and one gives the digest of one call's typed arguments. Both over canonical JSON, with the empty case defined | A permission is tied to them. Two implementations would drift |
| E9 must | The log carries the model digest and a session ID, and is refused against another model | No reuse across sessions or policy versions |
| E10 must | An end entry with `completed`, `aborted` or `budget_exhausted`. The same end twice is harmless; a different one is refused | Your repeated-finish case |
| E11 should | Event positions count from 1 everywhere, including shape errors (gap G6) | Otherwise we map errors to events ourselves |

Separate `call`, `outcome` and `end` entries satisfy E1 to E4 directly. If you prefer one record per call, please say how a prefix taken while a call is running looks.

## 2. Checking API

Proposed shape; names are yours:

```python
check_trace(model, log, *, proposed=None, max_work=...) -> dict
```

| ID | Need | Why |
|---|---|---|
| A1 must | A public Python function over a loaded `Model` and in-memory entries: no files, no subprocess, no hidden state, no input changed | Called before every tool call |
| A2 must | Same inputs, same findings. The CLI gives the same findings for the same log | Parity is a completion criterion |
| A3 must | `proposed=None` audits the log. With `proposed`, it judges that call against the log, before any result exists | One evaluator for both uses |
| A4 must | Judging call k with the first k-1 calls gives the same findings about call k as replaying any longer log, unless a later entry settles something that was unknown then | Prefix parity. **Please list any rule form for which this is false** |
| A5 must | A work limit that ends in an explicit `unchecked` with its own reason, never a partial `pass` | We cannot safely kill a Python call. A slow check must end as "cannot decide" |
| A6 should | A second call in one process may reuse earlier work, with equal findings | We start with full replay and measure |

## 3. Findings

| ID | Need | Why |
|---|---|---|
| F1 must | Each finding has rule ID, modality, verdict, `about` (the ID of the call it judges) and `evidence` (IDs of the calls it relied on) | In the 200 recorded airline runs, judging the whole history flags 281 calls; judging only the current one flags 134. The gate needs the second and the audit needs the first |
| F2 must | `unchecked` has a machine-readable reason, and names the call and field that were missing | The gate tells the agent what to look up |
| F3 must | Three reasons stay apart: missing earlier data; **the proposed call's own result does not exist yet**; work limit reached | They lead to different next steps |
| F4 must | `vacuous` only when it is known that the rule does not apply. If the missing data could make it apply, the verdict is `unchecked` | Otherwise "no data" reads as "no rule applies", and the call runs. Milestone 19's case `a09_payments_incomplete` passes wrongly this way today |
| F5 must | A computed helper relation over incomplete facts gives `unchecked`, not `pass` or `fail` | Same gap, `helper-false-pass` |
| F6 must | Every rule of the model appears once per judged call with a verdict, or in a list of rules that were not evaluated | A rule skipped in silence would look like permission |
| F7 must | Open end-of-session duties are reported as `pending` until the end entry, not as `fail` | They must not block an unfinished session |
| F8 must | Values are withheld by default. Rule IDs, call IDs and field names stay | Gate decisions are logged and shown to the agent |
| F9 should | A finding tells a rule about calls apart from a rule about the state after the result | We judge the second kind when the result is recorded |

## 4. Exit behaviour

| ID | Need | Why |
|---|---|---|
| X1 must | Keep today's meaning: 1 fail, 4 unchecked, 2 vacuous only, 0 clean, 3 refused input; 1 wins over 4 | Existing consumers |
| X2 must | The Python result has the per-rule verdicts. The gate reads those and **never the exit code** | A compliant history can exit 4: when a state rule reads a computed relation that `covers` leaves out and no tool can change its inputs. With the relation covered it exits 0 (corrected December 24, 2026) |
| X3 must | Refused input is a returned `exit_code: 3` with issues, as in `gnd.api.transition`, not a partial report | We turn it into a block |
| X4 should | A compliant history with a helper rule stops exiting 4 | Milestone 19's `helper-exit-code` |

## 5. One thing that crosses our milestones

`gnd exp run` owes a refusal of trace rules, and milestone 20 gave that to us. But the day your schema accepts a trace rule, `gnd exp run` stops refusing it by accident. If our fix lands later, sessions run with a rule nobody checks.

**Request:** if you add a rule kind or a model section, ship one shared helper that says "this tool does not support trace rules" and call it in `gnd exp run` in the same change. We own the test `tests/test_runtime_monitor.py::test_refusal[exp-run]` and the documentation. If you add no syntax, tell us: then there is nothing to refuse, and the pending entry closes with that reason.

## 6. What we do not need

Timestamps, live tool access, temporal formulas beyond the measured cases, value origin (milestone 23) or repair advice (milestone 24). We write the storage, locking, permissions and dispatch.

## 7. What we need back

The committed path of your contract, plus a yes, no or renamed for each **must**. The ones most likely to change our design are E2, E5, A4, F1, F3 and F4.
