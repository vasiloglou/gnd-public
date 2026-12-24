# Findings ledger: phase-2-r2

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
| F1 | A transfer can complete without a valid reason | yes | blocking | fixed | 180983da | test_every_transfer_needs_its_reason_at_that_moment. In the second example the first answer was no. The policy model lets a no block the cancellation for good, so that transfer is right and still completes |
| F2 | A single task runs with a budget made by hand or for another document | yes | blocking | fixed | 180983da | test_one_task_cannot_be_run_around_the_approval. Only a matching approval creates a budget |
| F3 | A cached digest hides a changed policy | yes | blocking | fixed | 180983da | test_another_judge_makes_another_trial. No cache |
| F4 | Two runs at once can spend the same money | yes | blocking | fixed | 180983da | test_two_runs_at_once_cannot_share_the_same_money. Reserved under a lock before the call |
| F5 | The ceiling is rounded down and ignores a larger pool | yes | blocking | fixed | 180983da | test_no_run_costs_more_than_the_ceiling_even_when_calls_fail, test_the_evaluation_pool_must_hold_enough_independent_tasks. Rounded up, and the pool must have the planned size |
| F6 | The leak check misses an ID that equals its replacement | yes | blocking | fixed | 180983da | test_a_hint_with_a_task_value_stops_the_trial, with the ID renamed-0 |
| F7 | Reordered keys make a copy a different task | yes | blocking | fixed | 180983da | test_an_exact_copy_does_not_count_as_another_task. The attempt to recognise renamed copies is removed: text matching cannot do it reliably, so the approver judges independence and the guide says so |
| F8 | The guide omits the assumption behind 80% power | yes | blocking | fixed | 180983da | Guide corrected, with 67% at 45% discordance |
| F9 | The sentence about step numbers is too broad | yes | blocking | fixed | 180983da | Guide corrected |
| F10 | The command test passes for a disabled command | yes | hardening | fixed | 180983da | test_the_guides_repository_commands_run reads the block with shlex |
