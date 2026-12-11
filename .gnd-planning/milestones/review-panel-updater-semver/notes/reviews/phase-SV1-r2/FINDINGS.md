# Findings ledger: phase-SV1-r2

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
| F1 | npm always strips build metadata | no | blocking | rejected | — | npm 11.12.1 returned the complete combined version from both npm ls -g --depth=0 --json (temporary installed package) and npm view sv-probe version --json (loopback fixture). semver.clean in isolation does not establish either command's output. A banner differing from the advertised version is intentionally noncurrent under D1. |
| F2 | All npm matrix inputs impossible and an independently differing banner absent | partial | hardening | fixed | 5cf642ef | The CLI experiment refuted the first premise. Added independent tests where the inventory and registry agree but only the banner includes metadata. |
| F3 | Some malformed versions or adjacent punctuation are recognized | yes | hardening | deferred | — | The approved scope preserves the original permissive grammar, including single-suffix cases. Platform-like hyphenated identifiers can also be legal SemVer. Stricter grammar or banner delimiters are outside issue 427 and would require separate compatibility design. |
