# Findings ledger: pr-399-r2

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
| S1 | Non-ASCII codes use JSON Unicode escapes in prose. | yes | hardening | rejected | — | Escaping preserves exact code points and round trips through JSON, including line separators. The extraction dictionary is required to stay one line per type. |
| S2 | The sidecar contract omitted the verify mismatch rule and the digest distinction. | yes | completeness | fixed | c2a7a1e4 | The value_lists entry now documents both rules and the historical limit. |
| S3 | Distinct projection serializers must continue to produce distinct digests. | yes | hardening | rejected | — | The regression checks digest inequality and schema equality. Earlier sidecars with identical digests and omitted mode cannot be disambiguated retrospectively. The extraction contract now records that limit. |
