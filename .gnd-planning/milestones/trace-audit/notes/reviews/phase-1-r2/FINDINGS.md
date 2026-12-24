# Findings ledger: phase-1-r2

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
| F1 | An uncovered computed relation gives exit 70 | yes | blocking | fixed | 7971a249 | `test_an_uncovered_computed_relation_is_no_crash`. Schema 1 walks at 556b13c3 crash as well; they now give exit 4. |
| F2 | The coverage gates count the effects of failed calls | yes | blocking | fixed | 7971a249 | `test_a_call_without_effects_needs_no_coverage` |
| F3 | The dynamic coverage gate of walks reads provenance as a use | yes | hardening | deferred |  | Same at 556b13c3 for schema 1 walks. It refuses too much and never gives a wrong verdict. Target: a separate fix on main, owner to schedule. |
| F4 | An unreadable log with a proposed call raises ValueError | yes | blocking | fixed | 7971a249 | `test_an_unreadable_log_with_a_proposed_call_is_a_report` |
| F5 | The text of a precondition failure names an argument | yes | completeness | rejected |  | The inner report keeps the messages of walks on purpose, because they name the missing fact. Redaction applies to them. Spec T9 claimed too much; contract r6 says what holds. |
| F6 | Refusals lose the call ID and can break a line | yes | hardening | fixed | 7971a249 | `test_a_refusal_in_text_is_one_line_and_names_the_call`, `test_half_a_surrogate_pair_is_refused` |
| F7 | The plan app raises on a version 7 call log | yes | blocking | fixed | 7971a249 | `test_the_plan_app_reports_the_verdict_of_a_call_log` |
| F8 | A caller can pass the loader's validation context | yes | hardening | fixed | 7971a249 | `test_nobody_gets_a_model_for_a_version_7_document`. The context is now a private object and not a text. Python code that imports it on purpose can still pass it. |
| F9 | Version 7 drops the hint `unattended:flat-without-root` | yes | completeness | rejected |  | The hint is about a flat include file. Version 7 has no includes. The exit code and the real issue are the same. |
| F10 | Contract r5 leaves two reason choices open | yes | completeness | fixed | 7971a249 | Contract r6 names both. The answer key already followed them. |
