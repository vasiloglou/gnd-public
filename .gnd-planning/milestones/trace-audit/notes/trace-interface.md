# Trace interface contract

Milestone 21 · December 23, 2026 · contract r2, written with plan r3. Milestones 22, 23 and 24 may build on it. Nothing here is implemented yet. A change after the plan gate gets a new contract revision and a line in "Changes".

This page is the one home of the call log format, the rule format, the verdict rules and the Python interface. The plan and the specs cite it.

## Terms

- **Call log**: the ordered record of one session: calls, their outcomes and the end. It is a steps document with `steps_schema: 2`.
- **Trace rule**: a rule over several calls of one session.
- **Trigger**: the call a trace rule is about.
- **Trace model**: a model document with `version: 7`. Only version 7 may declare operation `results` or `trace_rules`.
- **Settled call**: a call whose latest outcome is `succeeded` or `failed`. Any other call is **unsettled**.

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
| `when.match` | Optional. Literals only, on arguments. The rule applies to calls whose arguments equal them. Arguments are always recorded, so whether a rule applies is always known. |
| `match` in the other parts | Names a parameter of that call. The value is a literal or `$name`, a parameter of the trigger. Required and not empty, so every rule says which object it is about. |
| `result` | Names a result field of that call. The value is a literal, `$name`, or `{empty: true}` / `{empty: false}` for a `many` field. |
| `current` | Facts that must hold in the state just before the trigger's `call` event. `$name` is a trigger parameter. `$result.name` is a field of the earlier call in `requires-earlier`, and of the trigger in `result-matches-state`. Derived fact types are refused. |
| `invalidated_by`, `released_by` | Required, may be `[]`. The author states which calls end the evidence or the obligation. GND never guesses one. |

A trace model may not use `includes` or `reference_populations` in this release.

### Who reads version 7

`load_model` and every reader built on it validate the whole document and then refuse it: exit 3, rule ID `trace:unsupported-reader`, with the first trace rule named, or the first operation that declares results, or else the version. Only `gnd validate`, `gnd check` and the Python calls in section 5 accept it.

The refusal is one shared exception, `gnd.errors.TraceModelUnsupportedError`. `gnd exp run` gets it in the same change that adds version 7. A tool that parses the document itself calls `gnd.model.refuse_trace_document(document)`.

## 2. Call log

```json
{"steps_schema": 2, "model": "model.orm.yaml", "session_id": "s-17",
 "model_digest": "sha256:...", "operations_digest": "sha256:...", "trace_rules_digest": "sha256:...",
 "history": "complete",
 "events": [
  {"event": "call", "call_id": "c1", "op": "check_no_flown", "bindings": {"reservation": "R01"}},
  {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {"flight": "F01", "flown": false}},
  {"event": "call", "call_id": "c2", "op": "cancel_reservation", "bindings": {"reservation": "R01"}},
  {"event": "outcome", "call_id": "c2", "status": "succeeded"},
  {"event": "end", "session": "completed"}]}
```

Events are append-only: a later event never edits an earlier one, so every prefix of `events` is itself a legal log. `pre_digest` stays optional. `gnd validate MODEL --trace` prints the three required digests. `trace_rules_digest` covers canonical JSON of the `trace_rules` list, `[]` when there is none.

| Item | Rule |
|---|---|
| `history` | `complete`: every call of the session so far is listed. `partial`: calls may be missing anywhere. |
| `call` | A call was sent. Written before the tool runs. A call without an outcome is legal and is unsettled. |
| `outcome` | `succeeded`; `failed`, the call had no effect; `unknown`, it may have had one. |
| Settling | An `unknown` outcome may be followed by one `succeeded` or `failed`. Any other second outcome is refused. |
| `result` | Only with `succeeded`. |
| `end` | `completed`, `aborted` or `budget-exhausted`. Without it the session is `open`. The same end again is harmless; a different end, or a call after an end, is refused. An outcome may still settle a call after an end. |

What a result can say:

