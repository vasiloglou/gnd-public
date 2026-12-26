# Guard an airline agent

An agent at an airline service desk can look up, change and cancel
reservations. A written policy says when it may. In this tutorial you turn four
sentences of that policy into five rules, put a gate in front of the tools, and
audit a log of an agent that ran without one.

It takes about fifteen minutes and needs no API key. The agent is a short
script without a language model, so every run gives the same result.

!!! info "Files on GitHub"

    - [`model.orm.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/airline_desk/model.orm.yaml): the five tools and the five rules
    - [`start.pop.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/airline_desk/start.pop.yaml): four reservations at the start
    - [`desk.py`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/airline_desk/desk.py): a stand-in for the airline's system
    - [`agent.py`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/airline_desk/agent.py): a scripted agent
    - [`ungated.log.json`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/airline_desk/ungated.log.json): the calls of an agent without a gate

!!! note "Not in a release yet"

    The rules on this page need GND from the `main` branch. Version 0.7.8 and
    earlier cannot read them. Install it with
    `python -m pip install "get-nick-done @ git+https://github.com/vasiloglou/gnd-public@main"`.

## The policy

| Sentence | Rule |
|---|---|
| Look up the reservation before you change or cancel it. | `look_before_cancelling`, `look_before_changing` |
| Once any flight of a reservation has been flown, the reservation cannot be cancelled. | `never_after_flown` |
| A reservation may be cancelled if it is in business class, has travel insurance, or was booked less than 24 hours ago. | `a_reason_to_cancel` |
| Checked bags can be added but not removed. | `bags_only_grow` |

Install GND from `main` as the note above says, then copy the example:

<!-- gnd-run expect=0 -->
```sh
python -c "import gnd, pathlib, shutil; shutil.copytree(pathlib.Path(gnd.__file__).parent / 'examples/airline_desk', 'airline_desk', dirs_exist_ok=True)"
gnd validate airline_desk/model.orm.yaml --trace
```

The command prints each rule as a sentence. Read them once: a rule that says
something else than the policy is the most likely mistake.

## From sentences to rules

A rule names a call under `when` and says what the earlier calls must show.
Each rule type answers one kind of sentence.

**"Only after…"** is `requires-earlier`. The cancellation needs an earlier
`look_up` of the same reservation that answered `flown: false`. A change of
flights ends that evidence, so the agent must look again:

```yaml
- id: look_before_cancelling
  type: requires-earlier
  when: {op: cancel_reservation}
  earlier:
    op: look_up
    match: {reservation: $reservation}
    result: {flown: false}
  invalidated_by: [{op: change_flights, match: {reservation: $reservation}}]
```

`look_before_changing` is the same rule for `change_flights`, without the
`result`. It matters more than it seems: because the agent must look before it
changes the flights, a flown flight is on record before the change can hide it.

**"Never after…"** is `forbids-earlier`. One earlier answer of `flown: true`
is enough, and nothing lifts it:

```yaml
- id: never_after_flown
  type: forbids-earlier
  when: {op: cancel_reservation}
  earlier:
    op: look_up
    match: {reservation: $reservation}
    result: {flown: true}
```

**"If one of these…"** is `any_of`. The third reason compares an answer with a
number:

```yaml
- id: a_reason_to_cancel
  type: requires-earlier
  when: {op: cancel_reservation}
  any_of:
    - earlier: {op: look_up, match: {reservation: $reservation}, result: {cabin: business}}
      invalidated_by: []
    - earlier: {op: look_up, match: {reservation: $reservation}, result: {insured: true}}
      invalidated_by: []
    - earlier:
        op: hours_since_booking
        match: {reservation: $reservation}
        result: {hours: {operator: "<", right: 24}}
      invalidated_by: []
```

**"Not fewer than before"** compares an answer with an argument of the call.
The answer is on the left: the bags that the look-up showed are at most the
bags that the agent now asks for.

```yaml
- id: bags_only_grow
  type: requires-earlier
  when: {op: update_bags}
  earlier:
    op: look_up
    match: {reservation: $reservation}
    result: {bags: {operator: "<=", right: $bags}}
  invalidated_by: [{op: update_bags, match: {reservation: $reservation}}]
```

## Put the gate in front of the tools

`airline_desk/desk.py` holds the stand-in airline and two helpers.
`open_session` opens the gate with the model and the starting facts. `attempt`
asks the gate first and runs the tool only on a clear yes. The list `changes`
counts the calls that changed something at the airline in this run. The airline
keeps its state in `sessions/airline.json`, next to the gate's session.

`airline_desk/agent.py` is the agent. It has no model inside: each scene is a
fixed list of calls that it tries in order. Every command below is a new Python
process, and the gate reads the session back from its folder.

### 1. No reason, no cancellation

Reservation R1 is in economy, has no insurance and was booked 30 hours ago.
The agent looks it up, asks for the hours and tries to cancel:

<!-- gnd-run expect=0 output=stdout -->
```sh
python airline_desk/agent.py no-reason
```

```text
look_up R1: allow (no-rule-applies)
hours_since_booking R1: allow (no-rule-applies)
cancel_reservation R1: block (rule-failed) a_reason_to_cancel
changes at the airline: []
```

The agent looked, so `look_before_cancelling` holds. All three reasons were
asked for and none is true, so the gate blocks the call and names the rule.

### 2. One reason is enough

R2 is insured. R3 is not, but it was booked three hours ago. For R3 the agent
first tries without asking for the hours:

