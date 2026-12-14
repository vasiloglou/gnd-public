# Findings ledger: phase-SF1-r3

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
| F1 | Deep unary and binary arithmetic triggered native timeouts | yes | blocking | fixed | 068df4a5 | All emitted arithmetic operators now carry depth-dependent cost. Deep add, sub and neg cases explicitly refuse. |
| F2 | Equality cost could be halved without failing the tests | yes | hardening | fixed | 068df4a5 | A one-comparison budget admits one bound and refuses equality against exactly the same operands. |
