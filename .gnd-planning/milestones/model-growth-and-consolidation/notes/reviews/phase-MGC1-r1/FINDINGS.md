# Findings ledger: phase-MGC1-r1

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
| F1 | Existing reading only | yes | completeness | fixed | e9d744c0 | Rechecked exact match dictionary in test_public_substitution_and_historical_apply and corrected K3. |
| F2 | Subtype-link grade unasserted | yes | hardening | fixed | e9d744c0 | Added four cases to test_existing_subtype_edge_with_retained_samples. |
| F3 | Host routing scope | yes | completeness | fixed | e9d744c0 | Checked both guide instructions and validation tests. H1 correction specifies kind and shape routing only. |
