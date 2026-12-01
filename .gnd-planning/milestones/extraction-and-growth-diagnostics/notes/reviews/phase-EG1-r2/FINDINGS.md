# Findings ledger: phase-EG1-r2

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
| F1 | Inline type-wide enumeration omitted | yes | blocking | fixed | 571c0054 | test_visible_codes_respect_all_type_wide_intersections, inline case |
| F2 | Mixed enumeration fails to narrow declared strings | yes | blocking | fixed | 571c0054 | test_visible_codes_respect_all_type_wide_intersections, mixed case |
| F3 | Rebuilt blind bundle can mask disclosed case | yes | blocking | fixed | 571c0054 | test_disclosed_case_cannot_be_scored_using_rebuilt_blind_bundle |
