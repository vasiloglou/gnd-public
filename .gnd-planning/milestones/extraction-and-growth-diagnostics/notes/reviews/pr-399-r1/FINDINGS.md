# Findings ledger: pr-399-r1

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
| F1 | Identical readings involving included facts were absent. | yes | blocking | fixed | e78f4bba | Both root/pinned and pinned/pinned cases produced zero groups before repair. Both pass test_identical_reading_spans_include_boundary. |
| F2 | Rebuilding a blind bundle bypassed disclosure when the sidecar flag was missing. | yes | blocking | fixed | e78f4bba | The undeclared case scored at exit 0 before repair. It now returns binding failure, and verify checks the declared mode against the supplied bundle. |
| F3 | Two version 2 proposal passes charge operation visits. | yes | hardening | rejected | — | object_origins visits object lineage and _fact_lineage visits fact lineage. The counter charges both actual traversals. Removing a charge would undercount the bounded work. |
