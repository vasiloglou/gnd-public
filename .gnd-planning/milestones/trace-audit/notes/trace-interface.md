# Trace interface contract

Milestone 21 · December 23, 2026 · contract r1, written with plan r2. Milestones 22, 23 and 24 may build on it. Nothing here is implemented yet. A change after the plan gate gets a new contract revision and a line in "Changes".

This page is the one home of the call log format, the rule format, the verdict rules and the Python interface. The plan and the specs cite it.

## Terms

- **Call log**: a walk that also records what each call returned. It is a steps document with `steps_schema: 2`.
- **Trace rule**: a rule over several calls of one session.
- **Trigger**: the call a trace rule is about.
- **Trace model**: a model document with `version: 7`. Only version 7 may declare operation `results` or `trace_rules`.

## 1. Model format, version 7

An operation may declare the fields its call returns:

```yaml
version: 7
operations:
  - id: check_no_flown
    parameters: [{name: reservation, object_type: reservation}]
    results:
      - {name: flight, object_type: flight}
      - {name: flown, object_type: flown}
      - {name: note, object_type: note, nullable: true}
      - {name: flown_flights, object_type: flight, many: true}
```

`nullable: true` lets a log record `null`. `many: true` makes the field a list. A field cannot be both.

A model may carry `trace_rules`. Each rule has `id`, `type`, `modality`, `source`, `status`, and provenance under the same policy as other rules. There are three types:

```yaml
trace_rules:
  - id: cancel_needs_clean_check
    type: requires-earlier
    when: {op: cancel_reservation}
    earlier:
      op: check_no_flown
      match: {reservation: $reservation}
      result: {flown: false}
      current:
        - {fact_type: reservation_has_flight, bind: {reservation: $reservation, flight: $result.flight}}
    invalidated_by:
      - {op: replace_flight, match: {reservation: $reservation}}

  - id: read_returns_current_value
    type: result-matches-state
    when: {op: read_setting}
    current:
      - {fact_type: setting_has_value, bind: {setting: $setting, value: $result.value}}

  - id: write_is_read_back
    type: requires-later
    when: {op: write_setting}
    later:
      op: read_setting
      match: {setting: $setting}
      result: {value: $value}
    released_by:
      - {op: write_setting, match: {setting: $setting}}
```

| Part | Meaning |
|---|---|
| `when.match` | Optional. Literals only. The rule applies to calls whose arguments equal them. |
| `match` in the other parts | Names a parameter of that call. The value is a literal or `$name`, a parameter of the trigger. Required and not empty, so every rule says which object it is about. |
| `result` | Names a result field of that call. The value is a literal, `$name`, or `{empty: true}` / `{empty: false}` for a `many` field. |
| `current` | Facts that must hold in the state just before the trigger. `$name` is a trigger parameter. `$result.name` is a field of the earlier call in `requires-earlier`, and of the trigger in `result-matches-state`. Derived fact types are refused. |
| `invalidated_by`, `released_by` | Required, may be `[]`. The author states which later calls end the evidence or the obligation. GND never guesses one. |

A trace model may not use `includes` or `reference_populations` in this release.

### Who reads version 7

`load_model` and every reader built on it validate the whole document and then refuse it: exit 3, rule ID `trace:unsupported-reader`, with the first trace rule named, or the first operation that declares results. Only `gnd validate`, `gnd check` and the Python calls in section 5 accept it.

## 2. Call log

```json
{"steps_schema": 2, "model": "model.orm.yaml",
 "model_digest": "sha256:...", "operations_digest": "sha256:...", "trace_rules_digest": "sha256:...",
 "history": "complete", "session": "completed",
 "steps": [
  {"call_id": "c1", "op": "check_no_flown", "bindings": {"reservation": "R01"}, "status": "succeeded",
   "result": {"flight": "F01", "flown": false}},
  {"call_id": "c2", "op": "cancel_reservation", "bindings": {"reservation": "R01"}, "status": "succeeded"}]}
```

