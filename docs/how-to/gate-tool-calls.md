# Stop a tool call that breaks a policy

Use this when a program runs an agent's tool calls and a written policy says
what must happen first. The gate asks GND before each call. The tool runs only
on a clear yes.

The first half is a tutorial: an airline agent tries to cancel two trips. One
call is blocked, one is allowed. It takes about ten minutes and needs no API
key. The second half is for putting the gate into your own program.

!!! note "Not in a release yet"

    The gate and its example need GND from the `main` branch. Version 0.7.8 and
    earlier do not have them. Install it with
    `python -m pip install "get-nick-done @ git+https://github.com/vasiloglou/gnd-public@main"`.

!!! info "Files on GitHub"

    - [`model.orm.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/gated_agent/model.orm.yaml): the model with its rule
    - [`start.pop.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/gated_agent/start.pop.yaml): the facts at the start
    - [`airline.py`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/gated_agent/airline.py): the stand-in airline and the two helpers

!!! warning "The gate sees only what you send through it"

    A call made without the gate is not stopped, and the gate does not notice
    it. GND judges the recorded calls and answers. It cannot tell whether a
    tool's answer is true.

## Tutorial: one blocked call and one allowed call

Install GND with the [quickstart](../quickstart.md), then copy the example:

<!-- gnd-run expect=0 -->
```sh
python -c "import gnd, pathlib, shutil; shutil.copytree(pathlib.Path(gnd.__file__).parent / 'examples/gated_agent', 'gated_agent', dirs_exist_ok=True)"
gnd validate gated_agent/model.orm.yaml
```

The policy sentence is: "If any portion of the flight has already been flown,
the agent cannot help". The model turns it into a rule about the order of calls:

```yaml
trace_rules:
  - id: check_before_cancelling
    type: requires-earlier
    when: {op: cancel_reservation}
    earlier:
      op: check_flown
      match: {reservation: $reservation}
      result: {flown: false}
      current:
        - {fact_type: reservation_has_itinerary, bind: {reservation: $reservation, itinerary: $result.itinerary}}
    invalidated_by: []
```

Before `cancel_reservation`, there must be a `check_flown` of the *same*
reservation that answered `flown: false`. The last part says that the checked
flights must still be the flights of that reservation.

### 1. Without the gate

Trip R2 has a flight that was already flown. Nothing stops the agent:

<!-- gnd-run expect=0 output=stdout -->
```python
from gated_agent.airline import cancel_reservation, runs

cancel_reservation({"reservation": "R2"})
print("calls that reached the airline:", runs)
```

```text
calls that reached the airline: ['cancel_reservation']
```

### 2. A blocked call

`gated_agent/airline.py` holds the stand-in airline and two short helpers.
`open_session` opens the gate with the model and the starting facts. `attempt`
is the pattern to copy:

```python
decision = gate.preview(call)
if decision.decision != "allow":
    return decision
return gate.dispatch(decision.permit, call, tool)
```

Now the agent tries to cancel R1 without checking first:

<!-- gnd-run expect=0 output=stdout -->
```python
from gated_agent.airline import attempt, cancel_reservation, open_session, runs

gate = open_session("S1")
attempt(gate, "c1", cancel_reservation, "R1")
print("calls that reached the airline:", runs)
```

```text
cancel_reservation R1: block (rule-failed) check_before_cancelling
calls that reached the airline: []
```

The airline was never called.

### 3. An allowed call

The agent makes the missing check and asks again. This is a new Python process.
The gate reads the session back from its folder:

<!-- gnd-run expect=0 output=stdout -->
```python
from gated_agent.airline import attempt, cancel_reservation, check_flown, open_session, runs

gate = open_session("S1")
attempt(gate, "c1", check_flown, "R1")
attempt(gate, "c2", cancel_reservation, "R1")
print("calls that reached the airline:", runs)
```

```text
check_flown R1: allow (no-rule-applies)
cancel_reservation R1: allow (rules-hold) check_before_cancelling
calls that reached the airline: ['check_flown', 'cancel_reservation']
```

A check is not a password. For R2 it answers `flown: true`, and the
cancellation stays blocked:

<!-- gnd-run expect=0 output=stdout -->
```python
from gated_agent.airline import attempt, cancel_reservation, check_flown, open_session, runs

gate = open_session("S1")
attempt(gate, "c3", check_flown, "R2")
attempt(gate, "c4", cancel_reservation, "R2")
print("calls that reached the airline:", runs)
```

```text
check_flown R2: allow (no-rule-applies)
cancel_reservation R2: block (rule-failed) check_before_cancelling
calls that reached the airline: ['check_flown']
```

