# Trace interface contract

Milestone 21 · December 23, 2026 · contract r10. Milestones 22, 23 and 24 may build on it. Sections 1, 2 and 4 are implemented in phase 1. Trace rules (section 3), `TraceSession` and `check_trace` follow in phase 2. A change after the plan gate gets a new contract revision and a line in "Changes".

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

An operation that only reads declares `effects: []`. Earlier versions require at least one effect.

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

A trace model may not use `includes` or `reference_populations` in this release. The schema refuses them. A call log over an earlier model with `reference_populations` is refused with `trace:unsupported-section`.

A rule that is written wrongly must never pass quietly. `gnd validate` refuses it with exit 3:

| Rule ID | Cause |
|---|---|
| `trace:unknown-operation` | `op` names no operation of this model |
| `trace:unknown-parameter` | A `match` key or a `$name` is not a parameter of that operation |
| `trace:unknown-field` | A `result` key or a `$result.name` is not a declared result field of that operation |
| `trace:value-type` | A literal, a parameter or a field does not have the type of the place it is used in; `empty` on a field that is not `many`; anything but `empty` on a field that is |
| `trace:value-place` | `$name` in `when.match`, or `$result.name` outside `current` |
| `trace:unknown-fact`, `trace:derived-fact` | A `current` atom names an unknown fact type or role, or a derived fact type |
| `trace:duplicate-field`, `trace:unknown-type` | Two result fields of one operation share a name; a result field has an unknown object type |
| `semantic:id-unique` | Two rules share an ID. Same ID as for other rules. |

### Who reads version 7

`load_model` and every reader built on it validate the whole document and then refuse it: exit 3, rule ID `trace:unsupported-reader`, with the first trace rule named, or the first operation that declares results, or else the version. Only `gnd validate`, `gnd check` and the Python calls in section 5 accept it.

The refusal is one shared exception, `gnd.errors.TraceModelUnsupportedError`. `gnd exp run` gets it in the same change that adds version 7. A tool that parses the document itself calls `gnd.model.refuse_trace_document(document)`.

`gnd check` on a directory and `gnd check --composition` keep the refusal. Four readers answer with a single reason code and have no room for the name of the rule: `gnd why-not`, `gnd export souffle` and the two forms of `gnd export lean`. They return `trace:unsupported-reader` alone.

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

Checked in this order: shape, digests, order and identity of events, operations and arguments, results, then the coverage gates that walks have today. Those gates look only at calls that are replayed, and at the effects only of calls that had them; the two `*-inputs-uncovered` rules look at every listed or proposed call. The first group with an issue is reported in full.

| Rule ID | Cause |
|---|---|
| `transition:steps-shape`, `transition:*-digest-mismatch`, `transition:unknown-operation`, `transition:bindings-mismatch`, `transition:binding-type` | As in schema 1 |
| `transition:trace-rules-digest-mismatch` | The log was made for other trace rules |
| `trace:duplicate-call-id`, `trace:unknown-call-id` | Two calls share an ID; an outcome names no call |
| `trace:outcome-conflict` | An outcome after the call was settled, or a repeated `unknown` |
| `trace:end-conflict` | A different end, or a call after the end |
| `trace:inconsistent-status` | A result on an outcome that is not `succeeded` |
| `trace:unknown-result-field`, `trace:result-type`, `trace:result-null` | The result does not fit the declaration |
| `trace:helper-inputs-uncovered` | A snapshot rule reads a computed relation whose inputs the starting population, or a declared post-state, does not cover. Judging it could pass or fail wrongly. |
| `trace:precondition-inputs-uncovered` | A listed or proposed call has a precondition on a fact type the population does not cover. Schema 1 walks report `fail` there and keep doing so. |
| `trace:post-not-comparable` | A declared post-state although the final state is not known: a call with effects is unsettled or overlaps another, a call is only proposed, or the history is partial |
| `trace:call-log-required` | A trace model with a schema 1 walk |

