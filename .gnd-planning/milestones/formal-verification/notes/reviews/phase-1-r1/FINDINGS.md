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
| F1 | The author's folder supplied the audited statement | yes | blocking | fixed | fc5a6a62 | planted fault `statement supplied by the author` |
| F2 | An extra imported module escaped kernel replay | yes | blocking | fixed | fc5a6a62 | planted fault `extra module` |
| F3 | A csimp theorem replaced compiled behavior unseen | yes | blocking | fixed | fc5a6a62 | planted fault `replaced by csimp` |
| F4 | A raw field read hid the reviewed relation | yes | blocking | fixed | fc5a6a62 | planted fault `raw projection` |
| F5 | A passing rule could support a disagreement | yes | blocking | fixed | fc5a6a62 | `test_only_a_rejection_on_both_sides_is_a_disagreement` |
| F6 | Bound source bytes could differ from compiled bytes | yes | blocking | fixed | fc5a6a62 | `test_sources_edited_during_a_run_are_refused` |
| F7 | Evidence version `true` was confirmed | yes | hardening | fixed | fc5a6a62 | `test_evidence_version_is_exact`. Fixed here because evidence reading is this phase's deliverable |
| F8 | The README edit broke a pinned checkpoint | yes | blocking | fixed | fc5a6a62 | `test_checkpoint_identities_and_semantic_outputs` and the decision tutorial |

F1 to F7 were reproduced through the command or its functions on `58e694e1` before the fix: the new cases failed there. The reviewer also tried SSH to beast-3 without success and ran nothing.

One reviewer is one reviewer. The reviewer noted that a multi-line list from Lean would break the witness reader; the rows are now printed on one line each.
