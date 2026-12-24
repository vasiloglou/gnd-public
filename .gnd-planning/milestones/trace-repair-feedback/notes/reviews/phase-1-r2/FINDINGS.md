# Findings ledger: phase-1-r2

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
| F1 | A redacted snapshot report loses its findings, and a validation reads as a passed check | yes | blocking | fixed | 7f7443b6 | test_a_redacted_snapshot_report_keeps_its_findings, test_a_validation_is_not_a_check. 169 model and population pairs of the repository now read without a refusal |
| F2 | A walk without one of its parts suppresses findings | yes | blocking | fixed | 7f7443b6 | test_a_walk_without_one_of_its_parts_is_refused, test_a_declared_walk_cannot_lose_its_final_findings. `post` decides the mode, not the presence of a key |
| F3 | A missing derivation list erases violations | yes | blocking | fixed | 7f7443b6 | test_missing_derivation_findings_are_not_read_as_none. The list may be absent only for a model without structured derivations |
| F4 | A registered reason can explain the wrong finding | yes | hardening | fixed | 7f7443b6 | test_only_a_reason_registered_for_the_finding_is_shown |
| F5 | A refusal repeats a retained file name | yes | blocking | fixed | 7f7443b6 | test_a_refusal_does_not_repeat_a_retained_file_name |