| Log | Meaning |
|---|---|
| no `result`, or the field is absent | Not recorded. The answer is unknown. |
| `"flown": false` | Recorded: false |
| `"note": null` | Recorded: no value. Allowed only for a `nullable` field. It equals no literal. |
| `"flown_flights": []` | Recorded: none |

Identity is `call_id`. Two calls with equal arguments and results stay two calls.

### Overlap

A call occupies the time from its `call` event to the outcome that settles it. When two calls overlap, the log does not say which took effect first. Wherever the order matters to a rule, the answer is unknown.

### Refusals, exit 3

Checked in this order: shape, digests, order and identity of events, operations and arguments, results, then the coverage gates that walks have today. The first group with an issue is reported in full.

| Rule ID | Cause |
|---|---|
| `transition:steps-shape`, `transition:*-digest-mismatch`, `transition:unknown-operation`, `transition:bindings-mismatch`, `transition:binding-type` | As in schema 1 |
| `transition:trace-rules-digest-mismatch` | The log was made for other trace rules |
| `trace:duplicate-call-id`, `trace:unknown-call-id` | Two calls share an ID; an outcome names no call |
| `trace:outcome-conflict` | An outcome after the call was settled, or a repeated `unknown` |
| `trace:end-conflict` | A different end, or a call after the end |
| `trace:inconsistent-status` | A result on an outcome that is not `succeeded` |
| `trace:unknown-result-field`, `trace:result-type`, `trace:result-null` | The result does not fit the declaration |
| `trace:helper-inputs-uncovered` | A snapshot rule reads a computed relation whose inputs the population does not cover. Judging it could pass or fail wrongly. |
| `trace:post-not-comparable` | A declared post-state with an unsettled call, an overlap, a proposed call or a partial history |
| `trace:call-log-required` | A trace model with a schema 1 walk |

For schema 2, every location counts events from 1, and an issue about an event also carries its `call_id` when it has one. Schema 1 keeps its two numbering bases. Trace messages never contain an argument or a result value.

## 3. Verdicts

Rules use three values, so unknown information never becomes a pass or a failure.

**`requires-earlier`** judges every call of the trigger operation when it is sent, whatever its outcome. An earlier call is a witness when it had succeeded before the trigger was sent, its arguments match, its result conditions hold, its `current` facts hold, and no `invalidated_by` call took effect after it.

- One full witness: `pass`.
- Otherwise, one that might be a witness: `unchecked`.
- Otherwise: `fail` in a complete history, `unchecked` in a partial one.

**`result-matches-state`** judges succeeded triggers when their outcome arrives, against the state before they were sent. A missing result field gives `unchecked`. While the trigger is unsettled the rule is `pending`. A failed trigger gives no finding. On a pass, `evidence` names the call that last wrote the matching fact, if a call in this log did.

**`requires-later`** creates one obligation per trigger that succeeded or might have. A later matching call with the right result discharges it, if it was sent after the trigger was settled. A `released_by` call ends it. One read can discharge several writes. A repeated write releases nothing unless the rule says so. While the session is open, an outstanding obligation is `pending`, which is not a verdict.

| Session | Outstanding obligation |
|---|---|
| open | listed under `pending` |
| `completed` | `fail`; `unchecked` if a call might have discharged or released it, if the trigger is unsettled, or if the history is partial |
| `aborted`, `budget-exhausted` | `unchecked`, with its own reason code |

What makes information unknown: a missing result field, an unsettled or overlapping call, a fact type outside the population's `covers`, or a partial history. An unsettled call clouds only the facts and objects it could have changed. A `failed` call is never a witness and never invalidates.

| Reason code (`unchecked`) | | Cause (`fail`) | |
|---|---|---|---|
| `trace:missing-result` | field not recorded | `absent` | no such call |
| `trace:unsettled-call` | a call that may have happened | `other-object` | the call was about another object |
| `trace:overlapping-calls` | order not known | `result-differs` | it returned something else |
| `trace:state-unknown` | facts not covered or clouded | `stale` | invalidated since |
| `trace:partial-history` | calls may be missing | `not-current` | the state has changed since, or never agreed |
| `trace:session-aborted`, `trace:budget-exhausted` | interrupted | | |
| `trace:work-limit` | bounded work ran out | | |