`pre_digest` stays optional, as in schema 1. `gnd validate MODEL --trace` prints the three required digests. `trace_rules_digest` covers canonical JSON of the `trace_rules` list, `[]` when there is none.

| Field | Values |
|---|---|
| `history` | `complete`: every call of the session is listed. `partial`: calls may be missing anywhere. |
| `session` | `open`, `completed`, `aborted` or `budget-exhausted`. |
| `status` | `succeeded`; `failed`, the call reported an error and changed nothing; `unknown`, nobody knows whether it took effect; `proposed`, not sent yet. |
| `result` | Only on a `succeeded` call. |

What a result can say:

| Log | Meaning |
|---|---|
| no `result`, or the field is absent | Not recorded. The answer is unknown. |
| `"flown": false` | Recorded: false |
| `"note": null` | Recorded: no value. Allowed only for a `nullable` field. It equals no literal. |
| `"flown_flights": []` | Recorded: none |

Order is the position in `steps`. Identity is `call_id`. Two calls with equal arguments and results stay two calls.

### Refusals, exit 3

Checked in this order: shape, digests, call identity and status, operations and arguments, results, then the coverage gates that walks have today.

| Rule ID | Cause |
|---|---|
| `transition:steps-shape`, `transition:*-digest-mismatch` and the other existing IDs | As in schema 1 |
| `transition:trace-rules-digest-mismatch` | The log was made for other trace rules |
| `trace:duplicate-call-id` | Two calls share an ID |
| `trace:inconsistent-status` | A result on a call that did not succeed; a `proposed` call that is not last or whose session is not `open` |
| `trace:unknown-result-field`, `trace:result-type`, `trace:result-null` | The result does not fit the declaration |
| `trace:post-not-comparable` | A declared post-state with an `unknown` or `proposed` call, or with a partial history |
| `trace:call-log-required` | A trace model with a schema 1 walk |

For schema 2, every location counts steps from 1, and an issue about a step also carries its `call_id`. Schema 1 keeps its two numbering bases. Trace messages never contain an argument or a result value.

## 3. Verdicts

A rule gives one finding per trigger, `pass` included. Rules use three values, so unknown information never becomes a pass or a failure.

**`requires-earlier`** judges every call of the trigger operation, whatever its status, because the call was made. An earlier call is a witness when it succeeded, its arguments match, its result conditions hold, its `current` facts hold, and no `invalidated_by` call came between.

- One full witness: `pass`.
- Otherwise, one that might be a witness: `unchecked`.
- Otherwise: `fail` in a complete history, `unchecked` in a partial one.

**`result-matches-state`** judges succeeded triggers. A missing result field gives `unchecked`. An `unknown` trigger gives `unchecked`. On a pass, `evidence` names the call that last wrote the matching fact, if a call in this log did.

**`requires-later`** creates one obligation per trigger that succeeded or might have. A later matching call with the right result discharges it. A `released_by` call ends it. One read can discharge several writes. A repeated write releases nothing unless the rule says so. While the session is open, an outstanding obligation is `pending`, which is not a verdict.

| Session | Outstanding obligation |
|---|---|
| `open` | listed under `pending` |
| `completed` | `fail`; `unchecked` if a call might have discharged or released it, if the trigger's outcome is unknown, or if the history is partial |
| `aborted`, `budget-exhausted` | `unchecked`, with its own reason code |

What makes information unknown: a missing result field, an `unknown` call, a fact type outside the population's `covers`, or a partial history. An `unknown` call clouds only the facts and objects it could have changed. A `failed` call is never a witness and never invalidates.

