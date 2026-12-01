# Findings ledger: phase-EG3-r1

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
| F1 | Observed unresolved unit and subtype references conflated with absence | yes | blocking | fixed | 502e5b0f | Observed bindings of unresolvable or wrong primitive type have an explicit counter and unresolved grade. |
| F2 | Equivalent numeric identities counted twice | yes | blocking | fixed | 502e5b0f | Number 1 and 1.0 now yield one reference with population scalar validation and canonical scalar identity. |
| F3 | Rename labelled retained evidence proposed and suggested deleted kinds | yes | blocking | fixed | 502e5b0f | The CLI rename regression and the preimage ID map preserve surviving identity and translate parent edges. |
| F4 | Digit punctuation escaped the modifier match | yes | hardening | fixed | 502e5b0f | Letter-to-digit boundaries make GPT-4 a whole-token modifier of GPT4Benchmark. |
