# Findings ledger: phase-NI2-r1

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
| F1 | Root identity absent from visited live files | yes | blocking | fixed | 71e0a906 | The verified root read now supplies its identity. Rooted buffers inspect the named live source under the retained root when present. |
| F2 | An intermediate missing target named a root coordinate | yes | blocking | fixed | 71e0a906 | A missing fact in the cluster now names the cluster and its local attachment in the focused test. |
| F3 | Rooted buffer source reduced to its basename | yes | blocking | fixed | 71e0a906 | The distinct source in a subdirectory and vocabulary of the same name resolve independently. |
| F4 | Diff wraps the underlying include refusal | yes | completeness | fixed | 71e0a906 | The format reference now gives the public wrapped diagnostic. |
| F5 | Details omitted the failed rule's address | yes | hardening | fixed | 71e0a906 | Structural and semantic failures retain rule coordinates. Semantic failures also include an applicable default hint. |

The reviewer ran the live alias and command checks. The coordinator checked the resolver and verified the new tests. The confirmation uses one Claude Code seat over the repairs.

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| NI2 r1 | Claude Code | 5 | 0/5 | 3/5 | blocking | changes requested |
