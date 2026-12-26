# Audit an agent's tool calls

Use this when an agent has finished a session, you have a log of its tool
calls, and you want to know whether the calls came in the right order. For
example: was the flight checked before the reservation was cancelled, and did
the flight change in between?

!!! note "Not in a release yet"

    Trace rules and call logs need GND from the `main` branch. Version 0.7.8 and
    earlier do not have them. Install it with
    `python -m pip install "get-nick-done @ git+https://github.com/vasiloglou/gnd-public@main"`.

!!! info "Files on GitHub"

    - [`model.orm.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_audit/model.orm.yaml): the model with its three trace rules
    - [`start.pop.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_audit/start.pop.yaml): the facts at the start
    - [`allowed.log.json`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_audit/allowed.log.json), [`rebooked.log.json`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_audit/rebooked.log.json), [`no_answer.log.json`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_audit/no_answer.log.json): the three sessions

Three pages cover tool calls. Pick by what you need:

| You want to | Page |
|---|---|
| Judge the order of calls in a log | this page |
| Count, add up, or look at every item of a list | [Check tool calls against a policy](check-tool-call-policies.md) |
| Stop a call before it runs | [Stop a tool call that breaks a policy](gate-tool-calls.md) |

GND judges the log you give it. It does not watch the agent, and it cannot tell
whether a tool's answer is true.

## The example

An airline agent has four tools: `check_flown`, `look_up`, `rebook` and
`cancel`. Install GND with the [quickstart](../quickstart.md), then copy the
model, the starting facts and three logs:

<!-- gnd-run expect=0 -->
```sh
python -c "import gnd, pathlib, shutil; shutil.copytree(pathlib.Path(gnd.__file__).parent / 'examples/tool_audit', 'tool_audit', dirs_exist_ok=True)"
```

The first session did everything right:

<!-- gnd-run expect=0 output=stdout -->
```sh
gnd check tool_audit/model.orm.yaml --pre tool_audit/start.pop.yaml --steps tool_audit/allowed.log.json
```

```text
...
CALL LOG S1: session completed, complete history
  c1 check_flown: succeeded, effects none, step 1
  c2 cancel: succeeded, effects applied, step 2
  c3 look_up: succeeded, effects none, step 3
  PASS check_before_cancelling at c2: 'cancel' needs an earlier 'check_flown': satisfied (calls: c1)
  PASS read_back_cancellation at c2 [discharged]: 'cancel' needs a later 'look_up': satisfied (calls: c3)
  PASS look_up_is_current at c3: 'look_up' must return what the state holds: satisfied (calls: c2)
```

In the second session the agent moved the reservation to another flight after
the check. The new flight was never checked, so the cancellation fails:

<!-- gnd-run expect=1 output=stdout -->
```sh
gnd check tool_audit/model.orm.yaml --pre tool_audit/start.pop.yaml --steps tool_audit/rebooked.log.json
```

```text
...
  FAIL check_before_cancelling at c3 [stale]: 'cancel' needs an earlier 'check_flown': a later call ended this evidence (calls: c1, c2)
...
```

In the third session the check ran, but nobody recorded its answer. GND does
not guess. It says what to look up:

<!-- gnd-run expect=4 output=stdout -->
```sh
gnd check tool_audit/model.orm.yaml --pre tool_audit/start.pop.yaml --steps tool_audit/no_answer.log.json
```

```text
...
  UNCHECKED check_before_cancelling at c2 [trace:missing-result]: 'cancel' needs an earlier 'check_flown': a result field was not recorded (calls: c1)
    look up: call id c1, field flown
...
```

## Write the rules

Trace rules need `version: 7` at the top of the model. Each operation then
lists what its tool returns, and a tool that only reads has `effects: []`:

```yaml
- id: check_flown
  parameters:
    - {name: reservation, object_type: reservation}
  results:
    - {name: flight, object_type: flight}
    - {name: flown, object_type: flown}
  effects: []
```

There are four types of rule.

**An earlier call is needed** (`requires-earlier`):

```yaml
- id: check_before_cancelling
  type: requires-earlier
  when: {op: cancel}
  earlier:
    op: check_flown
    match: {reservation: $reservation}
    result: {flown: false}
    current:
      - {fact_type: has_flight, bind: {reservation: $reservation, flight: $result.flight}}
  invalidated_by:
    - {op: rebook, match: {reservation: $reservation}}
```

