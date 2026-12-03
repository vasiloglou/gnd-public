# Findings ledger: phase-NI3-r1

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
| F1 | Previous-include flag obscured the v6 re-pin refusal | yes | blocking | fixed | 87da3a42 | CLI and service now check the operation kind before reading previous dependency bytes. The same typed refusal occurs with a missing previous file and no file is published. |
| F2 | Publication prepended two components to a legal direct edge | yes | blocking | fixed | 87da3a42 | A direct dependency gets a short generated filename outside its children's names in its own directory. The test includes a 32-component path and an occupied generated name. |

The reviewer also reported an inherited optional-note failure. The v6 wire serializer now preserves an omitted rationale. Valid v5 record bytes remain untouched. A v5 mismatch-order difference was also restored.

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| NI3 r1 | Claude Code | 2 | 0/2 | 2/2 | blocking | changes requested |

One confirmation, as budgeted at the NI3 spec gate.
