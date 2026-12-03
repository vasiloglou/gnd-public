# Findings ledger: phase-NI1-r2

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
| F1 | Case H depended on a whole-record digest | yes | hardening | fixed | e248cd83 | Flatten the same authored input twice and compare both files and the independently computed hashes in the record. |
| F2 | Gate outcomes and decisions were absent from the diff | yes | completeness | deferred | phase close | NI1-gate-summary.md records decisions, measurements and the outstanding lint ruling. Final phase exit depends on the lint disposition. |
| F3 | Case A lacked a named witness | yes | completeness | fixed | e248cd83 | The layered compatibility test checks host origin and root attachment coordinates. |
| F4 | Note and candidate ownership were absent from the follow-up table | yes | completeness | fixed | e248cd83 | The consolidation row now explicitly assigns both witnesses. |

The confirmation checked all six r1 repairs. Three of four r2 findings concern evidence bookkeeping. The review budget is exhausted. The final edits have focused executable checks and carry no third-round review opinion.