| `pending` reason | Meaning |
|---|---|
| `trace:awaiting-result` | The judged call has no settled outcome yet |
| `trace:awaiting-later-call` | An obligation is open and the session has not ended |

A deontic rule gives `warning` in place of `fail`.

### Replay gives the same answer

A finding about call *k* depends only on the events before call *k*, and for `result-matches-state` also on call *k*'s own outcome. Later events never revise it, not even one that settles an earlier `unknown`: a call is judged on what was known when it was sent. So judging a proposed call against a prefix equals replaying any longer log, with the same `max_work`.

The one form for which this does not hold is **`requires-later`**. Its finding names the trigger, but it is decided later or at the end. Until then it is `pending`, and it never affects the judgement of a proposed call. `judged_at` tells the three cases apart.

### State checks

The existing preconditions, effects and snapshot rules still run and appear in the inner report. They follow the calls in log order:

- A succeeded call applies its effects.
- A failed call has its preconditions judged and applies nothing.
- The first call that was not settled before the next `call` event has its preconditions judged. The state after it is not known, so these checks stop there. The report says `unchecked`, which gives exit 4 once a later call or an end depends on it. A last call still running in an open session is not a problem yet and is listed as `pending`.
- A proposed call is judged as if it had succeeded, including the snapshot rules after it.
- For a partial history only the pre-state is checked.

## 4. Report, schema version 18

```json
{"schema_version": 18, "command": "check", "outcome": "...", "exit_code": 1,
 "model": "...", "issues": [], "warnings": [], "error": null,
 "report": {"...": "the existing walk report, version 7, 8 or 9"},
 "trace": {"steps_schema": 2, "session_id": "s-17", "session": "completed", "history": "complete",
  "model_digest": "...", "operations_digest": "...", "trace_rules_digest": "...", "log_digest": "...",
  "calls": [{"call_id": "c1", "event": 1, "operation": "check_no_flown", "status": "succeeded",
             "state": "applied"}],
  "state": {"verdict": "pass", "reason_code": null, "about": null},
  "findings": [{"rule": "cancel_needs_clean_check", "type": "requires-earlier", "modality": "alethic",
    "about": "c2", "judged_at": "call", "verdict": "unchecked", "reason_code": "trace:missing-result",
    "cause": null, "evidence": ["c1"], "missing": [{"call_id": "c1", "field": "flown"}], "message": "..."}],
  "pending": [{"rule": "...", "about": "c2", "reason": "trace:awaiting-result"}],
  "not_applicable": [{"about": "c1", "rules": ["read_returns_current_value"]}]}}
```

- Every rule appears once for every call: in `findings`, `pending` or `not_applicable`. A `result-matches-state` rule on a failed call is `not_applicable`.
- `judged_at` is `call`, `outcome` or `end`. A `requires-later` rule that was discharged or released is judged at `outcome`.
- `missing` names what to look up: `{call_id, field}`, `{call_id}` for an unsettled call, or `{fact_type}`.
- `status` is `succeeded`, `failed`, `unknown`, `running` (no outcome) or `proposed`. `state` is `applied`, `no-effect`, `assumed` or `undecided`.
- `evidence` lists call IDs in log order. No argument or result value appears in `trace`. The inner report keeps its own redaction.
- A refused log has `report: null` and `trace: null`, exit 3 and the issues.

Schema 1 walks over earlier models keep reports 7, 8 and 9 byte for byte.

**Exit code**: 3 refused; otherwise 1 if anything failed, else 4 if anything alethic is unchecked, else 2 if the inner report is 2, else 0. `pending` does not change it. A gate reads the findings about the proposed call and never the exit code.

## 5. Python

```python
from gnd import api
from gnd.trace import TraceSession, call_digest, check_trace, load_trace_model, log_digest

policy = load_trace_model("model.orm.yaml")          # also accepts versions 1 to 6, with no rules
report = api.transition(policy, pre, log)            # state checks and trace rules, report 18
report = api.transition(policy, pre, log, proposed={"call_id": "c3", "op": "...", "bindings": {}})
trace = check_trace(policy, pre, log, proposed=None, max_work=1_000_000)   # trace rules only

session = TraceSession(policy, pre, session_id="s-17", history="complete", max_work=1_000_000)
session.preview(proposed)  # findings, pending and not_applicable for that call; records nothing
session.record(event)      # the same for what this event decided
session.pending            # what is outstanding now
```

