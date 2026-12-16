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
| F1 | Independent strata | no | hardening | rejected | — | derivation_strata emits one SCC at a time. A second independent head gave two separate singleton tuples. |
| F2 | Clause metadata | yes | blocking | fixed | 385d77ac | join-negative retained all four kinds. The grammar uses negate. Multi-clause union-repeat loses its root head in _clauses. Retain the complete rule. |
| F3 | Unsupported scalar | yes | blocking | fixed | 385d77ac | A plan with Rational roles passed check_support despite no supported cell decoder. Refuse at capability check. |
| F4 | Diagnostic identity | yes | hardening | fixed | 385d77ac | Closure error has literal unknown, and recv EOF maps to malformed output. Preserve selected name and distinguish worker failure. |
| F5 | Worker cleanup | yes | hardening | fixed | 385d77ac | The initial join can consume all grace. Reserve kill time and verify reaping on a hung worker. |
| F6 | Generated disclosure and catalog | yes | blocking | fixed | 385d77ac | Table equality failed. Strict index identified cli.api and subsystem.check. Preserve table and explain child and result policy separately. |
| local-1 | Query inventory | yes | blocking | fixed | 385d77ac | Two RF6 failures. Append an exact successor from AST candidates without changing any allowances. |
| local-2 | Python selection | yes | blocking | fixed | 385d77ac | Python is a direct branch in _evaluate_locked. Exercise the reference through a named Python adapter and spy on exact, opaque and semiderived dispatch. |
