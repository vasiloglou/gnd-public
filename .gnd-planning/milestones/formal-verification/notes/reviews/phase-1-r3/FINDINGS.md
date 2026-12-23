# Findings ledger: phase-1-r3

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
| F1 | A loaded command did not notice an edit to its own file | yes | hardening | fixed | faef6c7d | `test_a_command_edited_after_loading_is_refused` failed before the fix. Caused by round 1's F6 repair. The command line starts a new process each time and was not affected |

The reviewer confirmed the repairs for round 1's F1 to F8. No further review is authorized, so this last repair is unreviewed by Codex. One reviewer is one reviewer.

| Round | Findings | Blocking | From an earlier repair |
|---|---|---|---|
| 1 | 8 | 7 | 0 |
| 2 | no review returned | | |
| 3 | 1 | 0 | 1 |