### 4. When a tool does not answer

In a second session the airline times out. Nobody knows whether R1 is
cancelled, so the gate blocks further changes until you find out:

<!-- gnd-run expect=0 output=stdout -->
```python
from gated_agent.airline import attempt, cancel_and_time_out, cancel_reservation, check_flown, open_session, runs

gate = open_session("S2")
attempt(gate, "c1", check_flown, "R1")
outcome = attempt(gate, "c2", cancel_and_time_out, "R1", operation="cancel_reservation")
print("outcome:", outcome.status)
attempt(gate, "c3", cancel_reservation, "R1")

gate.reconcile("c2", "failed", source="the airline's support desk: nothing was cancelled")
attempt(gate, "c3", cancel_reservation, "R1")
print("calls that reached the airline:", runs)
```

```text
check_flown R1: allow (no-rule-applies)
cancel_reservation R1: allow (rules-hold) check_before_cancelling
outcome: unknown
cancel_reservation R1: block (unresolved-write)
cancel_reservation R1: allow (rules-hold) check_before_cancelling
calls that reached the airline: ['check_flown', 'cancel_reservation', 'cancel_reservation']
```

The gate never repeats a call by itself.

### 5. End the session and check it again

<!-- gnd-run expect=0 output=stdout -->
```python
import json
from gated_agent.airline import open_session

gate = open_session("S1")
report = gate.finish("completed")
print("broken rules:", report["fails"])
with open("S1.json", "w") as stream:
    json.dump(gate.log(), stream)
```

```text
broken rules: []
```

