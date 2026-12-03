# Findings ledger: phase-NI4-r1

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
| F1 | Standalone CLI version ambiguous | yes | completeness | fixed | e86a61cc | The README requires the v6 checkout and explains why the version number alone is insufficient. |
| F2 | A refusal at another edge could pass | yes | blocking | fixed | e86a61cc | Structured JSON checks the exact rule, message and edge for all three refusals. |
| F3 | Missing path and owner digest controls | yes | blocking | fixed | e86a61cc | The independent example oracle pins the four authored digests and all relative path pairs. |
| F4 | Stripped projection consequence unclear | yes | completeness | fixed | e86a61cc | The README explains why the stripped vocabulary can validate and loses original ownership. |
