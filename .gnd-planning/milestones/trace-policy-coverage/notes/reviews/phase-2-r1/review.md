## Review result

**C2 is refuted.** All 26 SHA-256 hashes in the brief match, and the supplied diff matches `e99eb108..b3b6ee1e`. All 62 committed expected failing and unchecked sets reproduce, but additional legal histories expose errors in the encodings and their comparison with frozen labels.

## 1. Findings

### F1 — High — A10 and A11 accept payments exceeding their available balance

[build_model.py:63](.gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/build_model.py:63) · [model.orm.json:676](tests/fixtures/trace_policy/model.orm.json:676)

The balance helpers treat a missing payment method as evidence that its balance was not exceeded. The printed formulas require an earlier profile lookup containing the applicable balance for each payment.

Reproduce by modifying the base history:

- At step 10, look up U with a gift card balance of 5,000 cents.
- At step 15, look up U again, this time with only a credit card.
- At step 70, book using the gift card for 5,001 cents.

| Formula | Expected | Observed |
|---|---|---|
| A09 | Pass | Pass |
| A10 | Fail | Pass |

The same experiment with a certificate produces an incorrect A11 pass.

I also changed the model in memory to require the relevant payment to exist in the candidate profile. With the inputs fixed, GND correctly failed A10 and A11 respectively.

