# GF2 independent review, round 1

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | The sidecar exception omitted the invalid field name. | Yes | Blocking | Fixed | c73d335c | The affected suite failed test_unknown_field_is_rejected on d8e7f38d. The repair names each issue path and omits rejected values. The predecessor test and both sidecar-version privacy cases pass. |

The reviewer also identified an untested case involving an included fact type. The added integration test moves the fact type into a pinned include, regenerates the bundle and verifies the original feedback against it.

Round budget declared before the follow-up: one additional Opus review of the repair. Stop prose review if the fraction of findings caused by the prior repair exceeds one half. Resolve reproducible blocking defects with regression tests. Round 1 had one finding, one blocking, and no prior repairs. Verdict CHANGES_REQUESTED.
