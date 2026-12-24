# Plan review: three valid responses

December 23, 2026. Light panel over plan r3 and contract r2 at 1f559986, effort `high`. The launcher and `gnd review finalize` exited 0. The owner's bar of three valid reviews is met. All three seats ask for a revision. Repairs are in plan r4 and contract r3; no reviewer has read those.

| Seat | Status | Observed cause |
|---|---|---|
| claude | success, revise | 10 concerns; read the source |
| codex | success, revise | 2 concerns |
| qwen | success, revise | 1 concern; it read the plan only |
| gemini, kimi | nonzero | No usable response |
| glm | timeout | Reached the 15 minute limit |

"Reproduced" means that the contradiction was found again in the text by a second reading, or that the stated source behaviour was observed.

| Seat | Id | Class | Reproduced | Disposition | Notes |
|---|---|---|---|---|---|
| claude, codex | partial-history-false-pass, partial-history-witness | blocking | text | fixed | A `pass` in a partial history needs `invalidated_by: []` and no `current`; state facts are unknown there |
| claude | overlap-after-trigger-contradiction | blocking | text | fixed | `result-matches-state` depends on events up to its outcome; an overlapping write gives `unchecked` |
| codex | proposed-longer-log-equality | blocking | text | fixed | C4 now covers the findings fixed at the call |
| claude | ended-session-pending-exit-zero | blocking | text | fixed | `end` closes pending entries as `unchecked` |
| qwen | open-session-pending-returns-pass | blocking | text | fixed | Pending alethic work gives exit 4, which is the cautious answer |
| claude | malformed-rule-refusals-unowned | hardening | text | fixed | Eight rule IDs in contract section 1, one case each under C1 |
| claude | settlement-after-end-undefined | hardening | text | fixed | The end is final for findings |
| claude | release-verdict-undefined | hardening | text | fixed | `pass` with `resolved_by`; a failed call never releases |
| claude | uncovered-precondition-false-fail | hardening | run | fixed | A schema 1 walk over a population that does not cover the precondition's fact type gives `fail`, exit 1. Schema 2 refuses; schema 1 is pinned |
| claude | bundled-validator-accepts-v7 | hardening | source | fixed | C2 covers readers that parse a model themselves |
| claude | inner-report-numbering | hardening | source | fixed | Each call has `step` |
| claude | pyrel-refusal-external-dependency | hardening | source | fixed | The export fix is merged at 524e35ca; phase 1 takes it first |

A first run over plan r2 was stopped by the coordinator of this milestone before any response was read. Its output was not kept.