The log is an ordinary call log. Anyone with the model and the starting facts
can judge it without the gate. See [Audit an agent's tool calls](audit-tool-calls.md):

<!-- gnd-run expect=0 -->
```sh
gnd check gated_agent/model.orm.yaml --pre gated_agent/start.pop.yaml --steps S1.json
```

## Put it into your own program

### The three answers

Treat `undecided` as no. The tool runs only on `allow`.

| Answer | Reason | What happened | What to do |
|---|---|---|---|
| `block` | `rule-failed` | A rule named in `rules` does not hold | Tell the agent the rule |
| `block` | `earlier-violation` | An earlier call already broke a rule. Only tools listed as `read_only` may run | A person decides |
| `block` | `unresolved-write` | An earlier change has an unknown outcome | Find out, then `reconcile` |
| `block` | `call-open` | A call is running, or a crash left it open | Wait, or `recover` |
| `block` | `invalid-request` | Unknown tool, wrong arguments, or a call ID used before | Correct the request |
| `block` | `session-ended` | The session is over | Start a new one |
| `block` | `journal-refused` | The session folder is damaged, was changed, or cannot be read | Find out why before you start a new session |
| `undecided` | `missing-evidence` | A needed answer is missing. `missing` names the call and field | Look it up |
| `undecided` | `needs-result` | A rule about this call's own answer cannot be judged yet | See `audit_after` below |
| `undecided` | `check-failed` | The check failed, was too slow or was too large. See `cause` | Shorten the session, or report the fault |
| `allow` | `rules-hold`, `no-rule-applies`, `audit-after` | The call may run | `dispatch` |

A rule marked as advice (`modality: deontic`) never blocks. It appears in
`warnings`. An answer names rules, calls and fields. `detail` can quote the
checker's own message.

### Settings

| Setting | Meaning | If you forget it |
|---|---|---|
| `read_only` | Tools that change nothing | The tool counts as a change and is blocked more often. It never runs more freely |
| `audit_after` | For a rule about a lookup's own answer: the lookups that may run before the rule is judged. If the answer lacks the field, the rule usually stays open: later calls go on, and `finish` lists it under `unchecked`. If no value of the field could satisfy the rule, the rule is broken, and later changes are blocked | The lookup stays `undecided` |
| `max_calls`, `max_facts` | 100 calls and 1,000 starting facts | The defaults apply |
| `check_deadline` | 30 seconds. An answer that comes later counts as `undecided` | The default applies |

List every fact type that a rule or an effect reads under `covers` in the
starting facts. If a rule about facts reads one that is not listed, `Gate.open`
refuses. A rule about all instances of an object type, and an operation that
creates one, read every fact type where such an instance can appear. A computed
fact type needs its inputs listed too. If only a precondition reads it, the
answer is `undecided`.

If the starting facts state a computed fact that does not
follow from the others, every change is blocked as `earlier-violation`.

Do not list instances under `instances`: `Gate.open` refuses, because the
checker forgets them after the first call. State a fact about each one.

### Write the tool function

- Raise `gnd.gate.ToolRefused` only if nothing happened **and nothing can
  happen later**. The gate then treats the call as if it had changed nothing. Its call
  ID is used up: try again under a new one.
- Any other exception counts as "unknown". For a change, that blocks later
  changes until you call `reconcile`.
- Return the fields that the model declares. A missing field is recorded as
  missing.
- A permit works once, for exactly the call you previewed, and only while the
  history has not changed. If two calls race, one runs. Preview the other again.

### After a crash

The gate writes each call down before the tool starts. If your program dies in
between, the call stays open and everything else is blocked. Open the session
again and say what you know:

```python
gate.recover("c7", source="restart after a crash")          # the outcome is now "unknown"
gate.reconcile("c7", "succeeded", source="airline record")  # once you have looked it up
```

The agent has no way to call these two. Keep it that way.

### What is stored

The session folder holds every argument and answer, so it holds your customers'
data. Only its owner can read it. The gate never deletes it; that is up to you.

An open gate notices when a file that it has read is changed or gone. A gate
that opens the folder again cannot notice that the *last* file was changed, or
that the last files were deleted. Someone who can write to the folder can also
rewrite all of it. Keep it where the agent cannot reach it.

All arguments and answers of a session may take 10 MiB together, counted as
`json.dump` writes them: a letter such as é takes 6 bytes. A call that would go
beyond that is `undecided`, with the cause `max_log`; a single call of more than
10 MiB of UTF-8 text is a `block`, `invalid-request`. An answer that goes beyond it is recorded
as unknown; settle it with `reconcile` and leave out the large result.

Use a local disk on macOS or Linux. Network disks were not tested, and the gate
does not open on Windows.

## What it cannot do

- **It cannot see** calls made outside it, changes other people make, or two
  sessions working on the same booking.
- **Many policy sentences do not fit.** A `trace_rules` entry can say "this
  call needs that earlier answer about the same thing", or "never after that
  answer". It can compare an answer with a number and accept one of several
  reasons. It cannot count, add up amounts, or look at every item of a list.
- **We measured one policy.** Of the 32 airline rules that GND can check
  [after the fact](check-tool-call-policies.md), we wrote 12 for the gate.
  One of them needs a tool that says how long ago the booking was made; the
  airline has no such tool, so your program must add it. In our 33 labelled
  calls the gate decided 21 as labelled by a rule, allowed 3 correctly because
  no rule applied, and let 9 through that the policy forbids or leaves open.
- **It guards only programs that use it.** A project made with `gnd codegen`
  does not contain the rules about operations, and nothing there says so.
  `gnd exp run` refuses a model with `trace_rules`.
- **It can block too much.** See the next section.

## How well it works

We ran the gate on 13 of 200 recorded airline sessions from τ²-bench. We chose
them and wrote down the expected answers first. All answers were as expected.
The sessions were picked to include rule breaks, so these are counts, not rates.

| Calls | Number |
|---|---|
| All | 167 |
| That change something | 38 |
| Blocked | 7 |
| of these, right by policy text and benchmark | 4 |
| of these, right by policy text, but the benchmark cancels the flown trip | 2 |
| of these, wrong: a booking the agent had just made, cancelled without a separate lookup | 1 |
| Undecided | 0 |
| Let through although wrong: a cancellation without a valid reason, and two repeated bookings | 3 |

Time on one Mac, over the same 167 calls. A session had at most 34 calls:

| | Half within | 99% within |
|---|---|---|
| `preview` | 24 ms | 78 ms |
| `dispatch`, with the tool's own time left out | 27 ms | 72 ms |

With the machine four times as busy, both took about twice as long. A check replays the whole session, so its time grows with calls times starting
facts. At both default limits one check took about 4 seconds, and more than 10
on a busy machine.

We did not measure what an agent does after a block, or how many more tasks
succeed with the gate.

## Where the idea comes from

Enforcing rules over the history of an agent's tool calls while the agent runs
is the subject of *Soteria: Formally Verified Planning with Runtime Enforcement
for Safe LLM Agents* by Mike He, Ankush Desai, Sharad Malik and Aarti Gupta
([arXiv:2611.17880](https://arxiv.org/abs/2611.17880),
[code](https://github.com/TrustedAgents/Soteria), Apache-2.0). The airline
policy and the recorded sessions are from
[τ²-bench](https://github.com/sierra-research/tau2-bench) by Sierra Research
(MIT). We read the recordings from a
[copy](https://github.com/AD1024/tau2-bench) and do not redistribute them. The
gate is our own code, and none of these authors has reviewed it.