This is an encoding defect. [Soteria v1, Appendix C.2.1, p. 27](https://arxiv.org/pdf/2611.17880v1).

### F2 — High — The history adapter loses flight identity required by A01

[test_trace_policy_baseline.py:75](tests/test_trace_policy_baseline.py:75)

`itinerary()` retains only flight numbers. The policy explicitly permits the same flight number on multiple dates.

I varied H06 so R01 contained flight F01 on June 1 and R02 contained F01 on June 2. The successful check concerned R02.

Both itineraries became `["F01"]`. A01 passed, although the checked flight differed from the flight in the requested reservation.

The adapter needs to preserve the flight identity used by the printed formula. [Airline policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md).

### F3 — High — The reservation-keyed rule does not establish the current itinerary

[model.orm.json:2889](tests/fixtures/trace_policy/model.orm.json:2889) · [test_trace_policy_baseline.py:64](tests/test_trace_policy_baseline.py:64)

Two variations of H07 expose opposite errors.

| History variation | Expected strict witness | Observed |
|---|---|---|
| Replace F01 with F02, omit the refreshed lookup, cancel | Fail | Pass |
| Replace F01, refresh the lookup, successfully check F02, cancel | Pass | Fail |

The first loses the replacement as a policy-relevant observation. The second requires witnesses for obsolete itineraries.

I reproduced both through the public API. The packaged example has the second defect as well. Looking up F1, subsequently looking up F2, checking F2 successfully and cancelling produces exit 1.

This also invalidates the current-flights guarantee described in the guide at [line 166](docs/how-to/check-tool-call-policies.md:166).

### F4 — High — The policy rules disregard newer evidence of flown segments

[model.orm.json:2963](tests/fixtures/trace_policy/model.orm.json:2963) · [model.orm.json:3208](tests/fixtures/trace_policy/model.orm.json:3208)

I inserted a reservation lookup immediately before H01's cancellation, reporting that its segment had since been flown.

All four additional policy rules passed. The policy requires cancellation refusal and transfer.

A second experiment removed the separate flown check from H09 while retaining the lookup that already reported a flown segment. `flown_then_transfer` became vacuous despite the transfer obligation remaining applicable.

The frozen readers explicitly recognize reservation lookup results as evidence of flown status. The rules must account for that evidence consistently.

### F5 — High — The frozen-label comparison leaves material outcomes unverified

[test_trace_policy_baseline.py:103](tests/test_trace_policy_baseline.py:103)

I exercised the existing assertion function with in-memory variations:

- **H02:** Duplicated the current-cabin interpretation in the original-cabin case. The frozen-label test passed, despite eliminating the independently labeled denial.
- **H09:** Changed the transfer rule's triggering answer and adjusted the case's expected failure set accordingly. GND then passed the transfer rule, and the frozen-label test passed even though both readers require transfer.

The test's ambiguous-label predicate permits either cabin outcome in either case. It also never compares the transfer verdict against the frozen transfer label.

There is a separate evidence omission at [cases.json:83](tests/fixtures/trace_policy/cases.json:83). H05 has an A01 failure and a policy allowance, yet its gap is null. The spec requires that differences from frozen labels have named gaps.

### F6 — Medium — The public guide confuses formula coverage with GND capability

[check-tool-call-policies.md:169](docs/how-to/check-tool-call-policies.md:169)

The counts of 128 clauses, 22 unobservable clauses, 66 unsupported clauses and 30 unsupported definitions are correct.

However, the guide claims that the remaining 36 unsupported clauses require facts unavailable from recorded calls. The clause table measures coverage by the printed formulas.

A concrete counterexample is the five-passenger limit, which the guide lists under unsupported clauses.

I loaded the archived policy model and populations directly from `6ebb5a2d`:

| Population | `five_passengers` |
|---|---|
| `policy_normal.pop.json` | Pass |
| `policy_large.pop.json` | Fail |

The guide must distinguish absent benchmark formulas, missing observations and demonstrated GND limitations.

Two additional factual corrections:

- Line 125 overstates the demonstrated equivalence of all 24 formulas, given F1.
- Line 179 omits the qualification that the prohibited recommendations are subjective.

### F7 — Medium — The ledger reader fails on equivalent Markdown

[test_trace_policy_inventory.py:66](tests/test_trace_policy_inventory.py:66) · [test_trace_policy_baseline.py:110](tests/test_trace_policy_baseline.py:110)

Both readers extract the CSV using literal Markdown fence splits.

I ran `test_freeze()` with two legal formatting variations supplied in memory:

- Trailing spaces after the opening CSV fence produced `IndexError`.
- Three backticks within a quoted CSV variant field produced `AssertionError`.

Both preserve the ledger's required labels. The extraction mechanism incorrectly rejects the document before interpreting its CSV data.

### F8 — Medium — The registered-rule map test checks cardinality without checking correspondence

[test_trace_policy_baseline.py:132](tests/test_trace_policy_baseline.py:132)

I exchanged the registered rule names for A01 and A02 in memory. `test_registered_rules_map_to_the_printed_formulas()` still passed.

The mapping would incorrectly attribute archived evidence to the other formula. Its actual committed contents are correct, including the set of 29 registered rule IDs.

## 2. What I checked and found true

**C1 holds on the available repository evidence.** The initial case file in `f855d62b` matches the gate hash. Reversing the three `helper-exit-code` renames makes the current case data identical to that commit. No expected failing or unchecked set changed.

Other checks:

- The five frozen files reproduce digest `2edeec169c9fe9b453deab867dbdb245d8e8a2a2ae49c81853972576226c7bd8`.
- The model generator reproduces the committed model byte-for-byte.
- I inspected all 24 printed formulas against their declarations. Apart from the findings above, the logical shapes agree on faithful observations, including the combined count and user-lookup rules.
- All 62 cases reproduce their expected failing and unchecked sets through `api.check`, using typed populations loaded from memory.
- The successful base case has the three expected vacuous payment-count rules.
- All five packaged example populations return their documented exit codes: `0`, `1`, `1`, `1`, and `4`. The CLI diagnostic for the wrong-reservation example matches the guide.
- The helper relation works inside `any_of`, and the split-profile A09 control fails correctly.
- The uppercase-rule-ID probe reproduces the documented validation refusal.
- The clause dispositions and reader agreement counts are correct.

**Phase 1 repairs:** Missing and duplicate clause links, blank reasons, invalid dispositions, altered ledger transfer labels and premature observations were rejected in my probes. Both independent reader checks passed. The policy-map wording correctly states the shared revision and the meaning of dispositions. F7 remains a defect in the revised ledger extraction.

**Standing matcher check:** I exercised the comma-separated clause links with absent and duplicate IDs, the registered-rule mapping with exchanged IDs, the Markdown fence extraction with equivalent formatting and embedded backticks, and the itinerary projection with different flight dates. The failures are recorded above.

## 3. What I could not check

- Git history corroborates the recorded first-run chronology. It cannot establish whether an unrecorded execution occurred before the initial commit.
- I did not rerun the filesystem-writing tutorial runner, documentation builds or full pytest suite because the brief requires read-only work.
- I inspected the published paper and pinned policy source, but did not independently verify their raw download hashes.

No repository files were changed.

VERDICT: CHANGES_REQUESTED