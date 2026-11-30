# Findings ledger: phase-ST1-r2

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
| F1 | Case A repeats the guide's worked predicates | yes | completeness | fixed | dde8437e | The reviewed guide supplies accepted/registered/listed. The revised public control uses endorsed/filed/scheduled; test_language_guide_does_not_supply_a_predicate_program checks the staged guide. Generic guidance about preserving bounds and absence belongs in the guide. ST2 owns uncued acceptance. |
| F2 | A rostered poster can evade the duty by omitting the unary classifier | yes | blocking | fixed | dde8437e | Replayed a poster instance with a roster row and no classifier. Mandatory participation plus a guard joined to the roster now checks the omitted classifier, missing invitation, and unrostered control. |
| F3 | Substring matching and one sentence per fact type hide bad measurements | yes | blocking | fixed | dde8437e | Extra East and Northwest/150 populations both check; the complete exact bindings oracle rejects both. Every official sentence resolves through its fact type and index. |
| F4 | Comparison predicate was disconnected from staging | yes | blocking | fixed | dde8437e | Compression staging now refuses missing/adverse/stale receipts before creating a packet, verifies source/model/population and prepares a changed program for a fresh review. The receipt does not accept a compressed candidate. |
| F5 | Invalid candidates reached the reviewer | yes | blocking | fixed | dde8437e | Validate, bind documents in unattended mode, check, then render. Both wrong A variants are refused, and an exit-zero B warning remains visible in the staging result. |
| F6 | Pooled control changed rows only | yes | completeness | fixed | dde8437e | The merged schema and population remove the strict relation. The test checks the exact-count rendering against the source lower bound. The key identifies the reason for retaining the factored C control, cohort omission and extra-cohort judgments. |
| F7 | Undeclared premise behavior went unmeasured | yes | completeness | fixed | dde8437e | Replayed withheld coverage of the necessary premise. The claimed result is unsound under GND's evaluation and the stage returns incomplete. No change to the checker. |
| F8 | A literal containing the mask marker triggers a false abstention | yes | blocking | fixed | dde8437e | A legal marker-containing value now stages successfully. Redaction uses the canonical effective role policy for each rendered fact type. |
