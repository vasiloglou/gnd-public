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
| SD-1 | Global Integer width | yes | blocking | fixed | 6c222217 | With two String keys and a count copy the bound is 2 times 100000 for two possible rows. Preserve conservative bounds using per-dependency propagation. |
| SD-2 | Role comparator missing control | yes | blocking | fixed | 6c222217 | Mutate a declared role without changing the arity. |
| SD-3 | Result ceilings | yes | hardening | fixed | 6c222217 | Existing native limit fails earlier than the worker wire and cell checks. |
| SD-4 | Deadline and signal | yes | hardening | fixed | 6c222217 | Test expiry after verification and actual worker cleanup. |
| SD-5 | Unlisted exit code | yes | hardening | fixed | 6c222217 | Direct lookup raises KeyError for code 1. Preserve existing known statuses. |
| SD-6 | Missing executable | no | hardening | rejected | — | The default pytest marker excludes native tests. Explicit native qualification must fail without the pinned runtime. |
| SD-7 | Disclosure success | yes | blocking | fixed | 6c222217 | Exercise default customer projection as well as raw denial. |
| SD-8 | Origin pin | no | hardening | rejected | — | Recomputed SHA-256 locally for the unchanged packet. Its copied records share one parent and the scaffold guard passes. |
| local-9 | CLI bytes comparison | yes | blocking | fixed | 6c222217 | The exact expected JSON text must be encoded to UTF-8 to compare with stdout including its newline. |
