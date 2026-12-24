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
| F1 | An accepted session is refused when its ranking prefers a rejected attempt | yes | blocking | fixed | 744e9e14 | test_an_accepted_session_whose_ranking_prefers_a_rejected_attempt. Acceptance now comes from the last attempt; `accepted_attempt` names it |
| F2 | A contradictory terminal disposition is accepted | yes | blocking | fixed | 744e9e14 | test_a_result_that_names_another_ending_is_refused. `terminal_reason` cannot be replayed, so it is no longer returned |
| F3 | An unregistered reason text reaches a hint | yes | blocking | fixed | 744e9e14 | test_damaged_reports_are_refused_without_quoting_them. Only registered reasons pass |
| F4 | A null `verdicts` list renders as a passed check | yes | blocking | fixed | 744e9e14 | test_a_list_that_is_not_there_never_reads_as_no_findings, for each list and snapshot the reader uses |
| F5 | A computed walk with an unloadable final state is refused | yes | blocking | fixed | 744e9e14 | test_a_computed_walk_whose_states_cannot_be_loaded_keeps_its_findings |
| F6 | A case its judges rejected is described as accepted | yes | blocking | fixed | 744e9e14 | test_a_case_its_judges_rejected_is_not_accepted. New member `judgment_admitted` |
