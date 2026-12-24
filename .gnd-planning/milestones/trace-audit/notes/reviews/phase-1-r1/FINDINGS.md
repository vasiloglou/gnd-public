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
| F1 | A failed write softens a frame failure to a warning | yes | blocking | fixed | bfafa517 | `test_a_call_without_effects_buys_no_leniency` |
| F2 | A text with half a surrogate pair gives exit 70 or a traceback and shows the value | yes | blocking | fixed | bfafa517 | `test_half_a_surrogate_pair_is_refused` (8 places) |
| F3 | Imported trace rules pass with blank evidence | yes | blocking | fixed | bfafa517 | `test_an_imported_rule_needs_real_evidence` |
| F4 | The helper gate reads provenance as a use and misses a declared post-state | yes | blocking | fixed | bfafa517 | `test_a_quote_is_not_a_read`, `test_uncovered_helper_inputs` |
| F5 | The plan app takes the inner exit code of a call log | yes | blocking | fixed | bfafa517 | `test_the_plan_app_reports_the_verdict_of_a_call_log` |
| F6 | `Model.model_validate` accepts a version 7 document | yes | blocking | fixed | bfafa517 | `test_nobody_gets_a_model_for_a_version_7_document` |
| F7 | Version 7 rejects temporal syntax | yes | hardening | fixed | bfafa517 | `test_earlier_models_mean_the_same_as_version_7` compares 412 fixture models |
| F8 | A digest with a trailing newline passes the shape check | yes | hardening | fixed | bfafa517 | `test_a_digest_ends_where_it_ends` |