- `match` ties the check to the *same* reservation.
- `result` is the answer it must have given.
- `current` says that the flight it looked at must still be the flight of this
  reservation when the cancellation is sent.
- `invalidated_by` lists the calls after which the check no longer counts.

If one of several reasons is enough, list them under `any_of`. Each reason has
its own `earlier` and `invalidated_by`:

```yaml
- id: a_reason_to_cancel
  type: requires-earlier
  when: {op: cancel}
  any_of:
    - earlier: {op: look_up, match: {reservation: $reservation}, result: {cabin: business}}
      invalidated_by: []
    - earlier:
        op: hours_since_booking
        match: {reservation: $reservation}
        result: {hours: {operator: "<=", right: 24}}
      invalidated_by: []
```

The rule fails only if every reason fails. If none holds but one is not known,
the verdict is `unchecked`.

The second reason compares a number. Read it from left to right: *the answer*
is at most 24. The right side can also be an argument of the call, such as
`$bags`. You can use `!=`, `<`, `<=`, `>` and `>=`; a plain value means equal.
GND refuses the model if the two sides are of different kinds. Values without an
order, such as two texts, can only be compared with `!=`.

**An earlier answer forbids the call** (`forbids-earlier`):

```yaml
- id: never_after_a_flown_answer
  type: forbids-earlier
  when: {op: cancel}
  earlier:
    op: check_flown
    match: {reservation: $reservation}
    result: {flown: true}
```

- One such answer is enough, also when a newer check says something else. No
  later call lifts the rule, so it has no `invalidated_by` and no `current`.
- Without `result`, any earlier successful call counts. With the same tool under
  `when` and `earlier`, the rule says "at most once".
- If no such answer is known, but a check has no recorded answer or no known
  outcome, the verdict is `unchecked`. The report names every check to look up.
- It does not ask for a check. If one is needed, add a `requires-earlier` rule.

**A later call is needed** (`requires-later`), for example to read a change
back. `released_by` lists other calls that end this duty:

```yaml
- id: read_back_cancellation
  type: requires-later
  when: {op: cancel}
  later:
    op: look_up
    match: {reservation: $reservation}
    result: {status: cancelled}
  released_by: []
```

**An answer must be true** (`result-matches-state`), measured against the
starting facts and the recorded changes:

```yaml
- id: look_up_is_current
  type: result-matches-state
  when: {op: look_up}
  current:
    - {fact_type: has_status, bind: {reservation: $reservation, status: $result.status}}
```

`gnd validate` prints every rule as a sentence. Read it before you trust the
rule:

<!-- gnd-run expect=0 output=stdout -->
```sh
gnd validate tool_audit/model.orm.yaml --trace
```

```text
...
  [alethic] read_back_cancellation: Each 'cancel' that succeeds needs a successful 'look_up' with reservation = the reservation of that 'cancel' that returned status = "cancelled", sent after that 'cancel' has finished. Nothing else ends this duty.
...
```

!!! warning "An empty list can hide a mistake"

    `invalidated_by` and `released_by` are required, but may be `[]`. GND never
    adds a call you forgot. If the rule above had an empty list and no
    `current`, the second session would pass.

## Write the log

A log is a JSON file with one event when a call is sent and one when its
outcome is known. This is the start of `allowed.log.json`:

```json
{
 "steps_schema": 2,
 "model": "model.orm.yaml",
 "session_id": "S1",
 "model_digest": "sha256:...",
 "operations_digest": "sha256:...",
 "trace_rules_digest": "sha256:...",
 "history": "complete",
 "events": [
  {"event": "call", "call_id": "c1", "op": "check_flown", "bindings": {"reservation": "R1"}},
  {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {"flight": "F100 06-01", "flown": false}}
 ]
}
```

`gnd validate MODEL --trace` prints the three digests. They tie the log to one
version of the rules: change the model, and GND refuses the old log.

| What happened | What to write |
|---|---|
| The tool failed and changed nothing | `"status": "failed"` |
| It timed out, and nobody knows | `"status": "unknown"`. Later you may add one `succeeded` or `failed` |
| It answered, but you did not keep a field | Leave the field out. Do not write `null` or a guess |
| Calls may be missing from the log | `"history": "partial"` |
| The session is over | `{"event": "end", "session": "completed"}`, or `aborted`, or `budget-exhausted` |

