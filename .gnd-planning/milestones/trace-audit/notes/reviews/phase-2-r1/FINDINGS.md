# Findings ledger: phase-2-r1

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
| F1 | Two spellings of one decimal or rational count as different | yes | blocking | fixed | ba37765d | `test_two_spellings_of_one_exact_number_are_equal`. Schema 1 walks have the same defect for step arguments; that is a follow-up and is not changed here. |
| F2 | `unchecked` although no missing value could satisfy the rule | yes | hardening | fixed | ba37765d | `test_a_missing_value_that_fits_nowhere_is_a_failure`; the exhaustive comparison now has such rules. The old verdict was cautious, not wrong. |
| F3 | Overlapping writes lose facts that hold in every order | yes | completeness | rejected |  | The evaluator judges each fact alone, as it judges each call alone (D6). It is cautious and never wrong. Contract r8 says so with this example. |
| F4 | Evidence is missing or names the wrong call | yes | hardening | fixed | ba37765d | `test_a_failure_names_the_call_that_came_closest`, `test_missing_names_the_field_and_the_fact_type`. In a partial history the finding keeps the reason `trace:partial-history` alone when no call can be the witness. |
| F5 | Duties stay pending after the work runs out | yes | blocking | fixed | ba37765d | `test_a_duty_is_undecided_as_soon_as_the_work_runs_out` |
| F6 | `check_trace` raises on an unsupported model, and `error.type` changed | yes | blocking | fixed | ba37765d | `test_check_trace_refuses_an_unsupported_model_like_the_other_calls` |
| F7 | `check_trace` and `TraceSession` have no coverage gate | yes | completeness | rejected |  | Both judge trace rules only and never look at a precondition. Contract r8 says that `api.transition` and the CLI have the gates. |
| F8 | The reference evaluator reads past the end and assumes one operation name | yes | hardening | fixed | ba37765d | `tests/support/trace_worlds.py`; results on a write are now in the generated logs. |
| F9 | Rule sentences leave out success and settlement | yes | completeness | fixed | ba37765d | `test_validate_prints_every_rule_in_words` |
