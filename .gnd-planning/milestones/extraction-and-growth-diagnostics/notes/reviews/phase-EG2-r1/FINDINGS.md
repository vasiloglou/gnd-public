# Findings ledger: phase-EG2-r1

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
| F1 | Existing consolidation threshold test exceeded 100 | yes | blocking | fixed | 7d358fe2 | Tested 100, refusal of 101, and a loose match below threshold. |
| F2 | Frozen reader accepted a new optional field | yes | blocking | fixed | 7d358fe2 | Legacy preview with a recomputed digest now refuses the field. |
| F3 | Pure rename appeared to add a duplicate | yes | blocking | fixed | 7d358fe2 | Public preview regression for a renamed member preserves its prior group. |
| F4 | Converse ring readings share the exact signal | yes | completeness | fixed | 7d358fe2 | Documented that shared rendering does not determine direction. |
| F5 | Identity and customer JSON lacked CLI coverage | yes | hardening | fixed | 7d358fe2 | Both modes now have CLI assertions. |