Write the `call` event before the tool runs. If two calls overlap, GND does not
assume which one took effect first.

## Read the result

| Exit code | Meaning |
|---|---|
| 0 | Every rule was judged, and none failed |
| 1 | At least one rule that must hold (`modality: alethic`) failed |
| 2 | Nothing failed, but a rule about single states had no facts to judge |
| 3 | The model, the facts or the log was refused. Nothing was judged |
| 4 | No rule failed, but at least one could not be decided, or still waits for a call because the log has no `end` |

A trace rule with `modality: deontic` is advice: it gives `WARNING` and leaves
the exit code alone.

**In CI**, accept only a result of 0, and read the verdict of each rule when you
get 4. `--format json` gives them under `trace.findings`, with the rule, the
call it is about, the verdict, the reason, and the calls it rests on.

**In Python**, `check_trace` judges only the trace rules:

<!-- gnd-run expect=0 output=stdout -->
```python
import json
from pathlib import Path

from gnd.trace import check_trace, load_trace_model, load_trace_population

folder = Path("tool_audit")
model = load_trace_model(folder / "model.orm.yaml")
start = load_trace_population(model, folder / "start.pop.yaml")
report = check_trace(model, start, json.loads((folder / "rebooked.log.json").read_text()))

print(report["exit_code"])
for finding in report["trace"]["findings"]:
    print(finding["about"], finding["rule"], finding["verdict"], finding["cause"], finding["evidence"])
```

```text
1
c3 check_before_cancelling fail stale ['c1', 'c2']
c3 read_back_cancellation pass None ['c4']
c4 look_up_is_current pass None ['c3']
```

It skips preconditions and the rules about single states. `gnd.api.transition`
runs those too and gives the same report as the command.

## Limits

- **The log is a claim.** A wrong or missing entry can give a wrong verdict. Set
  `history` to `partial` if you are not sure that every call is there.
- **State rules over a computed relation.** List the computed relation under
  `covers` too, with its rows at the start. GND works out the later rows itself.
  If you leave the relation out, the log is refused or the result is undecided,
  even when the agent did nothing wrong.
- **Missing starting facts.** List every fact type that a rule or precondition
  reads under `covers`. Otherwise the answer is `unchecked`, or the log is
  refused.
- **`unchecked` can be too careful.** GND judges each call and each fact alone.
  If two overlapping calls each set a different flight, it does not conclude
  that the reservation has *some* flight.
- **Decimals.** In call logs `"+01.00"` equals `"1"`. In the older walk files
  (`steps_schema: 1`) the two are different texts, and a precondition can fail
  for that reason. Write decimals the same way everywhere.
- **Very long logs.** `max_work` in Python limits the work on trace rules; what
  is left over is `unchecked`. It does not limit the state checks.
- **What the rules cannot say.** They cannot count, add amounts, or look at
  every item of a list. They do not measure time: "within 24 hours" needs a tool
  that returns the hours. Use [recorded facts](check-tool-call-policies.md) for
  the rest.
- **Other tools refuse the model.** Only `gnd validate`, `gnd check`, the
  Python calls above and [the gate](gate-tool-calls.md) read version 7. See
  [what each tool does](../reference/trace-compatibility.md#what-each-tool-does).

## Credits

The idea of stating an agent's policy as rules over the history of its tool
calls is from **Soteria**: Mike He, Ankush Desai, Sharad Malik and Aarti Gupta,
[Soteria: Formally Verified Planning with Runtime Enforcement for Safe LLM
Agents](https://arxiv.org/abs/2611.17880), arXiv:2611.17880, 2026
([code](https://github.com/TrustedAgents/Soteria), Apache-2.0). Soteria also
plans the calls and enforces the rules while the agent runs.

The sentence behind `check_before_cancelling` is from the airline policy of
[τ²-bench](https://github.com/sierra-research/tau2-bench) by Sierra Research
(MIT). We read Soteria's copy of it.

The three rule types, their YAML form, the example logs and the checker are
GND's own. No Soteria code is included, and none of these authors has reviewed
or endorsed this page.
