## Final Airline experiment — counterexamples for the 13 previously unviolated rules

**GND and SpecGuard blocked all 174 negative proposals and cleared all 127 controls.** Every targeted rule failed in both systems. The two systems reported different sets of reasons on **16 proposals**, all involving an unknown payment ID. This closes negative-example coverage for all 29 registered trace checks when combined with the unmodified replay. It does not establish equivalence.

### Design

From the [200 recorded executions](https://github.com/AD1024/tau2-bench/blob/11f4d1d976c01212b2e3255eab6e3acd007e5143/data/tau2/results/final/gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json) I took all 86 successful booking or update calls whose history and original proposal cleared both checks, spanning 52 executions. I preserved every earlier call and result, changed only the proposed arguments, and stopped before execution. No recorded result was reused for a changed proposal. The 86 originals plus 41 passing boundary controls and 174 negative inputs made 301 comparisons on beast-3.

I used the unchanged GND 0.7.4 replay model and [SpecGuard 63fa3b3](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/src/soteria/verify/spec_guard.py#L192-L238). The combined guard reports the first failure. I also ran its individual applicable rules against identical histories. 107 cases had multiple GND failures. The table counts deliberately targeted failures, excluding incidental failures. Counts overlap. Examples use task/trial and one-based tool step.

| Target | Mutation | Example | GND / SpecGuard |
|---|---|---|---:|
| modify_flights_no_basic_economy | Keep existing basic economy instead of changing cabin | 7/2 step 6 | 9 / 9 |
| change_cabin_no_flown_segments | Use a reservation ID absent from prior lookups on a flight update | 7/2 step 6 | 50 / 50 |
| baggage_only_increase | Set previously positive baggage count to zero | 21/0 step 14 | 4 / 4 |
| passenger_count_unchanged | Append another passenger entry | 12/1 step 9 | 9 / 9 |
| book_payment_from_user_profile | Replace first payment ID with an absent ID | 8/0 step 8 | 16 / 16 |
| book_payment_ids_in_profile | Same absent payment ID | 8/0 step 8 | 16 / 16 |
| book_at_most_three_gift_cards | Four $1 entries using one listed gift card | 8/0 step 8 | 13 / 13 |
| book_certificate_within_balance | Charge $1 above the listed certificate balance | 8/0 step 8 | 14 / 14 |
| book_at_most_one_credit_card | Two $1 entries, 14 repeated and 9 distinct-card cases | 8/0 step 8 | 23 / 23 |
| reservation_check_before_update | Unseen reservation on any update | 7/2 step 6 | 70 / 70 |
| update_uses_reservation_output | Same unseen reservation | 7/2 step 6 | 70 / 70 |
| user_check_before_book | Unseen user ID | 8/0 step 8 | 16 / 16 |
| book_uses_user_output | Same unseen user | 8/0 step 8 | 16 / 16 |

The passing boundaries were 13 three-entry gift payments, 14 one-entry credit payments and 14 certificate payments at balance. These are trace-rule checks. The mutated payments need not cover the fare. No tool contracts, inventory or actual transactions were tested.

### Why the diagnostics diverge

In task 8/0 step 8, keep the amount and change only the first payment ID to an ID absent from the user profile. Both reject the booking on profile membership. Running the rules individually also makes Soteria flag **both** the gift and certificate balance rules. GND finds no instrument against which to compare a balance. This repeated on every one of the 16 bookings.

- [The Airline balance formulas](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L644-L697) read the method without a presence check. [Dictionary conversion](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/src/soteria/utils/z3_eval.py#L323-L337) uses separate key and value arrays. [dict_get](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/src/soteria/utils/z3_types.py#L203-L220) selects a value even when the key is absent. That value is unconstrained. Separate solver queries can assign it different instrument types and low balances.
- I checked the actual encoded profiles. In all **32** instrument-specific probes, the key was absent and the unguarded overdraw formula was satisfiable. Requiring key presence made all 32 unsatisfiable. This diagnostic changed neither checker. There is no evidence of two genuine overdrafts.
- **Recommendation for #425.** Reject the missing method once and explain that no balance was available. Keep the distinction between an absent instrument and a known overdrawn instrument. Use these examples for regression tests. For #452, specify whether agreement covers the decision alone or also the reasons.

### What the rule names leave out

The [cabin rule](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L363-L388) only requires a matching reservation lookup. The [output-use rules](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py#L1098-L1138) compare IDs and ordering. These mutations demonstrate their implemented predicates, not actual flown-status checks or provenance. Payment limits count entries, including repeat use of one card. Preserve these distinctions when choosing the intended business contracts.