For schema 2, every location counts events from 1, and an issue about an event also carries its `call_id` when it has one. Schema 1 keeps its two numbering bases. Trace messages never contain an argument or a result value. The inner report keeps the messages of walks, and those name the facts a precondition wanted.

## 3. Verdicts

Rules use three values, so unknown information never becomes a pass or a failure.

**`requires-earlier`** judges every call of the trigger operation when it is sent, whatever its outcome. An earlier call is a witness when it had succeeded before the trigger was sent, its arguments match, its result conditions hold, its `current` facts hold, and no `invalidated_by` call took effect after it.

- One full witness: `pass`. In a partial history an invalidating call may be missing, so this holds only for a rule with `invalidated_by: []` and no `current`. Any other rule is `unchecked` there.
- Otherwise, one that might be a witness: `unchecked`.
- Otherwise: `fail` in a complete history, `unchecked` in a partial one.

**`result-matches-state`** judges succeeded triggers when their outcome arrives, against the state before they were sent. If a call that could change the fact overlapped the trigger, the read may have seen either value, so the verdict is `unchecked`, unless the recorded value fits neither. The same holds for a missing result field and for every partial history. While the trigger is unsettled the rule is `pending`; at an end it becomes `unchecked`. A failed trigger gives no finding. On a pass, `evidence` names the call that last wrote the matching fact, if a call in this log did.

**`requires-later`** creates one obligation per trigger that succeeded or might have. A later matching call with the right result discharges it, if it was sent after the trigger was settled. A `released_by` call ends it. One read can discharge several writes. A repeated write releases nothing unless the rule says so. A failed call neither discharges nor releases; an unsettled or overlapping one leaves both unknown. Both ways of ending an obligation give `pass`, and `resolved_by` says which one: `discharged` or `released`. While the session is open, an outstanding obligation is `pending`, which is not a verdict.

| Session | Outstanding obligation |
|---|---|
| open | listed under `pending`; exit 4 |
| `completed` | `fail`; `unchecked` if a call might have discharged or released it, if the trigger is unsettled, or if the history is partial |
| `aborted`, `budget-exhausted` | `unchecked`, with its own reason code |

The `end` event is final for every rule. An outcome that arrives after it changes the status of its call and no finding.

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

A deontic rule gives `warning` in place of `fail`, with the same cause. A warning of a trace rule leaves the exit code alone.

### One reason per finding

Several things can be wrong at once. A finding names one, chosen like this. `evidence` lists the calls it rests on, in log order.

**Is a fact known?** A fact is unknown when the order or the outcome of the calls that touch it could change whether it holds, or when its fact type is not covered and no call in the log settles it. Two overlapping writes that agree leave it known. Each fact is judged alone: if two overlapping writes each put a different flight on a reservation, both facts are unknown, and so is "the reservation has some flight", although every order leaves one. A write that certainly happened and was sent after all others were settled makes it known again. A recorded `null` matches no fact.

**`requires-earlier`** looks at each earlier call of the named operation on its own. A failed call does not count. The others are tested in this order: arguments, result, invalidation, `current`. One test that certainly fails rules the call out, whatever else is unknown.

| Verdict | What is named |
|---|---|
| `pass` | `evidence`: the latest full witness |
| `unchecked` | The latest call that might be a witness. Reason, from the first that applies: `trace:unsettled-call` for that call itself; `trace:missing-result`; for a possible invalidation, `trace:unsettled-call` if an unsettled call might have ended the evidence, else `trace:overlapping-calls`; `trace:state-unknown`. `evidence`: that call, and the calls that make its invalidation or its facts uncertain. |
| `fail` | The call that passed the most tests, then the latest. Cause by the test that ruled it out: `other-object`, `result-differs`, `stale`, `not-current`. `evidence`: that call, and for `stale` the latest call that ended it. No call at all: `absent`, no evidence. |

If two calls might each be a witness and one of them must be, the verdict is still `unchecked`.

