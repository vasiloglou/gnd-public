# Phase 1 · Call log and refusals

## 1. Status

Draft r3 · December 23, 2026. Ruling: [phase-1-gate.md](phase-1-gate.md), once recorded. Draft r1 of December 13 is in history at e7549599.

## 2. Provenance

The [plan](trace-audit-plan.md) (sections 2 to 6 and 9) and the [interface contract](trace-interface.md), which owns every format, message ID and verdict rule. Milestone 20's [consumer list](../../../../tests/fixtures/trace-compatibility/consumers.json) and [pending list](../../../../tests/fixtures/trace-compatibility/v1/pending.json).

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| C1 | Legacy walks byte for byte; one case per refusal; missing, `false`, `null` and `[]` differ; equal calls stay two; every prefix accepted | T1 to T6 |
| C2 | Every listed consumer refuses version 7 and names the cause | T7, T8 |
| Plan §2 | One refusal in the shared loader, second entry point for supported callers | §6 Loader |
| G6 | Schema 2 counts from 1 and names the call | T5 |
| Task | The refusal ships with the format, `gnd exp run` included | T7 |
| Coordinator | Take the merged G1 fix (524e35ca) before implementation | §10 |

## 4. Standing rules

1. Total over arbitrary bytes: the log goes through the bounded steps reader. Shape comes before any field access.
2. Validation order is fixed in contract section 2 and tested with logs that carry two defects.
3. One home: operation and argument checks stay in `operation_binding_issues`; type checks use the population's predicate table; atoms use `patterns`.
4. General rule, not examples: helper coverage uses the model's own derivation closure.
5. No value of an argument or result in any message of a schema 2 log.
6. Measure: legacy bytes are compared with the baseline commit, not with a copy made afterwards.

## 5. Goal

`gnd check MODEL --pre PRE --steps LOG` reads a call log, replays the state checks over it and writes report 18. Every other reader refuses a version 7 model.

## 6. Design

### Loader

- The model schema accepts version 7, operation `results`, `effects: []` and `trace_rules`, each only with version 7.
- `src/gnd/trace_model.py` holds the semantic checks of `results` and `trace_rules`, the `TraceModel` class and `trace_rules_digest`.
- `_finish_model` validates a version 7 document in full, builds the `TraceModel` and raises `TraceModelUnsupportedError` that carries it. `load_trace_model` calls `load_model` and takes the carried object. So one line decides, and a new reader is refused by default.
- `TraceModelUnsupportedError` is a `ModelValidationError`. Existing handlers therefore print the issue and exit 3. Readers that hide the cause today get the cause added.
- `refuse_trace_document` is called by the readers that parse a document without the loader: `export/pyrel_runtime.py` and the packaged `validate_model.py`.

### Log

`src/gnd/trace_log.py` reads a log in two ways with the same functions: the whole document, group by group, and one event at a time for phase 2. Its shape has its own schema file, `call-log.schema.json`, so the schema 1 file and its messages do not change.

`src/gnd/trace_service.py` owns the route: it decides by `steps_schema` and by the type of the model, runs the gates, replays the state and builds report 18.

### State replay

`_evaluate_to_state` gets one optional argument, the positions of calls without effects. For those, preconditions are judged and effects and dynamic rules are left out. The default keeps today's behaviour. A call that is not judged is left out of the replayed steps; it declares no effects, so nothing is lost. The replay ends for good when two calls with effects overlap.

`start_state`, `effects`, `step` and `state.complete` are computed by one pass over the events in `trace_log.py`, before the replay runs.

### Trace rules before phase 2

A model with trace rules loads, and `gnd validate` accepts it. `gnd check` on a call log refuses it with `trace:unsupported-reader` until phase 2 adds the evaluator. A rule is never accepted and ignored.

## 7. Decisions

| ID | Question | Ruling |
|---|---|---|
| D1 | Extend `steps.schema.json` or add a file? | Add a file. Legacy messages stay byte for byte. The plan named the old file. |
| D2 | May a read-only operation have no effects? | Yes in version 7: `effects: []`. Until now an author had to invent a fact such as "was looked up". |
| D3 | How does a caller load a population for a trace model? | `load_trace_population(policy, path)`. The inner `Model` stays private, so nobody passes it to another tool. |
| D4 | Which report does an unreadable model with a call log get? | Report 18, because the log says `steps_schema: 2`. |
| D5 | Coverage gates for a partial history | They apply to calls that are replayed, so to none. The two `*-inputs-uncovered` gates always apply. |

## 8. Tests

Expected results are committed before the reader exists, in `tests/fixtures/trace-audit/`: `cases.json` (inputs) and `labels.json` (expected exit, rule IDs, locations).

| ID | Case | Expected |
|---|---|---|
| T1 | The legacy walk corpus and the milestone 19 and 20 baselines | Existing tests pass; bytes equal at e7549599 |
| T2 | One case per refusal in contract sections 1 and 2, and inputs with two defects | Exit 3, that rule ID first |
| T3 | Missing, `false`, `null`, `[]` | Four different records, two of them refused for a field that does not allow them |
| T4 | Two equal calls | Two entries in `calls` |
| T5 | Shape, binding and result errors on one event | Same event number, same `call_id` |
| T6 | Every prefix of every accepted log | Accepted; the shared part of `calls` is equal except for `status` and `state` |
| T7 | Every consumer row and the API-only rows, with a rule and with only `results` | Exit 3 or the listed form; the rule ID and the cause are in the output |
| T8 | A loaded `TraceModel` handed to every public function that takes a model | `TypeError`, or accepted by check, validate and transition |
| T9 | Marker value in every argument and result, in accepted and refused logs | Absent from `trace`, `issues` and text output |
| T10 | Failed, unsettled, overlapping, proposed and partial logs. A write that times out, a lookup, then settlement as `succeeded` and as `failed`, then a further write. A second write sent while the first is unsettled | State replay as in the contract. After settlement the next call is judged from the state with, or without, the first write. After two overlapping writes nothing is judged again |
| T11 | Random JSON values as a log | Exit 3, never 70 |

Commands: plan section 9.

## 9. Out of scope

Evaluating trace rules, `TraceSession`, G2 and the user documentation.

## 10. Size and blockers

dvt-estimate {"source":[500,1100],"tests":[400,900],"fixtures":[300,900],"generated":[0,200]}

The export fix for G1 is merged into the integration branch at 524e35ca. Until milestone 20's follow-up arrives, four rows of its table that recorded the old behaviour fail.

The panel never read these parts of contract r3, so the Codex brief names them: resuming the state checks, `start_state` and `state.complete`, `effects: []`, `load_trace_population`.

## 11. Approval instrument

Corpus first: `labels.json` is the answer key. It is committed before the reader.
