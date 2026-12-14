# Findings ledger: phase-SF1-r4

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
| F1 | Recursive specialization could exceed the native deadline | yes | blocking | fixed | cdd8591c | Reproduced on 64 recursive occurrences with the shipped 30-second limit, native exit 4 tool-timeout after 31.11 seconds. The budget now bounds specialization by positive atom count. The original and a one-atom control form a regression pair. |
| F2 | Right-nested arithmetic lacked a cost test | yes | hardening | fixed | cdd8591c | Right-nested subtraction must refuse at 24 levels. |
