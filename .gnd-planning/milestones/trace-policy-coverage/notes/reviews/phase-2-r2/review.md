<!-- Edited after the review: local file links became plain text. Original SHA-256 3d5bb007ba9c8d34ffecf7d9aaff2714389cf49fcb505a5c1c6272566bf87056. -->

## Review result

All listed SHA-256 hashes match. The supplied diff also matches the named revisions when the archived first-round patch is excluded.

All 70 committed cases reproduce their recorded verdicts. Several repairs are effective, but five defects remain.

## 1. Findings

### F1 — High — A10 and A11 still produce definite failures from incomplete observations

`build_model.py:64`

I supplied a booking with a gift-card payment, an earlier matching user lookup, and an incomplete payment-method record. I omitted `method` from `covers`.

| Payment | Expected | Observed |
|---|---|---|
| Gift card | Unchecked | A10 fail |
| Certificate | Unchecked | A11 fail |

Adding the missing balance observation changes each respective verdict to pass.

The repaired helpers correctly reject missing methods in complete records. With incomplete records, their negation treats missing evidence as a definite shortage. This violates the phase's three-valued verdict requirement.

### F2 — High — The itinerary key still changes for equivalent flight identities

`test_trace_policy_baseline.py:88`

Two new histories expose problems with the revised serialization.

- In H06, I supplied identical nested departure information with the JSON object keys in different orders. A01 incorrectly failed.
- In H01, I inserted a refreshed lookup of the same flight with its price changed from 100 to 150. `keyed_unflown` incorrectly failed.

The projection sorts top-level keys only and includes mutable fields unrelated to flight identity. The original different-date counterexample is repaired, but canonical identity is still incomplete.

### F3 — High — A positive observation of an obsolete itinerary authorizes cancellation

`build_model.py:156` · `test_trace_policy_baseline.py:145`

I constructed a history with three successive itineraries. The first two had positive unflown observations. The final itinerary was recorded without any flown-status observation.

| Outcome | Observed |
|---|---|
| `keyed_unflown` | Fail |
| `seen_unflown_first` | Pass |
| `never_seen_flown` | Pass |
| `decision()` | Allow |

The policy allowance should require positive evidence concerning the current itinerary. The earlier positive observations cannot establish that condition.

### F4 — High — The packaged guide accepts cancellation after a negative flown check

`model.orm.yaml:68` · `check-tool-call-policies.md:52`

I checked this new session against the packaged model.

1. Look up R1 and its itinerary.
2. Receive a successful unflown check.
3. Check the same reservation and itinerary again, receiving `no`.
4. Cancel R1.

Both constraints passed and GND returned exit 0.

The later answer establishes that the cancellation is prohibited. The policy fixture's new `never_seen_flown` rule correctly catches this situation, but the public example still accepts it.

### F5 — Medium — The frozen-label test can still lose the original-cabin interpretation

`test_trace_policy_baseline.py:134`

I removed the `cabin: original` selector from `H02_original_cabin` and supplied its current-cabin expected outcomes. The frozen-label test passed.

I then removed the original-cabin case entirely. All remaining frozen-history comparisons and the formula coverage guard passed.

The test selects the expected interpretation from the mutable case data without independently requiring both interpretations to be present. The original-cabin denial can therefore disappear undetected.

## 2. What I checked and found true

| Round 1 finding | Recheck |
|---|---|
| F1 — Missing payment balance | Repaired for complete observations. Disjoint-profile payment controls fail correctly. A common sufficient profile passes. |
| F2 — Flight dates lost | Original counterexample repaired. F2 above remains. |
| F3 — Replaced itinerary | Original false acceptance and false rejection repaired. Additional three-itinerary checks behave correctly for `keyed_unflown`. |
| F4 — Newer flown evidence | Baseline policy rules correctly deny after a newer negative observation. An unrelated reservation's flown status does not trigger denial or transfer. |
| F5 — Frozen labels | The H09 transfer mutation is now rejected. H05 has a named gap. Cabin coverage remains incomplete. |
| F6 — Guide scope | The distinction between printed-formula coverage and GND capability is corrected. |
| F7 — Ledger parsing | A quoted CSV field containing backticks and an embedded newline passes. Altered transfer labels fail. |
| F8 — Registered-rule mapping | Exchanging A01 and A02's registered rule names now fails the digest assertion. |

Additional verification:

- All 70 failing, unchecked and vacuous verdict sets match `observed.json`.
- All six packaged populations return their documented exit codes.
- A transfer following flown evidence passes `flown_then_transfer`. A premature transfer fails.
- The model generator reproduces the committed model byte-for-byte.
- The cases are unchanged since `c2ac328a`. The subsequent evidence commit is consistent with C1's recorded chronology.
- All four mutations in `old_behaviour.py` reproduce the named regression failures recorded in `old_behaviour.txt`.

The standing matcher checks covered nested JSON ordering, mutable flight metadata, quoted CSV fields, reordered rule-map pairs and incomplete observations.

## 3. What I could not check

- The Git chronology cannot prove that no unrecorded execution preceded `c2ac328a`.
- I did not run filesystem-writing tutorial commands, documentation builds or the full pytest suite. The executable checks used in-memory populations and the public GND API.

No repository files were changed.

VERDICT: CHANGES_REQUESTED