# Findings ledger: phase-NI2-r2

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
| F1 | Rooted buffers rejected a virtual diagnostic path | yes | blocking | fixed | 0982485c | A source label beneath a regular file now works. Rooted buffers use an observable source identity only when one is available. Descendant reads remain confined. |
| F2 | An intermediate collision named the root in its message | yes | hardening | fixed | 0982485c | Both declaration owners now use the layer's actual id path. |

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| NI2 r1 | Claude Code | 5 | 0/5 | 3/5 | blocking | changes requested |
| NI2 r2 | Claude Code | 2 | 2/2 | 1/2 | blocking | changes requested |

Both findings concerned the preceding repairs. The two-round budget and convergence stop apply. The last corrections follow the review and are checked by direct regressions.
