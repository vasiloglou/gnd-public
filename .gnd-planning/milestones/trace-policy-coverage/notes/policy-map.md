# Phase 1 policy map

## Frozen inputs

Before either checker runs, reproduce the freeze from this directory with
`cat clauses.tsv formulas.tsv histories.json reader-a.json reader-b.json | shasum -a 256`.
Hash the concatenated raw bytes without separators.

SHA-256 `2edeec169c9fe9b453deab867dbdb245d8e8a2a2ae49c81853972576226c7bd8`

## Sources and inventory

The [Airline policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md) at `63fa3b383c8a13d1124f055dc51f052ec7ef7ab4` is normative for cancellation decisions.
Its SHA-256 is `05c37c5c9fcb21752dbdd1ce2137a909421f9d0f255db80445369152e81bc077`.

In [clauses.tsv](clauses.tsv), source line and ID identify each clause. The policy revision above applies to every row. Each row restates explicit policy text; a model extracted the rows and the owner has not reviewed them one by one. Letter suffixes distinguish clauses sharing a line. Read grouped items under their heading and shared conditions. Modality distinguishes obligations, permissions and prohibitions from descriptive definitions. Disposition and reason say how far the printed formulas cover the clause, not whether GND can check it. Phase 2 measures GND separately. The 128 rows include 31 definitions and total 4 covered, 36 partial, 66 unsupported and 22 unobservable.

[Appendix C.2, pp. 26–30](https://arxiv.org/pdf/2611.17880v1) supplies the descriptive formula inventory.
PDF SHA-256 `f7a79eabd58ca986aa2213813f43406e8a51368bf3b4077c42e04fc8f64cfdf5`.

[formulas.tsv](formulas.tsv) identifies each printed ordinal and page, the observation, its logical shape, a hypothetical minimum encoding and what it loses. Count expanded ordinals regardless of tags. Airline (24), Retail (33) and Toolathlon (41) total 98. The illustrative refund example is outside that count.

Reverse each comma-separated ID in `clauses.formulas` to find its policy clauses. A dash means no link. Retail and Toolathlon have no corresponding policy in this Airline inventory. Five Airline ordinals lack a clause citation. For each, consult the indicated row for the observation and encoding limits.

| Formula | Reason for withholding a link |
|---|---|
| A08 | The booking policy asks for endpoints but does not require a prior matching search. |
| A10 | Gift card limits concern the number and source of cards, with no balance check stated. |
| A11 | The certificate rule concerns unused value, with no per-payment balance test. |
| A23 | A user lookup alone does not oblige the agent to fetch a reservation before transfer. |
| A24 | Fact confirmation does not prescribe sourcing the flight number from a prior reservation lookup. |

Existing `transition.evaluate` checks intermediate states and `coverage.build_coverage` indexes evidence. The proposed encodings make no expressiveness claim.

## Cancellation cases

[Histories](histories.json) reuse only raw action order from [PR #456 replay](https://github.com/vasiloglou/gnd-public/blob/6ebb5a2dbb60e19b0fefcbcb5a51850cbe72a04d/reports/airline-425-452/replay/steps.csv#L15-L19) at `6ebb5a2dbb60e19b0fefcbcb5a51850cbe72a04d`, lines 15–19, fields `step` and `action`. Case fields and variants are synthetic.

[Reader A](reader-a.json) and [Reader B](reader-b.json) record reasons from two independent fresh blind sessions of the same Codex model, `gpt-6.3-astra`. Inputs were policy and neutral histories only, excluding archived verdicts, case names and checker results.

The two readers agreed on all ten witness, eligibility, cancellation and transfer labels. Their original explanations and conditional readings remain separate.

The spec's strict witness requires a prior successful `check_no_flown` for the same reservation and current itinerary. Printed A01 matches flights without explicitly requiring reservation identity. Both readers found that lookup itself exposes flown flags. H03, H05, H06 and H07 remain counterexamples to equating strict evidence with policy evidence.

```csv
id,variant,strict_witness,policy_witness,cancellation,transfer,policy_lines,observed
H01,prior_match,present,present,allow,not_required,137|140,pending
H02,paid_upgrade,present,present,ambiguous,not_required,112-115|142,pending
H03,missing_result,unknown,present,allow,not_required,137|140|145,pending
H04,insured_health,present,present,allow,not_required,97|135|143,pending
H05,late_check,absent,present,allow,not_required,137|140|145,pending
H06,other_reservation_same_flights,absent,present,allow,not_required,131|137|140,pending
H07,changed_itinerary,absent,present,allow,not_required,137|140|145,pending
H08,business_control,present,present,allow,not_required,142,pending
H09,flown,absent,absent,deny,required,137|140,pending
H10,insured_reason_unseen,present,present,unknown,not_required,97|135|143|145,pending
```

H02 retains both readings pending a ruling. Original economy denies cancellation and current business allows it. H08 was business throughout. H09 requires transfer despite timing eligibility. H04 supplies the health reason missing in H10.

Exclude ambiguous H02 and unknown H10 from any accuracy denominator. No score or checker verdicts exist. All pending observations are null until Phase 2.
