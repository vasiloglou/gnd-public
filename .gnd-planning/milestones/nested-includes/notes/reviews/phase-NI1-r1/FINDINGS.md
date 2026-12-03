# Findings ledger: phase-NI1-r1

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
| F1 | Flatten record also trips the forbidden section | yes | hardening | fixed | da0dd412 | Added the independently pinned record as a fourth input. |
| F2 | Route inventory omitted wire fields and activation witnesses | yes | blocking | fixed | da0dd412 | Appended route identities, common current v6 refusal paths and route-specific NI3 witnesses. |
| F3 | Missing baseline caps | yes | hardening | fixed | da0dd412 | Verified both numbers in the loader and recorded their byte values. |
| F4 | The inventory cited separate malformed and stale fixtures | yes | blocking | fixed | da0dd412 | New CLI test holds the malformed child bytes constant and changes only the pin. |
| F5 | Static counts could not be regenerated from the note | yes | blocking | fixed | da0dd412 | Added the exact generator and ran it against both printed totals. |
| F6 | Substring checks permitted additional output | yes | completeness | fixed | da0dd412 | Pin stdout and empty stderr so the recorded refusals are executable. |

One confirmation round is budgeted over the repaired NI1 diff. Stop after that round and disposition concrete evidence. Apply the shared convergence thresholds to new findings.
