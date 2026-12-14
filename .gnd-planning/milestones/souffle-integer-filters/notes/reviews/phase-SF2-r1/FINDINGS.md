# Findings ledger: phase-SF2-r1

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
| F1 | The runtime guide could imply that a refused predicate is dropped | yes | hardening | fixed | b1a2baec | The correlated input from the review returned exit 2 and created no bundle. The rendered page lacked the refusal code and no-bundle outcome. Both are explicit after repair. |
| F2 | The guide omitted the nonaggregate scope | yes | completeness | fixed | b1a2baec | The rendered guide lacked the nonaggregate qualifier. Include it in this phase because the entry point to T6 needs to tell readers where the example applies before they try it. |
| F3 | Strict greater-than and inequality lacked direct expected rows | yes | hardening | fixed | b1a2baec | The varied subtraction case passed when both paths saw >= in place of > or > in place of !=. Both substitutions now fail the direct row assertion in test_native_integer_operator_matrix. No production mismatch was observed. |
