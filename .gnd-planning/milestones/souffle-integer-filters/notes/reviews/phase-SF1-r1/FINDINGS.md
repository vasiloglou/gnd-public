# Findings ledger: phase-SF1-r1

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
| F1 | Equality can form cyclic aliases | yes | blocking | fixed | a42a1227 | Native shared-operand matrix matches the GND oracle for all six operators. |
| F2 | Nested absolute values can expand in the native compiler | yes | blocking | fixed | a42a1227 | Sign-stable ranges simplify. Mixed-sign expansion consumes the work budget. |
| F3 | Missing native regression matrix | yes | hardening | fixed | a42a1227 | Added 24 executable comparisons, joined-column bounds, count propagation and legacy golden checks. Broader composition belongs to SF2. |
| F4 | Profile contract was ambiguous | yes | completeness | fixed | a42a1227 | Scoped the original arithmetic statement and enumerated both profiles. |
| F5 | Joined bounds depended on atom order | yes | hardening | fixed | a42a1227 | Both orders of a joined wide Integer column now refuse before native conversion. |
