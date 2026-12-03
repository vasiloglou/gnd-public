# GF3 repair review

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | A mixed-ownership identical-fact merge was compared to object IDs | yes | blocking | fixed | 713dddd3 | The public step regression failed on the reviewed bytes. It now removes the root fact while keeping the included fact bytes unchanged. The new guard applies to object groups. |
| F2 | Missing candidate snapshot refusal depended on available work | yes | hardening | fixed | 713dddd3 | Budgets 0 and 10 failed to refuse before the repair. The API validates the input before the meter; an authenticated budget-limited request still reports incomplete. |
| F3 | Fully pinned substitution pairs omit a leave_reason | yes | completeness | deferred | — | The group explicitly carries ownership and allowed_actions. Consider a reason string in the next consolidation reporting revision. |
| F4 | Text assertion could pass if the reference appeared on a different line | yes | hardening | fixed | 713dddd3 | The assertion now locates the finding line and checks the reference mode and type there. |

All four observations concern round 1 repair code or tests (4/4). Under the convergence rule, executable regressions settle the repair. Opus requested changes on 6f337f37. Its verdict is retained for those bytes. The reviewer's actual mixed entity merge succeeded, and its actual mixed fact merge found the regression. Local independent-input regression coverage now exercises both classes. The focused suite passed 95 tests after correction.
