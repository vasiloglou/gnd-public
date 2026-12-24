# Phase 1 · Gate one tool call

Spec r6 · December 23, 2026 · Ruling: [phase 1 decision](phase-1-gate.md). The plan panel read r5 beside the plan. Written against milestone 21's [contract r4](inputs/trace-interface-r4.md). Two parts: **1a** needs no evaluator and starts after the plan and spec rulings. **1b** starts when milestone 21's evaluator and a public list of rules and operations are on this branch.

## 2. Provenance

[Plan r6](runtime-monitor-plan.md), whose section 2 is the only home of the decision rules. [Request to milestone 21](interface-from-trace-audit.md) and [our reading of its contract r4](contract-check.md). Base 95b2a945. No earlier phase in this milestone.

## 3. Obligations

| ID | Obligation | Shown by |
|---|---|---|
| C1 | Zero calls unless allowed; one call per permit; history unchanged on denial | 1b: tests T1 to T8 with the real checker |
| C2a | Offline replay gives the same decision for every prefix | 1b: test T9 |
| none yet | The mechanics behind C1 | 1a: tests T4 to T8, T10 (counts only), T11 and T12 with the test double |

## 4. Standing rules applied

| Rule | Here |
|---|---|
| Total over any input | `preview` returns a decision for any JSON value as a call: wrong types, huge integers, `NaN`, deep nesting. It never raises for bad agent input |
| A cap bounds the document, not the work | `max_work` is always passed and bounds trace rules. Calls and facts are counted before a check starts. A time-bound test runs `preview` at both limits |
| Stated order of checks | The table in plan section 2, tested where two rows apply at once |
| One walk over all kinds | One function turns a report into a decision. It walks every rule once |
| One home for prose | The decision table stays in the plan until the guide ships, then the guide owns it |
| Fields defined over canonical JSON | Digests come from milestone 21's functions; none is written here |

## 5. Goal

A Python program can put GND between an agent and its tools. The smallest complete use:

```python
from gnd.gate import Gate, GateSettings
from gnd.trace import load_trace_model, load_trace_population

policy = load_trace_model("model.orm.yaml")
population = load_trace_population(policy, "start.pop.yaml")
gate = Gate.open("sessions/S1", policy, population, session="S1",
                 settings=GateSettings(read_only={"check_no_flown"}))
call = {"call_id": "c1", "op": "cancel_reservation", "bindings": {"reservation": "R01"}}
decision = gate.preview(call)
if decision.permit:
    outcome = gate.dispatch(decision.permit, call, tool)
else:
    print(decision.reason, decision.rules)
```

Names inside `call` are milestone 21's. The scenario file uses `id` and `arguments`; one small test adapter renames them.

## 6. Design

### Module

`src/gnd/gate.py`, one module, no command.

| Name | Does |
|---|---|
| `GateSettings` | `read_only`, `audit_after`, `max_work`, `max_calls`, `max_facts`, `check_deadline`. Refuses tools and rules the model does not have, a `read_only` operation with effects, and `audit_after` on a writing tool |
| `Gate.open` | Creates a session, or reopens one and verifies every entry. Checks the log once and refuses what the checker refuses, such as `trace:helper-inputs-uncovered` |
| `preview(call)` | Returns a `Decision`. No history change |
| `dispatch(permit, call, tool)` | Uses the permit, runs the tool once, records the outcome |
| `reconcile(call_id, outcome, result=None, source=...)` | Settles one unknown outcome |
| `recover(call_id, source=...)` | Records `unknown` for a call left open by a crash |
| `finish(status)` | Ends the session and returns the completion report |
| `log()` | The history in milestone 21's format |
| `ToolRefused` | Raised by a tool wrapper to say "nothing happened" |

`Decision` holds `decision`, `reason`, `rules`, `missing` (call ID and field), `warnings`, `audit_after`, `revision` and `permit`. The permit is `None` unless the decision is `allow`. Values never appear in it. `bool(decision)` raises an error, because `if decision:` would treat a block as true.

### The two parts

| | 1a | 1b |
|---|---|---|
| Product code | All of `gate.py`, except the calls into milestone 21's modules | Those calls |
| Checker in tests | `tests/gate_double.py`, a test double written from the pinned contract | The real one |
| Tests | `tests/test_gate_journal.py` | `tests/test_runtime_monitor.py`, and the 1a tests again |

`gate.py` reaches milestone 21 in one place: a private class with five methods (digest the model and facts, list the rules and operations, digest a call, digest a log, judge). The list gives each trace rule's ID, type and modality, and each operation's name and whether it has effects or preconditions. Contract r4 has no public source for it, and the double says so in its first line. In 1a its methods raise `CheckerUnavailable`. So the shipped module opens no session, and a test proves that. The double replaces that class by a test patch. `Gate` has no argument, setting or environment variable that selects another checker.

The double answers from a table of prepared reports in the shape of contract section 4. It does not evaluate rules. In 1b every prepared report is compared with the real checker's report for the same log. A difference is a finding, not a label to update.

### Journal

One folder per session, readable by its owner only. Each entry is one file, named by its position. It holds the digest of the entries before it and is created with the existing create-once function.

- That creation decides every race. The loser gets "file exists" and runs nothing.
- `dispatch`, `reconcile`, `recover` and `finish` hold an exclusive `flock` on the session's lock file, without waiting for it. `dispatch` holds it until the outcome is written. A caller that does not get it is refused: `used` or `stale` for a permit, an error for a host action.
- Entry 0 holds the digests of the model, the starting facts and the settings.
- The entry for a call is complete and flushed to disk before the tool starts.
- If the entry cannot be written, the tool does not start. If the outcome cannot be written, the call stays open and everything after it is blocked.
- Reopening refuses a gap, an unexpected file, a changed entry, or another model, set of starting facts or settings. It ignores a regular file whose name is exactly the writer's staging name for an entry position (`.gnd-staging-ENTRY-` and 16 hexadecimal digits). It never reads such a file.
- Blocked and undecided previews are written to a separate `attempts/` folder without values. If that write fails the decision stands.

