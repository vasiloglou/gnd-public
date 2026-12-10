# Findings ledger: phase-SV1-r3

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
| F1 | npm publish can normalize registry metadata | yes | hardening | rejected | — | Reproduced npm 11.12.1 publishing 1.2.3-rc.1+build.5 to an isolated localhost registry with tag next. Registry returned 1.2.3-rc.1 while the tarball and installed inventory retained +build.5. Exact installed == latest already fails before banner parsing on the old and new implementations in this case. D1 expressly refuses to certify differing builds as current. Disclose this boundary. |
| F2 | Terminal punctuation may be consumed | yes | hardening | deferred | — | Same compatibility limitation as round 2 F3. No affected vendor banner established. Separate delimiter/validation work would require a new scope. |
