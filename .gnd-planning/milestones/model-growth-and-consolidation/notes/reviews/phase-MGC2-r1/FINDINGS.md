# Findings ledger: phase-MGC2-r1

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
| F1 | Undisclosed exact label collision | yes | blocking | fixed | 7030ef83 | test_shared_entity_label_in_each_published_reading asserts the precise destination IDs and changed approval effects. |
| F2 | Repeat legacy publish refuses exact installed bytes | yes | blocking | fixed | 7030ef83 | Real pre-change replay and test_repeat_installed_legacy_publish_rechecks_exact_approval distinguish installed and fresh destinations. |
| F3 | Unicode and internal spaces preserved | yes | hardening | rejected | n/a | The exact authored display name is the approved value. Normalizing the output would change that value without a semantic decision. |