| Reason code (`unchecked`) | | Cause (`fail`) | |
|---|---|---|---|
| `trace:missing-result` | field not recorded | `absent` | no such call |
| `trace:unknown-outcome` | a call that may have happened | `other-object` | the call was about another object |
| `trace:state-unknown` | facts not covered or clouded | `result-differs` | it returned something else |
| `trace:partial-history` | calls may be missing | `stale` | invalidated since |
| `trace:session-aborted`, `trace:budget-exhausted` | interrupted | `not-current` | the state has changed since, or never agreed |
| `trace:work-limit` | bounded work ran out | | |

A deontic rule gives `warning` in place of `fail`.

### State checks

The existing preconditions, effects and snapshot rules still run. They see succeeded calls, and a proposed call as if it had succeeded. A failed call is skipped. From the first `unknown` call on, and for a whole partial history, the state is not known: those checks stop there and the report says `unchecked`, which gives exit 4.

## 4. Report, schema version 18

```json
{"schema_version": 18, "command": "check", "outcome": "...", "exit_code": 1, "issues": [], "error": null,
 "report": {"...": "the existing walk report, version 7, 8 or 9, unchanged"},
 "trace": {"steps_schema": 2, "session": "completed", "history": "complete",
  "model_digest": "...", "operations_digest": "...", "trace_rules_digest": "...",
  "calls": [{"step": 1, "call_id": "c1", "operation": "check_no_flown", "status": "succeeded", "state": "applied"}],
  "state": {"verdict": "pass", "reason_code": null, "from_call": null},
  "findings": [{"rule": "cancel_needs_clean_check", "type": "requires-earlier", "modality": "alethic",
    "verdict": "fail", "reason_code": null, "cause": "absent", "step": 1, "call_id": "c1",
    "evidence": [], "message": "..."}],
  "pending": [], "not_triggered": []}}
```

`calls[].state` is `applied`, `skipped`, `assumed` (proposed) or `undecided`. `evidence` lists call IDs in log order. No argument or result value appears in `trace`; the inner report keeps its own redaction. A refused log has `report: null` and `trace: null`.

Schema 1 walks over earlier models keep reports 7, 8 and 9 byte for byte.

**Exit code**: 3 refused; otherwise 1 if anything failed, else 4 if anything alethic is unchecked, else 2 if the inner report is 2, else 0. Exit 0 on an `open` session means nothing is wrong so far; read `pending`. A gate must read the findings of the proposed call and must not treat 4 as permission.

## 5. Python

```python
from gnd import api
from gnd.trace import TraceSession, load_trace_model

policy = load_trace_model("model.orm.yaml")          # also accepts versions 1 to 6, with no rules
report = api.transition(policy, "pre.pop.yaml", log)  # path, loaded Model or TraceModel
api.validate(policy); api.check(policy, "pre.pop.yaml")

session = TraceSession(policy, population, history="complete")
session.preview(call)      # findings for a call as if proposed; records nothing
session.record(call)       # findings decided by this call
session.pending            # outstanding obligations
session.finish("completed")  # findings for what is left
```

- `call` is one entry of `steps`. `preview` and `record` refuse a malformed call with the same rule IDs, and leave the session unchanged.
- `finish` with the same outcome returns the same findings again. Another outcome, or `record` after `finish`, raises `TraceSessionClosed`.
- `api.transition` and the CLI feed the same `TraceSession`, so a batch report and a call-by-call run give the same findings.
- `TraceSession` judges trace rules only. Preconditions and snapshot rules come from `api.transition`.
- `TraceModel` is not a `Model`. Passing it to another tool is a type error, so a rule cannot be dropped by accident.
- `TraceSession` holds no permission, does not dispatch, and is not thread-safe. Those belong to milestone 22.

## 6. Not supported

Counting or rate rules; conditions on time; disjunction between witnesses; "for every element" over a `many` field other than `empty`; `requires-later` conditions on the trigger's own result; derived fact types in `current`; includes and reference populations. Each is refused by the schema or by a named rule ID. None is ignored.

## Changes

- r1, December 23, 2026: first version.
