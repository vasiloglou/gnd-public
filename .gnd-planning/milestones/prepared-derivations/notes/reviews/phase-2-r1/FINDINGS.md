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
| PD-1 | Exact failure leaks through opaque filtering | yes | blocking | fixed | 78d0125c | Add an opaque ticket row to a covered version 2 mod-zero population. Observed term:mod-zero where full dispatch removed the head and gave opaque-value. Filter affected metadata before applying reason order. |
| PD-2 | Model read before population path resolution | yes | hardening | fixed | 78d0125c | A self-referential population symlink produced OSError after one model read. Check resolution before opening either file and preserve lexical suffix. |