**`result-matches-state`**: one fact that is certainly absent gives `fail` with `not-current` and no evidence. Otherwise the reason is `trace:missing-result`, without evidence, then `trace:state-unknown` with the uncertain writes as evidence. A trigger that is unsettled at the end, with no outcome or with `unknown`, gives `trace:unsettled-call`. On a `pass`, `evidence` names the latest writes of the matching facts, if the log has any.

**`requires-later`** at a `completed` end:

| Situation | Finding |
|---|---|
| The trigger is unsettled | `trace:unsettled-call`, no evidence |
| A call might have discharged or released it | The latest such call as evidence. Reason: `trace:unsettled-call` if it is unsettled, `trace:overlapping-calls` if it overlapped the trigger, else `trace:missing-result`. |
| None might have | `fail`. The later call of the named operation that came closest, then the latest: `result-differs` or `other-object`. None that succeeded: `absent`. |

An `aborted` or `budget-exhausted` end gives its own reason for every outstanding obligation, without evidence. On a `pass`, `evidence` names the call that discharged or released the obligation. If one call does both, it is `discharged`.

**Partial history.** Where a rule would `fail`, or where a full witness could have been undone by a missing call, the reason is `trace:partial-history`. The witness is then the evidence; without one there is none. If a listed call could still decide the rule, its own reason is given instead, because looking that up would help. A `requires-earlier` rule with `invalidated_by: []` and no `current`, and every `requires-later` rule, can pass in a partial history.

`missing` lists everything to look up: each missing field and each unsettled call named in the evidence, the trigger itself if it is unsettled, and each fact type that is not covered. It is sorted by fact type, call and field. It lists what was missing when the finding was fixed, also if a later event supplied it.

### Replay gives the same answer

When a finding is fixed depends on its rule, and nothing that comes later revises it:

| Rule | Fixed at | Depends on |
|---|---|---|
| preconditions, `requires-earlier` | the call | the events before it |
| `result-matches-state` | the trigger's settled outcome, or the end | the events up to that point |
| `requires-later` | discharge, release or the end | the events up to that point |

So a proposed call gets the same `requires-earlier` and precondition findings as the same call in any longer log, with the same `max_work`. This holds even when an earlier `unknown` is settled afterwards: a call is judged on what was known when it was sent. The other two rules are `pending` for a proposed call, because no result exists yet. A longer log in which the call fails gives `not_applicable` for them. `judged_at` tells the cases apart.

### State checks

The existing preconditions, effects and snapshot rules still run and appear in the inner report. They follow the calls in log order. A call is judged only when the state it starts from is known.

- A succeeded call applies its effects. A failed call applies nothing. A proposed call is judged as if it had succeeded, including the snapshot rules after it.
- Only a call whose operation declares effects can make the state unknown. While such a call is unsettled, the state is unknown. A call sent in that time is not judged, and that stays so.
- When the call is settled, the state is known again and judging resumes with the next call. `succeeded` applies its effects at that point; `failed` applies nothing.
- When two calls with effects overlap, their order is unknown. The state stays unknown for the rest of the log.
- For a partial history only the pre-state is checked.

`failed` is a claim that the call had no effect and will have none. If a write marked `failed` takes effect later, the log is wrong and GND cannot notice.

## 4. Report, schema version 18

```json
{"schema_version": 18, "command": "check", "outcome": "...", "exit_code": 1,
 "model": "...", "issues": [], "issues_total": 0, "warnings": [], "error": null,
 "report": {"...": "the existing walk report, version 7, 8, 9 or 11"},
 "trace": {"steps_schema": 2, "session_id": "s-17", "session": "completed", "history": "complete",
  "model_digest": "...", "operations_digest": "...", "trace_rules_digest": "...", "log_digest": "...",
  "calls": [{"call_id": "c1", "event": 1, "operation": "check_no_flown", "status": "succeeded",
             "start_state": "known", "effects": "none", "step": 1}],
  "state": {"complete": true, "reason_code": null, "about": null},
  "findings": [{"rule": "cancel_needs_clean_check", "type": "requires-earlier", "modality": "alethic",
    "about": "c2", "judged_at": "call", "verdict": "unchecked", "reason_code": "trace:missing-result",
    "cause": null, "resolved_by": null, "evidence": ["c1"], "missing": [{"call_id": "c1", "field": "flown"}], "message": "..."}],
  "pending": [{"rule": "...", "type": "requires-later", "about": "c2", "reason": "trace:awaiting-result"}],
  "not_applicable": [{"about": "c1", "rules": ["read_returns_current_value"]}]}}
```

