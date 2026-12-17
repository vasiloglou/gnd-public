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
| F1 | Misplaced overflow test | yes | blocking | fixed | f77c169f | Missing-runtime test raises NameError. Restore separate sum overflow control. |
| F2 | Broken driver exception reporting | yes | blocking | fixed | f77c169f | Original ValueError masked by undefined error on beast-3. |
| F3 | Swapped recursive atoms | yes | completeness | fixed | f77c169f | Direct binary edge probe succeeds edge-first and refuses equivalent reach-first. |
| F4 | Recursive preflight | yes | hardening | fixed | f77c169f | supports returned true for two reach atoms. Enforce shape at preflight. |
| F5 | Reordered role coverage | yes | completeness | fixed | f77c169f | Cover reordered inputs explicitly with typed results or precise refusal. |
| F6 | Inferred counters | yes | completeness | fixed | f77c169f | Distinguish measured calls from inferred structural counts and verify the bound. |
| F7 | Interval controls missing | yes | hardening | fixed | f77c169f | Add cases for subtraction, multiplication, negation, absolute value and overflow. |
| F8 | Different launch populations | yes | completeness | fixed | f77c169f | Use identical selection for comparisons and preserve missed deadlines separately. |
| Local-1 | 200-head Python request exceeds 64 | yes | blocking | fixed | f77c169f | First measurement failed at extension_request. A bounded probe reached all 200 cases. |
| Local-2 | Lost resource refusal | yes | blocking | fixed | f77c169f | First two joins mapped to execution-failure. Shared one-shot refusal transport restores resource-limit. |
| Local-3 | Eleven additional Ruff findings | yes | blocking | fixed | f77c169f | Include SIM102 and SIM114 corrections. Require exact historical baseline. |
