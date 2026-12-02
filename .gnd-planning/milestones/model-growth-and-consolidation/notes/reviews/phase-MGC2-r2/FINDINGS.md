# Findings ledger: phase-MGC2-r2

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
| F1 | Visually similar Unicode labels | yes | hardening | deferred | n/a | The approved exact-string comparison preserves author spelling. NFC equivalence or cross-script confusables need a separately specified comparison policy owned by publication maintainers. |
| F2 | Additional historical replay permutations lack dedicated automated cases | yes | completeness | deferred | n/a | The pre-change paired run and reviewer probes exercised these paths. Publication maintainers may add a portable versioned writer fixture for broader replay automation. |
