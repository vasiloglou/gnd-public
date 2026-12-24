# Check an agent's tool calls against a policy

Use this when an agent calls tools, a written policy says what must happen
before each call, and you want to know whether a recorded session followed it.
The example is an airline agent that may cancel a reservation only after
checking that none of its flights has been flown.

GND checks a record of what happened. It does not watch the agent or block a
call. The verdict is only as good as the record you give it.

!!! info "Files on GitHub"

    - [`tool_policy/model.orm.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_policy/model.orm.yaml): four kinds of recorded call and two rules
    - [`tool_policy/`](https://github.com/vasiloglou/gnd-public/tree/main/src/gnd/examples/tool_policy): the five recorded sessions used below
    - [this page's Markdown source](https://github.com/vasiloglou/gnd-public/blob/main/docs/how-to/check-tool-call-policies.md)

Install GND with the [quickstart](../quickstart.md), then copy the example:

<!-- gnd-run expect=0 -->
```sh
python -c "import gnd, pathlib, shutil; shutil.copytree(pathlib.Path(gnd.__file__).parent / 'examples/tool_policy', 'tool_policy', dirs_exist_ok=True)"
gnd validate tool_policy/model.orm.yaml
```

## Record each call as a fact

Give every fact the session and the step number of the call. Record the inputs
and the result separately, because a call can be made and never answered.

```yaml
facts:
  looked_up:
    - {session: S1, step: 1, reservation: R1, itinerary: "F100,F200"}
  asked_if_unflown:
    - {session: S1, step: 2, reservation: R1, itinerary: "F100,F200"}
  unflown_answer:
    - {session: S1, step: 2, answer: "yes"}
  cancelled:
    - {session: S1, step: 3, reservation: R1}
```

`itinerary` is one text value for the ordered list of flights. Your adapter
must write the same list the same way every time.

## Write "only after" as a rule

"Cancel only after checking" becomes: for every cancellation, there exists an
earlier check. Order is a comparison between two step numbers.

```yaml
antecedent:
  - {fact_type: cancelled, bind: {session: $s, step: $now, reservation: $r}}
  - {fact_type: looked_up, bind: {session: $s, step: $seen, reservation: $r, itinerary: $i}}
where:
  - {left: $seen, operator: "<", right: $now}
consequent:
  exists:
    atoms:
      - {fact_type: asked_if_unflown, bind: {session: $s, step: $before, reservation: $r, itinerary: $i}}
      - {fact_type: unflown_answer, bind: {session: $s, step: $before, answer: "yes"}}
    where:
      - {left: $before, operator: "<", right: $now}
```

`$r` and `$i` appear on both sides. That is what ties the check to *this*
reservation and to *these* flights. A second rule in the model,
`look_up_before_cancelling`, requires the lookup itself.

## Check the sessions

The first session did everything in order:

<!-- gnd-run expect=0 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/allowed.pop.yaml --rule-ids
```

In the next one the check succeeded, but on reservation R2, which has the same
flights. It fails:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/other_reservation.pop.yaml --rule-ids
```

```text
  [fail] constraint:check_unflown_before_cancelling (constraints[1]): Guarded exists consequent evaluated over bindings=1 — violated by bindings: {'$s': 'S1', '$now': '3', '$r': 'R1', '$seen': '1', '$i': 'F100,F200'}.
    remedy: Check this reservation's current flights, and cancel only after the answer is yes.
```

`$now` is the step to look at: the cancellation at step 3 has no matching
check before it. A check that comes too late fails the same way:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/late_check.pop.yaml --rule-ids
```

## Decide what a missing answer means

If the check was called and its answer was never recorded, you must choose.
List `unflown_answer` under `covers` to say "every answer is in this file".
A missing one then counts as no answer, and the rule fails:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/no_answer.pop.yaml --rule-ids
```

Leave it out of `covers` to say "answers may be missing". The rule is then
`unchecked` and the command exits 4:

<!-- gnd-run expect=4 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/answer_unknown.pop.yaml --rule-ids
```

This choice covers the whole file. You cannot mark one answer as unknown and
keep the others decided: with two cancellations and one missing answer, the
other cancellation becomes undecided too. Check each session in its own file
to limit the effect.

## Patterns for other clauses

All 24 airline rules printed in the [Soteria paper](https://arxiv.org/abs/2611.17880)
can be written this way and checked with one `gnd check`. These patterns cover
them:

| The policy says | Write |
|---|---|
| A before B | `exists` with an earlier step |
| A before B, on the same subject | the same variable in both facts |
| Any one of several grounds | `any_of`, one branch per ground |
| Every time A happened earlier, B must have happened too | A in the `antecedent`, B in `exists` |
| B must follow A | `exists` with a later step; check only finished sessions |
| At most three | four rows in the `antecedent`, in order, and a comparison that cannot hold |
| An amount follows from a rate | an exact comparison with `mul` |
| One earlier lookup must cover every item | a `semiderived` helper that finds such a lookup, read inside `any_of` |

Three details save time:

- An "at most three" rule is `vacuous` while the limit is respected. It has
  nothing to judge.
- With a helper relation, a session that follows the policy exits 4, not 0,
  because nobody claimed the helper's rows. Read the rule verdicts instead of
  the exit code.
- Rule and fact ids must be lower case. With a capital letter the model is
  refused, and the message names other fields.

The complete model and its cases are in the repository's
[test fixtures](https://github.com/vasiloglou/gnd-public/tree/main/tests/fixtures/trace_policy).

## Check the rule against the policy, not only the trace

A rule can be checked perfectly and still be weaker than the policy. The
printed airline rules, checked exactly as written, accept these sessions:

| Session | Why the printed rule accepts it |
|---|---|
| The flown check was made on another reservation with the same flights | it compares flights, not reservations |
| The flights were replaced after the check | any earlier lookup will do, not the latest |
| An insured customer cancels for a reason insurance does not cover | it looks at the insurance flag only |
| One gift card pays twice, each time within its balance | it checks each payment alone |
| A delayed flight is compensated at the rate for a cancelled one | it allows either rate |

The first two are why the example rule above uses both `$r` and `$i` and looks
at every earlier lookup.

## What GND cannot check from tool calls

We split the
[airline policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md)
into 128 clauses. 22 of them are about the conversation or about judgment, and
no tool call shows them. GND can use these only if someone, or a reviewed
classifier, records the answer as a fact.

| Policy lines | Clause |
|---|---|
| 7 | Use only what the user or the tools said; no outside knowledge or procedures; no recommendations or subjective comments |
| 9 | Refuse requests that are against the policy |
| 11 | Transfer when, and only when, a request is out of scope; send the fixed transfer message |
| 63 | Ask for the trip type, the origin and the destination |
| 93 | Do not add bags the user does not need |
| 96 | Ask whether the user wants insurance |
| 102, 103, 132, 133 | The user gives their own user id; help them find a reservation id |
| 127 | The user names the payment or refund method |
| 135 | Infer the reason for cancelling from what the user wrote |
| 151 | Do not offer compensation unless the user asks |
| 161 | The user wants to change or cancel the delayed reservation |

Another 66 clauses have no printed rule. 30 define terms, such as what
"delayed" means. The other 36 are rules that need facts the recorded calls do
not carry. They were not part of this test:

- **Fares and fees:** price differences, bag fees, unused certificate value.
- **Passengers:** names, birth dates, at most five, everyone on the same flights and cabin.
- **Flights and cabins:** seat status when booking, one cabin per reservation, trip type kept, no cabin change after a flown leg.
- **Refunds:** the original payment method, within five to seven business days. GND has no business calendar, so the adapter must supply the count of days.
- **Order and identity:** the user id first, the reason before cancelling, the change before compensation for a delay, the transfer call before its message.
- **Permissions:** what the agent or the user may do. A permission forbids nothing by itself.

One question belongs to the policy's owner. If a customer upgrades to business
and then cancels, does the original cabin count or the current one? The text
does not say. Your adapter decides by recording one or the other, so ask
before you choose.

## Next

- [Guarded rules](../bookrec/08-guarded-rules.md) builds up the rule language step by step.
- [Data and transitions](../guides/data-and-transitions.md) explains `covers`, vacuous rules and state changes.
- [Adopt rules with a baseline](adopt-rules-with-a-baseline.md) puts a check like this in CI.
