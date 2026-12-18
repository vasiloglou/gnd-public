# Findings ledger: phase-2-r1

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
| P2-R1 | YAML parser exception escapes | yes | hardening | fixed | 82072c6e | Direct project with an unclosed sequence raised ParserError. Add a typed refusal test. |
| P2-R2 | Unsupported closure transport | yes | blocking | fixed | 82072c6e | Worker allowlist omits the bridge refusal. Keep public and private reasons consistent. |
| P2-R3 | Missing branch controls | yes | completeness | fixed | 82072c6e | Test excluded assertions, retained guards and changed clauses on projected inputs. |
| P2-R4 | Suspected missing graph edge | no | completeness | rejected | — | Regenerated graph and strict full-index check passed. Generated component dependencies follow the index tool. |
| P2-R5 | Wrong container shape | yes | hardening | fixed | 82072c6e | facts list cannot supply items. Handle shape errors and test at direct boundary. |
| P2-R6 | Deadline asymmetry | yes | completeness | fixed | 82072c6e | Driver abort branch exists on timeout after a private fit. Preserve negative cases and mark incomplete on real mismatches. |
| P2-R7 | Test can bypass projection | yes | completeness | fixed | 82072c6e | Assert the projected path when claiming projection coverage. |
| P2-R8 | Consistent replacement of private state | no | hardening | rejected | — | The private pin checks accidental mutation. No trust claim for arbitrary alteration of the running process. |
| P2-R9 | Refusal telemetry | yes | completeness | fixed | 82072c6e | Capture completed stages and mark unavailable data explicitly. |
| Local-1 | Large population fails before projection | yes | blocking | fixed | 82072c6e | All 200 large cases malformed. Model parse with population-sized limits raises fixed witness ceiling error even on an empty object. Test over-ceiling originals with small selected closures. |
