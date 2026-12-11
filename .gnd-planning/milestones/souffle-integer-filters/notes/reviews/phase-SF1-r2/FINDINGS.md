# Findings ledger: phase-SF1-r2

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
| F1 | Interactions between expanded bounds exceeded native budget | yes | blocking | fixed | 95e46f7e | Charge the square of total expanded comparison size per clause, including both ordered bounds of equality. Exercise mixed-sign equality and two explicit bounds. |
| F2 | Many simple comparisons incurred quadratic compile time | yes | hardening | fixed | 95e46f7e | The same cumulative charge refuses 1500 differing comparisons at export. |
| F3 | Mixed-sign native path lacked a regression | yes | hardening | fixed | 95e46f7e | Explicit mixed-sign inputs execute two levels on both sides and refuse deeper repeated expansion. |