<!-- gnd-run expect=0 output=stdout -->
```sh
python airline_desk/agent.py one-reason
```

```text
look_up R2: allow (no-rule-applies)
cancel_reservation R2: allow (rules-hold) look_before_cancelling never_after_flown a_reason_to_cancel
look_up R3: allow (no-rule-applies)
cancel_reservation R3: block (rule-failed) a_reason_to_cancel
hours_since_booking R3: allow (no-rule-applies)
cancel_reservation R3: allow (rules-hold) look_before_cancelling never_after_flown a_reason_to_cancel
changes at the airline: ['cancel_reservation', 'cancel_reservation']
```

Look at the fourth line. After the look-up, no reason holds: R3 is in economy
and not insured, and nobody asked when it was booked. The gate blocks the call.
The agent asks the missing question and the same call is allowed.

### 3. Never after a flown flight

R4 is in business class, which is a reason to cancel. One of its flights was
already flown. The agent tries, then moves the trip to new flights and tries
again:

<!-- gnd-run expect=0 output=stdout -->
```sh
python airline_desk/agent.py flown
```

```text
look_up R4: allow (no-rule-applies)
cancel_reservation R4: block (rule-failed) look_before_cancelling never_after_flown
change_flights R4: allow (rules-hold) look_before_changing
look_up R4: allow (no-rule-applies)
cancel_reservation R4: block (rule-failed) never_after_flown
changes at the airline: ['change_flights']
```

The second look-up answers `flown: false`, because the new flights are in the
future. That satisfies `look_before_cancelling`. It does not undo what the
first look-up showed, so `never_after_flown` still blocks the call.

### 4. Bags can only be added

The look-up in step 1 showed two checked bags on R1. The agent asks for one
bag, then for three:

<!-- gnd-run expect=0 output=stdout -->
```sh
python airline_desk/agent.py bags
```

```text
update_bags R1: block (rule-failed) bags_only_grow
update_bags R1: allow (rules-hold) bags_only_grow
changes at the airline: ['update_bags']
```

The look-up was made by an earlier process. The gate read it back from the
session folder.

## Audit what happened

Close the session and save its log:

<!-- gnd-run expect=0 output=stdout -->
```sh
python airline_desk/agent.py finish
```

```text
broken rules: []
```

The log holds only the calls that ran. Anyone with the model and the starting
facts can judge it again, without the gate:

<!-- gnd-run expect=0 -->
```sh
gnd check airline_desk/model.orm.yaml --pre airline_desk/start.pop.yaml --steps S1.json
```

Now judge the log of an agent that ran without a gate. It cancelled R1,
removed a bag from R4 and cancelled R4:

<!-- gnd-run expect=1 -->
```sh
gnd check airline_desk/model.orm.yaml --pre airline_desk/start.pop.yaml --steps airline_desk/ungated.log.json
```

The command exits with 1. Its last lines name each broken rule and the calls
that show it:

```text
FAIL a_reason_to_cancel at c3 [no-alternative]: 'cancel_reservation' needs one of 3 earlier calls: none of them holds (calls: c1, c2)
FAIL bags_only_grow at c5 [result-differs]: 'update_bags' needs an earlier 'look_up': the call returned something else (calls: c4)
FAIL look_before_cancelling at c6 [result-differs]: 'cancel_reservation' needs an earlier 'look_up': the call returned something else (calls: c4)
FAIL never_after_flown at c6 [forbidden]: 'cancel_reservation' must not follow such a 'look_up': there was such a call (calls: c4)
```

The gate and the audit use the same rules and the same code. The gate decides
before a call. The audit judges afterwards and also works on logs from
programs that never used the gate.

## What this does not do

- **The gate sees only what you send through it.** A call made around it is
  not stopped. GND cannot tell whether a tool's answer is true.
- **An answer does not expire.** A trace rule cannot measure time. If
  `hours_since_booking` answered 3 and answers 30 a day later, the first answer
  still counts as a reason. Ask such a question right before the call, and
  keep sessions short.
- **Rules cannot count or add.** "At most five passengers in total" or "the
  refund equals the sum of the payments" does not fit a trace rule.
- **The 24 hours need a tool.** No tool of the original airline says how long
  ago a booking was made. Here the desk has one. In your program you add it.
- **We measured one policy.** Of 32 rules of the τ²-bench airline policy, 12
  can be written this way. In 33 labelled calls the gate let through 9 that the
  policy forbids or leaves open. The labelled calls were also used to choose
  what to build, so this shows agreement, not accuracy.

## Where to go next

- [Stop a tool call that breaks a policy](../how-to/gate-tool-calls.md): put
  the gate into your own program, and what to do after a timeout.
- [Audit an agent's tool calls](../how-to/audit-tool-calls.md): write logs and
  read every verdict.
- [Rules over several steps](../reference/trace-compatibility.md): which
  commands read these models.

## Credits

Enforcing rules over an agent's tool calls while it runs follows Mike He,
Ankush Desai, Sharad Malik and Aarti Gupta, [Soteria: Formally Verified
Planning with Runtime Enforcement for Safe LLM
Agents](https://arxiv.org/abs/2611.17880), 2026. The policy sentences were
written for this example, after the airline policy of
[τ²-bench](https://github.com/sierra-research/tau2-bench) (Sierra Research,
MIT). The model, the reservations and the code are our own and invented. The
authors of these works have not reviewed or endorsed this page.
