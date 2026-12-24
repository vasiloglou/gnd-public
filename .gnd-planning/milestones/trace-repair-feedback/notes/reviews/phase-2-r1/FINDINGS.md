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
| F1 | One task can run without an approval, and the adapter names no model | yes | blocking | fixed | cd3934a8 | test_one_task_cannot_be_run_around_the_approval. Code in the same process can still call its own model client directly; the runner cannot prevent that |
| F2 | A provider that ignores the limits is noticed only after the call | yes | blocking | fixed | cd3934a8 | test_the_adapter_is_told_the_input_limit_of_every_call, test_usage_above_the_limit_fails_the_run. The adapter gets the input limit and must check it first. A breach stops the whole trial. One such call can still cost too much |
| F3 | The cost ceiling leaves out retries | yes | blocking | fixed | cd3934a8 | test_no_run_costs_more_than_the_ceiling_even_when_calls_fail. The ceiling rises from $193.76 to $314.09 (Opus 5.6). Prices read again on 2026-12-23 |
| F4 | The digest does not cover the policy model | yes | blocking | fixed | cd3934a8 | test_another_judge_makes_another_trial. The digest covers the model, the runner and the GND code |
| F5 | Cancelling first and changing later completes the task | yes | blocking | fixed | cd3934a8 | test_a_reservation_cannot_be_changed_or_cancelled_again_after_its_cancellation |
| F6 | An empty answer list ends the trial with an exception | yes | blocking | fixed | cd3934a8 | test_a_document_with_an_unusable_task_is_refused. The example also showed that a transfer without any check completed two tasks: test_a_transfer_without_its_reason_completes_nothing |
| F7 | A value that equals a refusal message is dropped | yes | blocking | fixed | cd3934a8 | test_a_value_that_looks_like_a_message_is_still_a_value |
| F8 | A short ID is mistaken for a leak, and the dry run misreports its count | yes | blocking | fixed | cd3934a8 | test_a_value_that_looks_like_a_message_is_still_a_value, test_a_hint_with_a_task_value_stops_the_trial. The check renames every value and compares the hints |
| F9 | Copies count as independent tasks, and an invented result is analysed | yes | blocking | fixed | cd3934a8 | test_copies_of_a_task_do_not_count_as_independent_tasks, test_an_incomplete_or_foreign_result_is_not_analysed. The analysis needs a matching approval. A forged result cannot be detected, and the code says so |
| F10 | The guide misstates two hint behaviours | yes | blocking | fixed | cd3934a8 | Guide corrected |
| F11 | The command test depends on the first column | yes | hardening | fixed | cd3934a8 | test_the_guides_repository_commands_run compares whole commands instead of slicing lines |

The review also measured something that is not a defect: with a true gain of exactly 15 points, the trial observes a gain that large with a chance of 53%, although its power to detect a difference is 80%. The `size` command and the guide now say so. The rule itself is unchanged and is listed for the owner.
