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
| DDB-P2-1 | Wrong arity escapes as ValueError | yes | blocking | open | — | Existing C1 native control fails at strict zip. Add invalid row shape coverage. |
| DDB-P2-2 | Domain count with high proof multiplicity | no | completeness | open | — | extensions.py checks bindings before folding at 1415. Test a legal fanout against the reference instead of assuming distinct counts. |
| DDB-P2-3 | Decimal proof multiplicity | no | completeness | open | — | Reference also limits extended bindings at 1410. Replace duplicate-only evidence with a distinct proof join and check actual parity. |
| DDB-P2-4 | Nonmapping aggregate raises | yes | hardening | open | — | A count string in a single component raised AttributeError at line 465. |
| DDB-P2-5 | Body-only postfilter variable | no | hardening | open | — | Compile guard covers head terms only. Reject invalid postfilter scope before evaluation and add control. |
| DDB-P2-6 | Average target types | no | completeness | open | — | Reference encodes extended average as Rational at 1539. Test Integer to Rational and the Decimal target boundary. |
| DDB-P2-7 | Temporary DDL per group | yes | hardening | deferred | — | Per-group table creation confirmed in native_fold. Measure C3 under existing deadline before eligibility. |
| DDB-P2-8 | Mixed failure order | no | hardening | deferred | — | No legal conflicting reasons reproduced. Include mixed failures in C3 parity checks before admission. |
| Local-1 | Protected reference fixture | yes | blocking | open | — | Redacted rb yields protected at test line 1109. Preserve that control and use separate public data for complete answers. |
| Local-2 | Existing adapter protocol rejected | yes | blocking | open | — | 13 backend API failures. Preserve exact two-key contract for existing adapters and validate extended DuckDB metadata separately. |