### From report to decision

One call to `api.transition` with `proposed` returns both halves. An `allow` is built in one place and needs all of these:

1. The size limits hold before the check, and the deadline after it.
2. The input was not refused (exit 3). No other exit code is read. `trace:precondition-inputs-uncovered` becomes `missing-evidence`; a refusal about the proposed call itself becomes `invalid-request`; any other refusal becomes `check-failed`.
3. Trace half: every trace rule appears exactly once for the proposed call, in `findings`, `pending` or `not_applicable`. Each alethic finding is `pass`. A deontic finding never decides; one that is not `pass` becomes a warning. A `pending` rule stops the call with `needs-result`, except when the list says that it is `requires-later` or deontic, or when the host named it in `audit_after` for this tool. If the list does not state type or modality, only the last case can occur. The pending reason is never used, because both kinds may share it.
4. State half: `start_state` of the proposed call is `known`, unless the operation has neither preconditions nor effects. `state.complete` is not read; it is about the whole log. The call's step is in the inner report. Every alethic entry of that step is `pass` or `vacuous`, whatever its kind: `precondition`, `dynamic-rule`, `create-freshness`, `retract-target`, `intermediate-unloadable`. A `fail` is row 8 and an `unchecked` is row 9. An entry of an unknown kind, modality or verdict is `check-failed`. For an operation with effects, the same holds for every state rule after the call. A precondition that holds leaves no entry, so a missing one cannot be noticed.
5. Every verdict and reason is one the gate knows.

A missing half counts as `check-failed`. Findings about earlier calls feed only row 6 of the decision table. For state rules the gate compares the state before the call with the state after it, from the same report.

### Threads and processes

A lock guards one `Gate` object. Two objects on one folder, in one process or two, meet at the journal. The tool runs outside the lock, with the open call visible to all.

### Not decided here

`os.link` and `flock` semantics on network file systems are not claimed. The writer is `publish_leaf_atomic` with mode 0600 in a folder with mode 0700. In 40 two-process races on it, one writer won each time, the file had mode 0600 and no working file was left. A lost race is told apart from another storage error by the `FileExistsError` behind the `ArtifactError`, not by its message.

## 7. Decision used

Plan question Q1, with its cautious answer. Q2 to Q4 likewise.

## 8. Tests and acceptance

The fake tool counts attempts and effects separately and can raise, time out, return a bad result or stop the process before or after its effect. Expected decisions are in [`scenarios.json`](../../../../tests/fixtures/runtime_gate/scenarios.json), committed before any checker ran on them. A second reader labelled 63 of the 86 lifecycle scenarios from the contract alone, before any run: [reading](second-reading.md). Three rows have `without_rule_types`: the answer when the list does not state the pending rule's type or modality. 1a tests both answers. The 33 policy rows rest on milestone 19's frozen labels and have had one reader as gate decisions. A label may change later only with a written reason.

| Test | Shows |
|---|---|
| T11 no checker (1a) | The shipped module without the double: `Gate.open` is refused, no session folder is left, no tool runs |
| T1 first result | Block with the rule name and zero calls, then one call |
| T2 policy cases | Every row under `policy_calls` that the contract can express. The test lists the others by name with the reason, and fails if that list changes |
| T3 lifecycle | Every row under `lifecycle`: decision, reason, attempts, effects, history growth |
| T4 thread race | 100 rounds of two threads on one permit, and of two permits for one history: one effect each round |
| T5 process race | The same with two processes, 20 rounds |
| T6 crash points | Process killed before the entry, between entry and tool, between tool and outcome, and inside the writer before and after the link, for the call and for the outcome. Reopen always works, and never a second effect |
| T12 host actions on a running call | `recover`, `reconcile` and `finish` from a second process while the tool runs: all refused. After the first process is killed, `recover` works |
| T7 checker faults | A stub checker that raises, is late, drops or repeats a trace rule, drops the call's step, returns an unknown word or kind, exit 3, or exit 0 with an `unchecked` rule. Each kind of entry in the state half fails and is `unchecked` once. Never `allow`. The reverse: a compliant session with a computed relation exits 4 and is allowed |
| T8 hostile calls | Generated JSON values as calls, and values that change type but look alike. No exception, no effect |
| T9 parity | For each prefix of each scenario history: `gnd check` on the exported log gives the findings that the gate recorded for each call that ran. The decisions are compared with the labels, not with a second run of the gate's code. In the full log, `requires-earlier` and precondition findings about that call are the same. The two rule types that wait for a result are compared once they are decided |
| T10 size and time | `preview` at the limits for calls and facts finishes inside a bound fixed after the first measurement, which also sets the default limits. The step of the proposed call is found through `step` in its `calls` entry. One call or fact above a limit is `undecided`, and the checker is never started |

T7 and one test in T3 must fail when the row-9 check is removed; the record shows that run.

Gates: the 1a or 1b command in plan section 9, the guard list, affected tests, component index, and `ruff` on the new files.

## 9. Out of scope

Generated projects, `gnd exp run`, measurements on recorded runs, the guide.

## 10. Size

About 450 lines of product code and 600 of tests. Above 650 product lines, stop and split reconcile and recover into their own phase. No paid calls and no network.

## 11. Approval

One spec ruling, recorded after the plan ruling, covers 1a and 1b. If the evaluator differs from contract r4 where the gate reads it, 1b waits for an amended ruling. Before coding: bind the exact revision, and check that token capture is armed.