- Every rule appears once for every call: in `findings`, `pending` or `not_applicable`. A `result-matches-state` rule on a failed call is `not_applicable`.
- `judged_at` is `call`, `outcome` or `end`. A `requires-later` rule that was discharged or released is judged at `outcome`.
- `missing` names what to look up: `{call_id, field}`, `{call_id}` for an unsettled call, or `{fact_type}`.
- `status` is `succeeded`, `failed`, `unknown`, `running` (no outcome) or `proposed`.
- `start_state` is `known` or `unknown`. It describes the state this call starts from and nothing else. A gate reads it on the proposed call. An earlier call that was not judged does not affect it.
- `effects` is `applied`, `none` (it failed or declares none, also when it is only proposed), `assumed` (proposed), `unknown` (unsettled) or `not-applied` (it succeeded, but the state it changed is unknown; this includes two writes that overlap).
- `step` is the position in the inner report's `steps`, from 1, or `null` when the call is not in it. Locations inside the inner report count these steps, not events.
- `state.complete` is about the whole log: every call that has preconditions or effects was judged, and all effects are known. Otherwise `reason_code` and `about` say why, from the first line that applies:
  1. a partial history: `trace:partial-history`, `about` is `null`;
  2. the first logged call that has preconditions or effects and an unknown start state: `trace:overlapping-calls` if the order of two writes was lost, else `trace:unsettled-call`;
  3. the first logged call whose effects are unknown: `trace:awaiting-result` if it is running and the session is open, else `trace:unsettled-call`.

  A proposed call does not count. `state` affects only the exit code.
- In the inner report, `computed_post` is the last state that is known, not necessarily the final one.
- `evidence` lists call IDs in log order. No argument or result value appears in `trace`. The inner report keeps its own redaction.
- A refused log has `report: null` and `trace: null`, exit 3 and the issues.

Schema 1 walks over earlier models keep reports 7, 8 and 9 byte for byte.

**Exit code**: 3 refused; otherwise 1 if anything failed, else 4 if anything alethic is unchecked or pending or `state.complete` is false, else 2 if the inner report is 2, else 0. A log without an `end` may come from a crash, so an open obligation is undecided and not compliant. A gate reads the entries about the proposed call and never the exit code.

## 5. Python

```python
from gnd import api
from gnd.trace import (TraceSession, call_digest, check_trace, load_trace_model,
                       load_trace_population, log_digest)

policy = load_trace_model("model.orm.yaml")          # also accepts versions 1 to 6, with no rules
pre = load_trace_population(policy, "pre.pop.yaml")
report = api.transition(policy, pre, log)            # state checks and trace rules, report 18
report = api.transition(policy, pre, log, proposed={"call_id": "c3", "op": "...", "bindings": {}})
trace = check_trace(policy, pre, log, proposed=None, max_work=1_000_000)   # trace rules only

session = TraceSession(policy, pre, session_id="s-17", history="complete", max_work=1_000_000)
session.preview(proposed)  # findings, pending and not_applicable for that call; records nothing
session.record(event)      # the same for what this event decided
session.pending            # what is outstanding now
```

