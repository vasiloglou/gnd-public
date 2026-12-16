# Findings ledger: phase-1-r1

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
| F1 | Circular digest check | yes | blocking | fixed | 9440ac64 | Appending whitespace retained stale digest. Check materialized files and identity independently. |
| F2 | Private labels outside fixture | yes | hardening | fixed | 9440ac64 | Move reason and source expectations into a separately pinned supplement. |
| F3 | Raw unavailable relation unchecked | yes | blocking | fixed | 9440ac64 | Changing missing to a row passed. Pin raw observations by route. Uncovered negation has a private row and opaque differs by route. |
| F4 | Malformed identity | yes | hardening | fixed | 9440ac64 | Empty identity raised KeyError. Require controlled rejection. |
| F5 | False success | yes | blocking | fixed | 9440ac64 | Deleted rows still count as a match. Compute totals from comparator verdicts. |
| F6 | Unbound version | yes | hardening | fixed | 9440ac64 | Manifest version ignored. Distinguish qualified and regression runs. |
| F7 | Extra intake errors | yes | hardening | fixed | 9440ac64 | The any predicate accepts a second rule. Check exact validation inventory. |
| F8 | Patch excludes new files | yes | hardening | deferred | — | The reviewer read all four new modules as packet files. Preserve original digests. Stage the new files before the next phase brief. |
| local-9 | Projection drops evidence | yes | blocking | fixed | 9440ac64 | Wrong public head ID and unavailable canary rows accepted by observe. Reject both at source. |
| local-10 | Weak controls | yes | blocking | fixed | 9440ac64 | Equal claims, identical clauses and an exclusion that matches no proof cannot detect bypass. Distinguish those inputs. |
