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
| F1 | Synthesized name shares a source identifier | yes | blocking | fixed | 46d37e4e | _Names returns active_derived for the two uses. Distinguish or refuse before emission. |
| F2 | Payload variable collision | yes | blocking | fixed | 46d37e4e | String and m receive suffixes but payload remains unchanged and shadows the input. |
| F3 | Refusal coverage | yes | hardening | fixed | 46d37e4e | Missing boundary controls for compilation and worker reasons in the C1 tests. |
| F4 | Untested capabilities | yes | hardening | fixed | 46d37e4e | Check supports against generated clauses. Restrict advertised support to qualified combinations. |
| F5 | Digest increases wire size | yes | blocking | fixed | 46d37e4e | Parent checks bytes before adding digest while worker checks final length. |
| F6 | Runtime sentinel | yes | hardening | fixed | 46d37e4e | Message comparison, unreachable float check and stale work annotation confirmed. |
| F7 | Scaffold scope | no | hardening | rejected | — | Integrated guard fails on unchanged #27 packet. The identical pinned origin is shared across all three branches. |
| local-8 | Reader routing and disclosure | yes | blocking | fixed | 46d37e4e | RF7 and T28 failed on the new worker reader and launcher. Preserve guard strength. |
| local-9 | Intermittent timeout | yes | blocking | fixed | 46d37e4e | Under load the public path exceeded five seconds. Serial runs passed. Keep the deadline, isolate optional execution and check process cleanup. |
