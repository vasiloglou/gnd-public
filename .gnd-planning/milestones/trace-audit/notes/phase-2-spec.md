# Phase 2 · Rules over several calls

## 1. Status

Draft r1 · December 23, 2026. Ruling: phase-2-gate.md, once recorded.

## 2. Provenance

The [plan](trace-audit-plan.md) (sections 2, 4, 6, 9) and the [interface contract](trace-interface.md). The nine shared [vectors](../../../../tests/fixtures/trace-compatibility/v1/vectors.json). Phase 1's record.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| C3 | Shared vectors and labelled cases match in the CLI, `api.transition`, `check_trace` and `TraceSession` | T1, T2 |
| C4 | Equal to an exhaustive evaluator; a proposed call gets the findings of every longer log; call by call equals whole log; long logs stay in bounds | T3 to T6 |
| Contract §5 | `TraceSession`, `check_trace`, `max_work` | T5 to T8 |
| Plan §6 | `gnd validate --trace` prints each rule in words, with its `invalidated_by` | T9 |
| Phase 1 | A call log for a model with trace rules is refused until now | Refusal removed, its test replaced |

## 4. Standing rules

1. One evaluator. Batch, session and proposed calls use the same code.
2. Unknown is decided in one place: whether a fact holds, and whether a call counts.
3. Labels come first and are committed before the evaluator. A second reader labels them again without seeing the first labels.
4. Messages hold IDs and field names, never values.
5. General rule, not examples: the evaluator never looks at an operation or fact type by name.

## 5. Goal

`gnd check MODEL --pre PRE --steps LOG` judges the trace rules of the model, and Python can do the same call by call.

## 6. Design

`src/gnd/trace_rules.py` holds the evaluator. `gnd.trace` exports it. The plan named `trace.py` as its home, but the report service needs the evaluator, and `trace.py` exports the loaders of that service.

**Does a fact hold?** Take the calls that could touch the fact and are known or possible at that moment. A call that was settled as failed does not count. A later call hides an earlier one if it was sent after the earlier one was settled and it certainly happened. If all remaining calls, and the starting population where nothing hides it, agree, the answer is known. Otherwise it is unknown. A fact type outside `covers` starts as unknown.

**Does an earlier call count?** The conditions of the contract, each with three values. One false condition decides. One table of conditions serves the verdict, the reason, the cause and the evidence.

**Which reason?** Contract section 3, "One reason per finding", new in r5.

**Speed.** Calls are indexed by operation and by the arguments that the rule compares; writes and starting facts by fact type and one bound role. Every candidate looked at costs one unit of `max_work`.

## 7. Decisions

| ID | Question | Ruling |
|---|---|---|
| D1 | Two overlapping writes agree on the fact. Is it known? | Yes. Order cannot change it. The contract says a call clouds what it *could have changed*. |
| D2 | A failed read-back, or a failed check | Counts as absent, because it says nothing. |
| D3 | Which candidate is named when several miss? | The one that met the most conditions, then the latest. That is what a repair needs. |
| D4 | Partial history: which reason? | The reason of a listed call that could still decide the rule, else `trace:partial-history`. |
| D5 | Does `check_trace` exit 4 when `state.complete` is false? | No. It judges trace rules only. `api.transition` and the CLI do. |
| D6 | Several calls could each be the witness, and one of them must be | `unchecked`. The evaluator looks at one call at a time. It is cautious here, never wrong. |

## 8. Tests

`rule-cases.json` and `rule-labels.json` in `tests/fixtures/trace-audit/` are the answer key: 79 cases.

| ID | Case | Expected |
|---|---|---|
| T1 | The nine vectors, moved to a version 7 model with results | The verdict and the event of each vector |
| T2 | 79 labelled cases in the CLI, `api.transition`, `check_trace` and `TraceSession` | All fields of each finding, and the exit code |
| T3 | Generated histories of up to five calls, compared with a separate evaluator that lists every possible order, outcome and missing value | Never a different `pass` or `fail`. `unchecked` only where the possible worlds disagree, or under D6 |
| T4 | Every prefix: `preview` of the next call, and the finding of that call in the full log | Equal for `requires-earlier` |
| T5 | `record` event by event, and `check_trace` over the whole | The same findings |
| T6 | 2,000 calls with repeated arguments | Under a time bound, and the work grows no faster than the pairs that share an object |
| T7 | `max_work` too small | `unchecked` with `trace:work-limit`; never a `pass` that a larger limit would not give |
| T8 | A refused event in `record` | `TraceLogError`; the session and all later answers are as without it |
| T9 | Rules in words | One sentence per rule, `invalidated_by: []` stated in words |
| T10 | Every rule appears once for every call | Property over all cases |

Commands: plan section 9.

## 9. Out of scope

G2 and the user documentation (phase 3). Dispatch, permission and concurrency (milestone 22).

## 10. Size and blockers

dvt-estimate {"source":[450,800],"tests":[400,800],"fixtures":[150,500],"generated":[0,200]}

No blocker.

## 11. Approval instrument

Corpus first, as in phase 1.
