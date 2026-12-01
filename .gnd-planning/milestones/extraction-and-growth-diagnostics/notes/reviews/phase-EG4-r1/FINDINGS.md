# Findings ledger: phase-EG4-r1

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
| F1 | A base fact could be mistaken for its surviving candidate | yes | blocking | fixed | d9165d7a | Four lineage tests pin the candidate ID and whether its reading and players still agree. |
| F2 | Exact work accounting unavailable | yes | completeness | fixed | de617676 | The public evolution contract and phase record itemize every charge. |
| F3 | Replacing the single-fact role reader with the bulk signature reader | no | hardening | rejected | — | The reviewer found no breaking legal input. The existing ordered declaration reader and multiset helper allow precharging each fact before indexing it. A whole-model signature pass would do work before budget admission. |
