## τ²-Airline experiment • 18 December 2026

**Recommendation — build the observation and enforcement interface first.** Current GND can check all 29 named predicates in the pinned [Airline collection](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1245-L1320) on a normalized finite history under the assumptions below. No new trace grammar or solver was needed. The paper’s 24 Airline specs and this repository’s 29 entries are different counts. The [setup](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_setup.py#L38-L51) exposes individual groups too. These are 29 entry points, including duplicates, not 29 distinct policy clauses.

**What ran.** GND [b6a9f881](https://github.com/vasiloglou/gnd-public/tree/b6a9f8817d73c5357795917ce5cc964c14c7130a), version 0.7.4. Two version-4 ORM models passed schema and semantic validation and were verbalized. The first uses 17 asserted relations, 43 derived relations and 29 guarded constraints. A second adds five selected [prose policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md) checks. 18 + 9 synthetic populations ran through GND. Every named constraint had a failing example, both baselines passed without vacuity and no result was unchecked. The code-to-rule inventory was matched against the seven lists in `all_specs()`. No Soteria execution, benchmark score, proof of equivalence or coverage claim for the whole prose document.

### What the model does

One population represents a recorded history. Every event has a trace ID and a strictly ordered step. For each cancellation at step a, derive a witness from a reservation lookup at r and a positive no-flown check at k. Require matching reservation ID, equal ordered flight-number sequences, r < a and k < a. The formula does **not** require r < k. An independent rule checks the eligibility alternatives. A guard requires a witness for every cancellation. The same approach handles negative conditions by deriving violating pairs and excluding them. Payment caps count list positions per booking and profile snapshot. A missing aggregate group contributes no excess.

| Area | Entries | What the source actually tests |
|---|---:|---|
| Cancellation | 2 | Prior lookup, no-flown check, business, insurance, airline cancellation or age ≤ 24 hours |
| Modification | 6 | Cabin exception, route search in either direction, lookup, both baggage counts, passenger count and payment |
| Booking | 8 | Matching search, two profile membership checks, two per-entry balance limits and three type caps |
| Compensation | 4 | Context, eligibility, either amount multiplier and a delayed or cancelled status |
| Verification and relational | 3 + 3 | Earlier lookup with equal input ID. The three “uses output” checks repeat the lookup conditions. They do not establish data origin. |
| Transfer and status | 3 | Conditional presence of earlier calls and flight-number membership in an earlier lookup |

### Observability and expressiveness

| Category | Finding |
|---|---|
| Already expressible | Current eligibility through preconditions and effects. Explicit event relations handle past occurrences, order, same-subject joins, per-lookup obligations, missing witnesses, counts, exact arithmetic and finite deadlines. Existing operation preconditions alone are positive conjunctions. The richer rules here use snapshot derivations and guards. |
| Syntactic sugar | On a complete history, `before` is an index comparison, `forall_step` is a guard, `exists_step` is a witness, and finite “after each A there is a later B” is another ordered witness at closure. Named templates could generate these. Generating a trace from real calls is separate work. |
| Runtime instrumentation | Capture session, unique call ID, order, success, inputs, result snapshots, list positions, actual effects and a trustworthy end marker. Capture producer call and field → consumer argument for provenance. Two equal IDs or amounts cannot prove copying. Intercept every relevant dispatch, commit only observed results, and handle retries, failures and stale state. A GND audit can report failures and continue simulating effects. It cannot stop an external tool by itself. |
| Normalization outside this model | Search kinds share one relation. Use a collision-free canonical key for the ordered flight-number list, plus indexed members. Flatten profiles, map keys and payment types. Supply list lengths, exact cents, age in whole seconds and the literal, case-sensitive `certificate` substring observation for payment IDs. GND’s scalar comparisons lack a direct substring operator. A structured payment type is preferable for policy but differs from that source test. Arbitrary real precision and malformed or ambiguous inputs are outside this encoding. |
| Cannot infer from these facts | User intent, whether an offer was requested, subjective advice, unsupported assertions, completeness of tool records and true value origin. These need evidence or a reviewed classification. GND can check relationships once those observations exist. |
| Beyond concrete checking | One finite run cannot establish eventual success on every open-ended execution, correctness across every branch and tool response, or that production dispatch obeys the model. Distinguish a missed deadline on a closed trace from an obligation still pending. Connect to #452 for implementation refinement. |

The input contract assumes complete, well-formed observations, one call per trace position, immutable recorded outputs and correctly linked child rows. These are trusted adapter obligations. This is a **snapshot replay**, not a streaming monitor. GND computes each derived extension via `api.check_with_extensions`, then checks the materialized claims and guards via `api.check`. The first intermediate report is not an acceptance verdict. The fixture marks the encoded rules hard for diagnosis. It confers no production assurance.

### What the counterexamples revealed

- **Time and identity.** 86,400 seconds passed. 86,401 failed eligibility. Changing just the flight-list key failed the no-flown rule. Moving that check after cancellation and transfer failed both ordering rules. A second lookup with a different route exposed the universal route obligation.
- **Payments.** Four gift-card entries, two certificates and two cards with excess amounts tripped all five limits. Two $50 charges against the same $50 gift card passed the per-entry translation. A cumulative cap would require grouping by instrument and summing, a separate policy decision.
- **Names can mislead.** [The cabin rule](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L363-L388) requires a lookup only. The booking search is evidence of a route search, not proof the booked segments came from its response. The transfer rule accepts any prior no-flown call regardless of result.
- **Prose versus formulas.** The base encoding accepts insurance alone. The companion requires a prior health or weather reason on that branch. Six passengers fail its size cap. The companion rejects unrequested compensation and $200 for two delayed passengers where the base accepts either multiplier. A refund on day eight, to another method, or missing one of two due methods fails the closed-history check. The adapter supplies the original obligations and business-day calendar. The examples check timing and destination, not the refunded amount.

**Remaining prose work.** Model per-date seat inventory, common itinerary and cabin, collected passenger fields, tier/cabin allowance tables, $50 excess bags, $30 insurance, unchanged segment pricing, cabin price deltas, certificate remainder, insurance added after booking, ownership, reason and transfer/message sequencing. These are candidate joins, comparisons, reference tables, absent facts and ordered events once observed. Requests, need, scope, complaint meaning and language grounding require reviewed evidence. The companion demonstrates five selected checks only. Do not treat the remaining mapping as tested.

**Next experiment.** Capture real τ² calls and results, normalize each prefix, compare selected rule IDs against SpecGuard, and preserve the first disagreement with its bindings. Include a copied value and an independently supplied equal value. Only add syntax where repeated encodings justify it. Keep #452 independent until there is a gate to compare against the reference predicate.

### Reproduce with GND 0.7.4

Save the builder as `airline.py` and run in a fresh directory with the pinned GND package installed. It writes the models, synthetic populations and result files into the working directory. Use Python 3.12 or newer. The builder uses GND for all derivations and verdicts. Only normalized input facts and synthetic mutations are supplied by Python.

```sh
python airline.py
gnd validate model.orm.json
gnd validate policy.orm.json
gnd verbalize model model.orm.json > model.verbalization.txt
gnd verbalize model policy.orm.json > policy.verbalization.txt
gnd check model.orm.json good.pop.json
gnd check policy.orm.json policy_partial_refund.pop.json
```

The last check should exit 1 with only `refund_window` failing. Each population stem in the table takes a `.json` suffix.

| Group | Source function and GND rule ID | Example rejected |
|---|---|---|
| transfer_specs | [transfer_after_reservation_requires_flown_check](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1143) | late.pop |
| transfer_specs | [transfer_requires_reservation_context](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1174) | no_lookup.pop |
| transfer_specs | [flight_status_requires_reservation_context](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1204) | cert_bad.pop |
| relational_specs | [cancel_uses_reservation_output](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1084) | foreign.pop |
| relational_specs | [update_uses_reservation_output](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1111) | no_lookup.pop |
| relational_specs | [book_uses_user_output](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1119) | no_profile.pop |
| verification_specs | [reservation_check_before_cancel](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L939) | foreign.pop |
| verification_specs | [reservation_check_before_update](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L943) | no_lookup.pop |
| verification_specs | [user_check_before_book](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L951) | no_profile.pop |
| compensation_specs | [cert_requires_user_and_reservation](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L763) | no_profile.pop |
| compensation_specs | [cert_eligibility](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L801) | cert_bad.pop |
| compensation_specs | [cert_cancelled_flight_amount](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L845) | cert_bad.pop |
| compensation_specs | [cert_requires_flight_status_check](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L885) | cert_bad.pop |
| booking_specs | [book_requires_flight_search](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L505) | no_search.pop |
| booking_specs | [book_payment_from_user_profile](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L542) | unknown.pop |
| booking_specs | [book_payment_ids_in_profile](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L626) | unknown.pop |
| booking_specs | [book_gift_card_within_balance](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L644) | limits.pop |
| booking_specs | [book_certificate_within_balance](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L672) | limits.pop |
| booking_specs | [book_at_most_three_gift_cards](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L700) | limits.pop |
| booking_specs | [book_at_most_one_certificate](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L726) | limits.pop |
| booking_specs | [book_at_most_one_credit_card](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1050) | limits.pop |
| cancellation_specs | [cancel_no_flown_segments](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L102) | wrong_list.pop |
| cancellation_specs | [cancel_eligibility](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L153) | age_plus_one.pop |
| modification_specs | [modify_flights_no_basic_economy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L328) | basic.pop |
| modification_specs | [modify_flights_same_origin_dest](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L253) | second_route.pop |
| modification_specs | [change_cabin_no_flown_segments](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L363) | no_lookup.pop |
| modification_specs | [baggage_only_increase](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L389) | bad_update.pop |
| modification_specs | [passenger_count_unchanged](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L425) | bad_update.pop |
| modification_specs | [modify_payment_not_certificate](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L456) | bad_update.pop |
