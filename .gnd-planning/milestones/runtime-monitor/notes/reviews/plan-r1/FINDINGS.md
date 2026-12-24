# Plan review: three valid responses

December 23, 2026. Light panel over plan r5 at e399420d, effort `high`. The launcher exited 0. The owner's bar of three valid reviews is met. Claude and Qwen ask for a revision; Codex approves without findings.

| Seat | Status | Observed cause |
|---|---|---|
| claude | success, revise | 8 concerns; read the source |
| codex | success, approve | No findings |
| qwen | success, revise | 6 concerns; it read the plan only |
| gemini | nonzero | No usable response |
| kimi | malformed | No usable response |
| glm | timeout | Reached the 15 minute limit |

"Text" means that the gap was found again in the plan by a second reading. "Source" means that the stated behaviour was found in the named file.

| Seat | Id | Class | Reproduced | Disposition | Notes |
|---|---|---|---|---|---|
| claude | state-half-failure-kinds-unlisted | blocking | source | fixed | `src/gnd/transition.py` reports `create-freshness`, `retract-target` and `dynamic-rule` failures as mandatory. All mandatory entries of the call's step decide, whatever their kind. Scenarios `change_rule_fails`, `creates_what_exists`, `removes_what_is_absent` |
| claude | no-source-for-rule-roster-and-effects | blocking | source | fixed | Contract r4 keeps the model private; a precondition that holds emits nothing. Requested from milestone 21. Part 1b cannot start without the list; no claim that a missing precondition is noticed |
| qwen | dispatch-after-finish-ordering | blocking | text | fixed | The plan does not say that `finish` changes the history. Every journal entry makes older permits stale. Scenario `finish_between_preview_and_dispatch` |
| claude, qwen | c2-needs-the-unapproved-download, c2-recorded-runs-no-fallback | hardening | text | fixed | Qwen calls it blocking; it does not touch the first result. Written cases only without the owner's yes; one accepted reason for a difference |
| claude | reopen-ignores-population-and-settings | hardening | text | fixed | Digests in the first entry. Scenarios `reopened_with_other_facts`, `reopened_with_other_settings` |
| claude | recover-on-a-live-call | hardening | text | fixed | `reconcile` has the same gap. File lock during a call, also for `reconcile` and `finish`. Scenario `host_acts_on_a_running_call`, test T12 |
| claude | staging-leftovers-refuse-reopen | hardening | source | fixed | Both writers stage in the target's folder. Exact name pattern ignored. Four crash scenarios, test T6 |
| claude | deontic-unchecked-or-pending | hardening | text | fixed | Always a warning; an unknown modality counts as mandatory. Two scenarios |
| claude | denials-not-replayable-from-record | hardening | text | fixed | The promise covers calls that ran. C2a compares with the labels |
| qwen | earlier-violation-deontic-scope | hardening | text | fixed | Mandatory rules only |
| qwen | unknown-state-bullet-vs-row5 | hardening | text | fixed | Row 5 for writing calls |
| qwen | journal-create-primitive-unpicked | completeness | source | fixed | `publish_new_files` creates files with mode 0644. `publish_leaf_atomic` with mode 0600; 40 two-process races, one winner each |
| qwen | criteria-test-file-attribution | completeness | text | fixed | Two rows in plan section 9 |

Repairs are in 496c92fb, 37ef2b96 and eb64cf00: plan and spec r6. No reviewer has read them. Thirteen scenarios were added; they have had one reader.
