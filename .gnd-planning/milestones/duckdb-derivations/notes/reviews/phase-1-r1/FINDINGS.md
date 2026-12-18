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
| DD-P1-01 | Timeout after partial execution | yes | blocking | fixed | 769b9598 | The injected hang runs on the first compile. Signal progress after the first table is populated. |
| DD-P1-02 | Boolean round trip | yes | blocking | fixed | 769b9598 | The tests omit Boolean. Exercise both truth values with strict type identity. |
| DD-P1-03 | Unsupported inputs and negative bindings | yes | hardening | fixed | 769b9598 | Check fresh negative variables, typed filters, control characters and constant predicates. |
| DD-P1-04 | Operator selection | yes | hardening | fixed | 769b9598 | Only greater-than has a direct positive assertion. Compare all operators including a constant left operand. |
| DD-P1-05 | Public refusal | yes | hardening | fixed | 769b9598 | Exercise worker failure through the injected public path and check default reserved behavior. |
| DD-P1-06 | Duplicate head components | no | hardening | rejected | — | build_plan iterates disjoint SCCs from derivation_strata on a set of heads. No legal repeated component was shown. |
| DD-P1-07 | Worker reaping | yes | hardening | fixed | 769b9598 | Check the child exit in addition to the cleared handle. |
| DD-P1-08 | Version-specific settings | no | hardening | rejected | — | Native controls passed with the exact required version 1.5.5. No wider compatibility claimed. |
