# Findings ledger: plan-r1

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

Keep every Seat and Id. Classify before repair. Use add, simplify, cut, defer or reject.
For add cite an Obligation. Name the Target for defer. Explain Why now for immediate completeness.
Prior repair is none or the previous fixed row, e.g. plan-r1/claude/F1.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes | Seat | Action | Obligation | Target | Why now | Prior repair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
