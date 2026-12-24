# Findings ledger: phase-2-r1

One row per finding the review returned, under the reviewer's own id. Fill every cell:

- Reproduced: yes or no. A finding is believed only once it is reproduced against the bytes.
- Class: blocking, hardening or completeness, assigned here, not by the reviewer
  (review-convergence.md).
- Disposition: fixed, deferred, rejected or open.
- Repaired at: for a fixed finding, the commit or tag that holds the repaired bytes. Those
  bytes are unreviewed until a later round reads them; `review_tool.py status` says which.
- Notes: the regression test for a fixed finding, the target for a deferred one, the reason
  for a rejected one.

If the review returned no findings, replace the table with the line: No findings.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | A10 and A11 ignore a payment method missing from the lookup they rely on | yes, by reading the helper | blocking | fixed | this commit and c2ac328a | cases a10_/a11_balance_only_in_older_lookup, a10_unknown_card |
| F2 | The history adapter drops everything but the flight number | yes, by reading `itinerary` | blocking | fixed | this commit and c2ac328a | test_same_flight_number_on_another_date_is_another_flight |
| F3 | The keyed rule misses a replacement nobody looked up, and rejects a refreshed check | yes, by reading the rule | blocking | fixed | this commit and c2ac328a | test_replaced_flights_need_their_own_check, three policy_replaced_ cases, example replaced_flights |
| F4 | Newer evidence that a segment was flown is ignored | yes, by reading the rules | blocking | fixed | this commit and c2ac328a | test_later_flown_evidence_wins, policy_flown_since, policy_lookup_shows_flown |
| F5 | The label comparison accepts either cabin outcome and never reads the transfer label | yes, by reading the test | blocking | fixed | this commit and c2ac328a | test_frozen_history compares both readers, each cabin reading and the transfer label; H05 has a gap |
| F6 | The guide treats "no printed formula" as "GND cannot check it" | yes | blocking | fixed | this commit and c2ac328a | guide text; the archive already checks five passengers |
| F7 | The ledger is cut out of Markdown by string splits | yes | hardening | fixed | this commit and c2ac328a | the ledger is now case-ledger.csv, read with the csv module |
| F8 | The rule-map test counts names and does not check pairs | yes | hardening | fixed | this commit and c2ac328a | the reviewed map is pinned by digest |
