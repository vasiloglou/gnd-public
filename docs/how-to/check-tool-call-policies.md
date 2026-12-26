# Check an agent's tool calls against a policy

Use this when an agent calls tools, a written policy says what must happen
before each call, and you want to know whether a recorded session followed it.
The example is an airline agent that may cancel a reservation only after
checking that none of its flights has been flown.

If you only need "this call needs that earlier call", a trace rule is shorter
and reads the call log directly: see
[Audit an agent's tool calls](audit-tool-calls.md). To stop such a call before
it happens, see [the gate](gate-tool-calls.md).

This page checks a record of what happened. It does not watch the agent or block
a call. The verdict is only as good as the record you give it.

!!! note "Not in a release yet"

    The commands and the example on this page need GND from the `main` branch. Version 0.7.8 and
    earlier do not have them. Install it with
    `python -m pip install "get-nick-done @ git+https://github.com/vasiloglou/gnd-public@main"`.

!!! info "Files on GitHub"

    - [`tool_policy/model.orm.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_policy/model.orm.yaml): four kinds of recorded fact and three rules
    - [`tool_policy/`](https://github.com/vasiloglou/gnd-public/tree/main/src/gnd/examples/tool_policy): the seven recorded sessions used below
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
  saw_flights:
    - {session: S1, step: 1, reservation: R1, itinerary: "F100 06-01, F200 06-02"}
  asked_if_unflown:
    - {session: S1, step: 2, reservation: R1, itinerary: "F100 06-01, F200 06-02"}
  unflown_answer:
    - {session: S1, step: 2, answer: "yes"}
  cancelled:
    - {session: S1, step: 3, reservation: R1}
```

`itinerary` is one text value for the ordered list of flights. Include
everything that identifies a flight: the same flight number flies on many
dates. Write the same list the same way every time.

Record the reservation for each check, even when the tool itself receives only
the flights, as the airline's own check does. Without it, nobody can tell which
of two bookings on the same flights was checked.

`saw_flights` holds every call that showed the agent a reservation's flights.
That includes a call that *changed* them. If you leave the change out, GND
judges flights the customer no longer has.

## Write "only after" as a rule

"Cancel only after checking" becomes: for every cancellation, there exists an
earlier check. Order is a comparison between two step numbers.

```yaml
antecedent:
  - {fact_type: cancelled, bind: {session: $s, step: $now, reservation: $r}}
  - {fact_type: saw_flights, bind: {session: $s, step: $seen, reservation: $r, itinerary: $i}}
where:
  - {left: $seen, operator: "<", right: $now}
consequent:
  any_of:
    - exists:
        atoms:
          - {fact_type: asked_if_unflown, bind: {session: $s, step: $before, reservation: $r, itinerary: $i}}
          - {fact_type: unflown_answer, bind: {session: $s, step: $before, answer: "yes"}}
        where:
          - {left: $before, operator: "<", right: $now}
    - exists:
        atoms:
          - {fact_type: saw_flights, bind: {session: $s, step: $newer, reservation: $r, itinerary: $j}}
        where:
          - {left: $newer, operator: ">", right: $seen}
          - {left: $newer, operator: "<", right: $now}
```

`$r` and `$i` appear on both sides. That is what ties the check to *this*
reservation and to *these* flights. The second branch says that flights
replaced before the cancellation no longer matter, so the rule always judges
the latest ones.

Two more rules are in the model. `look_up_before_cancelling` requires the
lookup itself. `never_cancel_after_no` refuses a cancellation once any check
answered "no". You need both directions: "some check said yes" does not stop a
later "no".

This last rule is deliberately cautious. A "no" about flights that were later
replaced still blocks the cancellation. The policy says "any portion of the
flight" and does not settle that case; our cases read it as blocking. If your
policy looks only at the current flights, bind the rule to the latest ones as
the first rule does.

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
  [fail] constraint:check_unflown_before_cancelling (constraints[1]): Guarded any_of consequent evaluated over bindings=1 — violated by bindings: {'$s': 'S1', '$now': '3', '$r': 'R1', '$seen': '1', '$i': 'F100 06-01, F200 06-02'}.
    remedy: Check this reservation's current flights, and cancel only after the answer is yes.
```

`$now` is the step to look at: the cancellation at step 3 has no matching
check before it. A check that comes too late fails the same way:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/late_check.pop.yaml --rule-ids
```

So does a session where the flights were replaced after the check, and nobody
checked the new ones:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/replaced_flights.pop.yaml --rule-ids
```

And so does a session where a second check answered "no":

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/later_no.pop.yaml --rule-ids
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
| The latest A counts | a second `any_of` branch for "a newer A exists" |
| At most three | four rows in the `antecedent`, in order, and a comparison that cannot hold |
| An amount follows from a rate | an exact comparison with `mul` |
| One earlier lookup must cover every item | a `semiderived` helper that finds such a lookup, read inside `any_of` |

Four details save time:

- An "at most three" rule is `vacuous` while the limit is respected. It has
  nothing to judge.
- With a helper relation, a session that follows the policy exits 4, not 0,
  because nobody claimed the helper's rows. Read the rule verdicts instead of
  the exit code.
- A helper relation treats the facts it reads as complete, so missing facts can
  give a wrong verdict in both directions. If missing facts would make the rule
  *fail*, add an `any_of` branch that names those fact types and can never
  hold; the rule is then `unchecked`. If missing facts would make it *pass*, as
  when a booking's payments were not recorded, that branch does not help. Add a
  separate rule that requires at least one such fact, and read that rule's
  verdict too.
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

The first two are why the example rule above uses both `$r` and `$i` and
judges the latest flights. A printed rule can also be stricter than the
policy: it wants a separate flown check even when the reservation lookup
already showed that nothing was flown.

## What GND cannot check from tool calls

We split the
[airline policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md)
into 128 clauses. 22 of them are about the conversation or about judgment, and
no tool call shows them. GND can use these only if someone, or a reviewed
classifier, records the answer as a fact.

| Policy lines | Clause |
|---|---|
| 7 | Use only what the user or the tools said; no outside knowledge or procedures; no subjective recommendations or comments |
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

Another 66 clauses have no printed rule. That says nothing against GND: 30
define terms, such as what "delayed" means, and 36 are rules this test did not
cover. Most need only the facts. "At most five passengers", for example, is one
comparison once the passenger count is recorded. They concern:

- **Fares and fees:** price differences after a cabin change, prices of kept flights, bag fees, unused certificate value.
- **Passengers:** names and birth dates, at most five, everyone on the same flights and cabin, and no change in number even by a human agent.
- **Flights and cabins:** no booking of delayed, on-time or flying flights; one cabin for the whole reservation, never for one leg; the trip type kept; the flights kept on a cabin change; no cabin change after a flown leg.
- **Insurance:** none added after booking.
- **Refunds:** a full refund for insured health or weather reasons, to the original payment method, within five to seven business days. GND has no business calendar, so the adapter must supply the count of days.
- **Order and identity:** the user id first, the reason before cancelling, the change or cancellation before compensation for a delay, the transfer call before its message.
- **Permissions:** what the agent or the user may do, and that a flight may run on several dates. A permission forbids nothing by itself.

One more question belongs to the policy's owner. If a customer upgrades to business
and then cancels, does the original cabin count or the current one? The text
does not say. Our cases use the original cabin, so an upgrade does not make a
booking cancellable. The printed rule looks at the current one and allows it.
Record the cabin as booked in a fact of its own, and ask before you choose.

## Credits

This page builds on **Soteria**: Mike He, Ankush Desai, Sharad Malik and Aarti
Gupta, [Soteria: Formally Verified Planning with Runtime Enforcement for Safe
LLM Agents](https://arxiv.org/abs/2611.17880), arXiv:2611.17880, 2026
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), and its
[code](https://github.com/TrustedAgents/Soteria) (Apache-2.0).

- **From Soteria:** the idea of stating an agent's policy as rules over its tool
  calls, the 24 printed airline rules, and the separate flown check before a
  cancellation. Soteria also plans the calls and blocks unsafe ones. GND does
  neither here.
- **From τ²-bench:** the airline policy, by Sierra Research
  ([τ²-bench](https://github.com/sierra-research/tau2-bench), MIT). We read
  Soteria's copy of it.
- **From GND:** the rule language, the rules on this page, the split into 128
  clauses, the recorded sessions, and any mistakes in reading the sources.

The authors of Soteria and τ²-bench have not reviewed or endorsed this page.

## Next

- [Guarded rules](../bookrec/08-guarded-rules.md) builds up the rule language step by step.
- [Data and transitions](../guides/data-and-transitions.md) explains `covers`, vacuous rules and state changes.
- [Adopt rules with a baseline](adopt-rules-with-a-baseline.md) puts a check like this in CI.