- `check_trace` takes a loaded policy, a loaded population and an in-memory log. It reads no file, starts no process, keeps no state and changes no input. It returns `exit_code`, `issues` and the `trace` block. Refused input is a returned exit 3. It judges trace rules only, and so does `TraceSession`: neither checks preconditions, and neither refuses a log with `trace:precondition-inputs-uncovered` or `trace:helper-inputs-uncovered`. `api.transition` and the CLI do.
- `proposed` is a call that is not in the log. It is judged against the log and never enters it. A proposed call with an ID already in the log, or after an end, is refused.
- A trace rule judges facts under `current` with the same care as the state checks: a fact that an unsettled or overlapping call could have changed is unknown.
- `max_work` bounds the rule evaluator. When it runs out, everything not yet decided is `unchecked` with `trace:work-limit`, never a partial pass. It does not bound the state checks.
- `check_trace`, `api.transition` and the CLI all feed one `TraceSession`, so the findings cannot differ.
- `record` of a malformed event raises `TraceLogError` with the same issues and leaves the session unchanged.
- `log_digest(events)` and `call_digest(op, bindings)` are `sha256:` over canonical JSON. `log_digest([])` is defined. Equal numbers spelled differently, `1` and `1.0`, give different digests.
- `api.validate(policy)` and `api.check(policy, pre)` accept a trace model. A snapshot check says in `warnings` that trace rules were not judged (`trace:not-judged`).
- `TraceModel` is not a `Model`. Passing it to another tool is a type error, so a rule cannot be dropped by accident. The model inside it is private.
- `TraceModel` lists what a report must account for. `policy.trace_rules` is a copy of the trace rules as authored, with `id`, `type` and `modality`. `policy.declared_operations` has one entry per operation: `{"id": "cancel", "effects": true, "preconditions": true}`. Both follow the order of the model, and changing them changes nothing. For every call, each trace rule is in exactly one of `findings`, `pending` and `not_applicable`.
- These lists do not cover the snapshot rules and the change rules (`dynamic_rules`) of the model. Those appear only in the inner report, and no public list of them exists. A caller that must notice a missing one has no way to do so in this release.
- `TraceSession` is not a permission, does not dispatch, and is not thread-safe. Those belong to milestone 22.

## 6. Not supported

Counting or rate rules; conditions on time; disjunction between witnesses; "for every element" over a `many` field other than `empty`; conditions on the trigger's own result in `requires-later`; derived fact types in `current`; includes and reference populations. Each is refused by the schema or by a named rule ID. None is ignored.

A compliant session with a snapshot rule over a computed relation exits 0 if `covers` lists that relation and its inputs, with their rows at the start. A trace rule needs no such relation.

## Answers to milestone 22

Request: `interface-from-trace-audit.md` at a6bdc2c9 on `claude/trace-runtime-gate-576368`.

| ID | Answer |
|---|---|
| E1, E2, E3, E4, E7, E8, E9 | Yes |
| E5 | Yes. Unknown is per call and per field. State checks resume when the call is settled (your N1). |
| E6 | Yes, as `proposed`. It is judged and never recorded. |
| E10 | Yes, renamed `budget-exhausted`, the spelling `gnd exp run` already uses |
| E11 | Yes |
| A1 | Yes, over a loaded `TraceModel`, not a `Model`. It also needs the starting population, because `current` reads the state. |
| A2, A3, A5, A6 | Yes. `max_work` bounds trace rules, not the snapshot rules. A gate that needs a bound on those must limit the population. |
| A4 | Yes for `requires-earlier` and preconditions, without the exception you allowed: later settlement does not revise a finding. No for `result-matches-state` and `requires-later`, which are `pending` for a proposed call. |
| F1, F2 | Yes |
| F3 | Yes, renamed: a result that does not exist yet is a `pending` entry with `trace:awaiting-result`, not an `unchecked` verdict |
| F4 | Yes. Trace rules have no `vacuous`. Whether a rule applies depends only on recorded arguments, so `not_applicable` is always known. |
| F5 | Yes, stricter: the log is refused with `trace:helper-inputs-uncovered` |
| F6, F7, F8, F9 | Yes |
| X1, X2, X3 | Yes |
| X4 | Not needed for call logs: a compliant session exits 0 if `covers` lists the computed relation and its inputs, with their rows at the start. Plain `gnd check` on one population still exits 4 for a computed relation that `covers` leaves out. That is documented behaviour. The owner ruled on December 24, 2026: "Yes, leave it". |
| Section 5 | Yes. The shared refusal ships with version 7 in phase 1 and covers `gnd exp run`. You keep its test and documentation. |

