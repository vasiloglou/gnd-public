# Findings ledger: readiness-r1

Light panel on the readiness package. Valid: Claude, Codex, Qwen.

| Concern | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|
| approval-reusable-cap-resets | yes | hardening | fixed | e01ceeed | test_an_approval_pays_for_one_run_even_if_it_broke_off |
| model-settings-not-bound | yes | hardening | fixed | e01ceeed | test_an_adapter_with_other_settings_makes_no_call_and_uses_up_nothing. The chosen settings, effort medium and no system prompt, are a delegated choice for the owner to review |
| first-attempt-cannot-succeed | yes | hardening | fixed | e01ceeed | test_the_first_prompt_says_that_results_come_back. The first attempt still mostly finds out the flights; the guide says so. This is the same in all three arms |
| secondary-analysis-open | yes | hardening | fixed | e01ceeed | Measures and interval are in the protocol. The code that computes the intervals is not written |
| power-153-tasks-contradiction | no | completeness | fixed | e01ceeed | Not a contradiction: recomputed at 80.05% to detect a difference and 52.54% to also observe a gain of 15 points. The guide and the size command state both; the readiness record repeats them side by side |
| guide-hint-text-origin | yes | hardening | fixed | e01ceeed | Guide corrected |
| reference-omits-fields | yes | completeness | fixed | e01ceeed | Reference table completed |

Qwen marked `power-153-tasks-contradiction` as blocking. It is classed as completeness here because both numbers are correct and answer different questions.
