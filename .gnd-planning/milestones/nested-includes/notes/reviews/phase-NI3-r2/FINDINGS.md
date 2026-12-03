# Findings ledger: phase-NI3-r2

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
| F1 | Generated filename could collide on a case-insensitive filesystem | yes | blocking | fixed | 695df20f | Keep the original basename under the package directory. The publication test uses a mixed-case child and a 32-component direct path. |
| F2 | Lowercasing the new extension changed the parser mode | yes | blocking | fixed | 695df20f | The same test reads YAML behind an uppercase .JSON filename before and after publication. |
| S1 | Stale explanation of validation order | yes | completeness | fixed | 695df20f | The preview comment now describes guarded parsing before previous-file reads. |

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| NI3 r1 | Claude Code | 2 | 0/2 | 2/2 | blocking | changes requested |
| NI3 r2 | Claude Code | 2 findings and 1 style note | 3/3 | 2/3 | blocking | changes requested |

The confirmation verified the two r1 fixes and identified problems introduced by the naming repair. The final fix removes the renaming rule entirely. The two-round limit and the convergence rule stop further phase review. The final corrections were verified locally.
