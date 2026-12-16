# Findings ledger: phase-4-r2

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
| P4-1 | Unused prerequisites in individual models | yes | blocking | fixed | f62b2fe2 | All 20 included both reach and eligible. Select dependencies for each individual model. |
| P4-2 | Ambiguous p95 units | yes | blocking | fixed | f62b2fe2 | The combined arm emits one full latency and prepared arms record only evaluate. Split labels. |
| P4-3 | Residual reported as teardown | yes | hardening | fixed | f62b2fe2 | The combined residual and prepared close use distinct definitions. Label both. |
| P4-4 | Arithmetic overflow outside the complete-result oracle | yes | completeness | fixed | f62b2fe2 | The row overflow control exists. Add a separate term:float-overflow control using the real fixture. |
| P4-5 | Negative reporter coverage | yes | hardening | fixed | f62b2fe2 | Reproduced unbalanced, unpaired and nonfinite refusals with a 773-row input. Add checks. |
| P4-6 | Report link unresolved before generation | yes | blocking | fixed | f62b2fe2 | Initial guard run refused the link. Generate from final samples and rerun. |
| P4-7 | Error evidence drops all context | yes | hardening | fixed | f62b2fe2 | Injected a mismatch on a tiny pilot. Only AssertionError was retained. Include a safe diagnostic. |
| P4-8 | Unused seed and ambiguous resource labels | yes | hardening | fixed | f62b2fe2 | 442 and 443 gave equal population order. Use deterministic seeded order and explain cumulative high water and fanout. |
