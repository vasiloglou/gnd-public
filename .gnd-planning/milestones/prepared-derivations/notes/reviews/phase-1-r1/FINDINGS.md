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
| C1-1 | Test cap blocks bundled schema | yes | blocking | fixed | 96dcd22a | Direct and affected runs failed when decoding the 3249-byte schema. Use 1 MiB of valid JSON. |
| C1-2 | YAML transformation depends on textual layout | yes | hardening | fixed | 96dcd22a | Folded double-quoted header parsed as model.orm.yaml and stayed unchanged. Round-trip through YAML. |