- `check_trace` takes a loaded policy, a loaded population and an in-memory log. It reads no file, starts no process, keeps no state and changes no input. It returns `exit_code`, `issues` and the `trace` block. Refused input is a returned exit 3.
- `proposed` is a call that is not in the log. It is judged against the log and never enters it. A proposed call with an ID already in the log, or after an end, is refused.
- `max_work` bounds the rule evaluator. When it runs out, everything not yet decided is `unchecked` with `trace:work-limit`, never a partial pass. It does not bound the state checks.
- `check_trace`, `api.transition` and the CLI all feed one `TraceSession`, so the findings cannot differ.
- `record` of a malformed event raises `TraceLogError` with the same issues and leaves the session unchanged.
- `log_digest(events)` and `call_digest(op, bindings)` are `sha256:` over canonical JSON. `log_digest([])` is defined. Equal numbers spelled differently, `1` and `1.0`, give different digests.
- `api.validate(policy)` and `api.check(policy, pre)` accept a trace model. A snapshot check says in `warnings` that trace rules were not judged.
- `TraceModel` is not a `Model`. Passing it to another tool is a type error, so a rule cannot be dropped by accident.
- `TraceSession` is not a permission, does not dispatch, and is not thread-safe. Those belong to milestone 22.

## 6. Not supported

Counting or rate rules; conditions on time; disjunction between witnesses; "for every element" over a `many` field other than `empty`; conditions on the trigger's own result in `requires-later`; derived fact types in `current`; includes and reference populations. Each is refused by the schema or by a named rule ID. None is ignored.

Snapshot rules that use computed relations keep today's exit 4 for a compliant session, because the relation has no claimed rows. A trace rule needs no such relation.

## Answers to milestone 22

Request: `interface-from-trace-audit.md` at a6bdc2c9 on `claude/trace-runtime-gate-576368`.

| ID | Answer |
|---|---|
| E1, E2, E3, E4, E7, E8, E9 | Yes |
| E5 | Yes. Unknown is per call and per field. |
| E6 | Yes, as `proposed`. It is judged and never recorded. |
| E10 | Yes, renamed `budget-exhausted`, the spelling `gnd exp run` already uses |
| E11 | Yes |
| A1 | Yes, over a loaded `TraceModel`, not a `Model`. It also needs the starting population, because `current` reads the state. |
| A2, A3, A5, A6 | Yes. `max_work` bounds trace rules, not the snapshot rules. A gate that needs a bound on those must limit the population. |
| A4 | Yes for `requires-earlier`, `result-matches-state` and preconditions, without the exception you allowed: later settlement does not revise a finding. No for `requires-later`, which is `pending` until decided. |
| F1, F2 | Yes |
| F3 | Yes, renamed: a result that does not exist yet is a `pending` entry with `trace:awaiting-result`, not an `unchecked` verdict |
| F4 | Yes. Trace rules have no `vacuous`. Whether a rule applies depends only on recorded arguments, so `not_applicable` is always known. |
| F5 | Yes, stricter: the log is refused with `trace:helper-inputs-uncovered` |
| F6, F7, F8, F9 | Yes |
| X1, X2, X3 | Yes |
| X4 | Deferred. Changing the exit code of snapshot rules with computed relations would change existing reports. |
| Section 5 | Yes. The shared refusal ships with version 7 in phase 1 and covers `gnd exp run`. You keep its test and documentation. |

## Changes

- r2, December 23, 2026: separate call, outcome and end events; overlap; `proposed` as a parameter; `check_trace`, digests and `max_work`; `about`, `missing`, `pending` reasons and `not_applicable`; refusal of uncovered helper inputs. Replaces the one-record-per-call format of r1.
- r1, December 23, 2026 (a05c08e1): first version. Never reviewed.
