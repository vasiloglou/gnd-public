# Findings ledger: phase-2-r2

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
| F1 | A10 and A11 fail when payment methods are declared incomplete | yes | blocking | fixed | the next commits | case a10_methods_incomplete |
| F2 | The itinerary key changes with fields that do not identify a flight | yes | blocking | fixed | the next commits | test_a_price_change_is_not_another_flight |
| F3 | Old unflown evidence still counts after the flights were replaced | yes | blocking | fixed | the next commits | case policy_replaced_unchecked, test_replaced_flights_need_their_own_check |
| F4 | The packaged example allows a cancellation after a later "no" | yes | blocking | fixed | the next commits | session later_no, new rule never_cancel_after_no |
| F5 | The original-cabin case can disappear unnoticed | yes | hardening | fixed | the next commits | test_every_history_and_cabin_reading_is_present |

This was the last permitted phase review. Its repairs have no independent reader until the close panel.