## Changes

- r9, December 23, 2026, after the second phase 2 review. `api.transition` accepts `max_work`, for milestone 22; it raises `ValueError` for a walk that is not a call log. The order of the facts under `current` no longer matters: one order gave `unchecked` where the other gave `fail`. When the work runs out, every open obligation is closed, not only those that the last call could end. A finding about a missing field also names the unsettled write that could supply the fact.
- r8, December 23, 2026, after the phase 2 review. Two groups of verdicts changed. Decimal and rational values are compared as numbers: `"+01.00"` equals `"1"`, where r7 as built gave a false `fail`. A missing result field gives `fail`, not `unchecked`, when no value of it could satisfy the rule. An obligation is `unchecked` with `trace:work-limit` as soon as the work runs out; it no longer stays pending until the end. Made exact: `check_trace` and `TraceSession` have no coverage gates, and each fact is judged alone.
- r7, December 23, 2026, for milestone 22. Callers see two additions: `TraceModel.declared_operations`, and `type` on every `pending` entry in the report and in `TraceSession`. New statement: these lists do not cover snapshot rules and change rules. No verdict changed.
- r6, December 23, 2026, after the second phase 1 review. No verdict changed. Two reason choices made exact: an unsettled call comes before an overlapping one, and an outcome `unknown` counts as unsettled at the end. The coverage gates leave out the effects of failed and unsettled calls. The inner report keeps the messages of walks.
- r5, December 23, 2026, before phase 2. No verdict changed. New: *One reason per finding*, which fixes the choice of `reason_code`, `cause`, `evidence` and `missing`. A second reader labelled 79 cases from this text without seeing the first labels; all verdicts and reasons agreed. From the phase 1 review: `trace:helper-inputs-uncovered` also covers a declared post-state; a text with half of a surrogate pair is refused as a shape error; `gnd.model.Model` refuses a version 7 document.
- r4, December 23, 2026, from implementing phase 1. No verdict rule changed. New: `trace:duplicate-field`, `trace:unknown-type`, `issues_total`, the warning `trace:not-judged`, the exact choice of `state.about`, the meaning of `computed_post`. Made exact: which readers return only a reason code, which calls the coverage gates look at, when a post-state is not comparable, `effects` for a proposed read and for overlapping writes. The inner report may be version 11, for models with dates.
- r3, December 23, 2026, after the plan panel. From its findings: a partial history gives no `pass` that a missing call could undo; a read that overlaps a write is `unchecked`; `end` closes every pending entry; an outcome after `end` revises nothing; pending work gives exit 4; `resolved_by`; rule IDs for wrongly written rules; `trace:precondition-inputs-uncovered`; `step`. From milestone 22 and the phase 1 spec, not read by the panel: state checks resume after settlement; `start_state` and `effects` for each call, `state.complete` for the log; `effects: []`; `load_trace_population`.
- r2, December 23, 2026: separate call, outcome and end events; overlap; `proposed` as a parameter; `check_trace`, digests and `max_work`; `about`, `missing`, `pending` reasons and `not_applicable`; refusal of uncovered helper inputs. Replaces the one-record-per-call format of r1.
- r1, December 23, 2026 (a05c08e1): first version. Never reviewed.
- r10, December 24, 2026, before the close. No verdict and no exit code changed. X4 and the sentence about computed relations were wrong for call logs and are corrected. A refusal for an uncovered relation now says to add it to `covers` with its starting rows.
