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
| claude | state-half-failure-kinds-unlisted | blocking | source | open | `src/gnd/transition.py` reports `create-freshness`, `retract-target` and `dynamic-rule` failures as mandatory |
| claude | no-source-for-rule-roster-and-effects | blocking | source | open | Contract r4 keeps the model private; a precondition that holds emits nothing |
| qwen | dispatch-after-finish-ordering | blocking | text | open | The plan does not say that `finish` changes the history |
| claude, qwen | c2-needs-the-unapproved-download, c2-recorded-runs-no-fallback | hardening | text | open | Qwen calls it blocking; it does not touch the first result |
| claude | reopen-ignores-population-and-settings | hardening | text | open | |
| claude | recover-on-a-live-call | hardening | text | open | `reconcile` has the same gap |
| claude | staging-leftovers-refuse-reopen | hardening | source | open | Both writers stage in the target's folder |
| claude | deontic-unchecked-or-pending | hardening | text | open | |
| claude | denials-not-replayable-from-record | hardening | text | open | |
| qwen | earlier-violation-deontic-scope | hardening | text | open | |
| qwen | unknown-state-bullet-vs-row5 | hardening | text | open | |
| qwen | journal-create-primitive-unpicked | completeness | source | open | `publish_new_files` creates files with mode 0644 |
| qwen | criteria-test-file-attribution | completeness | text | open | |
