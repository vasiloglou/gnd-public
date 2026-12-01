# Findings ledger: phase-EG1-r3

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
| F1 | A declared subtype vocabulary admitted ancestor-rejected codes | yes | blocking | fixed | 5b359f5c | test_ancestor_list_narrows_declared_subtype_vocabulary failed before the fix and passed after it |
| F2 | The reviewed revision preceded the selector inventory successor | yes | blocking | fixed | 4723fc22 | Both RF6 guard nodes passed after the exact added annotation was recorded |
| F3 | Unrelated PyRel export byte pin differs on the baseline | yes | completeness | deferred | — | Reproduced on unmodified c866dbb0, 99138 bytes versus 98872 expected. Target the PyRel export pin owner. No EG1 export or expectation change. |
